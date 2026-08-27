"""
manuscript_audit.py — reproduce the primary numeric claims of the manuscript
directly from the released benchmark cards.

The Statements section of the paper commits to this script reproducing card
counts, outcome decompositions, cost ratios, stored-label checks, and the
4x4 threshold-sensitivity grid. Running it regenerates
results/manuscript_audit.json and prints a report.

Usage (from the repository root):
    python src/manuscript_audit.py
    python src/manuscript_audit.py --out results/manuscript_audit.json

No dependencies beyond numpy.
"""

import argparse
import glob
import json
import os
from collections import defaultdict

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MARGINS = [0.02, 0.05, 0.10, 0.15]
DROPS = [0.05, 0.10, 0.20, 0.30]
PAPER_MARGIN, PAPER_DROP = 0.05, 0.10


# ----------------------------------------------------------------------
# loading
# ----------------------------------------------------------------------
def load_cards():
    """Primary training cards from the three campaigns."""
    cards, baselines = [], []
    for pat in ("results/cards/*.json", "results/cards_phase2/*.json"):
        for path in sorted(glob.glob(os.path.join(ROOT, pat))):
            obj = json.load(open(path))
            (baselines if "baseline" in os.path.basename(path)
             else cards).append(obj)
    return cards, baselines


def load_trajectories():
    """Cards from the separately registered post-hoc trajectory audit."""
    return [json.load(open(p)) for p in
            sorted(glob.glob(os.path.join(ROOT,
                                          "results/trajectories/*/*.json")))]


def campaign_of(card):
    """Exploratory, confirmatory, or twelve-qubit extension."""
    study = card.get("study")
    if study is None:
        return "exploratory"
    if str(study).startswith("T"):
        return "extension"
    return "confirmatory"


# ----------------------------------------------------------------------
# outcome recomputation
# ----------------------------------------------------------------------
def outcome_flags(card, margin=PAPER_MARGIN, drop=PAPER_DROP):
    """Recompute the two success components from stored quantities."""
    tr = card["training"]
    acc_ok = tr["val_accuracy"] >= tr["majority_baseline"] + margin
    drop_ok = tr["early_loss_drop"] >= drop
    return acc_ok, drop_ok


def check_stored_labels(cards):
    """Verify that stored success labels match recomputation at paper thresholds."""
    mismatches = []
    for c in cards:
        acc_ok, drop_ok = outcome_flags(c)
        if (acc_ok and drop_ok) != bool(c["training"]["success"]):
            mismatches.append(c["cell_id"])
    return mismatches


def decompose(cards, margin=PAPER_MARGIN, drop=PAPER_DROP):
    """Split failures into accuracy-only, loss-drop-only, and both."""
    out = {"n": len(cards), "success": 0,
           "accuracy_only": 0, "loss_drop_only": 0, "both": 0}
    for c in cards:
        acc_ok, drop_ok = outcome_flags(c, margin, drop)
        if acc_ok and drop_ok:
            out["success"] += 1
        elif drop_ok:
            out["accuracy_only"] += 1
        elif acc_ok:
            out["loss_drop_only"] += 1
        else:
            out["both"] += 1
    out["failures"] = out["n"] - out["success"]
    return out


# ----------------------------------------------------------------------
# audits
# ----------------------------------------------------------------------
def audit_counts(cards):
    by_campaign = defaultdict(int)
    by_scale = defaultdict(int)
    by_campaign_scale = defaultdict(int)
    for c in cards:
        by_campaign[campaign_of(c)] += 1
        by_scale[c["n_qubits"]] += 1
        by_campaign_scale[f"{campaign_of(c)}_q{c['n_qubits']}"] += 1
    return {"total": len(cards),
            "by_campaign": dict(by_campaign),
            "by_scale": {f"q{k}": v for k, v in sorted(by_scale.items())},
            "by_campaign_scale": dict(by_campaign_scale)}


