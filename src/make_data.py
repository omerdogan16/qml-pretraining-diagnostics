"""
Dataset builder for the revision campaign (MLST-105986, round 1).

Produces every dataset used by the revision runs from the raw MNIST file,
with the same split and PCA settings as data_pipeline.py and
data_variants.py (split seed 42, stratified 60/20/20, PCA and scaler
fitted on the training split only).

Files written: data/{task}_f{n_features}_{variant}.npz (+ _manifest.json)

  task     : 3v5 (digits 3 vs 5) or 4v9 (digits 4 vs 9)
  variant  : minmax  -> PCA, then min-max scaling to [0,1]
             centred -> PCA, then subtraction of the training mean;
                        no rescaling (angles are therefore unbounded)

Feature counts: 4, 8, 12 (one feature per qubit) and 16, 256, 784
(amplitude encoding). 784 is the full PCA rotation of the 28x28 image
and is the count used by the twelve-qubit amplitude runs; it is zero-
padded to 4096 amplitudes by the embedding.

Verification: for task 3v5 this script reproduces the stored manifests
(pca_variance_explained and split sizes) and the stored D5 values of
the twelve-qubit cards to six decimal places.

Usage:
    python3 src/make_data.py data/mnist_raw.npz
"""

import sys, json
from pathlib import Path
import numpy as np
from sklearn.decomposition import PCA
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
SPLIT_SEED = 42
SPLITS = (0.6, 0.2, 0.2)
TASKS = {"3v5": (3, 5), "4v9": (4, 9)}
FEATURES = [4, 8, 12, 16, 256, 784]
VARIANTS = ["minmax", "centred"]


def load_raw(npz_path):
    d = np.load(npz_path)
    X = np.concatenate([d["x_train"], d["x_test"]]).astype(np.float64)
    y = np.concatenate([d["y_train"], d["y_test"]]).astype(int)
    return X.reshape(len(X), -1) / 255.0, y


def splits(X, y, classes):
    mask = np.isin(y, classes)
    Xs, ys = X[mask], (y[mask] == classes[1]).astype(int)
    X_tr, X_tmp, y_tr, y_tmp = train_test_split(
        Xs, ys, train_size=SPLITS[0], stratify=ys, random_state=SPLIT_SEED)
    rel = SPLITS[1] / (SPLITS[1] + SPLITS[2])
    X_va, X_te, y_va, y_te = train_test_split(
        X_tmp, y_tmp, train_size=rel, stratify=y_tmp,
        random_state=SPLIT_SEED)
    return X_tr, y_tr, X_va, y_va, X_te, y_te


def build(X, y, task, n_features, variant, out_dir):
    X_tr, y_tr, X_va, y_va, X_te, y_te = splits(X, y, TASKS[task])
    n_comp = min(n_features, X_tr.shape[1], len(X_tr))
    pca = PCA(n_components=n_comp, random_state=SPLIT_SEED)
    Z_tr = pca.fit_transform(X_tr)
    Z_va, Z_te = pca.transform(X_va), pca.transform(X_te)

    if variant == "minmax":
        lo, hi = Z_tr.min(0), Z_tr.max(0)
        span = np.where(hi - lo == 0, 1.0, hi - lo)
        f = lambda Z: np.clip((Z - lo) / span, 0.0, 1.0)
    elif variant == "centred":
        mu = Z_tr.mean(0)
        f = lambda Z: Z - mu
    else:
        raise ValueError(variant)
    Z_tr, Z_va, Z_te = f(Z_tr), f(Z_va), f(Z_te)

    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    stem = f"{task}_f{n_features}_{variant}"
    np.savez_compressed(out / f"{stem}.npz",
                        X_train=Z_tr, y_train=y_tr, X_val=Z_va, y_val=y_va,
                        X_test=Z_te, y_test=y_te)
    manifest = {
        "task": task, "classes": list(TASKS[task]), "variant": variant,
        "n_features_requested": n_features,
        "n_features_actual": int(n_comp),
        "pca_variance_explained": float(pca.explained_variance_ratio_.sum()),
        "split_seed": SPLIT_SEED,
        "splits": {"train": len(y_tr), "val": len(y_va), "test": len(y_te)},
        "class_balance_train": np.bincount(y_tr).tolist(),
        "train_feature_range": [float(Z_tr.min()), float(Z_tr.max())],
        "train_feature_std_mean": float(Z_tr.std(0).mean()),
        "scaling": ("min-max to [0,1], train-fitted" if variant == "minmax"
                    else "mean-centred, train-fitted; no rescaling"),
        "leakage_control": "PCA and scaler fitted on train split only",
    }
    json.dump(manifest, open(out / f"{stem}_manifest.json", "w"), indent=2)
    return manifest


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "data" / "mnist_raw.npz")
    X, y = load_raw(src)
    for task in TASKS:
        for v in VARIANTS:
            for nf in FEATURES:
                m = build(X, y, task, nf, v, ROOT / "data")
                print(f"{task} {v:8s} f={nf:4d} "
                      f"var={m['pca_variance_explained']:.4f} "
                      f"range=[{m['train_feature_range'][0]:+.2f},"
                      f"{m['train_feature_range'][1]:+.2f}] "
                      f"n={m['splits']['train']}/{m['splits']['val']}/"
                      f"{m['splits']['test']}")
