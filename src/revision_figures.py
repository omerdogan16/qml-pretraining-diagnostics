"""
New figures for the revised manuscript (MLST-105986, round 1).

fig_lightcone.png    : live parameters and D1 under the <Z_0> readout
                       (results/revision_lightcone.json)
fig_preprocessing.png: R1 design, preprocessing x register size
                       (published cards + results/cards_revision)

Usage: python3 src/revision_figures.py -> figures/
"""
import glob, json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures"; OUT.mkdir(exist_ok=True)
COL = {"hea": "#257de0", "mps": "#f47230", "qcnn": "#00b894"}
MRK = {"hea": "o", "mps": "s", "qcnn": "^"}
NAME = {"hea": "HEA", "mps": "MPS", "qcnn": "QCNN"}
Q = [4, 8, 12]
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6,
                     "axes.axisbelow": True, "legend.frameon": False})

# ---------------------------------------------------------------- light cone
lc = json.load(open(ROOT / "results/revision_lightcone.json"))
get = lambda a, e, q, k: next(r[k] for r in lc if r["ansatz"] == a and r["encoding"] == e and r["n_qubits"] == q)
single = ["basis", "angle", "amplitude"]

fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.5))
for a in COL:
    frac = [np.mean([get(a, e, q, "n_live_params") / get(a, e, q, "n_params") for e in single]) for q in Q]
    ax[0].plot(Q, frac, color=COL[a], marker=MRK[a], ms=6, lw=2, label=NAME[a])
    probe = [np.mean([get(a, e, q, "d1_probe_mean") for e in single]) for q in Q]
    live = [np.mean([get(a, e, q, "d1_live_mean") for e in single]) for q in Q]
    ax[1].plot(Q, live, color=COL[a], marker=MRK[a], ms=6, lw=2)
    ax[1].plot(Q, probe, color=COL[a], marker=MRK[a], ms=6, lw=1.2, ls="--", mfc="white")
    ax[2].plot(Q, [get(a, "reupload", q, "d1_live_mean") for q in Q], color=COL[a],
               marker=MRK[a], ms=6, lw=2)
ax[0].set_ylim(0, 1.05); ax[0].set_ylabel("live / total parameters")
ax[0].set_title("(a) single-pass encodings", fontsize=9)
ax[1].set_yscale("log"); ax[1].set_ylabel("D1 (gradient variance)")
ax[1].set_title("(b) D1: live (solid) vs probe (dashed)", fontsize=9)
ax[2].set_yscale("log"); ax[2].set_title("(c) re-uploading, live D1", fontsize=9)
ax[2].set_ylim(5e-4, 0.2); ax[1].set_ylim(5e-4, 0.2)
for x in ax:
    x.set_xticks(Q); x.set_xlabel("qubits")
ax[0].legend(loc="lower left", fontsize=8)
fig.tight_layout()
fig.savefig(OUT / "fig_lightcone.png", dpi=300)

# ------------------------------------------------------------- preprocessing
pools = {
    (8, "minmax"): "results/cards/3v5_q8d4_*_N0_s*.json",
    (8, "centred"): "results/cards_revision/R1_3v5_q8d4_*_centred_*.json",
    (12, "minmax"): "results/cards_revision/R1_3v5_q12d4_*_minmax_*.json",
    (12, "centred"): "results/cards_phase2/T1_q12d4_*_N0_centred_s*.json",
}
acc = {}
for (q, p), pat in pools.items():
    for f in glob.glob(str(ROOT / pat)):
        c = json.load(open(f))
        acc.setdefault((q, p, c["encoding"], c["ansatz"]), []).append(c["training"]["val_accuracy"])
PC = {"minmax": "#257de0", "centred": "#f47230"}
PN = {"minmax": "min-max to [0, 1]", "centred": "mean-centred, unscaled"}
encs = [("angle", "angle"), ("reupload", "re-uploading"), ("basis", "basis")]
fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.5), sharey=True)
for i, (e, lab) in enumerate(encs):
    for p, off in (("minmax", -0.25), ("centred", 0.25)):
        means = []
        for q in (8, 12):
            pts = [np.mean(acc[(q, p, e, a)]) for a in COL]
            means.append(np.mean(pts))
            for a, v in zip(COL, pts):
                ax[i].plot(q + off, v, marker=MRK[a], color=PC[p], ms=5, ls="none", alpha=0.85)
        ax[i].plot([8 + off, 12 + off], means, color=PC[p], lw=2,
                   label=PN[p] if i == 2 else None)
    ax[i].axhline(0.55, color="#9c9c9c", lw=1, ls=":")
    ax[i].set_xticks([8, 12]); ax[i].set_xlim(6.5, 13.5)
    ax[i].set_title(f"({'abc'[i]}) {lab}", fontsize=9); ax[i].set_xlabel("qubits")
ax[0].set_ylabel("validation accuracy"); ax[0].set_ylim(0.38, 0.95)
ax[2].legend(loc="lower left", fontsize=7.5)
for a in COL:
    ax[0].plot([], [], marker=MRK[a], color="#6b6b6b", ls="none", ms=5, label=NAME[a])
ax[0].legend(loc="center right", fontsize=7.5)
ax[1].text(13.3, 0.556, "0.55", fontsize=7, color="#6b6b6b", va="bottom", ha="right")
fig.tight_layout()
fig.savefig(OUT / "fig_preprocessing.png", dpi=300)
print("written", sorted(p.name for p in OUT.glob("fig_*.png")))
