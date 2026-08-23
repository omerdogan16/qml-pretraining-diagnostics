"""
Donanım doğrulaması — tanılar gerçek kuantum işlemcide de geçerli mi?
Hakem eleştirisi #11. Ön kayıt: https://osf.io/ncrx6

SORU
Simülasyonda hesapladığımız kodlama tanıları (çekirdek geometrisi, D5
hizalanması) gerçek donanımda da aynı sıralamayı veriyor mu? Eğer
vermiyorsa, tüm sentetik-gürültü sonuçlarımızın geçerliliği sınırlıdır
ve bunu bilmek gerekir.

NEDEN EĞİTİM YOK
Açık (ücretsiz) IBM hesabı ~10 dakika QPU süresi verir. Bir eğitim
koşusu binlerce devre değerlendirmesi ister ve bu bütçeye sığmaz.
Buna karşılık çekirdek geometrisi ölçümü yalnızca örnek çifti başına
tek devre gerektirir, dolayısıyla bütçeye rahat sığar ve hakemin
sorduğu soruyu doğrudan yanıtlar.

YÖNTEM
4 kübit, 3v5 görevi, iki kodlama (angle ve basis) — simülasyonda
sıralaması net biçimde ayrışan ikili. Her kodlama için:
  - N örnekten oluşan dengeli bir alt küme seçilir
  - Tüm çiftler için overlap devresi kurulur: E(x)† E(x') |0>
  - |0...0> ölçüm olasılığı sadakati verir: |<phi(x)|phi(x')>|^2
  - Aynı çekirdek matrisi simülatörde de hesaplanır
  - İkisi karşılaştırılır: sınıf içi/arası ayrım, KTA, sıralama

ÖNCEDEN BELİRLENMİŞ KARAR KURALI
  (a) Donanımda da angle'ın merkezlenmiş KTA'sı basis'inkinden yüksekse
      -> tanı sıralaması donanımda korunuyor
  (b) Sıralama tersine dönerse -> tanılar donanıma aktarılamıyor;
      bu, çalışmanın sentetik gürültü sınırının somut kanıtıdır
  (c) Donanım KTA'sı her iki kodlamada da sıfıra yakınsa (|KTA| < 0.02)
      -> gürültü tanıyı tamamen siliyor

BÜTÇE
  N=10 örnek -> 45 çift/kodlama -> 90 devre + 2 kalibrasyon = 92 devre
  1024 atış, ~4096 kübitlik cihazda saniyeler mertebesinde QPU süresi.

KULLANIM
  pip install qiskit qiskit-ibm-runtime
  export QISKIT_IBM_TOKEN="<API anahtariniz>"      # ANAHTARI PAYLASMAYIN
  python3 src/hw_validation.py                      # once --dry-run onerilir
  python3 src/hw_validation.py --dry-run            # QPU harcamadan test
"""

import os, sys, json, itertools, argparse
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
N_SAMPLES = 10          # dengeli: 5 + 5
SHOTS = 1024
N_QUBITS = 4
ENCODINGS = ["angle", "basis"]


# ----------------------------------------------------------------------
# Veri
# ----------------------------------------------------------------------
def load_subset():
    """3v5 gorevinden dengeli, kucuk bir alt kume (egitim bolmesinden)."""
    d = np.load(ROOT / "data" / f"3v5_f{N_QUBITS}.npz")
    X, y = d["X_train"], d["y_train"]
    rng = np.random.default_rng(SEED)
    idx = np.concatenate([rng.choice(np.where(y == c)[0], N_SAMPLES // 2,
                                     replace=False) for c in (0, 1)])
    rng.shuffle(idx)
    return X[idx], y[idx]


# ----------------------------------------------------------------------
# Kodlama devreleri (Qiskit)
# ----------------------------------------------------------------------
def encode_gates(qc, x, encoding):
    """data_encodings.py ile ayni tanimlar."""
    if encoding == "angle":
        for i in range(N_QUBITS):
            qc.ry(np.pi * float(x[i]), i)
    elif encoding == "basis":
        for i in range(N_QUBITS):
            if float(x[i]) > 0.5:
                qc.x(i)
    else:
        raise ValueError(encoding)


