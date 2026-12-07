"""
Held-out test additions for MLST-105986, round 1 (Reviewer 4, M8 and M2).

1. Random-Fourier-feature baseline with a tuned bandwidth. The submitted
   version used RBFSampler with its default gamma = 1 on standardised
   inputs, which at 8 and 12 features gives near-zero kernel values and
   near-chance accuracy. Here gamma and C are tuned by the same three-fold
   cross-validation as the other classical models, on the same subsample
   and the same test examples as results/testset_eval.json.
2. Twelve-qubit selection rerun after the revision runs. Applying the
   registered selection rule (highest mean validation accuracy under N0)
   to all twelve-qubit cards, including the min-max cells of R1, selects
   a different configuration; it is retrained with seeds 0-2 and evaluated
   once on the untouched test split, next to the classical suite on the
   same min-max features.

Usage:  python3 src/revision_testset.py   -> results/revision_testset.json
"""

import sys, json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).parent))
from testset import pick_best, classical_suite, train_and_test


def tuned_rff(d, n_train=240, seed=0):
    from sklearn.linear_model import LogisticRegression
    from sklearn.kernel_approximation import RBFSampler
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import GridSearchCV
    rng = np.random.default_rng(seed)
    it = rng.choice(len(d["X_train"]), size=min(n_train, len(d["X_train"])), replace=False)
    Xtr, ytr = d["X_train"][it], d["y_train"][it]
    est = make_pipeline(StandardScaler(), RBFSampler(random_state=seed, n_components=500),
                        LogisticRegression(max_iter=5000))
    grid = {"rbfsampler__gamma": [0.003, 0.01, 0.03, 0.1, 0.3, 1.0],
            "logisticregression__C": [0.1, 1, 10]}
    gs = GridSearchCV(est, grid, cv=3, n_jobs=1).fit(Xtr, ytr)
    return {"test_accuracy": float(gs.score(d["X_test"], d["y_test"])),
            "best_params": {k: str(v) for k, v in gs.best_params_.items()}}


def _seed(args):
    sel, d, seed = args
    return train_and_test(sel["ansatz"], sel["encoding"], d, 12, sel["depth"], seed,
                          n_train=240, epochs=12)


if __name__ == "__main__":
    prev = json.load(open(ROOT / "results" / "testset_eval.json"))
    out = {"rff_tuned": {}}
    cache = ROOT / "results" / "revision_rff_tuned.json"
    if cache.exists():  # written by an earlier, interrupted run of this script
        out["rff_tuned"] = json.load(open(cache))
    for key, nq in [("q4", 4), ("q8", 8), ("q12", 12)]:
        if key in out["rff_tuned"]:
            continue
        d = dict(np.load(ROOT / "data" / prev[key]["data_file"]))
        n_train = 400 if nq == 4 else 240
        r = tuned_rff(d, n_train)
        r["previous_default_gamma"] = prev[key]["classical_test"]["rff_linear"]["test_accuracy"]
        out["rff_tuned"][key] = r
        json.dump(out["rff_tuned"], open(cache, "w"), indent=1)
        print(key, r, flush=True)

    sel = pick_best(str(ROOT / "results" / "cards*" / "*.json"), 12)
    print("12-qubit selection incl. revision cells:", sel, flush=True)
    d = dict(np.load(ROOT / "data" / f"3v5_f12_{sel['preprocessing']}.npz"))
    with ProcessPoolExecutor(max_workers=3) as ex:
        res = list(ex.map(_seed, [(sel, d, s) for s in range(3)]))
    test = [r["test"] for r in res]
    classical = classical_suite(d, 240)
    classical["rff_tuned"] = tuned_rff(d, 240)
    best_cl = max(v["test_accuracy"] for k, v in classical.items() if k != "rff_linear")
    out["q12_reselected"] = {
        "selected": sel, "quantum_val_per_seed": [r["val"] for r in res],
        "quantum_test_per_seed": test, "quantum_test_mean": float(np.mean(test)),
        "quantum_test_std": float(np.std(test)), "classical_test": classical,
        "quantum_minus_best_classical": float(np.mean(test) - best_cl)}
    json.dump(out, open(ROOT / "results" / "revision_testset.json", "w"), indent=1)
    print(json.dumps(out["q12_reselected"], indent=1))
