"""
Revision campaign runner (MLST-105986, round 1).

Answers three reviewer requests with new noiseless runs:

  R1  preprocessing x scale (Reviewer 4, M2)
      Is the twelve-qubit encoding reversal caused by the register size
      or by the switch from min-max to mean-centred inputs?
      -> twelve qubits with min-max inputs, eight qubits with centred
         inputs; the two remaining cells of the 2x2 already exist.
  R2  global readout (Reviewer 4, M1)
      With <Z_0> and depth 4 the HEA/MPS output depends on qubits 0-4
      only, whatever the register size. R2 retrains HEA and MPS with the
      mean of <Z_k> over all qubits.
  R3  second task (Reviewer 4, M6)
      The prepared 4-vs-9 task at four, eight and twelve qubits.

The training loop reproduces train.train_cell exactly (same random
stream for the subsample, the initial parameters and the batch order),
so z0 runs here are directly comparable with the published cards. It
adds, without consuming random numbers:
  - full-training-set loss before training and after every epoch,
    which gives a noise-robust loss-drop criterion (Reviewer 4, M5);
  - final training accuracy (generalisation gap);
  - D1 over all parameters, the subset with non-zero gradient variance
    ("live" parameters), and absolute initial gradient norms
    (Reviewer 4, M1 and m16).

Diagnostics: D1 (extended, readout-aware), D2, D3 and D5 always; D4 and
D6 only for the z0 readout, because their implementation in
diagnostics.py is tied to <Z_0>.

Usage:
    python3 src/revision_runner.py configs/rev_r1_q12_minmax.json
Environment: QML_WORKERS = number of parallel cells (default 1).
"""

import sys, json, time, itertools, os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pennylane as qml
from pennylane import numpy as pnp

sys.path.insert(0, str(Path(__file__).parent))
from ansatze import ANSATZE
from data_encodings import ENCODINGS
from diagnostics import (d2_expressibility, d3_entangling_capability,
                         d4_effective_dimension, d5_kernel_target_alignment,
                         d6_fourier_richness)

ROOT = Path(__file__).resolve().parents[1]
RNG = np.random.default_rng
SUCCESS_ACC_MARGIN = 0.05
SUCCESS_LOSS_DROP = 0.10
LIVE_TOL = 1e-20


# ----------------------------------------------------------------------
# Model
# ----------------------------------------------------------------------
def build_model(ansatz, encoding, nq, depth, readout="z0",
                reupload_blocks=3):
    """Noiseless QNode returning <Z_0> or (1/n) sum_k <Z_k>."""
    A, E = ANSATZE[ansatz], ENCODINGS[encoding]
    dev = qml.device("default.qubit", wires=nq)
    wires = list(range(nq))
    if readout == "z0":
        obs = lambda: qml.expval(qml.PauliZ(0))
    elif readout == "meanz":
        H = qml.Hamiltonian([1.0 / nq] * nq, [qml.PauliZ(w) for w in wires])
        obs = lambda: qml.expval(H)
    else:
        raise ValueError(readout)

    if E["reupload"]:
        shape = (reupload_blocks,) + tuple(A["shape"](nq, depth))

        @qml.qnode(dev)
        def circuit(params, x):
            for b in range(reupload_blocks):
                E["fn"](x, wires)
                A["fn"](params[b], wires)
            return obs()
    else:
        shape = A["shape"](nq, depth)

        @qml.qnode(dev)
        def circuit(params, x):
            E["fn"](x, wires)
            A["fn"](params, wires)
            return obs()
    return circuit, shape


# ----------------------------------------------------------------------
# D1, extended
# ----------------------------------------------------------------------
def d1_extended(circuit, shape, X, n_inits=50, n_probe=8, seed=0):
    """
    Same random stream as diagnostics.d1_gradient_variance, so the
    probe-based value equals the published D1 for the z0 readout.
    Reports the variance over all parameters and over live parameters.
    """
    rng = RNG(seed)
    P = int(np.prod(shape))
    probe = rng.choice(P, size=min(n_probe, P), replace=False)
    G = np.zeros((n_inits, P))
    for r in range(n_inits):
        theta = pnp.array(rng.uniform(-np.pi, np.pi, size=shape),
                          requires_grad=True)
        x = X[rng.integers(len(X))]
        g = qml.grad(lambda p: circuit(p, x))(theta)
        G[r] = np.asarray(g).ravel()
    var = G.var(axis=0)
    live = var > LIVE_TOL
    norms = np.linalg.norm(G, axis=1)
    return {
        "grad_var_probe_mean": float(var[probe].mean()),
        "grad_var_all_mean": float(var.mean()),
        "grad_var_live_mean": float(var[live].mean()) if live.any() else 0.0,
        "n_params": P, "n_live_params": int(live.sum()),
        "live_fraction": float(live.mean()),
        "grad_norm_init_mean": float(norms.mean()),
        "grad_norm_init_median": float(np.median(norms)),
    }, {"circuit_evals": 2 * n_inits * P, "n_inits": n_inits}


