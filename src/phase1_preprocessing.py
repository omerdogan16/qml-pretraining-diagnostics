"""
FAZ 1 — Ön işleme kontrolleri (hakem eleştirisi #4)

Soru: Sekiz kübitte gözlenen genlik kodlaması çöküşü, genlik
kodlamasının kendi özelliği mi, yoksa PCA → min-max → L2 ön işleme
zincirimizin bir yan ürünü mü?

Yöntem: Beş ön işleme varyantı × altı özellik sayısı için, EĞİTİM
YAPMADAN durum geometrisini ölçer. Genlik kodlamalı durumlar hazırlanır
ve şu nicelikler hesaplanır:
  - sınıf içi / sınıflar arası ortalama fidelite ve ayrım
  - kernel matrisi özdeğer spektrumu ve etkin rank
  - kernel-hedef hizalanması (D5)
  - kernel ortalaması/std (temsil çökmesi göstergesi)

ÖNCEDEN BELİRLENMİŞ KARAR KURALI (deneyden önce sabitlenmiştir):
  Ayrım = (sınıflar arası ortalama fidelite) − (sınıf içi ortalama fidelite)
  |Ayrım| < 0.01 ise "çökmüş geometri" sayılır.
  - Varyant A çökmüş, B/C/E çökmemişse  -> ARTEFAKT
  - Tüm varyantlar çökmüşse             -> GENLİK KODLAMASININ ÖZELLİĞİ
  - Yalnız yüksek özellik sayılarında çöküş -> BOYUT ETKİSİ

Kullanım:
    python3 phase1_preprocessing.py [out.json]
"""

import sys, json, itertools
from pathlib import Path
import numpy as np
import pennylane as qml
from sklearn.decomposition import PCA
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
N_SUB = 120          # geometri örneklemi (sınıf başına dengeli)
FEATURES = [8, 16, 32, 64, 128, 256]
VARIANTS = ["A_minmax01", "B_standard", "C_center", "D_rawpixel", "E_minmax11"]
COLLAPSE_THRESHOLD = 0.01


def load_mnist(path):
    d = np.load(path)
    X = np.concatenate([d["x_train"], d["x_test"]]).astype(np.float64)
    y = np.concatenate([d["y_train"], d["y_test"]]).astype(int)
    return X.reshape(len(X), -1) / 255.0, y


def make_variant(Xtr, Xte, variant, n_feat):
    """Ön işleme varyantını uygula. Dönüş: (Z_train, Z_test)."""
    if variant == "D_rawpixel":
        # PCA yok: ilk n_feat pikseli varyansa göre seç
        var = Xtr.var(axis=0)
        idx = np.argsort(var)[::-1][:n_feat]
        return Xtr[:, idx], Xte[:, idx]

    pca = PCA(n_components=min(n_feat, Xtr.shape[1]), random_state=SEED)
    Ztr = pca.fit_transform(Xtr); Zte = pca.transform(Xte)

    if variant == "A_minmax01":
        lo, hi = Ztr.min(0), Ztr.max(0)
        span = np.where(hi - lo == 0, 1.0, hi - lo)
        f = lambda Z: np.clip((Z - lo) / span, 0.0, 1.0)
    elif variant == "E_minmax11":
        lo, hi = Ztr.min(0), Ztr.max(0)
        span = np.where(hi - lo == 0, 1.0, hi - lo)
        f = lambda Z: np.clip(2 * (Z - lo) / span - 1.0, -1.0, 1.0)
    elif variant == "B_standard":
        mu, sd = Ztr.mean(0), Ztr.std(0)
        sd = np.where(sd == 0, 1.0, sd)
        f = lambda Z: (Z - mu) / sd
    elif variant == "C_center":
        mu = Ztr.mean(0)
        f = lambda Z: Z - mu
    else:
        raise ValueError(variant)
    return f(Ztr), f(Zte)


def amplitude_states(Z, n_qubits):
    """Genlik kodlamalı durum vektörleri (L2 normalize + sıfır doldurma)."""
    dev = qml.device("default.qubit", wires=n_qubits)
    wires = list(range(n_qubits))

    @qml.qnode(dev)
    def circ(x):
        qml.AmplitudeEmbedding(x, wires=wires, normalize=True, pad_with=0.0)
        return qml.state()

    return np.stack([np.asarray(circ(z)) for z in Z])


