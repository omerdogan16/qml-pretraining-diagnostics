"""
Training loop and noise conditions (Sections 4.4-4.5 of the manuscript).

Noise conditions:
  N0 : noiseless statevector simulation (analytic expectation values)
  N1 : layer-wise depolarizing noise + measurement bit-flip (readout),
       simulated on default.mixed. Approximation note: noise is applied
       per ansatz layer on all wires rather than per gate; the layer
       rate is calibrated so total noise matches gate-wise budgets.
  N2 : N1 + linear zero-noise extrapolation (ZNE): expectations
       evaluated at rates p and 2p, extrapolated to 0. Mitigation
       doubles the circuit-evaluation cost (recorded in ledger).

Pre-registered success criteria (fixed BEFORE experiments):
  success :=  (final val accuracy >= majority_baseline + 0.05)
          AND (train loss decreased by >= 10% within the first
               quarter of the evaluation budget)
"""

import json
import numpy as np
import pennylane as qml
from pennylane import numpy as pnp

from ansatze import ANSATZE
from data_encodings import ENCODINGS

RNG = np.random.default_rng

SUCCESS_ACC_MARGIN = 0.05
SUCCESS_LOSS_DROP = 0.10


# ----------------------------------------------------------------------
# Noisy model builder
# ----------------------------------------------------------------------
def build_train_model(ansatz_name, encoding_name, n_qubits, depth,
                      noise_p=0.0, readout_p=0.0, reupload_blocks=3):
    """QNode <Z_0> with optional layer-wise depolarizing + readout noise."""
    A, E = ANSATZE[ansatz_name], ENCODINGS[encoding_name]
    dev_name = "default.mixed" if (noise_p > 0 or readout_p > 0) \
        else "default.qubit"
    dev = qml.device(dev_name, wires=n_qubits)
    wires = list(range(n_qubits))

    def _noise_layer():
        if noise_p > 0:
            for w in wires:
                qml.DepolarizingChannel(noise_p, wires=w)

    if E["reupload"]:
        block_shape = A["shape"](n_qubits, depth)
        param_shape = (reupload_blocks,) + tuple(block_shape)

        @qml.qnode(dev)
        def circuit(params, x):
            for b in range(reupload_blocks):
                E["fn"](x, wires)
                A["fn"](params[b], wires)
                _noise_layer()
            if readout_p > 0:
                qml.BitFlip(readout_p, wires=0)
            return qml.expval(qml.PauliZ(0))
    else:
        param_shape = A["shape"](n_qubits, depth)

        @qml.qnode(dev)
        def circuit(params, x):
            E["fn"](x, wires)
            A["fn"](params, wires)
            _noise_layer()
            if readout_p > 0:
                qml.BitFlip(readout_p, wires=0)
            return qml.expval(qml.PauliZ(0))

    return circuit, param_shape


def make_predictor(ansatz_name, encoding_name, n_qubits, depth,
                   condition="N0", noise_p=0.01, readout_p=0.02,
                   reupload_blocks=3):
    """
    Returns (predict(params, x) -> expectation in [-1,1],
             param_shape, evals_per_call).
    N2 wraps two noisy models (p and 2p) with linear ZNE.
    """
    if condition == "N0":
        c, s = build_train_model(ansatz_name, encoding_name, n_qubits,
                                 depth, 0.0, 0.0, reupload_blocks)
        return c, s, 1
    if condition == "N1":
        c, s = build_train_model(ansatz_name, encoding_name, n_qubits,
                                 depth, noise_p, readout_p,
                                 reupload_blocks)
        return c, s, 1
    if condition == "N2":
        c1, s = build_train_model(ansatz_name, encoding_name, n_qubits,
                                  depth, noise_p, readout_p,
                                  reupload_blocks)
        c2, _ = build_train_model(ansatz_name, encoding_name, n_qubits,
                                  depth, 2 * noise_p, readout_p,
                                  reupload_blocks)

        def zne(params, x):
            return 2 * c1(params, x) - c2(params, x)   # linear extrap.
        return zne, s, 2
    raise ValueError(condition)


# ----------------------------------------------------------------------
# Training (binary: labels {0,1} -> targets {-1,+1})
# ----------------------------------------------------------------------
def _accuracy(predict, params, X, y):
    preds = np.array([float(predict(params, x)) for x in X])
    return float(np.mean((preds > 0).astype(int) == y))


