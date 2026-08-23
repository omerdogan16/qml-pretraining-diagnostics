"""
Pre-registered analyses (Section 4.6):
  (i)  Spearman rank correlation: each diagnostic vs final val accuracy
  (ii) Outcome classification: diagnostics -> success/failure,
       leave-one-configuration-out AUROC (configuration = ansatz+encoding)
  (iii) Single-diagnostic ablation AUROCs

Usage:  python3 analyze.py [cards_dir]
Writes results/analysis.json and prints a summary table.
"""

import sys, json
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]

FEATURES = [
    ("D1_gradvar",  lambda d: d["D1"]["grad_var_mean"]),
    ("D2_exprKL",   lambda d: d["D2"]["expressibility_kl"]),
    ("D3_entangle", lambda d: d["D3"]["entangling_capability_mean"]),
    ("D4_deffratio",lambda d: d["D4"]["d_eff_ratio"]),
    ("D5_kta",      lambda d: d["D5"]["kta_centered"]),
    ("D6_nfreqs",   lambda d: float(d["D6"]["n_significant_freqs"])),
]


def load_cards(cards_dir):
    rows = []
    for f in sorted(Path(cards_dir).glob("*.json")):
        if f.name.startswith("baseline"):
            continue
        c = json.load(open(f))
        row = {"config": f"{c['ansatz']}_{c['encoding']}",
               "n_qubits": c.get("n_qubits", 4),
               "condition": c["condition"], "seed": c["seed"],
               "acc": c["training"]["val_accuracy"],
               "success": int(c["training"]["success"])}
        for name, fn in FEATURES:
            row[name] = fn(c["diagnostics"])
        rows.append(row)
    return rows


def analyze(cards_dir):
    rows = load_cards(cards_dir)
    if len(rows) < 4:
        raise SystemExit("Not enough cards to analyze.")
    nqs = sorted({r["n_qubits"] for r in rows})
    out = {"n_cards": len(rows), "per_scale": {}}
    for nq in nqs:
        rows_nq = [r for r in rows if r["n_qubits"] == nq]
        out["per_scale"][f"q{nq}"] = _analyze_rows(rows_nq, nq)
    return _write_and_print(out)


def _analyze_rows(rows, nq):
    conds = sorted({r["condition"] for r in rows})
    out = {"n_cards": len(rows), "per_condition": {}}

    for cond in conds:
        sub = [r for r in rows if r["condition"] == cond]
        accs = np.array([r["acc"] for r in sub])
        succ = np.array([r["success"] for r in sub])
        res = {"n": len(sub),
               "success_rate": float(succ.mean()),
               "spearman": {}, "auroc_loco": None,
               "auroc_single": {}}

        # (i) Spearman per diagnostic
        for name, _ in FEATURES:
            v = np.array([r[name] for r in sub])
            if np.std(v) < 1e-12 or np.std(accs) < 1e-12:
                res["spearman"][name] = None
                continue
            rho, p = spearmanr(v, accs)
            res["spearman"][name] = {"rho": round(float(rho), 3),
                                     "p": round(float(p), 4)}

        # (ii) leave-one-configuration-out AUROC (full battery)
        Xm = np.array([[r[n] for n, _ in FEATURES] for r in sub])
        configs = np.array([r["config"] for r in sub])
        if len(set(succ)) == 2 and len(set(configs)) >= 2:
            preds = np.zeros(len(sub))
            ok = True
            for cfg in set(configs):
                tr, te = configs != cfg, configs == cfg
                if len(set(succ[tr])) < 2:
                    ok = False; break
                sc = StandardScaler().fit(Xm[tr])
                clf = LogisticRegression(max_iter=2000).fit(
                    sc.transform(Xm[tr]), succ[tr])
                preds[te] = clf.predict_proba(
                    sc.transform(Xm[te]))[:, 1]
            if ok:
                res["auroc_loco"] = round(
                    float(roc_auc_score(succ, preds)), 3)

        # (iii) single-diagnostic AUROC (in-sample, descriptive)
        if len(set(succ)) == 2:
            for j, (name, _) in enumerate(FEATURES):
                v = Xm[:, j]
                if np.std(v) < 1e-12:
                    continue
                a = roc_auc_score(succ, v)
                res["auroc_single"][name] = round(
                    float(max(a, 1 - a)), 3)

        out["per_condition"][cond] = res
    return out


def _write_and_print(out):
    (ROOT / "results").mkdir(exist_ok=True)
    json.dump(out, open(ROOT / "results" / "analysis.json", "w"),
              indent=2)
    for scale, block in out["per_scale"].items():
        print(f"\n##### Scale {scale} (n={block['n_cards']}) #####")
        _print_block(block)
    return out


def _print_block(out):
    for cond, r in out["per_condition"].items():
        print(f"\n== Condition {cond}  (n={r['n']}, "
              f"success rate={r['success_rate']:.2f}) ==")
        print("  Spearman(diag, acc):")
        for k, v in r["spearman"].items():
            s = "  n/a" if v is None else \
                f"rho={v['rho']:+.3f} (p={v['p']})"
            print(f"    {k:12s} {s}")
        print(f"  AUROC (battery, leave-one-config-out): "
              f"{r['auroc_loco']}")
        if r["auroc_single"]:
            best = max(r["auroc_single"].items(), key=lambda x: x[1])
            print(f"  Best single diagnostic: {best[0]} "
                  f"(AUROC={best[1]})")


if __name__ == "__main__":
    d = sys.argv[1] if len(sys.argv) > 1 else ROOT / "results" / "cards"
    analyze(d)