def overlap_circuit(x1, x2, encoding):
    """E(x1) uygula, E(x2)^dagger uygula, hepsini olc.
    |0...0> olasiligi = |<phi(x2)|phi(x1)>|^2 sadakatidir."""
    from qiskit import QuantumCircuit
    qc = QuantumCircuit(N_QUBITS, N_QUBITS)
    encode_gates(qc, x1, encoding)
    inv = QuantumCircuit(N_QUBITS)
    encode_gates(inv, x2, encoding)
    qc.compose(inv.inverse(), inplace=True)
    qc.measure(range(N_QUBITS), range(N_QUBITS))
    return qc


# ----------------------------------------------------------------------
# Cekirdek matrisleri
# ----------------------------------------------------------------------
def kernel_simulator(X, encoding):
    """Ayni kodlamanin gurultusuz cekirdegi (referans)."""
    import pennylane as qml
    dev = qml.device("default.qubit", wires=N_QUBITS)

    @qml.qnode(dev)
    def state(x):
        if encoding == "angle":
            for i in range(N_QUBITS):
                qml.RY(np.pi * x[i], wires=i)
        else:
            bits = (np.asarray(x) > 0.5).astype(int)
            qml.BasisState(bits, wires=range(N_QUBITS))
        return qml.state()

    S = np.stack([np.asarray(state(x)) for x in X])
    return np.abs(S @ S.conj().T) ** 2


def kernel_hardware(X, encoding, sampler, dry_run=False):
    """Donanimda (veya dry-run'da yerel olarak) cekirdek matrisi."""
    from qiskit import transpile
    n = len(X)
    K = np.eye(n)
    pairs = list(itertools.combinations(range(n), 2))
    circs = [overlap_circuit(X[i], X[j], encoding) for i, j in pairs]

    if dry_run:
        from qiskit_aer import AerSimulator
        backend = AerSimulator()
        tc = transpile(circs, backend)
        res = backend.run(tc, shots=SHOTS).result()
        counts = [res.get_counts(i) for i in range(len(circs))]
    else:
        tc = transpile(circs, sampler._backend if hasattr(sampler, "_backend")
                       else None, optimization_level=3)
        job = sampler.run(tc, shots=SHOTS)
        print(f"    is gonderildi: {job.job_id()}", flush=True)
        res = job.result()
        counts = []
        for i in range(len(circs)):
            d = res[i].data
            reg = list(d.keys())[0]
            counts.append(getattr(d, reg).get_counts())

    zero = "0" * N_QUBITS
    for (i, j), c in zip(pairs, counts):
        f = c.get(zero, 0) / SHOTS
        K[i, j] = K[j, i] = f
    return K, len(circs)


# ----------------------------------------------------------------------
# Geometri olcumleri
# ----------------------------------------------------------------------
def geometry(K, y):
    n = len(y)
    iu = np.triu_indices(n, 1)
    same = y[iu[0]] == y[iu[1]]
    kv = K[iu]
    t = np.where(y == y[0], 1.0, -1.0)
    T = np.outer(t, t)
    H = np.eye(n) - np.ones((n, n)) / n
    Kc, Tc = H @ K @ H, H @ T @ H
    ev = np.clip(np.linalg.eigvalsh(K)[::-1], 0, None)
    p = ev / (ev.sum() + 1e-15)
    nz = p[p > 1e-12]
    return {
        "within": float(kv[same].mean()),
        "between": float(kv[~same].mean()),
        "separation": float(kv[~same].mean() - kv[same].mean()),
        "kernel_mean": float(kv.mean()),
        "kernel_std": float(kv.std()),
        "effective_rank": float(np.exp(-(nz * np.log(nz)).sum())),
        "kta_centered": float((Kc * Tc).sum() /
                              (np.linalg.norm(Kc) * np.linalg.norm(Tc) + 1e-15)),
    }


