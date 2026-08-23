"""Smoke test: D1 + D2 on 4 qubits, all ansatz families, angle encoding.

Expected qualitative pattern if the implementation is correct:
  - D2 (expressibility KL): HEA(depth 4) lowest (most Haar-like),
    MPS intermediate, QCNN least expressive (most structured).
  - D1: gradient variance smallest for the most expressive family
    at matched size (Holmes et al. 2022 relationship).
"""
import sys, json, time
sys.path.insert(0, "/home/claude/qml-diagnostics/src")
import numpy as np
from diagnostics import d1_gradient_variance, d2_expressibility

np.random.seed(0)
X = np.random.rand(32, 4)          # dummy data batch, 4 features
n_qubits, depth = 4, 4

results = {}
for name in ["hea", "mps", "qcnn"]:
    t0 = time.time()
    d1, led1 = d1_gradient_variance(name, "angle", n_qubits, depth, X,
                                    n_inits=30, n_probe_params=6, seed=1)
    d2, led2 = d2_expressibility(name, n_qubits, depth, n_pairs=300, seed=1)
    results[name] = {
        "D1_grad_var_mean": d1["grad_var_mean"],
        "D1_grad_abs_mean": d1["grad_abs_mean"],
        "D2_expressibility_kl": d2["expressibility_kl"],
        "circuit_evals_D1": led1["circuit_evals"],
        "circuit_evals_D2": led2["circuit_evals"],
        "wall_sec": round(time.time() - t0, 1),
    }
    print(f"{name:5s}  gradVar={d1['grad_var_mean']:.4e}  "
          f"exprKL={d2['expressibility_kl']:.3f}  "
          f"evals={led1['circuit_evals']+led2['circuit_evals']}  "
          f"({results[name]['wall_sec']}s)")

with open("/home/claude/qml-diagnostics/results/smoke_test.json", "w") as f:
    json.dump(results, f, indent=2)
print("\nSaved to results/smoke_test.json")
