"""
Light cone of the <Z_0> readout and diagnostics over live parameters
(Reviewer 4, M1, and m16). No training; noiseless gradients only.

For every ansatz x encoding x register size, using the same data files,
seeds and random stream as the published D1:
  - P, number of live parameters (non-zero gradient variance),
    qubits carrying at least one live parameter (the effective cone);
  - D1 over the published probe set (equals the card value), over all
    parameters and over live parameters; absolute initial gradient norm;
  - D4 normalised by P (published) and by the live count, from the cards.

Usage:  QML_WORKERS=8 python3 src/revision_lightcone.py
Output: results/revision_lightcone.json
"""

import sys, json, os, glob, itertools
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from revision_runner import build_model, d1_extended

ROOT = Path(__file__).resolve().parents[1]
SCALES = {4: ("minmax", 16), 8: ("minmax", 256), 12: ("centred", 784)}
SEEDS = [0, 1, 2, 3, 4]


def param_qubits(ansatz, enc, nq, depth=4, blocks=3):
    """Qubits touched by each flat parameter index."""
    if ansatz == "hea":
        per = [[i] for l in range(depth) for i in range(nq) for _ in range(2)]
    elif ansatz == "mps":
        per = [[i, i + 1] for l in range(depth) for i in range(nq - 1) for _ in range(4)]
    else:
        per, active = [], list(range(nq))
        while len(active) > 1:
            for i in range(0, len(active) - 1, 2):
                per += [[active[i], active[i + 1]]] * 4
            new = []
            for i in range(0, len(active) - 1, 2):
                per += [[active[i + 1], active[i]]] * 2
                new.append(active[i])
            if len(active) % 2 == 1:
                new.append(active[-1])
            active = new
    return per * blocks if enc == "reupload" else per


def one(args):
    ansatz, enc, nq = args
    prep, amp = SCALES[nq]
    nf = amp if enc == "amplitude" else nq
    X = np.load(ROOT / "data" / f"3v5_f{nf}_{prep}.npz")["X_train"]
    circ, shape = build_model(ansatz, enc, nq, 4, "z0")
    rs = [d1_extended(circ, shape, X, 50, 8, s)[0] for s in SEEDS]
    live_counts = [r["n_live_params"] for r in rs]
    # live set from pooled samples of all seeds is structural; recompute mask
    r0 = rs[0]
    pq = param_qubits(ansatz, enc, nq)
    # identify live indices with a dedicated pass (20 inits suffice: dead = exactly zero)
    import pennylane as qml
    from pennylane import numpy as pnp
    rng = np.random.default_rng(123)
    G = np.array([np.asarray(qml.grad(lambda p: circ(p, X[rng.integers(len(X))]))(
        pnp.array(rng.uniform(-np.pi, np.pi, size=shape), requires_grad=True))).ravel()
        for _ in range(20)])
    live = G.var(axis=0) > 1e-20
    cone = sorted({q for i in np.where(live)[0] for q in pq[i]})
    return dict(ansatz=ansatz, encoding=enc, n_qubits=nq, preprocessing=prep,
                n_params=r0["n_params"], n_live_params=int(live.sum()),
                live_counts_by_seed=live_counts, cone_qubits=cone, cone_size=len(cone),
                d1_probe_mean=float(np.mean([r["grad_var_probe_mean"] for r in rs])),
                d1_all_mean=float(np.mean([r["grad_var_all_mean"] for r in rs])),
                d1_live_mean=float(np.mean([r["grad_var_live_mean"] for r in rs])),
                grad_norm_init=float(np.mean([r["grad_norm_init_mean"] for r in rs])))


def d4_from_cards(rows):
    """Attach published D4 (ratio to P) and the ratio to live parameters."""
    pools = {4: "results/cards_phase2/S2b_q4d4_{a}_{e}_N0_s*.json",
             8: "results/cards/3v5_q8d4_{a}_{e}_N0_s*.json",
             12: "results/cards_phase2/T1_q12d4_{a}_{e}_N0_centred_s*.json"}
    for r in rows:
        pat = pools[r["n_qubits"]].format(a=r["ansatz"], e=r["encoding"])
        fs = glob.glob(str(ROOT / pat))
        if not fs:
            continue
        d4 = [json.load(open(f))["diagnostics"]["D4"] for f in fs]
        r["d4_effective_dimension"] = float(np.mean([d["effective_dimension"] for d in d4]))
        r["d4_ratio_published"] = float(np.mean([d["d_eff_ratio"] for d in d4]))
        r["d4_ratio_live"] = r["d4_effective_dimension"] / r["n_live_params"]
    return rows


if __name__ == "__main__":
    combos = list(itertools.product(["hea", "mps", "qcnn"],
                                    ["basis", "angle", "amplitude", "reupload"], [4, 8, 12]))
    w = int(os.environ.get("QML_WORKERS", "1"))
    with ProcessPoolExecutor(max_workers=w) as ex:
        rows = list(ex.map(one, combos))
    rows = d4_from_cards(rows)
    json.dump(rows, open(ROOT / "results" / "revision_lightcone.json", "w"), indent=1)
    for r in rows:
        print(f"{r['ansatz']:4s} {r['encoding']:9s} q{r['n_qubits']:2d} P={r['n_params']:3d} "
              f"live={r['n_live_params']:3d} cone={r['cone_size']:2d} "
              f"D1 probe={r['d1_probe_mean']:.4f} all={r['d1_all_mean']:.4f} live={r['d1_live_mean']:.4f} "
              f"|g0|={r['grad_norm_init']:.3f} "
              f"D4/P={r.get('d4_ratio_published', float('nan')):.3f} D4/live={r.get('d4_ratio_live', float('nan')):.3f}")