# ----------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true",
                    help="QPU harcamadan yerel simulatorle tam akisi test et")
    ap.add_argument("--backend", default=None,
                    help="cihaz adi; verilmezse en az mesgul cihaz secilir")
    ap.add_argument("--out", default=str(ROOT / "results" / "hw_validation.json"))
    a = ap.parse_args()

    X, y = load_subset()
    print(f"alt kume: n={len(X)} sinif dagilimi={np.bincount(y).tolist()}")
    n_pairs = len(X) * (len(X) - 1) // 2
    print(f"kodlama basina {n_pairs} devre, toplam {n_pairs*len(ENCODINGS)} devre, "
          f"{SHOTS} atis")

    sampler, backend_name = None, "aer_simulator (dry-run)"
    if not a.dry_run:
        from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2
        token = os.environ.get("QISKIT_IBM_TOKEN")
        if not token:
            sys.exit("QISKIT_IBM_TOKEN tanimli degil. "
                     "export QISKIT_IBM_TOKEN='...' yapin.")
        service = QiskitRuntimeService(channel="ibm_quantum_platform", token=token)
        backend = (service.backend(a.backend) if a.backend
                   else service.least_busy(operational=True, simulator=False))
        backend_name = backend.name
        print(f"cihaz: {backend_name}")
        sampler = SamplerV2(mode=backend)
        sampler._backend = backend

    results = {"backend": backend_name, "shots": SHOTS,
               "n_samples": int(len(X)), "n_qubits": N_QUBITS,
               "dry_run": bool(a.dry_run), "encodings": {}}

    for enc in ENCODINGS:
        print(f"\n--- {enc} ---")
        Ks = kernel_simulator(X, enc)
        gs = geometry(Ks, y)
        print(f"  simulator : KTA={gs['kta_centered']:+.4f} "
              f"ayrim={gs['separation']:+.4f} K_ort={gs['kernel_mean']:.4f}")
        Kh, ncirc = kernel_hardware(X, enc, sampler, a.dry_run)
        gh = geometry(Kh, y)
        print(f"  donanim   : KTA={gh['kta_centered']:+.4f} "
              f"ayrim={gh['separation']:+.4f} K_ort={gh['kernel_mean']:.4f}")
        corr = float(np.corrcoef(Ks[np.triu_indices(len(X), 1)],
                                 Kh[np.triu_indices(len(X), 1)])[0, 1])
        print(f"  cekirdek girdi korelasyonu (sim vs donanim): r={corr:.4f}")
        results["encodings"][enc] = {
            "simulator": gs, "hardware": gh,
            "kernel_entry_correlation": corr, "n_circuits": ncirc,
            "K_sim": Ks.tolist(), "K_hw": Kh.tolist(),
        }

    # --- onceden belirlenmis karar ---
    ks = {e: results["encodings"][e]["simulator"]["kta_centered"] for e in ENCODINGS}
    kh = {e: results["encodings"][e]["hardware"]["kta_centered"] for e in ENCODINGS}
    sim_order = sorted(ENCODINGS, key=lambda e: -ks[e])
    hw_order = sorted(ENCODINGS, key=lambda e: -kh[e])
    if max(abs(v) for v in kh.values()) < 0.02:
        verdict = "GURULTU TANIYI SILIYOR (|KTA| < 0.02 her iki kodlamada)"
    elif sim_order == hw_order:
        verdict = "SIRALAMA KORUNUYOR (tanilar donanima aktarilabilir)"
    else:
        verdict = "SIRALAMA TERSINE DONUYOR (tanilar donanima aktarilamiyor)"
    results["verdict"] = verdict
    results["order_simulator"] = sim_order
    results["order_hardware"] = hw_order

    print(f"\n=== ONCEDEN BELIRLENMIS KARAR ===")
    print(f"  simulator sirasi: {sim_order}")
    print(f"  donanim sirasi  : {hw_order}")
    print(f"  -> {verdict}")

    Path(a.out).parent.mkdir(exist_ok=True)
    json.dump(results, open(a.out, "w"), indent=2)
    print(f"\nKaydedildi: {a.out}")


if __name__ == "__main__":
    main()
