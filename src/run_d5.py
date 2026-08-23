"""D5 kernel-target alignment: 4 encodings x 3 MNIST tasks, 4 qubits.

Amplitude encoding consumes 2^4=16 features -> uses the f16 datasets;
basis/angle/reupload use the f4 datasets. Interpretation: higher
centered KTA means the encoding geometry is better aligned with the
task labels BEFORE any training (Huang et al. 2021 'power of data'
perspective made operational).
"""
import sys, json
sys.path.insert(0, "/home/claude/qml-diagnostics/src")
import numpy as np
from diagnostics import d5_kernel_target_alignment

DATA = "/home/claude/qml-diagnostics/data"
N_QUBITS, N_SUB, SEED = 4, 100, 3

results = {}
print(f"{'task':7s} {'encoding':10s} {'KTA_raw':>8s} {'KTA_cent':>9s} "
      f"{'K_mean':>7s} {'K_std':>6s}")
for task in ["3v5", "4v9", "4class"]:
    for enc in ["basis", "angle", "amplitude", "reupload"]:
        nf = 16 if enc == "amplitude" else 4
        d = np.load(f"{DATA}/{task}_f{nf}.npz")
        r, led = d5_kernel_target_alignment(
            enc, d["X_train"], d["y_train"], N_QUBITS,
            n_sub=N_SUB, seed=SEED)
        results[f"{task}/{enc}"] = {**r, **led}
        print(f"{task:7s} {enc:10s} {r['kta_raw']:8.4f} "
              f"{r['kta_centered']:9.4f} {r['kernel_mean']:7.4f} "
              f"{r['kernel_std']:6.4f}")

with open("/home/claude/qml-diagnostics/results/d5_kta.json", "w") as f:
    json.dump(results, f, indent=2)
print("\nSaved to results/d5_kta.json")
