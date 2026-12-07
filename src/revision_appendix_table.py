"""
Appendix B: per-configuration diagnostic values on the matched pool.

Pool (noiseless, depth 4, 240 training samples, 12 epochs):
  4 qubits  -> results/cards_phase2/S2b_q4d4_*_N0_s*.json        (min-max)
  8 qubits  -> results/cards/3v5_q8d4_*_N0_s*.json               (min-max)
  12 qubits -> results/cards_phase2/T1_q12d4_*_N0_centred_s*.json (mean-centred)

For each scale x ansatz x encoding: seed means of D1 (probe), D2 (KL),
D3, D4 ratio, D5 (centred KTA), D6, validation accuracy and success rate,
plus live parameters and D1 over live parameters from revision_lightcone.json.
Writes results/revision_appendix_table.json and .csv.
"""
import csv, glob, json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
POOLS = {4: "results/cards_phase2/S2b_q4d4_*_N0_s*.json",
         8: "results/cards/3v5_q8d4_*_N0_s*.json",
         12: "results/cards_phase2/T1_q12d4_*_N0_centred_s*.json"}
ANS = ["hea", "mps", "qcnn"]
ENC = ["basis", "angle", "amplitude", "reupload"]

lc = {(r["n_qubits"], r["ansatz"], r["encoding"]): r
      for r in json.load(open(ROOT / "results/revision_lightcone.json"))}

rows = []
for nq, pat in POOLS.items():
    cards = [json.load(open(f)) for f in sorted(glob.glob(str(ROOT / pat)))]
    for a in ANS:
        for e in ENC:
            cs = [c for c in cards if c["ansatz"] == a and c["encoding"] == e]
            assert len(cs) == 5, (nq, a, e, len(cs))
            g = lambda f: float(np.mean([f(c) for c in cs]))
            d = lambda c: c["diagnostics"]
            L = lc[(nq, a, e)]
            rows.append(dict(
                n_qubits=nq, ansatz=a, encoding=e, n_seeds=len(cs),
                n_params=d(cs[0])["D4"]["n_params"], n_live=L["n_live_params"],
                D1_probe=g(lambda c: d(c)["D1"]["grad_var_mean"]),
                D1_live=L["d1_live_mean"],
                D2_kl=g(lambda c: d(c)["D2"]["expressibility_kl"]),
                D3=g(lambda c: d(c)["D3"]["entangling_capability_mean"]),
                D4_ratio=g(lambda c: d(c)["D4"]["d_eff_ratio"]),
                D5_kta=g(lambda c: d(c)["D5"]["kta_centered"]),
                D6_freqs=g(lambda c: d(c)["D6"]["n_significant_freqs"]),
                val_acc=g(lambda c: c["training"]["val_accuracy"]),
                success=g(lambda c: float(c["training"]["success"])),
            ))

out = ROOT / "results/revision_appendix_table"
json.dump(rows, open(f"{out}.json", "w"), indent=1)
with open(f"{out}.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(r["n_qubits"], r["ansatz"], r["encoding"], r["n_live"], f'{r["D1_probe"]:.4f}',
          f'{r["D2_kl"]:.3f}', f'{r["D3"]:.3f}', f'{r["D4_ratio"]:.3f}', f'{r["D5_kta"]:.3f}',
          f'{r["D6_freqs"]:.1f}', f'{r["val_acc"]:.3f}', r["success"])
