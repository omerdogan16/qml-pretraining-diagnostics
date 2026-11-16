"""
Quick summary of the revision campaign cards.

Prints, per study and cell group, the number of runs, the success rate
under the published criterion and under the full-loss criterion, and the
mean validation accuracy with a seed-level bootstrap interval.

Usage:  python3 src/revision_summary.py [results/cards_revision]
"""

import sys, json, glob, os
from collections import defaultdict
import numpy as np

root = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(__file__), "..", "results", "cards_revision")
rows = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(root, "*.json")))]
print(f"{len(rows)} cards in {os.path.abspath(root)}  (target 350)\n")

groups = defaultdict(list)
for c in rows:
    key = (c["study"], c["task"], c["n_qubits"], c["preprocessing"], c["readout"],
           c["ansatz"], c["encoding"])
    groups[key].append(c)

rng = np.random.default_rng(0)
def ci(v):
    v = np.asarray(v)
    if len(v) < 2: return (np.nan, np.nan)
    b = [rng.choice(v, len(v)).mean() for _ in range(2000)]
    return np.quantile(b, [0.025, 0.975])

hdr = f"{'study':5s} {'task':4s} {'nq':>3s} {'prep':8s} {'read':5s} {'ansatz':5s} {'enc':9s} {'n':>2s} {'succ':>5s} {'succF':>5s} {'val':>6s} {'95% CI':>15s} {'gap':>6s} {'live':>7s}"
print(hdr); print("-" * len(hdr))
for key in sorted(groups):
    cs = groups[key]
    val = [c["training"]["val_accuracy"] for c in cs]
    lo, hi = ci(val)
    d1 = cs[0]["diagnostics"]["D1"]
    print(f"{key[0]:5s} {key[1]:4s} {key[2]:3d} {key[3]:8s} {key[4]:5s} {key[5]:5s} {key[6]:9s} "
          f"{len(cs):2d} {np.mean([c['training']['success'] for c in cs]):5.2f} "
          f"{np.mean([c['training']['success_full_loss'] for c in cs]):5.2f} "
          f"{np.mean(val):6.3f} [{lo:.3f}, {hi:.3f}] "
          f"{np.mean([c['training']['train_val_gap'] for c in cs]):+6.3f} "
          f"{d1['n_live_params']:3d}/{d1['n_params']:<3d}")
