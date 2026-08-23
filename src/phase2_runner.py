"""
Faz 2 koşucusu — ön kayıtlı alt çalışmalar S1, S2, S2b, S3, S4.
Ön kayıt: https://osf.io/ncrx6

Mevcut modülleri (ansatze, data_encodings, diagnostics, train) kullanır;
onlara dokunmaz. Her hücre için bir benchmark card yazar ve kesintiye
dayanıklıdır (tamamlanmış hücreyi atlar).

Kullanım:
    python3 src/phase2_runner.py configs/s1_preprocessing.json
    python3 src/phase2_runner.py configs/s2_fullbudget.json
    python3 src/phase2_runner.py configs/s2b_reverse.json
    python3 src/phase2_runner.py configs/s3_lr.json
    python3 src/phase2_runner.py configs/s4_matched.json

Config alanları:
  study        : "S1" | "S2" | "S2b" | "S3" | "S4"
  n_qubits, depth
  ansatze, encodings, conditions, seeds
  variants     : ["minmax","centred"]   (yalnız S1)
  learning_rates: [...]                 (yalnız S3)
  n_train, n_val, epochs, batch, lr
  d*_ ... tanı bütçeleri
  match        : {"encoding": {"depth":..,"n_features":..}}  (yalnız S4)
"""

import sys, json, time, itertools, os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from diagnostics import (d1_gradient_variance, d2_expressibility,
                         d3_entangling_capability, d4_effective_dimension,
                         d5_kernel_target_alignment, d6_fourier_richness)
from train import train_cell, classical_baseline

ROOT = Path(__file__).resolve().parents[1]


def data_path(cfg, encoding, variant=None):
    """S1 varyant dosyalarını, diğerlerinde standart dosyaları kullanır."""
    nq = cfg["n_qubits"]
    nf = (2 ** nq) if encoding == "amplitude" else nq
    if cfg.get("study") == "S4":
        nf = cfg["match"].get("n_features", nf)
    if variant:
        return ROOT / "data" / f"3v5_f{nf}_{variant}.npz"
    return ROOT / "data" / f"3v5_f{nf}.npz"


def cell_id(cfg, ansatz, enc, cond, seed, variant=None, lr=None):
    s = cfg["study"]
    parts = [s, f"q{cfg['n_qubits']}d{cfg['depth']}", ansatz, enc, cond]
    if variant: parts.append(variant)
    if lr is not None: parts.append(f"lr{lr}")
    parts.append(f"s{seed}")
    return "_".join(parts)


def _execute_cell(cfg, ansatz, enc, cond, variant, lr, seed,
                  cards, nq, depth, study):
    """Tek bir deney hücresini koşar ve benchmark card yazar."""
    cid = cell_id(cfg, ansatz, enc, cond, seed, variant,
                  lr if study == "S3" else None)
    out = cards / f"{cid}.json"
    if out.exists():
        print(f"[skip] {cid}"); return

    t0 = time.time()
    dpath = data_path(cfg, enc, variant)
    if not dpath.exists():
        print(f"[MISSING DATA] {dpath}"); return
    data = dict(np.load(dpath))
    X = data["X_train"]
    d_depth = cfg["match"]["depth"] if study == "S4" else depth

    # ---------- tanılar ----------
    diag, ledger = {}, {}
    for name, fn, kw in [
        ("D1", d1_gradient_variance,
         dict(X=X, n_inits=cfg["d1_inits"],
              n_probe_params=cfg["d1_probe"], seed=seed)),
        ("D2", d2_expressibility, dict(n_pairs=cfg["d2_pairs"], seed=seed)),
        ("D3", d3_entangling_capability,
         dict(n_samples=cfg["d3_samples"], seed=seed)),
        ("D4", d4_effective_dimension,
         dict(X=X, n_theta=cfg["d4_theta"], n_data=cfg["d4_data"],
              seed=seed, n_dataset=len(X))),
        ("D6", d6_fourier_richness,
         dict(X=X, n_theta=cfg["d6_theta"], n_grid=cfg["d6_grid"],
              seed=seed)),
    ]:
        if name in ("D2", "D3"):
            r, l = fn(ansatz, nq, d_depth, **kw)
        else:
            r, l = fn(ansatz, enc, nq, d_depth, **kw)
        diag[name], ledger[name] = r, l
    r, l = d5_kernel_target_alignment(enc, X, data["y_train"], nq,
                                      n_sub=cfg["d5_sub"], seed=seed)
    diag["D5"], ledger["D5"] = r, l

    # ---------- eğitim ----------
    tr, tl = train_cell(ansatz, enc, data, nq, d_depth,
                        condition=cond, seed=seed,
                        n_train=cfg["n_train"], n_val=cfg["n_val"],
                        epochs=cfg["epochs"], batch=cfg["batch"],
                        lr=lr,
                        noise_p=cfg.get("noise_p", 0.01),
                        readout_p=cfg.get("readout_p", 0.02))

    c_diag = sum(l.get("circuit_evals",
                 l.get("hardware_equiv_evals",
                 l.get("hardware_equiv_overlap_circuits", 0)))
                 for l in ledger.values())
    c_train = tl["hardware_equiv_circuit_evals"]

    card = {
        "cell_id": cid, "study": study, "task": "3v5",
        "ansatz": ansatz, "encoding": enc, "condition": cond,
        "preprocessing": variant or "minmax",
        "learning_rate": lr, "seed": seed,
        "n_qubits": nq, "depth": d_depth,
        "diagnostics": diag, "diagnostic_ledger": ledger,
        "training": {k: v for k, v in tr.items() if k != "loss_curve"},
        "loss_curve": tr["loss_curve"], "training_ledger": tl,
        "cost_ratio_diag_over_train": round(c_diag / c_train, 4),
        "preregistration": "https://osf.io/ncrx6",
        "wall_seconds": round(time.time() - t0, 1),
    }
    json.dump(card, open(out, "w"), indent=2)
    print(f"[done] {cid} acc={tr['val_accuracy']:.3f} "
          f"success={tr['success']} ({card['wall_seconds']:.0f}s)")