def train_cell(ansatz_name, encoding_name, task_data, n_qubits, depth,
               condition="N0", seed=0, n_train=200, n_val=100,
               epochs=30, batch=16, lr=0.05, noise_p=0.01,
               readout_p=0.02):
    """
    Train one (ansatz, encoding, condition, seed) cell on a fixed
    subsample; return metrics + ledger + pre-registered success label.
    """
    rng = RNG(seed)
    X_tr, y_tr = task_data["X_train"], task_data["y_train"]
    X_va, y_va = task_data["X_val"], task_data["y_val"]
    it = rng.choice(len(X_tr), size=min(n_train, len(X_tr)),
                    replace=False)
    iv = rng.choice(len(X_va), size=min(n_val, len(X_va)),
                    replace=False)
    X_tr, y_tr, X_va, y_va = X_tr[it], y_tr[it], X_va[iv], y_va[iv]
    t_tr = 2.0 * y_tr - 1.0                     # {0,1} -> {-1,+1}

    predict, pshape, evals_per_call = make_predictor(
        ansatz_name, encoding_name, n_qubits, depth, condition,
        noise_p, readout_p)
    theta = pnp.array(rng.uniform(-np.pi, np.pi, size=pshape),
                      requires_grad=True)

    def loss_fn(params, xb, tb):
        preds = pnp.stack([predict(params, x) for x in xb])
        return pnp.mean((preds - tb) ** 2)

    opt = qml.AdamOptimizer(stepsize=lr)
    losses, evals = [], 0
    steps_per_epoch = int(np.ceil(len(X_tr) / batch))
    total_steps = epochs * steps_per_epoch

    for ep in range(epochs):
        order = rng.permutation(len(X_tr))
        for s in range(steps_per_epoch):
            bi = order[s * batch:(s + 1) * batch]
            xb, tb = X_tr[bi], pnp.array(t_tr[bi])
            theta, l = opt.step_and_cost(
                lambda p: loss_fn(p, xb, tb), theta)
            losses.append(float(l))
            # ledger: fwd + backprop-equivalent parameter-shift cost
            P = int(np.prod(pshape))
            evals += evals_per_call * len(bi) * (1 + 2 * P)

    # --- pre-registered success evaluation ---
    q = max(1, len(losses) // 4)
    early_drop = (losses[0] - min(losses[:q])) / (abs(losses[0]) + 1e-12)
    val_acc = _accuracy(predict, theta, X_va, y_va)
    majority = float(max(np.mean(y_va), 1 - np.mean(y_va)))
    success = bool(val_acc >= majority + SUCCESS_ACC_MARGIN
                   and early_drop >= SUCCESS_LOSS_DROP)

    return {
        "val_accuracy": val_acc,
        "majority_baseline": majority,
        "final_train_loss": losses[-1],
        "initial_train_loss": losses[0],
        "early_loss_drop": float(early_drop),
        "success": success,
        "loss_curve": losses,
    }, {
        "hardware_equiv_circuit_evals": int(evals),
        "n_train": len(X_tr), "n_val": len(X_va),
        "epochs": epochs, "batch": batch, "lr": lr,
        "condition": condition, "noise_p": noise_p,
        "readout_p": readout_p, "seed": seed,
        "n_params": int(np.prod(pshape)),
    }


# ----------------------------------------------------------------------
# Classical baseline (parity reference, Section 4.3)
# ----------------------------------------------------------------------
def classical_baseline(task_data, seed=0, n_train=200, n_val=100):
    """Tuned RBF-SVM on the identical subsample (grid over C, gamma)."""
    from sklearn.svm import SVC
    from sklearn.model_selection import GridSearchCV
    rng = RNG(seed)
    X_tr, y_tr = task_data["X_train"], task_data["y_train"]
    X_va, y_va = task_data["X_val"], task_data["y_val"]
    it = rng.choice(len(X_tr), size=min(n_train, len(X_tr)),
                    replace=False)
    iv = rng.choice(len(X_va), size=min(n_val, len(X_va)),
                    replace=False)
    gs = GridSearchCV(SVC(kernel="rbf"),
                      {"C": [0.1, 1, 10], "gamma": ["scale", 0.5, 2.0]},
                      cv=3, n_jobs=-1)
    gs.fit(X_tr[it], y_tr[it])
    return {"svm_val_accuracy":
            float(gs.score(X_va[iv], y_va[iv])),
            "svm_best_params": gs.best_params_}