def audit_costs(cards):
    """Cost ratios by scale, reported both pooled and per campaign.

    The manuscript quotes the exploratory-campaign figure at four and eight
    qubits, because the confirmatory sub-studies use a reduced training
    budget that inflates the ratio. Both are reported here so the two
    numbers cannot be confused.
    """
    def summary(sel):
        r = [c["cost_ratio_diag_over_train"] for c in sel
             if "cost_ratio_diag_over_train" in c]
        if not r:
            return None
        return {"mean": round(float(np.mean(r)), 4),
                "min": round(float(np.min(r)), 4),
                "max": round(float(np.max(r)), 4), "n": len(r)}

    out = {"pooled_by_scale": {}, "by_campaign_and_scale": {}}
    for scale in sorted({c["n_qubits"] for c in cards}):
        at_scale = [c for c in cards if c["n_qubits"] == scale]
        s = summary(at_scale)
        if s:
            out["pooled_by_scale"][f"q{scale}"] = s
        for camp in ("exploratory", "confirmatory", "extension"):
            s = summary([c for c in at_scale if campaign_of(c) == camp])
            if s:
                out["by_campaign_and_scale"][f"{camp}_q{scale}"] = s
    return out


def audit_encoding_accuracy(cards):
    out = {}
    for scale in sorted({c["n_qubits"] for c in cards}):
        row = {}
        for enc in sorted({c["encoding"] for c in cards}):
            sel = [c for c in cards
                   if c["n_qubits"] == scale and c["encoding"] == enc]
            if sel:
                row[enc] = {
                    "mean_val_accuracy": round(
                        float(np.mean([c["training"]["val_accuracy"]
                                       for c in sel])), 4),
                    "failure_rate": round(
                        1 - float(np.mean([c["training"]["success"]
                                           for c in sel])), 4),
                    "n": len(sel)}
        out[f"q{scale}"] = row
    return out


def audit_sensitivity(cards):
    """4x4 grid over success thresholds: rate and failure composition."""
    rate, share = {}, {}
    for m in MARGINS:
        for d in DROPS:
            dec = decompose(cards, m, d)
            key = f"margin{m}_drop{d}"
            rate[key] = round(dec["success"] / dec["n"], 4)
            share[key] = (round(dec["accuracy_only"] / dec["failures"], 4)
                          if dec["failures"] else None)
    return {"success_rate": rate, "accuracy_only_share_of_failures": share}


def audit_trajectories(trajs):
    """Scale-resolved trajectory summary and the train-validation gap."""
    if not trajs:
        return {"note": "no trajectory cards found"}
    by_scale, classes = {}, defaultdict(list)
    for t in trajs:
        o, tr = t["outcome"], t["trajectory"]
        acc_ok = (o["final_val_accuracy"] >=
                  o["majority_baseline"] + o["accuracy_margin"])
        drop_ok = o["early_loss_drop"] >= o["early_loss_drop_threshold"]
        cls = ("success" if (acc_ok and drop_ok)
               else "accuracy_only" if drop_ok else "other")
        gap = tr["train_accuracy"][-1] - tr["val_accuracy"][-1]
        rms = tr.get("gradient_rms") or tr.get("gradient_l2")
        classes[cls].append({"gap": gap, "scale": t["n_qubits"],
                             "grad_ratio": rms[-1] / (rms[0] + 1e-12)})
    for scale in sorted({t["n_qubits"] for t in trajs}):
        sel = [t for t in trajs if t["n_qubits"] == scale]
        rms = [(t["trajectory"].get("gradient_rms")
                or t["trajectory"]["gradient_l2"]) for t in sel]
        by_scale[f"q{scale}"] = {
            "n": len(sel),
            "success": sum(
                1 for t in sel
                if t["outcome"]["final_val_accuracy"] >=
                t["outcome"]["majority_baseline"] + t["outcome"]["accuracy_margin"]
                and t["outcome"]["early_loss_drop"] >=
                t["outcome"]["early_loss_drop_threshold"]),
            "mean_final_val_accuracy": round(
                float(np.mean([t["outcome"]["final_val_accuracy"]
                               for t in sel])), 4),
            "median_gradient_rms_ratio": round(
                float(np.median([r[-1] / (r[0] + 1e-12) for r in rms])), 4)}
    gaps = {k: {"n": len(v),
                "mean_train_val_gap": round(
                    float(np.mean([x["gap"] for x in v])), 4)}
            for k, v in classes.items()}
    for cls in ("success", "accuracy_only"):
        for scale in (4, 8, 12):
            sel = [x["gap"] for x in classes.get(cls, [])
                   if x["scale"] == scale]
            if sel:
                gaps[f"{cls}_q{scale}"] = {
                    "n": len(sel),
                    "mean_train_val_gap": round(float(np.mean(sel)), 4)}
    return {"by_scale": by_scale, "by_outcome_class": gaps}


