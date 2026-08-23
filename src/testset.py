"""
Test kumesi degerlendirmesi + genisletilmis klasik taban cizgiler.
Hakem elestirisi #10. On kayit: https://osf.io/ncrx6

Kural (on kayitli): her olcekte, N0 kosulunda tohumlar uzerinden en yuksek
ORTALAMA DOGRULAMA dogrulugunu veren TEK yapilandirma secilir; secilen
yapilandirma dokunulmamis TEST bolmesinde BIR KEZ degerlendirilir.
Ayni test ornekleri ve ayni ozellik sayisiyla alti klasik taban cizgi.

Kullanim (TRUBA, kuyruk uzerinden):
  sbatch -p debug -N 1 -c 56 --time=04:00:00 -o logs/test-%j.out --wrap \
    "source $HOME/qmlenv/bin/activate; cd $SLURM_SUBMIT_DIR; python src/testset.py"
"""
import sys, json, glob
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).parent))
from train import make_predictor, train_cell
from ansatze import n_params

SEED = 0


def pick_best(cards_glob, nq):
    """N0 kosulunda en yuksek ortalama dogrulama dogrulugu olan yapilandirma."""
    best, rows = None, {}
    for f in glob.glob(cards_glob):
        if "baseline" in f: continue
        c = json.load(open(f))
        if c.get("n_qubits") != nq or c.get("condition") != "N0": continue
        k = (c["ansatz"], c["encoding"], c.get("preprocessing", "minmax"),
             c.get("depth", 4))
        rows.setdefault(k, []).append(c["training"]["val_accuracy"])
    if not rows: return None
    k = max(rows, key=lambda k: np.mean(rows[k]))
    return {"ansatz": k[0], "encoding": k[1], "preprocessing": k[2],
            "depth": k[3], "val_mean": float(np.mean(rows[k])),
            "n_seeds": len(rows[k])}


def data_for(enc, nq, variant):
    if enc == "amplitude":
        nf = min(2 ** nq, 784)
    else:
        nf = nq
    for name in (f"3v5_f{nf}_{variant}.npz", f"3v5_f{nf}.npz"):
        p = ROOT / "data" / name
        if p.exists(): return dict(np.load(p)), name
    raise FileNotFoundError(f"veri yok: f{nf}")


