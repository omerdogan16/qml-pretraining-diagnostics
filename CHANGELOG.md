# Changelog

## v1.2.1 (2026-12-07): final files for revision 1 of MLST-105986

- `revision_ablation.py`: the pre-specified single-diagnostic ablation, the
  gradient-boosted-tree battery and a battery without D4, on both registered
  pools (`results/revision_ablation.json`).
- Final Markdown source of the revised manuscript and response letter
  (title wording "training outcomes", complete hypothesis table, fixes).
- README: Zenodo DOI of v1.2.0 and the ablation command.

## v1.2.0 (2026-12-07): revision 1 of MLST-105986

Data, code and manuscript source for the first revision. All new runs were
preregistered at doi:10.17605/OSF.IO/QB7NV before they were executed.

### New runs (350, TRUBA)
- R1: preprocessing × register size. Angle, re-uploading and basis encodings
  at twelve qubits with min-max inputs and at eight qubits with mean-centred
  inputs (90 runs).
- R2: global readout (1/n)ΣZ_k for HEA and MPS at eight and twelve qubits
  (80 runs).
- R3: second task, 4-vs-9, all configurations at four, eight and twelve
  qubits (180 runs).
- Revision cards record full-training-set loss, training accuracy, the
  readout, and gradient variance over all, live and probe parameters.

### New analyses
- `revision_decisions.py`: registered decisions for H-R1 to H-R3.
- `revision_reanalysis.py`: per-fold, per-scale, permutation-null and
  register-size baselines for the leave-one-encoding-out AUROCs; within-scale,
  pooled and scale-stratified correlations; smoothed loss-drop rule; continuous
  outcomes for H2b and H9.
- `revision_lightcone.py`: live parameters of the ⟨Z₀⟩ readout, D1 and D4
  over live parameters.
- `revision_scale_adjusted.py`, `revision_r3c.py`, `revision_testset.py`
  (tuned random-Fourier-feature baseline, re-selected twelve-qubit test),
  `revision_appendix_table.py`, `revision_figures.py`.
- `manuscript/revision1/`: Markdown source of the revised paper and of the
  response to the reviewers.

### Corrections to the interpretation of v1.1.1
- The twelve-qubit encoding reversal is a preprocessing artefact, not a
  scale effect.
- The eight-qubit "loss drops but accuracy does not" summary depended on
  mini-batch noise.
- The pooled correlations of the former Table 5 are replaced by values
  computed on an explicit matched-budget pool.

## v1.1.1 and earlier

Data and code for the first submission.