def _run_one(args):
    """Tek hücreyi koşar (paralel çalıştırma için sarmalayıcı)."""
    cfg, combo, cards, nq, depth, study = args
    ansatz, enc, cond, variant, lr, seed = combo
    try:
        return _execute_cell(cfg, ansatz, enc, cond, variant, lr, seed,
                             cards, nq, depth, study)
    except Exception as e:
        print(f"[HATA] {ansatz}/{enc}/{cond}/{variant}/{lr}/s{seed}: "
              f"{type(e).__name__}: {e}", flush=True)


def _write_baseline(cfg, cards, study, variants):
    bpath = cards / f"baseline_{study}.json"
    if bpath.exists():
        return
    d0 = dict(np.load(data_path(cfg, cfg["encodings"][0], variants[0])))
    b = classical_baseline(d0, seed=cfg["seeds"][0],
                           n_train=cfg["n_train"], n_val=cfg["n_val"])
    json.dump(b, open(bpath, "w"), indent=2)
    print(f"[baseline] {study}: {b['svm_val_accuracy']:.3f}")


def run(config_path):
    cfg = json.load(open(config_path))
    study = cfg["study"]
    cards = ROOT / "results" / "cards_phase2"
    cards.mkdir(parents=True, exist_ok=True)
    nq, depth = cfg["n_qubits"], cfg["depth"]

    variants = cfg.get("variants", [None])
    lrs = cfg.get("learning_rates", [cfg.get("lr", 0.05)])

    combos = list(itertools.product(
        cfg["ansatze"], cfg["encodings"], cfg["conditions"],
        variants, lrs, cfg["seeds"]))
    print(f"[{study}] {len(combos)} hücre | preregistration https://osf.io/ncrx6")

    n_workers = int(os.environ.get("QML_WORKERS", "1"))
    if n_workers > 1:
        print(f"[paralel] {n_workers} işçi ile koşuluyor")
        with ProcessPoolExecutor(max_workers=n_workers) as ex:
            list(ex.map(_run_one, [(cfg, c, cards, nq, depth, study)
                                   for c in combos]))
        _write_baseline(cfg, cards, study, variants)
        return

    for ansatz, enc, cond, variant, lr, seed in combos:
        _execute_cell(cfg, ansatz, enc, cond, variant, lr, seed,
                      cards, nq, depth, study)

    # klasik taban çizgisi (çalışma başına bir kez)
    bpath = cards / f"baseline_{study}.json"
    if not bpath.exists():
        d0 = dict(np.load(data_path(cfg, cfg["encodings"][0],
                                    variants[0])))
        b = classical_baseline(d0, seed=cfg["seeds"][0],
                               n_train=cfg["n_train"], n_val=cfg["n_val"])
        json.dump(b, open(bpath, "w"), indent=2)
        print(f"[baseline] {study}: {b['svm_val_accuracy']:.3f}")


if __name__ == "__main__":
    run(sys.argv[1])
