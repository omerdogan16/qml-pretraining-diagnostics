"""
Data pipeline (Section 4.3 of the manuscript).

Tasks:
  3v5     - binary MNIST digits 3 vs 5
  4v9     - binary MNIST digits 4 vs 9
  4class  - digits {0,1,2,3}

Pipeline: load -> filter classes -> PCA to n_features -> min-max scale
to [0,1] -> fixed stratified 60/20/20 split (seed 42) -> save .npz +
JSON manifest (benchmark-card provenance fields).

DATA SOURCE HANDLING
--------------------
`load_raw(source="auto")` tries, in order:
  1. "mnist"  : fetch_openml('mnist_784')  - full 28x28 MNIST (70k).
                Requires internet access to openml.org.
  2. "digits" : sklearn.datasets.load_digits() - bundled OFFLINE 8x8
                digits (1797 samples). Used automatically as fallback
                when MNIST cannot be downloaded (e.g. sandboxed or
                air-gapped environments).
The manifest records which source was actually used, so results are
never silently mislabeled. Final paper experiments MUST use
source="mnist" on a machine with internet access; the digits fallback
exists only to develop and test the pipeline end-to-end.
"""

import json
import numpy as np
from pathlib import Path
from sklearn.decomposition import PCA
from sklearn.model_selection import train_test_split

TASKS = {
    "3v5":    {"classes": [3, 5], "binary": True},
    "4v9":    {"classes": [4, 9], "binary": True},
    "4class": {"classes": [0, 1, 2, 3], "binary": False},
}

SPLIT_SEED = 42
SPLITS = (0.6, 0.2, 0.2)   # train / val / test


_RAW_CACHE = {}


def load_raw(source="auto"):
    """Return (X, y, source_used). X float64 flat images, y int labels.
    Result is cached per `source` so repeated build_task calls load once."""
    if source in _RAW_CACHE:
        return _RAW_CACHE[source]
    result = _load_raw_uncached(source)
    _RAW_CACHE[source] = result
    return result


def _load_raw_uncached(source):
    # --- local Keras-format mnist.npz (x_train/y_train/x_test/y_test) ---
    if source.endswith(".npz"):
        d = np.load(source)
        X = np.concatenate([d["x_train"], d["x_test"]]).astype(np.float64)
        y = np.concatenate([d["y_train"], d["y_test"]]).astype(int)
        X = X.reshape(len(X), -1) / 255.0   # flatten 28x28 -> 784, scale
        return X, y, "mnist_local_npz"
    if source in ("auto", "mnist"):
        try:
            from sklearn.datasets import fetch_openml
            X, y = fetch_openml("mnist_784", version=1,
                                return_X_y=True, as_frame=False)
            return X.astype(np.float64), y.astype(int), "mnist_784"
        except Exception as e:
            if source == "mnist":
                raise RuntimeError(
                    f"MNIST download failed and source='mnist' was "
                    f"forced: {e}") from e
            print(f"[data] MNIST unavailable ({type(e).__name__}); "
                  f"falling back to offline sklearn digits (8x8).")
    from sklearn.datasets import load_digits
    d = load_digits()
    return d.data.astype(np.float64), d.target.astype(int), "sklearn_digits_8x8"


def build_task(task, n_features, source="auto", out_dir="data"):
    """
    Build one task dataset reduced to `n_features` PCA components.
    n_features should equal n_qubits for angle/re-uploading encodings,
    and 2**n_qubits for amplitude encoding.
    Saves <out_dir>/<task>_f<n_features>.npz and a matching manifest.
    """
    cfg = TASKS[task]
    X, y, used = load_raw(source)

    mask = np.isin(y, cfg["classes"])
    Xs, ys = X[mask], y[mask]
    # Relabel to 0..K-1 (binary: {0,1} -> mapped to {-1,+1} at model level)
    label_map = {c: i for i, c in enumerate(cfg["classes"])}
    ys = np.vectorize(label_map.get)(ys)

    # --- fixed stratified splits BEFORE fitting PCA (no leakage) ---
    X_tr, X_tmp, y_tr, y_tmp = train_test_split(
        Xs, ys, train_size=SPLITS[0], stratify=ys, random_state=SPLIT_SEED)
    rel = SPLITS[1] / (SPLITS[1] + SPLITS[2])
    X_va, X_te, y_va, y_te = train_test_split(
        X_tmp, y_tmp, train_size=rel, stratify=y_tmp,
        random_state=SPLIT_SEED)

    # --- PCA fit on train only, applied to all splits ---
    n_comp = min(n_features, X_tr.shape[1], len(X_tr))
    pca = PCA(n_components=n_comp, random_state=SPLIT_SEED)
    Z_tr = pca.fit_transform(X_tr)
    Z_va, Z_te = pca.transform(X_va), pca.transform(X_te)

    # --- min-max scale to [0,1] using train statistics only ---
    lo, hi = Z_tr.min(axis=0), Z_tr.max(axis=0)
    span = np.where(hi - lo == 0, 1.0, hi - lo)
    scale = lambda Z: np.clip((Z - lo) / span, 0.0, 1.0)
    Z_tr, Z_va, Z_te = scale(Z_tr), scale(Z_va), scale(Z_te)

    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    stem = f"{task}_f{n_features}"
    np.savez_compressed(out / f"{stem}.npz",
                        X_train=Z_tr, y_train=y_tr,
                        X_val=Z_va,   y_val=y_va,
                        X_test=Z_te,  y_test=y_te)

    manifest = {
        "task": task,
        "classes_original": cfg["classes"],
        "binary": cfg["binary"],
        "data_source": used,
        "source_warning": (None if used in ("mnist_784", "mnist_local_npz")
                           else
                           "FALLBACK dataset - development only; rerun "
                           "with source='mnist' for paper results"),
        "n_features_requested": n_features,
        "n_features_actual": int(n_comp),
        "pca_variance_explained": float(pca.explained_variance_ratio_.sum()),
        "split_seed": SPLIT_SEED,
        "splits": {"train": len(y_tr), "val": len(y_va), "test": len(y_te)},
        "class_balance_train": np.bincount(y_tr).tolist(),
        "scaling": "min-max to [0,1], train-fitted",
        "leakage_control": "PCA and scaler fitted on train split only",
    }
    with open(out / f"{stem}_manifest.json", "w") as f:
        json.dump(manifest, f, indent=2)
    return manifest


if __name__ == "__main__":
    import sys
    src = sys.argv[1] if len(sys.argv) > 1 else "auto"
    for task in TASKS:
        for nf in (4, 8, 16, 256):     # 4/8 qubit + amplitude (2^4, 2^8)
            m = build_task(task, nf, source=src,
                           out_dir="data")
            print(f"{task:7s} f={nf:2d}  src={m['data_source']:18s} "
                  f"var={m['pca_variance_explained']:.3f}  "
                  f"train/val/test={m['splits']['train']}/"
                  f"{m['splits']['val']}/{m['splits']['test']}")
