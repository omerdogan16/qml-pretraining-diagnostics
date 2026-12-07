# Preregistration: revision controls for "Predicting Trainability Before Training"

Registered on OSF on 5 December 2026: https://doi.org/10.17605/OSF.IO/QB7NV

Registered before any of the runs below were executed. The runs answer
Reviewer 4 (M1, M2, M6) of MLST-105986. Code: `src/revision_runner.py`,
configs `configs/rev_*.json`. The runner reproduces published cards
bit-for-bit (loss curves to 1e-15) for the z0 readout, so new and
published runs are directly comparable.

## Common design

- MNIST, PCA, split seed 42, 60/20/20 stratified; scalers fitted on train.
- Noiseless statevector simulation (N0), depth 4, 240 training and 200
  validation samples, 12 epochs, batch 16, Adam lr 0.05, five seeds (0-4).
- Primary outcome: validation accuracy (continuous). The published binary
  success label is reported as a secondary outcome, together with a
  full-training-set loss-drop variant of it.
- Intervals: cluster bootstrap over ansatz-encoding configurations
  (2,000 resamples); seeds are nested within configurations.
- Thresholds below were chosen before data collection and will not be
  changed.

## R1 - Preprocessing versus register size (M2), 90 runs

Cells: twelve qubits with min-max inputs; eight qubits with mean-centred
inputs. Ansatze HEA, MPS, QCNN; encodings basis, angle, re-uploading.
Comparison cells already published: eight qubits min-max (exploratory
campaign, N0) and twelve qubits centred (T1).

Let A(n, p) be the mean validation accuracy of angle and re-uploading
runs at n qubits with preprocessing p.

- H-R1a (preprocessing explanation): A(12, min-max) >= 0.70 and
  A(8, centred) <= 0.60.
- H-R1b (register-size explanation): A(12, min-max) <= 0.60 and
  A(8, centred) >= 0.70.
- Any other outcome is reported as "both factors contribute" with the
  full 2x2 table of means and intervals.

Consequence for the manuscript: under H-R1a the twelve-qubit encoding
reversal is withdrawn as a scale effect and reported as a preprocessing
effect; under H-R1b it is retained with the confound excluded.

## R2 - Global readout (M1), 80 runs

Cells: HEA and MPS, all four encodings, readout (1/n) sum_k <Z_k>;
eight qubits (min-max, 256 amplitude features) and twelve qubits
(centred, 784 amplitude features). QCNN is excluded because it pools
onto qubit 0 by construction.

- H-R2a: with the global readout, HEA/MPS amplitude runs at eight qubits
  keep a failure rate >= 0.80 (as with <Z_0>). If the rate is <= 0.40,
  the published eight-qubit amplitude failure is attributed to the
  readout light cone.
- H-R2b (descriptive): number of live parameters, D1 over all and over
  live parameters, and absolute initial gradient norms at 8 and 12
  qubits, for both readouts.

## R3 - Second task (M6), 180 runs

Cells: task 4 vs 9; three ansatze, four encodings; four qubits (min-max),
eight qubits (min-max), twelve qubits (centred); same budgets as the
published 3-vs-5 runs.

- H-R3a: at each scale, the Spearman correlation between the encoding
  ranks on 4-vs-9 and on 3-vs-5 (mean validation accuracy per encoding)
  is >= 0.8.
- H-R3b: at twelve qubits, basis encoding has the highest and
  re-uploading the lowest mean validation accuracy on 4-vs-9, as on
  3-vs-5.
- H-R3c (exploratory): diagnostic-outcome Spearman correlations on
  4-vs-9, with cluster intervals, next to the 3-vs-5 values.
