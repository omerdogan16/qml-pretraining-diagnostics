"""
Preregistered decisions for the revision runs (OSF 10.17605/OSF.IO/QB7NV).

Reads results/cards_revision (new runs) and the published cards used as
comparison cells, applies the registered thresholds, and writes
results/revision_decisions.json.

Comparison cells (published, same budget: 240 training samples, 12 epochs,
depth 4, noiseless):
  4 qubits, 3v5, min-max   -> S2b N0      (results/cards_phase2/S2b_*_N0_*)
  8 qubits, 3v5, min-max   -> exploratory (results/cards/3v5_q8d4_*_N0_*)
  12 qubits, 3v5, centred  -> T1          (results/cards_phase2/T1_*)

Intervals: cluster bootstrap over ansatz-encoding configurations
(2,000 resamples), seeds kept with their configuration.
"""

import json, glob
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
RNG = np.random.default_rng(20261205)
NB = 2000
ENC = ["basis", "angle", "amplitude", "reupload"]


def rows(pattern, **fixed):
    out = []
    for f in sorted(glob.glob(str(ROOT / pattern))):
        c = json.load(open(f))
        r = dict(ansatz=c["ansatz"], enc=c["encoding"], seed=c["seed"], nq=c["n_qubits"],
                 acc=c["training"]["val_accuracy"], succ=int(c["training"]["success"]),
                 succF=int(c["training"].get("success_full_loss", c["training"]["success"])),
                 tr=c["training"].get("train_accuracy"))
        r.update(fixed)
        out.append(r)
    return out


def cell(rs, **flt):
    return [r for r in rs if all(r[k] == v for k, v in flt.items())]


def boot_mean(rs, key="acc"):
    groups = {}
    for r in rs:
        groups.setdefault((r["ansatz"], r["enc"]), []).append(r[key])
    g = list(groups.values())
    est = float(np.mean([v for x in g for v in x]))
    b = []
    for _ in range(NB):
        s = [g[i] for i in RNG.integers(0, len(g), len(g))]
        b.append(np.mean([v for x in s for v in x]))
    return round(est, 3), [round(float(np.quantile(b, .025)), 3), round(float(np.quantile(b, .975)), 3)], len(g)


def A(rs):
    return boot_mean([r for r in rs if r["enc"] in ("angle", "reupload")])


new = rows("results/cards_revision/*.json")
for r, f in zip(new, sorted(glob.glob(str(ROOT / "results/cards_revision/*.json")))):
    c = json.load(open(f))
    r.update(study=c["study"], task=c["task"], prep=c["preprocessing"], readout=c["readout"])

pub4 = rows("results/cards_phase2/S2b_q4d4_*_N0_s*.json", task="3v5", prep="minmax", readout="z0")
pub8 = rows("results/cards/3v5_q8d4_*_N0_s*.json", task="3v5", prep="minmax", readout="z0")
pub12 = rows("results/cards_phase2/T1_q12d4_*_N0_centred_s*.json", task="3v5", prep="centred", readout="z0")

out = {"registration": "https://doi.org/10.17605/OSF.IO/QB7NV", "n_new_cards": len(new)}

# ---------------- R1 ----------------
r1_12mm = cell(new, study="R1", nq=12)
r1_8c = cell(new, study="R1", nq=8)
tab = {"8_minmax_published": A(pub8), "8_centred_new": A(r1_8c),
       "12_minmax_new": A(r1_12mm), "12_centred_published": A(pub12)}
a12, a8 = tab["12_minmax_new"][0], tab["8_centred_new"][0]
dec = ("H-R1a supported (preprocessing)" if a12 >= 0.70 and a8 <= 0.60 else
       "H-R1b supported (register size)" if a12 <= 0.60 and a8 >= 0.70 else "joint effect")
by_enc = {}
for name, rs in [("8_minmax_published", pub8), ("8_centred_new", r1_8c),
                 ("12_minmax_new", r1_12mm), ("12_centred_published", pub12)]:
    by_enc[name] = {e: boot_mean(cell(rs, enc=e))[0] for e in ["basis", "angle", "reupload"]
                    if cell(rs, enc=e)}
out["R1"] = {"A_angle_reupload_mean_ci_nconfig": tab, "by_encoding_mean_val_acc": by_enc,
             "decision": dec}

# ---------------- R2 ----------------
r2 = {}
for nq, pub in [(8, pub8), (12, pub12)]:
    for ro, rs in [("meanz", cell(new, study="R2", nq=nq)), ("z0", [r for r in pub if r["ansatz"] in ("hea", "mps")])]:
        for e in ENC:
            c = cell(rs, enc=e)
            if c:
                r2[f"{nq}q_{ro}_{e}"] = {"failure_rate": round(1 - np.mean([x["succ"] for x in c]), 3),
                                         "mean_val_acc": boot_mean(c)[0], "ci": boot_mean(c)[1], "n": len(c)}
fr = r2["8q_meanz_amplitude"]["failure_rate"]
out["R2"] = {"cells": r2,
             "decision": ("H-R2a supported: amplitude failure persists with global readout" if fr >= 0.80 else
                          "light-cone explanation supported" if fr <= 0.40 else "intermediate")}

# ---------------- R3 ----------------
r3 = {}
for nq, pub in [(4, pub4), (8, pub8), (12, pub12)]:
    m49 = {e: boot_mean(cell(new, study="R3", nq=nq, enc=e))[0] for e in ENC}
    m35 = {e: boot_mean(cell(pub, enc=e))[0] for e in ENC}
    rho = spearmanr([m49[e] for e in ENC], [m35[e] for e in ENC])[0]
    r3[nq] = {"mean_4v9": m49, "mean_3v5": m35, "spearman": round(float(rho), 3),
              "H-R3a_met": bool(rho >= 0.8)}
m = r3[12]["mean_4v9"]
order = sorted(m, key=m.get, reverse=True)
out["R3"] = {"by_scale": r3, "order_12q_4v9": order,
             "H-R3b_met": order[0] == "basis" and order[-1] == "reupload",
             "H-R3a_met_all_scales": all(v["H-R3a_met"] for v in r3.values())}

json.dump(out, open(ROOT / "results" / "revision_decisions.json", "w"), indent=1)
print(json.dumps(out, indent=1))
