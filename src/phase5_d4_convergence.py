"""
S5 — Etkin boyut kestiricisinin örneklem yakınsaması (H5).
Ön kayıt: https://osf.io/ncrx6

Soru: D4'te gözlenen düşüşün ne kadarı gerçek, ne kadarı kestiricinin
örnekleme tavanından kaynaklanıyor? F matrisi n_data örnekle
kestirildiği için rankı en fazla n_data olabilir; sekiz kübitte
P = 64...336 olduğundan bu tavan bağlayıcı olabilir.

Ön kayıtlı karar kuralı:
  n_data = 1024'teki değer, n_data = 32'dekini %20'den fazla aşıyorsa
  kestirici 32'de yakınsamamıştır (H5 desteklenir).

Eğitim yoktur; yalnız tanı hesaplanır.

Kullanım:
    python3 src/phase5_d4_convergence.py [out.json]
"""

import sys, json, itertools
from pathlib import Path
import numpy as np
import pennylane as qml
from pennylane import numpy as pnp

sys.path.insert(0, str(Path(__file__).parent))
from diagnostics import build_model

ROOT = Path(__file__).resolve().parents[1]
SAMPLE_SIZES = [16, 32, 64, 128, 256, 512, 1024]
N_THETA = 5
SEED = 0
ANSATZE = ["hea", "mps", "qcnn"]
ENCODINGS = ["basis", "angle", "amplitude", "reupload"]
SCALES = [(4, 4), (8, 4)]      # (n_qubits, depth)


def d4_with_spectrum(ansatz, encoding, n_qubits, depth, X,
                     n_theta, n_data, gamma=1.0, seed=0):
    """d_eff + spektrum + rank döndürür (diagnostics.d4 ile aynı formül)."""
    rng = np.random.default_rng(seed)
    circuit, pshape = build_model(ansatz, encoding, n_qubits, depth)
    P = int(np.prod(pshape))
    n = len(X)
    kappa = gamma * n / (2 * np.pi * np.log(n))

    try:
        grad_fn = qml.grad(circuit, argnums=0)
    except TypeError:
        grad_fn = qml.grad(circuit, argnum=0)

    fishers, trace_acc = [], 0.0
    ranks, spectra = [], []
    for _ in range(n_theta):
        theta = pnp.array(rng.uniform(-np.pi, np.pi, size=pshape),
                          requires_grad=True)
        xs = X[rng.choice(len(X), size=min(n_data, len(X)), replace=False)]
        G = np.stack([np.asarray(grad_fn(theta, x)).ravel() for x in xs])
        F = G.T @ G / len(xs)
        fishers.append(F); trace_acc += np.trace(F)
        ev = np.linalg.eigvalsh(F)[::-1]
        spectra.append(ev)
        ranks.append(int(np.linalg.matrix_rank(F, tol=1e-10)))

    mean_trace = trace_acc / n_theta
    vals = []
    for F in fishers:
        F_hat = P * F / (mean_trace + 1e-12)
        _, logdet = np.linalg.slogdet(np.eye(P) + kappa * F_hat)
        vals.append(0.5 * logdet)
    m = max(vals)
    log_mean = m + np.log(np.mean(np.exp(np.array(vals) - m)))
    d_eff = 2.0 * log_mean / np.log(kappa)

    ev_mean = np.mean(np.stack(spectra), axis=0)
    return {
        "d_eff": float(d_eff), "n_params": P,
        "d_eff_ratio": float(d_eff / P),
        "matrix_rank_mean": float(np.mean(ranks)),
        "rank_equals_ndata": bool(np.mean(ranks) >= min(n_data, P) - 0.5),
        "top10_eigen_share": float(ev_mean[:10].sum() /
                                   (ev_mean.sum() + 1e-15)),
        "eigen_spectrum_head": [float(v) for v in ev_mean[:20]],
    }


def main(out_path):
    results = {}
    print(f"{'scale':6s} {'ansatz':6s} {'enc':10s} {'n_data':>6s} "
          f"{'d_eff':>8s} {'P':>4s} {'ratio':>6s} {'rank':>6s}")
    for (nq, depth), ansatz, enc in itertools.product(SCALES, ANSATZE, ENCODINGS):
        nf = (2 ** nq) if enc == "amplitude" else nq
        dpath = ROOT / "data" / f"3v5_f{nf}.npz"
        if not dpath.exists():
            print(f"[atlandı] veri yok: {dpath}"); continue
        X = np.load(dpath)["X_train"]
        for nd in SAMPLE_SIZES:
            key = f"q{nq}_{ansatz}_{enc}_n{nd}"
            r = d4_with_spectrum(ansatz, enc, nq, depth, X,
                                 n_theta=N_THETA, n_data=nd, seed=SEED)
            r.update({"n_qubits": nq, "ansatz": ansatz,
                      "encoding": enc, "n_data": nd})
            results[key] = r
            print(f"q{nq:<5d} {ansatz:6s} {enc:10s} {nd:6d} "
                  f"{r['d_eff']:8.2f} {r['n_params']:4d} "
                  f"{r['d_eff_ratio']:6.3f} {r['matrix_rank_mean']:6.1f}")

    # --- ön kayıtlı H5 değerlendirmesi ---
    verdict = {}
    for (nq, _), ansatz, enc in itertools.product(SCALES, ANSATZE, ENCODINGS):
        k32 = f"q{nq}_{ansatz}_{enc}_n32"
        k1024 = f"q{nq}_{ansatz}_{enc}_n1024"
        if k32 in results and k1024 in results:
            v32, v1024 = results[k32]["d_eff"], results[k1024]["d_eff"]
            ratio = v1024 / (v32 + 1e-12)
            verdict[f"q{nq}_{ansatz}_{enc}"] = {
                "d_eff_32": v32, "d_eff_1024": v1024,
                "ratio": float(ratio),
                "not_converged_at_32": bool(ratio > 1.20),
            }
    n_nc = sum(v["not_converged_at_32"] for v in verdict.values())
    print(f"\n=== H5 (ön kayıtlı) ===")
    print(f"32'de yakınsamamış yapılandırma: {n_nc}/{len(verdict)}")
    ratios8 = [v["ratio"] for k, v in verdict.items() if k.startswith("q8")]
    if ratios8:
        print(f"8 kübit medyan oran (1024/32): {np.median(ratios8):.3f} "
              f"(eşik 1.20)")

    json.dump({"results": results, "verdict": verdict,
               "sample_sizes": SAMPLE_SIZES, "n_theta": N_THETA,
               "preregistration": "https://osf.io/ncrx6"},
              open(out_path, "w"), indent=2)
    print(f"Kaydedildi: {out_path}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1
         else ROOT / "results" / "phase5_d4_convergence.json")
