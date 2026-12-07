"""
Scale-adjusted association of D2 and D3 with validation accuracy
(Reviewer 2, point 3; Reviewer 4, M4).

Pool: 36 ansatz-encoding-scale configurations with the same training
budget (240 samples, 12 epochs, depth 4, noiseless): S2b N0 (4 qubits),
exploratory N0 (8 qubits), T1 (12 qubits).

Two equivalent adjustments for register size:
  (a) OLS of configuration-mean accuracy on the diagnostic with register
      size as a categorical covariate (standardised slope);
  (b) correlation after removing scale-specific means from both
      the diagnostic and accuracy.
D2 and D3 depend on the ansatz only, so the four encodings of one
ansatz at one scale share the same value. Intervals therefore resample
the nine ansatz-scale clusters (2,000 resamples).
Also reported: the pooled, unadjusted Spearman correlation and the
frame-potential ratio, an expressibility descriptor that does not
saturate at twelve qubits.

Usage: python3 src/revision_scale_adjusted.py -> results/revision_scale_adjusted.json
"""

import json, glob
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr, pearsonr

ROOT = Path(__file__).resolve().parents[1]
RNG = np.random.default_rng(7)
NB = 2000


def load():
    pats = {4: "results/cards_phase2/S2b_q4d4_*_N0_s*.json",
            8: "results/cards/3v5_q8d4_*_N0_s*.json",
            12: "results/cards_phase2/T1_q12d4_*_N0_centred_s*.json"}
    rows = {}
    for q, pat in pats.items():
        for f in glob.glob(str(ROOT / pat)):
            c = json.load(open(f)); d = c["diagnostics"]
            dim = 2 ** q
            fp = (d["D2"]["fidelity_std"] ** 2 + d["D2"]["fidelity_mean"] ** 2) * dim * (dim + 1) / 2
            k = (q, c["ansatz"], c["encoding"])
            rows.setdefault(k, []).append((c["training"]["val_accuracy"], d["D2"]["expressibility_kl"],
                                           d["D3"]["entangling_capability_mean"], fp))
    out = []
    for (q, a, e), v in rows.items():
        v = np.array(v)
        out.append(dict(q=q, ansatz=a, enc=e, acc=v[:, 0].mean(), D2=v[:, 1].mean(),
                        D3=v[:, 2].mean(), D2fp=v[:, 3].mean()))
    return out


def stats(rows, x):
    q = np.array([r["q"] for r in rows]); y = np.array([r["acc"] for r in rows])
    v = np.array([r[x] for r in rows], float)
    # (b) remove scale means
    yd, vd = y.copy(), v.copy()
    for s in np.unique(q):
        m = q == s; yd[m] -= y[m].mean(); vd[m] -= v[m].mean()
    r_b = pearsonr(vd, yd)[0] if vd.std() > 0 else np.nan
    # (a) OLS with scale dummies, standardised slope
    X = np.column_stack([v] + [(q == s).astype(float) for s in np.unique(q)])
    beta = np.linalg.lstsq(X, y, rcond=None)[0][0]
    slope = beta * v.std() / y.std()
    return dict(pooled_spearman=spearmanr(v, y)[0], adjusted_r=r_b, std_slope=slope)


def boot(rows, x):
    clusters = {}
    for r in rows:
        clusters.setdefault((r["q"], r["ansatz"]), []).append(r)
    keys = list(clusters)
    res = {k: [] for k in ("pooled_spearman", "adjusted_r", "std_slope")}
    for _ in range(NB):
        s = [r for i in RNG.integers(0, len(keys), len(keys)) for r in clusters[keys[i]]]
        if len({r["q"] for r in s}) < 2:
            continue
        st = stats(s, x)
        for k in res:
            if np.isfinite(st[k]):
                res[k].append(st[k])
    return {k: [round(float(np.quantile(v, .025)), 3), round(float(np.quantile(v, .975)), 3)]
            for k, v in res.items()}


if __name__ == "__main__":
    rows = load()
    out = {"n_configurations": len(rows), "n_clusters": len({(r["q"], r["ansatz"]) for r in rows})}
    for x in ["D2", "D3", "D2fp"]:
        st = stats(rows, x); ci = boot(rows, x)
        out[x] = {k: {"estimate": round(float(st[k]), 3), "ci95": ci[k]} for k in st}
    json.dump(out, open(ROOT / "results" / "revision_scale_adjusted.json", "w"), indent=1)
    print(json.dumps(out, indent=1))
