"""D3 (entangling capability) + D4 (effective dimension), 4 qubits,
all ansatz families, angle encoding, real MNIST 3v5 task."""
import sys, json
sys.path.insert(0, "/home/claude/qml-diagnostics/src")
import numpy as np
from diagnostics import d3_entangling_capability, d4_effective_dimension

d = np.load("/home/claude/qml-diagnostics/data/3v5_f4.npz")
X = d["X_train"]

results = {}
print(f"{'ansatz':6s} {'D3_ent':>7s} {'±std':>6s} {'D4_deff':>8s} "
      f"{'P':>4s} {'ratio':>6s}")
for name in ["hea", "mps", "qcnn"]:
    r3, l3 = d3_entangling_capability(name, n_qubits=4, depth=4,
                                      n_samples=150, seed=5)
    r4, l4 = d4_effective_dimension(name, "angle", n_qubits=4, depth=4,
                                    X=X, n_theta=10, n_data=24, seed=5,
                                    n_dataset=len(X))
    results[name] = {**r3, **r4,
                     "evals_D3": l3["circuit_evals"],
                     "hw_equiv_evals_D4": l4["hardware_equiv_evals"]}
    print(f"{name:6s} {r3['entangling_capability_mean']:7.3f} "
          f"{r3['entangling_capability_std']:6.3f} "
          f"{r4['effective_dimension']:8.2f} {r4['n_params']:4d} "
          f"{r4['d_eff_ratio']:6.3f}")

with open("/home/claude/qml-diagnostics/results/d3_d4.json", "w") as f:
    json.dump(results, f, indent=2)
print("\nSaved to results/d3_d4.json")
