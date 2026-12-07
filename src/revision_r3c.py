"""
H-R3c (exploratory, OSF 10.17605/OSF.IO/QB7NV): within-scale Spearman
correlations between each diagnostic and configuration-mean validation
accuracy on the 4-vs-9 task, next to the same quantity on 3-vs-5.

12 ansatz-encoding configurations per scale and task; intervals from a
cluster bootstrap over configurations (2,000 resamples, seeds stay with
their configuration). Writes results/revision_r3c.json.
"""
import glob, json
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
RNG = np.random.default_rng(31)
NB = 2000
DIAG = {"D1": lambda d: d["D1"].get("grad_var_mean", d["D1"].get("grad_var_probe_mean")),
        "D2": lambda d: d["D2"]["expressibility_kl"],
        "D3": lambda d: d["D3"]["entangling_capability_mean"],
        "D4": lambda d: d["D4"]["d_eff_ratio"],
        "D5": lambda d: d["D5"]["kta_centered"],
        "D6": lambda d: d["D6"]["n_significant_freqs"]}
POOLS = {
    "3v5": {4: "results/cards_phase2/S2b_q4d4_*_N0_s*.json",
            8: "results/cards/3v5_q8d4_*_N0_s*.json",
            12: "results/cards_phase2/T1_q12d4_*_N0_centred_s*.json"},
    "4v9": {q: f"results/cards_revision/R3_4v9_q{q}d4_*.json" for q in (4, 8, 12)},
}


def configs(pat):
    g = {}
    for f in glob.glob(str(ROOT / pat)):
        c = json.load(open(f))
        row = [c["training"]["val_accuracy"]] + [fn(c["diagnostics"]) for fn in DIAG.values()]
        g.setdefault((c["ansatz"], c["encoding"]), []).append(row)
    return [np.array(v) for v in g.values()]


def rho(groups, j):
    # round so that values equal up to float summation order are treated as ties
    m = np.round(np.array([v.mean(0) for v in groups]), 10)
    if np.ptp(m[:, j]) == 0:
        return np.nan
    return spearmanr(m[:, j], m[:, 0]).correlation


out = {}
for task, pools in POOLS.items():
    out[task] = {}
    for q, pat in pools.items():
        g = configs(pat)
        assert len(g) == 12, (task, q, len(g))
        res = {}
        for j, name in enumerate(DIAG, start=1):
            est = rho(g, j)
            b = [rho([g[i] for i in RNG.integers(0, 12, 12)], j) for _ in range(NB)]
            b = np.array(b)[~np.isnan(b)]
            res[name] = {"rho": None if np.isnan(est) else round(float(est), 3),
                         "ci95": [round(float(np.quantile(b, .025)), 3),
                                  round(float(np.quantile(b, .975)), 3)] if len(b) else None}
        out[task][str(q)] = res

json.dump(out, open(ROOT / "results/revision_r3c.json", "w"), indent=1)
for q in ("4", "8", "12"):
    for name in DIAG:
        a, b = out["3v5"][q][name], out["4v9"][q][name]
        print(q, name, "3v5", a["rho"], a["ci95"], "| 4v9", b["rho"], b["ci95"])