def classical_suite(d, n_train, seed=SEED):
    """Alti klasik taban cizgi, ayni bolme ve ayni ozellik sayisi."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.svm import SVC
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.neural_network import MLPClassifier
    from sklearn.kernel_approximation import RBFSampler
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import GridSearchCV

    rng = np.random.default_rng(seed)
    it = rng.choice(len(d["X_train"]), size=min(n_train, len(d["X_train"])),
                    replace=False)
    Xtr, ytr = d["X_train"][it], d["y_train"][it]
    Xte, yte = d["X_test"], d["y_test"]

    models = {
        "logistic": (LogisticRegression(max_iter=5000), {"C": [0.1, 1, 10]}),
        "svm_rbf": (SVC(kernel="rbf"), {"C": [0.1, 1, 10],
                                        "gamma": ["scale", 0.5, 2.0]}),
        "svm_poly": (SVC(kernel="poly"), {"C": [0.1, 1, 10],
                                          "degree": [2, 3]}),
        "random_forest": (RandomForestClassifier(random_state=seed),
                          {"n_estimators": [100, 300],
                           "max_depth": [None, 8]}),
        "mlp": (MLPClassifier(hidden_layer_sizes=(32, 16), max_iter=2000,
                              random_state=seed), {"alpha": [1e-4, 1e-2]}),
        "rff_linear": (make_pipeline(StandardScaler(),
                                     RBFSampler(random_state=seed, n_components=200),
                                     LogisticRegression(max_iter=5000)),
                       {"logisticregression__C": [0.1, 1, 10]}),
    }
    out = {}
    for name, (est, grid) in models.items():
        gs = GridSearchCV(est, grid, cv=3, n_jobs=-1)
        gs.fit(Xtr, ytr)
        out[name] = {"test_accuracy": float(gs.score(Xte, yte)),
                     "best_params": {k: str(v) for k, v in gs.best_params_.items()}}
        print(f"    {name:14s} test={out[name]['test_accuracy']:.4f}")
    return out




def train_and_test(ansatz, encoding, d, nq, depth, seed, n_train, epochs,
                   n_val=200, batch=16, lr=0.05):
    """Egitir, dogrulama ve TEST dogrulugunu birlikte dondurur."""
    import pennylane as qml
    from pennylane import numpy as pnp
    rng = np.random.default_rng(seed)
    predict, pshape, _ = make_predictor(ansatz, encoding, nq, depth, "N0")

    Xtr, ytr = d["X_train"], d["y_train"]
    it = rng.choice(len(Xtr), size=min(n_train, len(Xtr)), replace=False)
    Xtr, ytr = Xtr[it], ytr[it]
    ttr = 2.0 * ytr - 1.0
    iv = rng.choice(len(d["X_val"]), size=min(n_val, len(d["X_val"])),
                    replace=False)
    Xva, yva = d["X_val"][iv], d["y_val"][iv]
    Xte, yte = d["X_test"], d["y_test"]

    theta = pnp.array(rng.uniform(-np.pi, np.pi, size=pshape),
                      requires_grad=True)
    opt = qml.AdamOptimizer(stepsize=lr)
    spe = int(np.ceil(len(Xtr) / batch))
    for _ in range(epochs):
        order = rng.permutation(len(Xtr))
        for s in range(spe):
            bi = order[s * batch:(s + 1) * batch]
            xb, tb = Xtr[bi], pnp.array(ttr[bi])
            theta, _ = opt.step_and_cost(
                lambda p: pnp.mean((pnp.stack([predict(p, x) for x in xb]) - tb) ** 2),
                theta)

    acc = lambda X, y: float(np.mean(
        (np.array([float(predict(theta, x)) for x in X]) > 0).astype(int) == y))
    return {"val": acc(Xva, yva), "test": acc(Xte, yte)}


def main(out_path):
    results = {}
    for nq in (4, 8, 12):
        print(f"\n=== {nq} kubit ===")
        best = pick_best(str(ROOT / "results" / "cards*" / "*.json"), nq)
        if best is None:
            print("  yapilandirma bulunamadi, atlandi"); continue
        print(f"  secilen (yalnizca dogrulamayla): {best['ansatz']}/"
              f"{best['encoding']}/{best['preprocessing']} "
              f"val={best['val_mean']:.4f}")
        d, fname = data_for(best["encoding"], nq, best["preprocessing"])
        n_train = 400 if nq == 4 else 240
        epochs = 30 if nq == 4 else 12

        # secilen yapilandirmayi egit ve TEST bolmesinde BIR KEZ olc
        te_accs, va_accs = [], []
        for seed in range(3):
            q = train_and_test(best["ansatz"], best["encoding"], d, nq,
                               best["depth"], seed, n_train, epochs)
            va_accs.append(q["val"]); te_accs.append(q["test"])
            print(f"    tohum {seed}: val={q['val']:.4f} test={q['test']:.4f}")
        print(f"  kuantum ortalama: val={np.mean(va_accs):.4f} "
              f"TEST={np.mean(te_accs):.4f} (+/-{np.std(te_accs):.4f})")

        print("  klasik taban cizgiler (TEST bolmesi):")
        cls = classical_suite(d, n_train)
        results[f"q{nq}"] = {"selected": best, "data_file": fname,
                             "quantum_val_mean": float(np.mean(va_accs)),
                             "quantum_test_mean": float(np.mean(te_accs)),
                             "quantum_test_std": float(np.std(te_accs)),
                             "quantum_test_per_seed": [float(x) for x in te_accs],
                             "classical_test": cls}

    json.dump(results, open(out_path, "w"), indent=2)
    print(f"\nKaydedildi: {out_path}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1
         else ROOT / "results" / "testset_eval.json")