# ----------------------------------------------------------------------
# Training (mirrors train.train_cell, N0 only)
# ----------------------------------------------------------------------
def train(circuit, shape, data, seed, n_train, n_val, epochs, batch, lr):
    rng = RNG(seed)
    X_tr, y_tr = data["X_train"], data["y_train"]
    X_va, y_va = data["X_val"], data["y_val"]
    it = rng.choice(len(X_tr), size=min(n_train, len(X_tr)), replace=False)
    iv = rng.choice(len(X_va), size=min(n_val, len(X_va)), replace=False)
    X_tr, y_tr, X_va, y_va = X_tr[it], y_tr[it], X_va[iv], y_va[iv]
    t_tr = 2.0 * y_tr - 1.0
    theta = pnp.array(rng.uniform(-np.pi, np.pi, size=shape),
                      requires_grad=True)

    def predict_all(p, X):
        return np.array([float(circuit(p, x)) for x in X])

    def full_loss(p):
        return float(np.mean((predict_all(p, X_tr) - t_tr) ** 2))

    def loss_fn(p, xb, tb):
        return pnp.mean((pnp.stack([circuit(p, x) for x in xb]) - tb) ** 2)

    opt = qml.AdamOptimizer(stepsize=lr)
    P = int(np.prod(shape))
    steps = int(np.ceil(len(X_tr) / batch))
    losses, full = [], [full_loss(theta)]
    evals = 0
    for ep in range(epochs):
        order = rng.permutation(len(X_tr))
        for s in range(steps):
            bi = order[s * batch:(s + 1) * batch]
            xb, tb = X_tr[bi], pnp.array(t_tr[bi])
            theta, l = opt.step_and_cost(lambda p: loss_fn(p, xb, tb), theta)
            losses.append(float(l))
            evals += len(bi) * (1 + 2 * P)
        full.append(full_loss(theta))

    q = max(1, len(losses) // 4)
    early_drop = (losses[0] - min(losses[:q])) / (abs(losses[0]) + 1e-12)
    q_ep = max(1, epochs // 4)
    full_drop_quarter = (full[0] - min(full[1:q_ep + 1])) / (abs(full[0]) + 1e-12)
    full_drop_total = (full[0] - min(full[1:])) / (abs(full[0]) + 1e-12)
    val_pred = predict_all(theta, X_va)
    tr_pred = predict_all(theta, X_tr)
    val_acc = float(np.mean((val_pred > 0).astype(int) == y_va))
    tr_acc = float(np.mean((tr_pred > 0).astype(int) == y_tr))
    majority = float(max(np.mean(y_va), 1 - np.mean(y_va)))
    acc_ok = val_acc >= majority + SUCCESS_ACC_MARGIN
    return {
        "val_accuracy": val_acc, "train_accuracy": tr_acc,
        "train_val_gap": tr_acc - val_acc,
        "majority_baseline": majority,
        "initial_train_loss": losses[0], "final_train_loss": losses[-1],
        "early_loss_drop": float(early_drop),
        "full_loss_drop_first_quarter": float(full_drop_quarter),
        "full_loss_drop_total": float(full_drop_total),
        "success": bool(acc_ok and early_drop >= SUCCESS_LOSS_DROP),
        "success_full_loss": bool(acc_ok and full_drop_quarter >= SUCCESS_LOSS_DROP),
    }, losses, full, {
        "hardware_equiv_circuit_evals": int(evals),
        "full_loss_evals": int(len(full) * len(X_tr)),
        "n_train": len(X_tr), "n_val": len(X_va), "epochs": epochs,
        "batch": batch, "lr": lr, "seed": seed, "n_params": P,
    }


# ----------------------------------------------------------------------
# Cell
# ----------------------------------------------------------------------
def n_features(cfg, enc):
    nq = cfg["n_qubits"]
    if enc == "amplitude":
        return cfg.get("amplitude_features", 2 ** nq)
    return nq


def cell_id(cfg, ansatz, enc, seed):
    return "_".join([cfg["study"], cfg["task"], f"q{cfg['n_qubits']}d{cfg['depth']}",
                     ansatz, enc, cfg["preprocessing"], cfg["readout"],
                     f"s{seed}"])


def run_cell(cfg, ansatz, enc, seed, cards):
    cid = cell_id(cfg, ansatz, enc, seed)
    out = cards / f"{cid}.json"
    if out.exists():
        print(f"[skip] {cid}", flush=True); return
    nq, depth = cfg["n_qubits"], cfg["depth"]
    readout = cfg["readout"]
    if ansatz == "qcnn" and readout != "z0":
        print(f"[skip] {cid}: QCNN pools onto qubit 0; only z0 is defined",
              flush=True); return
    dpath = ROOT / "data" / f"{cfg['task']}_f{n_features(cfg, enc)}_{cfg['preprocessing']}.npz"
    if not dpath.exists():
        print(f"[MISSING DATA] {dpath}", flush=True); return
    t0 = time.time()
    data = dict(np.load(dpath))
    X, y = data["X_train"], data["y_train"]
    circuit, shape = build_model(ansatz, enc, nq, depth, readout)

    diag, ledger = {}, {}
    diag["D1"], ledger["D1"] = d1_extended(circuit, shape, X,
                                           cfg["d1_inits"], cfg["d1_probe"], seed)
    diag["D2"], ledger["D2"] = d2_expressibility(ansatz, nq, depth,
                                                 n_pairs=cfg["d2_pairs"], seed=seed)
    diag["D3"], ledger["D3"] = d3_entangling_capability(ansatz, nq, depth,
                                                        n_samples=cfg["d3_samples"], seed=seed)
    diag["D5"], ledger["D5"] = d5_kernel_target_alignment(enc, X, y, nq,
                                                          n_sub=cfg["d5_sub"], seed=seed)
    if readout == "z0":
        diag["D4"], ledger["D4"] = d4_effective_dimension(
            ansatz, enc, nq, depth, X=X, n_theta=cfg["d4_theta"],
            n_data=cfg["d4_data"], seed=seed, n_dataset=len(X))
        diag["D6"], ledger["D6"] = d6_fourier_richness(
            ansatz, enc, nq, depth, X=X, n_theta=cfg["d6_theta"],
            n_grid=cfg["d6_grid"], seed=seed)

    tr, losses, full, tl = train(circuit, shape, data, seed, cfg["n_train"],
                                 cfg["n_val"], cfg["epochs"], cfg["batch"],
                                 cfg["lr"])
    card = {
        "cell_id": cid, "study": cfg["study"], "task": cfg["task"],
        "ansatz": ansatz, "encoding": enc, "condition": "N0",
        "preprocessing": cfg["preprocessing"], "readout": readout,
        "n_features": n_features(cfg, enc), "seed": seed,
        "n_qubits": nq, "depth": depth,
        "diagnostics": diag, "diagnostic_ledger": ledger,
        "training": tr, "loss_curve": losses, "full_train_loss_by_epoch": full,
        "training_ledger": tl,
        "preregistration": cfg.get("preregistration"),
        "wall_seconds": round(time.time() - t0, 1),
    }
    json.dump(card, open(out, "w"), indent=2)
    print(f"[done] {cid} val={tr['val_accuracy']:.3f} train={tr['train_accuracy']:.3f} "
          f"success={tr['success']} ({card['wall_seconds']:.0f}s)", flush=True)


def _one(args):
    cfg, combo, cards = args
    try:
        run_cell(cfg, *combo, cards)
    except Exception as e:
        print(f"[ERROR] {combo}: {type(e).__name__}: {e}", flush=True)


def run(config_path):
    cfg = json.load(open(config_path))
    cards = ROOT / "results" / "cards_revision"
    cards.mkdir(parents=True, exist_ok=True)
    combos = list(itertools.product(cfg["ansatze"], cfg["encodings"], cfg["seeds"]))
    workers = int(os.environ.get("QML_WORKERS", "1"))
    print(f"[{cfg['study']}] {len(combos)} cells, {workers} workers", flush=True)
    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            list(ex.map(_one, [(cfg, c, cards) for c in combos]))
    else:
        for c in combos:
            _one((cfg, c, cards))


if __name__ == "__main__":
    run(sys.argv[1])
