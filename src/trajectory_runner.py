"""Post-hoc descriptive training-trajectory audit.

This runner is deliberately separate from ``train.py`` so the code path that
generated the 1,260 primary benchmark cards remains unchanged.  It reruns a
small, pre-specified N0 subset and records epoch-level optimisation traces.

Usage:
    python src/trajectory_runner.py configs/trajectory_smoke.json
    python src/trajectory_runner.py configs/trajectory_q4.json

For non-smoke runs, ``protocol_registration`` in the config must be replaced
with an immutable, time-stamped OSF registration URL before execution.
"""

import itertools
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pennylane as qml
from pennylane import numpy as pnp

sys.path.insert(0, str(Path(__file__).parent))
from train import (RNG, SUCCESS_ACC_MARGIN, SUCCESS_LOSS_DROP, _accuracy,
                   make_predictor)


ROOT = Path(__file__).resolve().parents[1]
PLACEHOLDER = "REPLACE_WITH_IMMUTABLE_OSF_REGISTRATION_URL"


def _data_path(cfg, encoding):
    n_qubits = int(cfg["n_qubits"])
    n_features = 2 ** n_qubits if encoding == "amplitude" else n_qubits
    variant = cfg.get("preprocessing", {}).get(encoding)
    suffix = f"_{variant}" if variant else ""
    return ROOT / "data" / f"3v5_f{n_features}{suffix}.npz"


def _cell_id(cfg, ansatz, encoding, seed):
    return (f"TRAJ_q{cfg['n_qubits']}d{cfg['depth']}_{ansatz}_"
            f"{encoding}_N0_s{seed}")


def _atomic_json(path, payload):
    tmp = path.with_suffix(path.suffix + f".tmp.{os.getpid()}")
    with open(tmp, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, allow_nan=False)
    os.replace(tmp, path)


def _full_loss(predict, params, X, targets):
    values = np.asarray([float(predict(params, x)) for x in X])
    return float(np.mean((values - np.asarray(targets)) ** 2))


def _gradient_metrics(loss_fn, params, X_monitor, t_monitor):
    grad = qml.grad(lambda p: loss_fn(p, X_monitor, t_monitor))(params)
    flat = np.asarray(grad, dtype=float).reshape(-1)
    return float(np.linalg.norm(flat)), float(np.sqrt(np.mean(flat ** 2)))


