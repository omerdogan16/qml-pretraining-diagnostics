"""Integration check: pipeline npz -> D1 gradient variance on task 3v5."""
import sys
sys.path.insert(0, "/home/claude/qml-diagnostics/src")
import numpy as np
from diagnostics import d1_gradient_variance

d = np.load("/home/claude/qml-diagnostics/data/3v5_f4.npz")
X_train = d["X_train"]
print(f"Loaded 3v5_f4: X_train {X_train.shape}, "
      f"range [{X_train.min():.2f}, {X_train.max():.2f}]")

for name in ["hea", "mps", "qcnn"]:
    r, led = d1_gradient_variance(name, "angle", n_qubits=4, depth=4,
                                  X=X_train, n_inits=20,
                                  n_probe_params=6, seed=7)
    print(f"{name:5s} gradVar={r['grad_var_mean']:.4e} "
          f"evals={led['circuit_evals']}")
print("Pipeline -> diagnostics integration OK")
