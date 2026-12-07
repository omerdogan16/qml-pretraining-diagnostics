"""
Re-analysis of the published cards for MLST-105986, round 1.
No new runs; reads results/cards and results/cards_phase2.

  M3  leave-one-encoding-out AUROC: pool composition, per-fold and
      per-scale AUROC, feature-free and register-size baselines, and a
      within-fold permutation null.
  M4  configuration-level Spearman correlations within each scale,
      pooled, and scale-stratified (ranks taken within scale); an
      expressibility descriptor that does not saturate (frame-potential
      ratio from the stored fidelity moments).
  M5  failure decomposition under the published mini-batch criterion
      and under a moving-average criterion (window = one epoch).
  M7  continuous validation accuracy for H9 and H2b with intervals.
  m1  amplitude successes at eight qubits by ansatz.

Pools are named explicitly in the output.
Usage:  python3 src/revision_reanalysis.py   -> results/revision_reanalysis.json
"""

import json, glob, os
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, rankdata
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
F = ["D1", "D2", "D3", "D4", "D5", "D6"]
RNG = np.random.default_rng(20261116)
NBOOT = 5000


def load():
    rows = []
    for f in sorted(glob.glob(str(ROOT / "results/cards/*.json"))) + \
             sorted(glob.glob(str(ROOT / "results/cards_phase2/*.json"))):
        if os.path.basename(f).startswith("baseline"):
            continue
        c = json.load(open(f)); d = c["diagnostics"]; t = c["training"]
        study = c.get("study") or ("E4" if c["n_qubits"] == 4 else "E8")
        dim = 2 ** c["n_qubits"]
        fm, fs = d["D2"]["fidelity_mean"], d["D2"]["fidelity_std"]
        rows.append(dict(
            study=study, nq=c["n_qubits"], ansatz=c["ansatz"], enc=c["encoding"],
            cond=c["condition"], prep=c.get("preprocessing", "minmax"),
            seed=c["seed"], succ=int(t["success"]), acc=t["val_accuracy"],
            maj=t["majority_baseline"], drop=t["early_loss_drop"],
            curve=np.asarray(c["loss_curve"]),
            spe=int(np.ceil(c["training_ledger"]["n_train"] / c["training_ledger"]["batch"])),
            D1=d["D1"]["grad_var_mean"], D2=d["D2"]["expressibility_kl"],
            D2fp=(fs ** 2 + fm ** 2) * dim * (dim + 1) / 2.0,
            D3=d["D3"]["entangling_capability_mean"], D4=d["D4"]["d_eff_ratio"],
            D5=d["D5"]["kta_centered"], D6=d["D6"]["n_significant_freqs"]))
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------
# M3
# ----------------------------------------------------------------------
def loeo_pred(d, X, y):
    p = np.zeros(len(d))
    for e in sorted(d.enc.unique()):
        te = (d.enc == e).values
        if X is None or len(set(y[~te])) < 2:
            p[te] = y[~te].mean(); continue
        m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000))
        p[te] = m.fit(X[~te], y[~te]).predict_proba(X[te])[:, 1]
    return p


def onehot(s):
    cats = sorted(s.astype(str).unique())
    return np.array([[float(str(v) == k) for k in cats] for v in s])


def auc(y, p):
    return float(roc_auc_score(y, p)) if len(set(y)) == 2 else None


def m3(df, n_perm=1000):
    pools = {
        "pool240_S2b_q4_plus_S4_q8": df[df.study.isin(["S2b", "S4"])],
        "pool375_S2b_q4_S4_q8_T_q12": df[df.study.isin(["S2b", "S4"]) | df.study.str.startswith("T")],
    }
    out = {}
    for name, d in pools.items():
        d = d.reset_index(drop=True); y = d.succ.values
        comp = d.groupby(["study", "nq"]).agg(n=("succ", "size"), success=("succ", "mean"))
        battery = loeo_pred(d, d[F].values, y)
        r = {"composition": [dict(study=s, nq=int(q), n=int(v.n), success_rate=round(float(v.success), 3))
                             for (s, q), v in comp.iterrows()],
             "n": int(len(d)), "base_success": round(float(y.mean()), 3),
             "auroc": {
                 "battery": auc(y, battery),
                 "feature_free_fold_rate": auc(y, loeo_pred(d, None, y)),
                 "encoding_identity": auc(y, loeo_pred(d, onehot(d.enc), y)),
                 "ansatz_identity": auc(y, loeo_pred(d, onehot(d.ansatz), y)),
                 "register_size_only": auc(y, loeo_pred(d, d[["nq"]].values.astype(float), y)),
                 "battery_plus_register_size": auc(y, loeo_pred(d, d[F + ["nq"]].values.astype(float), y)),
             },
             "battery_per_fold": {e: auc(y[(d.enc == e).values], battery[(d.enc == e).values])
                                  for e in sorted(d.enc.unique())},
             "battery_per_scale": {int(q): auc(y[(d.nq == q).values], battery[(d.nq == q).values])
                                   for q in sorted(d.nq.unique())}}
        null = []
        for _ in range(n_perm):
            yp = y.copy()
            for e in d.enc.unique():
                m = (d.enc == e).values; yp[m] = RNG.permutation(yp[m])
            null.append(roc_auc_score(yp, loeo_pred(d, d[F].values, yp)))
        null = np.array(null)
        r["permutation_null_within_fold"] = {
            "n_perm": n_perm, "mean": round(float(null.mean()), 3),
            "q025": round(float(np.quantile(null, .025)), 3),
            "q975": round(float(np.quantile(null, .975)), 3),
            "p_value": round(float((np.sum(null >= r["auroc"]["battery"]) + 1) / (n_perm + 1)), 4)}
        out[name] = r
    return out