def _execute_cell(cfg, ansatz, encoding, seed, output_dir):
    cell_id = _cell_id(cfg, ansatz, encoding, seed)
    output = output_dir / f"{cell_id}.json"
    if output.exists():
        print(f"[skip] {cell_id}", flush=True)
        return

    started = time.time()
    data_file = _data_path(cfg, encoding)
    if not data_file.exists():
        raise FileNotFoundError(f"Required dataset is missing: {data_file}")
    data = dict(np.load(data_file))

    rng = RNG(seed)
    X_train, y_train = data["X_train"], data["y_train"]
    X_val, y_val = data["X_val"], data["y_val"]
    train_idx = rng.choice(len(X_train), size=min(cfg["n_train"], len(X_train)),
                           replace=False)
    val_idx = rng.choice(len(X_val), size=min(cfg["n_val"], len(X_val)),
                         replace=False)
    X_train, y_train = X_train[train_idx], y_train[train_idx]
    X_val, y_val = X_val[val_idx], y_val[val_idx]
    train_targets = 2.0 * y_train - 1.0

    predict, param_shape, evals_per_call = make_predictor(
        ansatz, encoding, int(cfg["n_qubits"]), int(cfg["depth"]),
        condition="N0")
    params = pnp.array(rng.uniform(-np.pi, np.pi, size=param_shape),
                       requires_grad=True)

    def loss_fn(theta, xb, tb):
        predictions = pnp.stack([predict(theta, x) for x in xb])
        return pnp.mean((predictions - tb) ** 2)

    monitor_n = min(int(cfg["gradient_monitor_samples"]), len(X_train))
    X_monitor = X_train[:monitor_n]
    t_monitor = pnp.array(train_targets[:monitor_n])
    optimiser = qml.AdamOptimizer(stepsize=float(cfg["lr"]))
    batch = int(cfg["batch"])
    epochs = int(cfg["epochs"])
    steps_per_epoch = int(np.ceil(len(X_train) / batch))
    n_params = int(np.prod(param_shape))

    trajectory = {key: [] for key in (
        "epoch", "train_loss", "train_accuracy", "val_accuracy",
        "gradient_l2", "gradient_rms", "parameter_l2",
        "epoch_seconds", "cumulative_hardware_equiv_circuit_evals")}
    minibatch_loss_curve = []
    cumulative_evals = 0

    def record(epoch, elapsed):
        grad_l2, grad_rms = _gradient_metrics(
            loss_fn, params, X_monitor, t_monitor)
        trajectory["epoch"].append(epoch)
        trajectory["train_loss"].append(
            _full_loss(predict, params, X_train, train_targets))
        trajectory["train_accuracy"].append(
            _accuracy(predict, params, X_train, y_train))
        trajectory["val_accuracy"].append(
            _accuracy(predict, params, X_val, y_val))
        trajectory["gradient_l2"].append(grad_l2)
        trajectory["gradient_rms"].append(grad_rms)
        trajectory["parameter_l2"].append(
            float(np.linalg.norm(np.asarray(params).reshape(-1))))
        trajectory["epoch_seconds"].append(float(elapsed))
        trajectory["cumulative_hardware_equiv_circuit_evals"].append(
            int(cumulative_evals))

    record(0, 0.0)
    for epoch in range(1, epochs + 1):
        epoch_started = time.time()
        order = rng.permutation(len(X_train))
        for step in range(steps_per_epoch):
            idx = order[step * batch:(step + 1) * batch]
            xb, tb = X_train[idx], pnp.array(train_targets[idx])
            params, loss = optimiser.step_and_cost(
                lambda theta: loss_fn(theta, xb, tb), params)
            minibatch_loss_curve.append(float(loss))
            cumulative_evals += (evals_per_call * len(idx) *
                                 (1 + 2 * n_params))
        record(epoch, time.time() - epoch_started)

    quarter = max(1, len(minibatch_loss_curve) // 4)
    early_drop = ((minibatch_loss_curve[0] -
                   min(minibatch_loss_curve[:quarter])) /
                  (abs(minibatch_loss_curve[0]) + 1e-12))
    final_val = trajectory["val_accuracy"][-1]
    majority = float(max(np.mean(y_val), 1 - np.mean(y_val)))
    success = bool(final_val >= majority + SUCCESS_ACC_MARGIN and
                   early_drop >= SUCCESS_LOSS_DROP)

    payload = {
        "schema_version": "trajectory-audit-v1",
        "analysis_role": "post-hoc descriptive trajectory audit",
        "protocol_registration": cfg["protocol_registration"],
        "cell_id": cell_id,
        "task": "3v5",
        "ansatz": ansatz,
        "encoding": encoding,
        "condition": "N0",
        "preprocessing": cfg.get("preprocessing", {}).get(encoding) or "default",
        "seed": seed,
        "n_qubits": int(cfg["n_qubits"]),
        "depth": int(cfg["depth"]),
        "data_file": str(data_file.relative_to(ROOT)),
        "training_ledger": {
            "n_train": len(X_train), "n_val": len(X_val),
            "epochs": epochs, "batch": batch, "lr": float(cfg["lr"]),
            "n_params": n_params, "gradient_monitor_samples": monitor_n,
            "gradient_monitor_rule": "first N samples of seeded training subset",
            "hardware_equiv_circuit_evals_training": int(cumulative_evals),
        },
        "outcome": {
            "majority_baseline": majority,
            "accuracy_margin": SUCCESS_ACC_MARGIN,
            "early_loss_drop_threshold": SUCCESS_LOSS_DROP,
            "early_loss_drop": float(early_drop),
            "final_val_accuracy": final_val,
            "success": success,
        },
        "trajectory": trajectory,
        "minibatch_loss_curve": minibatch_loss_curve,
        "wall_seconds": round(time.time() - started, 3),
    }
    _atomic_json(output, payload)
    print(f"[done] {cell_id} val={final_val:.3f} success={success} "
          f"({payload['wall_seconds']:.1f}s)", flush=True)


def _worker(args):
    cfg, ansatz, encoding, seed, output_dir = args
    try:
        _execute_cell(cfg, ansatz, encoding, seed, output_dir)
    except Exception as exc:
        cell_id = _cell_id(cfg, ansatz, encoding, seed)
        error_file = output_dir / f"{cell_id}.error.json"
        _atomic_json(error_file, {
            "cell_id": cell_id,
            "error_type": type(exc).__name__,
            "error": str(exc),
        })
        print(f"[ERROR] {cell_id}: {type(exc).__name__}: {exc}", flush=True)


def run(config_path):
    with open(config_path, encoding="utf-8") as handle:
        cfg = json.load(handle)
    registration = cfg.get("protocol_registration", PLACEHOLDER)
    if not cfg.get("smoke_test", False) and (
            registration == PLACEHOLDER or not registration.startswith("https://")):
        raise RuntimeError(
            "Register the trajectory-audit protocol and replace "
            "protocol_registration in the config before a real run.")
    if cfg.get("conditions") != ["N0"]:
        raise ValueError("Trajectory audit is pre-specified for N0 only")

    output_dir = ROOT / cfg["output_dir"]
    output_dir.mkdir(parents=True, exist_ok=True)
    combos = list(itertools.product(cfg["ansatze"], cfg["encodings"],
                                    cfg["seeds"]))
    print(f"[trajectory] q={cfg['n_qubits']} cells={len(combos)} "
          f"registration={registration}", flush=True)
    args = [(cfg, a, e, s, output_dir) for a, e, s in combos]
    workers = min(int(os.environ.get("QML_WORKERS", "1")), len(args))
    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as executor:
            list(executor.map(_worker, args))
    else:
        for item in args:
            _worker(item)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python src/trajectory_runner.py CONFIG.json")
    run(sys.argv[1])