def geometry(states, labels):
    """Fidelite tabanlı geometri ölçümleri."""
    K = np.abs(states @ states.conj().T) ** 2
    n = len(labels)
    iu = np.triu_indices(n, 1)
    same = labels[iu[0]] == labels[iu[1]]
    kv = K[iu]
    within = float(kv[same].mean())
    between = float(kv[~same].mean())

    ev = np.linalg.eigvalsh(K)[::-1]
    ev = np.clip(ev, 0, None)
    p = ev / (ev.sum() + 1e-15)
    nz = p[p > 1e-12]
    eff_rank = float(np.exp(-(nz * np.log(nz)).sum()))   # entropi tabanlı

    t = np.where(labels == labels[0], 1.0, -1.0)
    T = np.outer(t, t)
    H = np.eye(n) - np.ones((n, n)) / n
    Kc, Tc = H @ K @ H, H @ T @ H
    kta = float((Kc * Tc).sum() /
                (np.linalg.norm(Kc) * np.linalg.norm(Tc) + 1e-15))

    return {
        "within_class_fidelity": within,
        "between_class_fidelity": between,
        "separation": between - within,
        "kernel_mean": float(kv.mean()),
        "kernel_std": float(kv.std()),
        "effective_rank": eff_rank,
        "rank_ratio": eff_rank / n,
        "top10_eigen_share": float(ev[:10].sum() / (ev.sum() + 1e-15)),
        "kta_centered": kta,
    }


def main(out_path):
    X, y = load_mnist(ROOT / "data" / "mnist_raw.npz")
    mask = np.isin(y, [3, 5])
    Xs, ys = X[mask], (y[mask] == 5).astype(int)
    Xtr, Xte, ytr, yte = train_test_split(
        Xs, ys, train_size=0.6, stratify=ys, random_state=SEED)

    rng = np.random.default_rng(SEED)
    idx = np.concatenate([
        rng.choice(np.where(ytr == c)[0], N_SUB // 2, replace=False)
        for c in (0, 1)])
    rng.shuffle(idx)

    results = {}
    for variant, nf in itertools.product(VARIANTS, FEATURES):
        nq = int(np.ceil(np.log2(nf)))
        Ztr, _ = make_variant(Xtr, Xte, variant, nf)
        S = amplitude_states(Ztr[idx], nq)
        g = geometry(S, ytr[idx])
        g.update({"variant": variant, "n_features": nf, "n_qubits": nq,
                  "collapsed": abs(g["separation"]) < COLLAPSE_THRESHOLD})
        results[f"{variant}_f{nf}"] = g
        print(f"{variant:12s} f={nf:3d} q={nq} | sep={g['separation']:+.5f} "
              f"| K_mean={g['kernel_mean']:.4f} | effrank={g['effective_rank']:6.1f} "
              f"| KTA={g['kta_centered']:+.4f} | {'ÇÖKMÜŞ' if g['collapsed'] else 'ok'}")

    # --- önceden belirlenmiş karar ---
    def collapsed_at(v, nf):
        return results[f"{v}_f{nf}"]["collapsed"]
    verdict = {}
    for nf in FEATURES:
        A = collapsed_at("A_minmax01", nf)
        others = [collapsed_at(v, nf) for v in ("B_standard", "C_center", "E_minmax11")]
        if A and not any(others):
            verdict[nf] = "ARTEFAKT (yalnız mevcut boru hattında çöküş)"
        elif A and all(others):
            verdict[nf] = "GENLIK KODLAMASININ OZELLIGI (tüm varyantlarda çöküş)"
        elif not A:
            verdict[nf] = "ÇÖKÜŞ YOK"
        else:
            verdict[nf] = "KARIŞIK (varyanta bağlı)"
    print("\n=== ÖNCEDEN BELİRLENMİŞ KARAR ===")
    for nf, v in verdict.items():
        print(f"  f={nf:3d}: {v}")

    json.dump({"results": results, "verdict": verdict,
               "threshold": COLLAPSE_THRESHOLD, "n_sub": N_SUB, "seed": SEED},
              open(out_path, "w"), indent=2)
    print(f"\nKaydedildi: {out_path}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1
         else ROOT / "results" / "phase1_preprocessing.json")