# ----------------------------------------------------------------------
# M4
# ----------------------------------------------------------------------
def boot_spearman(g, x, ycol="acc"):
    n = len(g); vals = []
    for _ in range(NBOOT):
        s = g.iloc[RNG.integers(0, n, n)]
        if s[x].nunique() > 1 and s[ycol].nunique() > 1:
            vals.append(spearmanr(s[x], s[ycol])[0])
    return [round(float(np.quantile(vals, .025)), 3), round(float(np.quantile(vals, .975)), 3)]


def m4(df):
    pool = df[((df.study == "S2b") & (df.cond == "N0")) |
              ((df.study == "E8") & (df.cond == "N0")) | (df.study == "T1")]
    feats = F + ["D2fp"]
    g = pool.groupby(["nq", "ansatz", "enc"])[feats + ["acc"]].mean().reset_index()
    # round so that values equal up to float summation order are treated as ties
    g[feats + ["acc"]] = g[feats + ["acc"]].round(10)
    out = {"pool": "S2b N0 (4 qubits) + exploratory N0 (8 qubits) + T1 (12 qubits); "
                   "all 240 training samples, 12 epochs, depth 4",
           "n_configurations": int(len(g)), "within_scale": {}, "pooled": {}, "scale_stratified": {}}
    for q in sorted(g.nq.unique()):
        s = g[g.nq == q]
        out["within_scale"][int(q)] = {
            f: {"rho": None if s[f].nunique() < 2 else round(float(spearmanr(s[f], s.acc)[0]), 3),
                "ci95": None if s[f].nunique() < 2 else boot_spearman(s, f),
                "distinct_values": int(s[f].round(12).nunique())} for f in feats}
    for f in feats:
        out["pooled"][f] = {"rho": round(float(spearmanr(g[f], g.acc)[0]), 3), "ci95": boot_spearman(g, f)}
    # ranks within scale, then pooled
    gs = g.copy()
    for c in feats + ["acc"]:
        gs[c] = gs.groupby("nq")[c].transform(lambda v: rankdata(v) / len(v))
    for f in feats:
        out["scale_stratified"][f] = {"rho": round(float(spearmanr(gs[f], gs.acc)[0]), 3),
                                      "ci95": boot_spearman(gs, f)}
    t1 = df[df.study == "T1"]
    out["D2_saturation_q12"] = {a: {"kl_zero_fraction": round(float((t1[t1.ansatz == a].D2 == 0).mean()), 3),
                                    "frame_potential_ratio_mean": round(float(t1[t1.ansatz == a].D2fp.mean()), 3)}
                                for a in sorted(t1.ansatz.unique())}
    out["note_D4"] = "D4 uses different n_data across scales; interpret within scale only."
    return out


