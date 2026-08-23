# Pre-training diagnostics for hybrid quantum-classical machine learning

Code, configurations, benchmark cards and analysis scripts for the paper

> **Predicting Trainability Before Training: A Cost-Normalized Diagnostic
> Framework for Ansatz and Encoding Selection in Hybrid Quantum-Classical
> Machine Learning**
> Ömer Doğan, İlyas Özer — Bandırma Onyedi Eylül University

**Preregistrations:** [osf.io/ncrx6](https://osf.io/ncrx6) (confirmatory
study) and a registered addendum to the same project (twelve-qubit
extension). Both were filed before the corresponding data were generated.

---

## What is here

Six pre-training diagnostics (gradient variance, expressibility,
entangling capability, effective dimension, kernel-target alignment,
Fourier-spectrum richness) evaluated against training outcomes across a
fully crossed design of three ansatz families, four data encodings,
three execution conditions and three qubit scales.

| Campaign | Runs | Scale | Section |
|---|---|---|---|
| Exploratory | 360 | 4 qubits | 5 |
| Exploratory | 180 | 8 qubits | 6 |
| Confirmatory (preregistered) | 585 | 4, 8 qubits | 7 |
| Extension (preregistered) | 135 | 12 qubits | 8 |
| Held-out test + classical suite | 9 + 18 | 4, 8, 12 qubits | 8.7 |
| Hardware validation (IBM) | 90 circuits | 4 qubits | 8.8 |

Every training run is released as a machine-readable **benchmark card**
recording the full configuration, all six diagnostics with their sampling
budgets, the complete loss curve, the outcome, and a resource ledger.

## Headline results

- No diagnostic predicts training outcomes for an unseen encoding.
  An apparent AUROC of 0.99 at eight qubits is shown to be an artefact of
  encoding identity; under leave-one-encoding-out validation nothing
  exceeded chance until twelve qubits, where the battery reaches 0.573.
- **The encoding ranking inverts with scale.** Data re-uploading is the
  best encoding at four and eight qubits and fails in every run at twelve;
  basis encoding is the worst at both smaller scales and the only survivor
  at the largest.
- **A common preprocessing chain silently destroys amplitude encoding.**
  PCA → min-max → L2 collapses the kernel to effective rank 2.2 of 120;
  mean-centring restores it to 94.6. The training effect replicates across
  a doubling of the register (+0.344 at eight qubits, +0.333 at twelve).
- **Classical models win at every scale.** Under a registered test
  protocol the selected quantum configuration loses by 0.007, 0.071 and
  0.200 accuracy points at four, eight and twelve qubits.
- Two measured limits: noisy density-matrix simulation is unreachable at
  twelve qubits (94.7 GB, 2.5 h for a minimal cell), and the
  effective-dimension estimator does not converge at commonly used
  sampling budgets.

## Repository layout

```
src/                 diagnostics, ansätze, encodings, training, runners
configs/             one JSON per sub-study (cell enumeration)
slurm/               HPC job scripts (SLURM)
results/cards/       benchmark cards, exploratory campaigns
results/cards_phase2/ benchmark cards, confirmatory study and extension
results/*.json       analyses, probes, test-set and hardware results
docs/                glossary (TR), plain-language overview (TR), guides
```

## Reproducing

```bash
pip install pennylane scikit-learn scipy numpy

python src/data_pipeline.py data/mnist_raw.npz     # task datasets
python src/data_variants.py data/mnist_raw.npz     # preprocessing variants
python src/run_campaign.py configs/paper.json      # exploratory campaign
python src/phase2_runner.py configs/s1_preprocessing.json   # confirmatory
python src/analyze.py                              # preregistered analyses
```

Runners are idempotent: completed cells are skipped, so an interrupted
campaign resumes without duplicating or omitting work. On a cluster, use
`slurm/run_job.sh`; set `QML_WORKERS` to the number of cells to run in
parallel (memory-bound at eight qubits and above).

Optional experiments:

```bash
python src/testset.py                              # held-out test protocol
python src/probe12.py                              # 12-qubit cost probe
python src/probe_padding.py                        # zero-padding geometry
export QISKIT_IBM_TOKEN="..."                      # never commit this
python src/hw_validation.py --dry-run              # hardware, local test
python src/hw_validation.py                        # hardware, real QPU
```

MNIST is public; `data/mnist_raw.npz` is the standard corpus in the Keras
`.npz` layout. Splits are stratified 60/20/20 with fixed seed 42, shared
across every campaign.

## Notes on honest use of this data

The exploratory campaigns of Sections 5 and 6 are labelled exploratory in
the paper and should be treated as such: several of their associations do
not survive cluster-robust resampling over configurations, and one
comparison reported there (a modest quantum edge over a classical
baseline) is withdrawn in Section 8.7. Analyses added after inspecting
results are labelled exploratory throughout. The benchmark cards contain
full loss curves, so alternative success criteria can be evaluated without
rerunning anything.

## Computing resources

Simulations were performed at TÜBİTAK ULAKBİM, High Performance and Grid
Computing Center (TRUBA resources). Hardware validation used IBM Quantum
(ibm_marrakesh, Heron r2).

## Citation

Citation details will be added on publication.

## License

MIT — see `LICENSE`.