# ----------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(
        ROOT, "results", "manuscript_audit.json"))
    args = ap.parse_args()

    cards, baselines = load_cards()
    trajs = load_trajectories()
    if not cards:
        raise SystemExit("No cards found. Run from the repository root.")

    exploratory = [c for c in cards if campaign_of(c) == "exploratory"]
    q8_all = [c for c in cards if c["n_qubits"] == 8]
    q12 = [c for c in cards if c["n_qubits"] == 12]

    report = {
        "card_counts": audit_counts(cards),
        "n_baseline_files": len(baselines),
        "n_trajectory_cards": len(trajs),
        "stored_label_mismatches": check_stored_labels(cards),
        "decomposition": {
            "all_eight_qubit_runs": decompose(q8_all),
            "exploratory_eight_qubit": decompose(
                [c for c in exploratory if c["n_qubits"] == 8]),
            "twelve_qubit": decompose(q12)},
        "cost_ratio_by_scale": audit_costs(cards),
        "encoding_accuracy_by_scale": audit_encoding_accuracy(cards),
        "threshold_sensitivity_trajectory_audit": audit_sensitivity(
            [{"training": {
                "val_accuracy": t["outcome"]["final_val_accuracy"],
                "majority_baseline": t["outcome"]["majority_baseline"],
                "early_loss_drop": t["outcome"]["early_loss_drop"],
                "success": None},
              "cell_id": t.get("cell_id", "")} for t in trajs]) if trajs else {},
        "trajectory_audit": audit_trajectories(trajs),
        "paper_thresholds": {"accuracy_margin": PAPER_MARGIN,
                             "early_loss_drop": PAPER_DROP},
    }

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    json.dump(report, open(args.out, "w"), indent=2)

    cc = report["card_counts"]
    print(f"Primary training cards: {cc['total']}")
    for k, v in sorted(cc["by_campaign"].items()):
        print(f"  {k:14s} {v}")
    print(f"Baseline files: {report['n_baseline_files']}")
    print(f"Trajectory cards: {report['n_trajectory_cards']}")
    mm = report["stored_label_mismatches"]
    print(f"Stored-label mismatches: {len(mm)}"
          + ("" if not mm else f"  {mm[:5]}"))
    print("\nFailure decomposition (accuracy-only / loss-drop-only / both):")
    for k, d in report["decomposition"].items():
        print(f"  {k:26s} {d['failures']:>4} failures of {d['n']:>4}"
              f"  ({d['accuracy_only']} / {d['loss_drop_only']} / {d['both']})")
    print("\nCost ratio C_diag / C_train (as quoted in the paper, per campaign):")
    for k, v in report["cost_ratio_by_scale"]["by_campaign_and_scale"].items():
        print(f"  {k:20s} mean {v['mean']:<8} range [{v['min']}, {v['max']}]  n={v['n']}")
    print("Pooled across campaigns at each scale:")
    for k, v in report["cost_ratio_by_scale"]["pooled_by_scale"].items():
        print(f"  {k:20s} mean {v['mean']:<8} range [{v['min']}, {v['max']}]  n={v['n']}")
    if trajs:
        print("\nTrajectory audit by scale:")
        for k, v in report["trajectory_audit"]["by_scale"].items():
            print(f"  {k}: {v['success']}/{v['n']} success, "
                  f"final val {v['mean_final_val_accuracy']}, "
                  f"median gradient-RMS ratio {v['median_gradient_rms_ratio']}")
        print("\nTrain-validation gap by outcome class:")
        for k, v in report["trajectory_audit"]["by_outcome_class"].items():
            print(f"  {k:22s} n={v['n']:>3}  gap {v['mean_train_val_gap']:+.4f}")
    print(f"\nWritten to {args.out}")


if __name__ == "__main__":
    main()
