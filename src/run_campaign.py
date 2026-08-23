"""
Factorial campaign runner (Section 4 + benchmark cards, Section 4.7).

Usage:
    python3 run_campaign.py configs/dev.json
Each completed cell writes results/cards/<cell_id>.json containing
diagnostics, training outcome, and the full resource ledger.
"""

import sys, json, time, itertools
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from diagnostics import (d1_gradient_variance, d2_expressibility,
                         d3_entangling_capability,
                         d4_effective_dimension,
                         d5_kernel_target_alignment,
                         d6_fourier_richness)
from train import train_cell, classical_baseline

ROOT = Path(__file__).resolve().parents[1]


def run(config_path):
    cfg = json.load(open(config_path))
    cards_dir = ROOT / "results" / "cards"
    cards_dir.mkdir(parents=True, exist_ok=True)

    task = cfg["task"]
    nq, depth = cfg["n_qubits"], cfg["depth"]

    # --- classical parity baseline (once per task) ---
    d4q = np.load(ROOT / "data" / f"{task}_f{nq}.npz")
    base = classical_baseline(d4q, seed=cfg["seeds"][0],
                              n_train=cfg["n_train"],
                              n_val=cfg["n_val"])
    json.dump(base, open(cards_dir / f"baseline_{task}.json", "w"),
              indent=2)
    print(f"[baseline] SVM val acc = {base['svm_val_accuracy']:.3f}")

    cells = list(itertools.product(cfg["ansatze"], cfg["encodings"],
                                   cfg["conditions"], cfg["seeds"]))
    print(f"[campaign] {len(cells)} cells: "
          f"{cfg['ansatze']} x {cfg['encodings']} x "
          f"{cfg['conditions']} x seeds{cfg['seeds']}")

    for ansatz, enc, cond, seed in cells:
        cell_id = f"{task}_q{nq}d{depth}_{ansatz}_{enc}_{cond}_s{seed}"
        out = cards_dir / f"{cell_id}.json"
        if out.exists():
            print(f"[skip] {cell_id}")
            continue
        t0 = time.time()
        nf = (2 ** nq) if enc == "amplitude" else nq
        data = np.load(ROOT / "data" / f"{task}_f{nf}.npz")
        X = data["X_train"]

        # ---------- diagnostics (budgets from config) ----------
        diag, ledger = {}, {}
        r, l = d1_gradient_variance(ansatz, enc, nq, depth, X,
                                    n_inits=cfg["d1_inits"],
                                    n_probe_params=cfg["d1_probe"],
                                    seed=seed)
        diag["D1"], ledger["D1"] = r, l
        r, l = d2_expressibility(ansatz, nq, depth,
                                 n_pairs=cfg["d2_pairs"], seed=seed)
        diag["D2"], ledger["D2"] = r, l
        r, l = d3_entangling_capability(ansatz, nq, depth,
                                        n_samples=cfg["d3_samples"],
                                        seed=seed)
        diag["D3"], ledger["D3"] = r, l
        r, l = d4_effective_dimension(ansatz, enc, nq, depth, X,
                                      n_theta=cfg["d4_theta"],
                                      n_data=cfg["d4_data"],
                                      seed=seed, n_dataset=len(X))
        diag["D4"], ledger["D4"] = r, l
        r, l = d5_kernel_target_alignment(enc, X, data["y_train"], nq,
                                          n_sub=cfg["d5_sub"],
                                          seed=seed)
        diag["D5"], ledger["D5"] = r, l
        r, l = d6_fourier_richness(ansatz, enc, nq, depth, X,
                                   n_theta=cfg["d6_theta"],
                                   n_grid=cfg["d6_grid"], seed=seed)
        diag["D6"], ledger["D6"] = r, l

        # ---------- training ----------
        train_res, train_led = train_cell(
            ansatz, enc, data, nq, depth, condition=cond, seed=seed,
            n_train=cfg["n_train"], n_val=cfg["n_val"],
            epochs=cfg["epochs"], batch=cfg["batch"], lr=cfg["lr"],
            noise_p=cfg.get("noise_p", 0.01),
            readout_p=cfg.get("readout_p", 0.02))

        # ---------- cost-normalization check (Section 3.3) ----------
        c_diag = sum(l.get("circuit_evals",
                           l.get("hardware_equiv_evals",
                                 l.get("hardware_equiv_overlap_circuits",
                                       0)))
                     for l in ledger.values())
        c_train = train_led["hardware_equiv_circuit_evals"]

        card = {
            "cell_id": cell_id,
            "task": task, "ansatz": ansatz, "encoding": enc,
            "condition": cond, "seed": seed,
            "n_qubits": nq, "depth": depth,
            "diagnostics": diag,
            "diagnostic_ledger": ledger,
            "training": {k: v for k, v in train_res.items()
                         if k != "loss_curve"},
            "loss_curve": train_res["loss_curve"],
            "training_ledger": train_led,
            "cost_ratio_diag_over_train": round(c_diag / c_train, 4),
            "classical_baseline": base,
            "wall_seconds": round(time.time() - t0, 1),
        }
        json.dump(card, open(out, "w"), indent=2)
        print(f"[done] {cell_id}  acc={train_res['val_accuracy']:.3f} "
              f"success={train_res['success']} "
              f"Cdiag/Ctrain={card['cost_ratio_diag_over_train']:.3f} "
              f"({card['wall_seconds']}s)")


if __name__ == "__main__":
    run(sys.argv[1])
