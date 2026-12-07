"""
Pre-specified analyses (iii) and the robustness variant of (ii), Section 4.7:

- single-diagnostic ablation: leave-one-encoding-out AUROC of each diagnostic
  alone, next to the six-diagnostic battery;
- gradient-boosted-tree variant of the battery classifier.

Same pools and folds as M3 in revision_reanalysis.py (Referee 3, point 7).
Writes results/revision_ablation.json.
"""
import json
from pathlib import Path
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier

import revision_reanalysis as R

ROOT = Path(__file__).resolve().parents[1]
F = ["D1", "D2", "D3", "D4", "D5", "D6"]


def loeo_gbt(d, X, y):
    p = np.zeros(len(d))
    for e in sorted(d.enc.unique()):
        te = (d.enc == e).values
        if len(set(y[~te])) < 2:
            p[te] = y[~te].mean(); continue
        m = GradientBoostingClassifier(random_state=0)
        p[te] = m.fit(X[~te], y[~te]).predict_proba(X[te])[:, 1]
    return p


df = R.load()
pools = {
    "pool240_S2b_q4_plus_S4_q8": df[df.study.isin(["S2b", "S4"])],
    "pool375_S2b_q4_S4_q8_T_q12": df[df.study.isin(["S2b", "S4"]) | df.study.str.startswith("T")],
}
out = {}
for name, d in pools.items():
    d = d.reset_index(drop=True); y = d.succ.values
    r = {"battery_logistic": R.auc(y, R.loeo_pred(d, d[F].values, y)),
         "battery_gbt": R.auc(y, loeo_gbt(d, d[F].values, y)),
         "battery_without_D4": R.auc(y, R.loeo_pred(d, d[[f for f in F if f != "D4"]].values, y)),
         "single_diagnostic_logistic": {f: R.auc(y, R.loeo_pred(d, d[[f]].values, y)) for f in F}}
    out[name] = r
    print(name, json.dumps(r))
json.dump(out, open(ROOT / "results/revision_ablation.json", "w"), indent=1)
