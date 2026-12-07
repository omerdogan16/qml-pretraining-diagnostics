# Pre-training diagnostics for hybrid quantum-classical machine learning

Code, configurations, benchmark cards and analysis scripts for the paper

> **Pre-training diagnostics do not predict training outcomes across data
> encodings: a preregistered benchmark of variational quantum classifiers**
> Ömer Doğan, İlyas Özer, Bandırma Onyedi Eylül University
> (MLST-105986, revision 1; first submitted as "Predicting Trainability
> Before Training: A Cost-Normalized Diagnostic Framework for Ansatz and
> Encoding Selection in Hybrid Quantum-Classical Machine Learning")

**Preregistrations:** [osf.io/ncrx6](https://osf.io/ncrx6) (confirmatory
study), [osf.io/8v3xb](https://osf.io/8v3xb) (twelve-qubit extension),
[doi:10.17605/OSF.IO/QB7NV](https://doi.org/10.17605/OSF.IO/QB7NV)
(revision studies R1–R3) and [osf.io/tfzdx](https://osf.io/tfzdx)
(descriptive trajectory audit). Each was filed before the corresponding
data were generated.

---

## What is here

Six pre-training diagnostics (gradient variance, expressibility,
entangling capability, effective dimension, kernel-target alignment,
Fourier-spectrum richness) evaluated against training outcomes for three
ansatz families and four data encodings at four, eight and twelve qubits,
on two binary MNIST tasks.

| Study | Runs | Qubits | Paper section |
|---|---|---|---|
| Exploratory | 540 | 4, 8 | 5 |
| Confirmatory, preregistered (S1–S4) | 585 | 4, 8 | 6 |
| Twelve-qubit extension, preregistered (T1, T3, T4) | 135 | 12 | 7 |
| Revision studies, preregistered (R1 preprocessing, R2 global readout, R3 task 4-vs-9) | 350 | 4, 8, 12 | 7.2–7.4 |
| Trajectory audit, registered post hoc | 108 | 4, 8, 12 | 8.3 |
| Held-out test + classical suite | 12 + classical | 4, 8, 12 | 8.1 |
| Hardware check (IBM) | 90 circuits | 4 | 8.2 |

Every training run is released as a machine-readable **benchmark card**
recording the full configuration, all six diagnostics with their sampling
budgets, the complete loss curve, the outcome, and a resource ledger.
Revision cards additionally record the full-training-set loss and training
accuracy per epoch, the readout used, and gradient variance over all,
live and probe parameters.

## Main results (revision 1)

- **No diagnostic battery transfers across encodings.** An exploratory
  leave-one-configuration-out AUROC of 0.99 reflects encoding identity.
  Holding out whole encodings gives 0.467 (four- and eight-qubit pool)
  and 0.573 (all three sizes), where register size alone scores 0.867.
  Within-scale diagnostic correlations change sign between the two tasks.
- **The ⟨Z₀⟩ readout makes register size partly nominal.** At depth 4 the
  HEA output depends on 19 parameters and the MPS output on at most 36 at
  every register size, so most of the apparent fall of gradient variance
  with scale is dilution by parameters with zero gradient.
- **The twelve-qubit "encoding reversal" was a preprocessing artefact.**
  Unscaled mean-centred inputs to RY(πx) give a near-identity kernel. With
  inputs scaled to [0, 1], angle and re-uploading reach 0.877 at twelve
  qubits; with mean-centred inputs they fall to 0.512 at eight.
- **Amplitude failures are not a light-cone effect.** With a global readout
  HEA and MPS still fail with amplitude encoding at eight qubits (9 of 10).
- **Classical models win at every scale.** Under the registered test
  protocol the selected quantum model trails the best classical model by
  0.007, 0.071 and 0.052 at four, eight and twelve qubits (0.200 with the
  mean-centred twelve-qubit campaign of the first submission).
- **Diagnostics are expensive.** The battery costs 0.05, 0.20 and 3.1 times
  one training run at four, eight and twelve qubits; the effective-dimension
  estimator does not converge at commonly used sampling budgets.

## Repository layout

```
src/                     diagnostics, ansätze, encodings, training, runners, analyses
configs/                 one JSON per sub-study (cell enumeration)
slurm/                   HPC job scripts (SLURM)
results/cards/           benchmark cards, exploratory campaigns
results/cards_phase2/    benchmark cards, confirmatory study and extension
results/cards_revision/  benchmark cards, revision studies R1-R3
results/trajectories/    trajectory-audit cards
results/*.json, *.csv    analyses, probes, test-set, hardware and revision results
figures/                 figures added in revision 1
manuscript/revision1/    Markdown source of the revised paper and response letter
docs/                    preregistration text, glossary and guides (TR)
```

## Reproducing

```bash
pip install pennylane scikit-learn scipy numpy pandas matplotlib

python src/data_pipeline.py data/mnist_raw.npz     # task datasets
python src/data_variants.py data/mnist_raw.npz     # preprocessing variants
python src/run_campaign.py configs/paper.json      # exploratory campaign
python src/phase2_runner.py configs/s1_preprocessing.json   # confirmatory
python src/analyze.py                              # preregistered analyses
```

Revision 1 (studies R1–R3 and the reanalyses requested in review):

```bash
python src/make_data.py data/mnist_raw.npz         # 3v5 / 4v9 data, both preprocessings
python src/revision_runner.py configs/rev_r1_q12_minmax.json   # one study; see configs/rev_*.json
python src/revision_decisions.py                   # preregistered decisions H-R1..H-R3
python src/revision_reanalysis.py                  # M3 AUROC decomposition, M4, M5, M7, m1
python src/revision_ablation.py                    # single-diagnostic ablation, tree variant
python src/revision_lightcone.py                   # live parameters, D1/D4 over live parameters
python src/revision_scale_adjusted.py              # scale-adjusted D2/D3
python src/revision_r3c.py                         # diagnostic correlations, 4v9 vs 3v5
python src/revision_testset.py                     # tuned RFF, re-selected 12-qubit test
python src/revision_appendix_table.py              # Appendix B table
python src/revision_figures.py                     # new figures
```

On TRUBA the revision campaign was submitted with `slurm/submit_revision.sh`
(see `REVIZYON_KOSULARI.md`). Runners are idempotent: completed cells are
skipped, so an interrupted campaign resumes without duplicating or
omitting work. Set `QML_WORKERS` to the number of cells to run in parallel
(memory-bound at eight qubits and above).

Optional experiments:

```bash
python src/testset.py                              # held-out test protocol
python src/probe12.py                              # 12-qubit cost probe
export QISKIT_IBM_TOKEN="..."                      # never commit this
python src/hw_validation.py --dry-run              # hardware, local test
python src/hw_validation.py                        # hardware, real QPU
```

MNIST is public; `data/mnist_raw.npz` is the standard corpus in the Keras
`.npz` layout. Splits are stratified 60/20/20 with fixed seed 42, shared
across every campaign.

## Notes on honest use of this data

The exploratory campaigns are labelled exploratory in the paper and should
be treated as such. Three claims of the first submission are withdrawn in
revision 1: the scale-dependent encoding reversal (preprocessing artefact),
the summary that eight-qubit optimization "proceeds but does not
generalise" (mini-batch noise in the loss-drop criterion), and the pooled
diagnostic correlations of the former Table 5 (not reproducible from the
cards and driven by between-scale differences). The twelve-qubit extension
and the trajectory audit used unscaled mean-centred inputs; use the
revision cards for any cross-scale comparison of rotation encodings. The
benchmark cards contain full loss curves, so alternative success criteria
can be evaluated without rerunning anything.

## Computing resources

Simulations were performed at TÜBİTAK ULAKBİM, High Performance and Grid
Computing Center (TRUBA resources). Hardware validation used IBM Quantum
(ibm_marrakesh, Heron r2).

## Citation

If you use this code or data, please cite the archived release: v1.2.1,
[doi:10.5281/zenodo.24944071](https://doi.org/10.5281/zenodo.24944071)
(see also `CITATION.cff`).
Citation details for the paper will be added on publication.

## License

MIT, see `LICENSE`.
