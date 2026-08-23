"""
Ön kayıtlı çalışma S1 için veri varyantları (H1).

Mevcut data_pipeline.py'ye dokunmadan, aynı bölmeleri kullanarak
farklı ön işleme zincirleriyle veri kümeleri üretir:

  minmax  : PCA -> min-max [0,1]        (mevcut boru hattı, referans)
  centred : PCA -> ortalama merkezleme  (ölçekleme yok)

L2 normalizasyonu genlik gömmesi tarafından uygulanır, burada değil.
Bölme tohumu ve oranları data_pipeline.py ile birebir aynıdır, böylece
S1 sonuçları önceki kampanyayla karşılaştırılabilir kalır.

Kullanım:
    python3 src/data_variants.py data/mnist_raw.npz
Çıktı:
    data/3v5_f{N}_{variant}.npz  ve  ..._manifest.json
"""

import sys, json
from pathlib import Path
import numpy as np
from sklearn.decomposition import PCA
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
SPLIT_SEED = 42
SPLITS = (0.6, 0.2, 0.2)
TASK_CLASSES = [3, 5]
FEATURES = [4, 8, 16, 256]
VARIANTS = ["minmax", "centred"]


def load_raw(npz_path):
    d = np.load(npz_path)
    X = np.concatenate([d["x_train"], d["x_test"]]).astype(np.float64)
    y = np.concatenate([d["y_train"], d["y_test"]]).astype(int)
    return X.reshape(len(X), -1) / 255.0, y


def build(npz_path, n_features, variant, out_dir):
    X, y = load_raw(npz_path)
    mask = np.isin(y, TASK_CLASSES)
    Xs = X[mask]
    ys = (y[mask] == TASK_CLASSES[1]).astype(int)

    X_tr, X_tmp, y_tr, y_tmp = train_test_split(
        Xs, ys, train_size=SPLITS[0], stratify=ys, random_state=SPLIT_SEED)
    rel = SPLITS[1] / (SPLITS[1] + SPLITS[2])
    X_va, X_te, y_va, y_te = train_test_split(
        X_tmp, y_tmp, train_size=rel, stratify=y_tmp,
        random_state=SPLIT_SEED)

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
    stem = f"3v5_f{n_features}_{variant}"
    np.savez_compressed(out / f"{stem}.npz",
                        X_train=Z_tr, y_train=y_tr,
                        X_val=Z_va, y_val=y_va,
                        X_test=Z_te, y_test=y_te)
    manifest = {
        "task": "3v5", "variant": variant,
        "n_features_requested": n_features,
        "n_features_actual": int(n_comp),
        "pca_variance_explained": float(pca.explained_variance_ratio_.sum()),
        "split_seed": SPLIT_SEED,
        "splits": {"train": len(y_tr), "val": len(y_va), "test": len(y_te)},
        "scaling": ("min-max to [0,1], train-fitted" if variant == "minmax"
                    else "mean-centred, train-fitted; no scaling"),
        "leakage_control": "PCA and scaler fitted on train split only",
        "preregistration": "https://osf.io/ncrx6",
    }
    json.dump(manifest, open(out / f"{stem}_manifest.json", "w"), indent=2)
    return manifest


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "data" / "mnist_raw.npz")
    for v in VARIANTS:
        for nf in FEATURES:
            m = build(src, nf, v, ROOT / "data")
            print(f"{v:8s} f={nf:4d}  var={m['pca_variance_explained']:.3f}  "
                  f"train/val/test={m['splits']['train']}/"
                  f"{m['splits']['val']}/{m['splits']['test']}")