# ----------------------------------------------------------------------
# M5
# ----------------------------------------------------------------------
def smoothed_drop(curve, w):
    if len(curve) < 2 * w:
        return np.nan, np.nan
    s = np.convolve(curve, np.ones(w) / w, mode="valid")
    q = max(1, len(curve) // 4) - w + 1
    early = (s[0] - s[:max(1, q)].min()) / abs(s[0])
    total = (s[0] - s[-1]) / abs(s[0])
    return early, total


def m5(df):
    out = {}
    for q in [4, 8, 12]:
        d = df[df.nq == q].copy()
        sm = [smoothed_drop(c, w) for c, w in zip(d.curve, d.spe)]
        d["drop_sm"] = [a for a, _ in sm]; d["drop_total_sm"] = [b for _, b in sm]
        acc_ok = d.acc >= d.maj + 0.05
        res = {"n": int(len(d))}
        for name, col in [("published_minibatch", "drop"), ("moving_average", "drop_sm")]:
            loss_ok = d[col] >= 0.10
            res[name] = {"success": int((acc_ok & loss_ok).sum()),
                         "accuracy_only_failure": int((~acc_ok & loss_ok).sum()),
                         "loss_only_failure": int((acc_ok & ~loss_ok).sum()),
                         "both_failure": int((~acc_ok & ~loss_ok).sum())}
        lab = d[(d.acc < d.maj + 0.05) & (d["drop"] >= 0.10)]
        res["published_accuracy_only_with_total_smoothed_drop_below_5pct"] = {
            "n": int((lab.drop_total_sm < 0.05).sum()), "of": int(len(lab))}
        out[int(q)] = res
    return out


# ----------------------------------------------------------------------
# M7
# ----------------------------------------------------------------------
def cluster_ci(d, col="acc", key=("ansatz", "enc")):
    g = d.groupby(list(key))[col].mean().values
    b = [g[RNG.integers(0, len(g), len(g))].mean() for _ in range(NBOOT)]
    return [round(float(np.quantile(b, .025)), 3), round(float(np.quantile(b, .975)), 3)]


def seed_ci(v):
    v = np.asarray(v); b = [v[RNG.integers(0, len(v), len(v))].mean() for _ in range(NBOOT)]
    return [round(float(np.quantile(b, .025)), 3), round(float(np.quantile(b, .975)), 3)]


def m7(df):
    out = {"H9_components_q12_amplitude": {}, "H2b_reduced_vs_full_budget_q4": {}}
    comp = {"256": "T3c256", "512": "T3c512", "784": "T3c784"}
    for k, s in comp.items():
        d = df[df.study == s]
        out["H9_components_q12_amplitude"][k] = {
            a: {"mean_val_acc": round(float(d[d.ansatz == a].acc.mean()), 3),
                "ci95_seeds": seed_ci(d[d.ansatz == a].acc)} for a in sorted(d.ansatz.unique())}
        out["H9_components_q12_amplitude"][k]["all"] = {
            "mean_val_acc": round(float(d.acc.mean()), 3), "ci95_by_ansatz": cluster_ci(d, key=("ansatz",))}
    a, b = df[df.study == "T3c784"], df[df.study == "T3c256"]
    diff = (a.groupby("ansatz").acc.mean() - b.groupby("ansatz").acc.mean())
    out["H9_components_q12_amplitude"]["diff_784_minus_256_by_ansatz"] = diff.round(3).to_dict()
    full, red = df[df.study == "E4"], df[df.study == "S2b"]
    gf = full.groupby(["ansatz", "enc", "cond"]).acc.mean()
    gr = red.groupby(["ansatz", "enc", "cond"]).acc.mean()
    dd = (gr - gf).reset_index()
    out["H2b_reduced_vs_full_budget_q4"]["mean_diff_all"] = round(float(dd.acc.mean()), 4)
    out["H2b_reduced_vs_full_budget_q4"]["ci95_cluster"] = cluster_ci(dd, key=("ansatz", "enc"))
    for e in sorted(dd.enc.unique()):
        s = dd[dd.enc == e]
        out["H2b_reduced_vs_full_budget_q4"][e] = {"mean_diff": round(float(s.acc.mean()), 4),
                                                    "ci95_cluster": cluster_ci(s, key=("ansatz",))}
    return out


def m1_check(df):
    d = df[(df.study == "E8") & (df.enc == "amplitude")]
    return {"eight_qubit_amplitude_successes_by_ansatz": d.groupby("ansatz").succ.sum().astype(int).to_dict(),
            "eight_qubit_amplitude_runs_by_ansatz": d.groupby("ansatz").succ.size().astype(int).to_dict(),
            "by_ansatz_and_condition": {f"{a}/{c}": int(v) for (a, c), v in
                                        d.groupby(["ansatz", "cond"]).succ.sum().items()}}


if __name__ == "__main__":
    df = load()
    res = {"m1_minor_check": m1_check(df), "M3": m3(df), "M4": m4(df), "M5": m5(df), "M7": m7(df)}
    out = ROOT / "results" / "revision_reanalysis.json"
    json.dump(res, open(out, "w"), indent=1, default=lambda o: None if o is None else str(o))
    print(json.dumps(res, indent=1, default=str))
