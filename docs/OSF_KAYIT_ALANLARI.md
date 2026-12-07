# OSF kaydı — alan alan yapıştırılacak metin

OSF Registries → **Add New** (ya da My Registrations → Add Registration)
→ Provider: **OSF Registries** → Template: **OSF Preregistration**.
Projeden kayıt açma yolu 16 Kasım'dan beri kapalı; doğrudan bu akıştan başlayın.

Kayıt **koşulardan önce** tamamlanmalı. "Register" ile göndermeden önce
embargo seçebilirsiniz (makale kabul edilene kadar gizli tutmak için).

---

## 1. Metadata

**Title**
Revision controls for pre-training trainability diagnostics in hybrid quantum-classical machine learning: preprocessing, readout and a second task

**Description**
Preregistration of three noiseless simulation sub-studies (350 runs) requested in the first-round review of manuscript MLST-105986 ("Predicting Trainability Before Training"). R1 separates the effect of register size from the effect of input preprocessing on the twelve-qubit encoding reversal. R2 retrains hardware-efficient and MPS ansatze with a global readout to test whether the single-qubit observable explains the reported gradient and effective-dimension decline. R3 repeats the design on a second MNIST task (4 vs 9). Earlier registrations of this project: osf.io/ncrx6, osf.io/8v3xb, osf.io/tfzdx. Code: github.com/omerdogan16/qml-pretraining-diagnostics (branch revision-mlst-r1).

**Contributors** Ömer Doğan, İlyas Özer
**Category** Methods and Measures
**License** CC-By Attribution 4.0 International
**Subjects** Physical Sciences and Mathematics → Computer Sciences; Physical Sciences and Mathematics → Physics → Quantum Physics
**Tags** quantum machine learning, trainability, barren plateaus, preregistration, negative results, robustness check

---

## 2. Study Information

**Hypotheses**

All runs: MNIST, PCA fitted on the training split, stratified 60/20/20 split (seed 42), noiseless statevector simulation, circuit depth 4, 240 training and 200 validation samples, 12 epochs, batch 16, Adam (learning rate 0.05), seeds 0-4. Primary outcome: validation accuracy. Let A(n, p) be the mean validation accuracy of angle- and re-uploading-encoded runs at n qubits with preprocessing p.

R1 (preprocessing versus register size).
H-R1a: A(12, min-max) >= 0.70 and A(8, mean-centred) <= 0.60 (the reversal is caused by preprocessing).
H-R1b: A(12, min-max) <= 0.60 and A(8, mean-centred) >= 0.70 (the reversal is caused by register size).
Any other outcome is reported as a joint effect, with the full 2x2 table.

R2 (global readout).
H-R2a: with the readout (1/n) sum_k <Z_k>, HEA and MPS amplitude-encoded runs at eight qubits keep a failure rate >= 0.80. A failure rate <= 0.40 attributes the published eight-qubit amplitude failure to the <Z_0> light cone.
H-R2b (descriptive): number of parameters with non-zero gradient variance, gradient variance over all and over those parameters, and absolute initial gradient norms, for both readouts at eight and twelve qubits.

R3 (second task).
H-R3a: at each register size, the Spearman correlation between encoding ranks on 4-vs-9 and on 3-vs-5 (mean validation accuracy per encoding) is >= 0.8.
H-R3b: at twelve qubits, basis encoding has the highest and re-uploading the lowest mean validation accuracy on 4-vs-9.

---

## 3. Design Plan

**Study type** Experiment (computational simulation; all factors are set by the researchers)

**Blinding** No blinding is involved in this study.

**Is there any additional blinding in this study?**
Not applicable. Decision thresholds were fixed in this registration before any run; analysis scripts read result files automatically.

**Study design**
Full factorial within each sub-study.
R1: 2 cells (12 qubits with min-max scaling; 8 qubits with mean-centring) x 3 ansatze (HEA, MPS, QCNN) x 3 encodings (basis, angle, re-uploading) x 5 seeds = 90 runs. The two complementary cells (8 qubits min-max; 12 qubits centred) are the published runs.
R2: 2 register sizes (8 qubits min-max, 256 amplitude features; 12 qubits centred, 784 amplitude features) x 2 ansatze (HEA, MPS) x 4 encodings x 5 seeds = 80 runs, global readout. QCNN is excluded because it pools onto qubit 0 by construction.
R3: task 4 vs 9; 3 register sizes (4 and 8 qubits min-max; 12 qubits centred) x 3 ansatze x 4 encodings x 5 seeds = 180 runs.

**Randomization**
The seed fixes the training and validation subsample, the initial parameters (uniform on [-pi, pi]) and the mini-batch order. The runner reproduces published runs bit-for-bit for the same seed.

---

## 4. Sampling Plan

**Existing data** Registration prior to creation of data.

**Explanation of existing data**
The new runs do not exist yet. Two comparison cells for R1 and all 3-vs-5 values for R3 come from the published archive (doi.org/10.5281/zenodo.22118722); they are used unchanged.

**Data collection procedures**
Runs are executed on TRUBA (TÜBİTAK ULAKBİM) with src/revision_runner.py and configs/rev_*.json. Each run writes one JSON card containing diagnostics, the mini-batch loss curve, full-training-set loss after every epoch, training and validation accuracy, and the cost ledger.

**Sample size** 350 runs (R1 90, R2 80, R3 180).

**Sample size rationale**
Five seeds per configuration, matching the published runs, so new and published cells are directly comparable. The independent unit is the ansatz-encoding configuration (12 per register size); intervals are computed at that level, and the limited number of configurations is reported as a limitation.

**Stopping rule**
All 350 runs are executed. A run that stops with a software error is restarted once; if it fails again it is reported as missing. No run is stopped early or excluded because of its outcome.

---

## 5. Variables

**Manipulated variables**
Register size (4, 8, 12 qubits); preprocessing (min-max to [0,1]; mean-centring without rescaling); readout (<Z_0>; mean of <Z_k> over all qubits); task (3 vs 5; 4 vs 9); ansatz (HEA, MPS, QCNN); encoding (basis, angle, amplitude, re-uploading); seed.

**Measured variables**
Primary: validation accuracy. Secondary: training accuracy and train-validation gap; published success label (validation accuracy >= majority + 0.05 and mini-batch loss drop >= 10% in the first quarter of training); full-loss success label (same with full-training-set loss); diagnostics D1 (gradient variance over all parameters and over parameters with non-zero variance; initial gradient norm), D2, D3, D5 for every run; D4 and D6 for <Z_0> runs.

**Indices**
A(n, p) as defined under Hypotheses. Encoding ranks per register size for R3.

---

## 6. Analysis Plan

**Statistical models**
Means of validation accuracy per cell with 95% cluster-bootstrap intervals (2,000 resamples, resampling ansatz-encoding configurations with their seeds). Differences between cells with the same procedure. Spearman correlations for R3 over the four encoding means.

**Transformations** None.

**Inference criteria**
The thresholds stated under Hypotheses decide each hypothesis. Intervals are reported alongside but do not change the decision.

**Data exclusion** None.

**Missing data**
Runs missing after one restart are listed; cell means are computed over the remaining seeds and the count is reported.

**Exploratory analysis**
Diagnostic-outcome Spearman correlations on 4-vs-9 with cluster intervals, next to the 3-vs-5 values; success labels under the published and the full-loss criterion; per-scale breakdowns of R2.

---

## 7. Other

This registration answers reviewer requests M1, M2 and M6 of MLST-105986. Its outcomes will be reported in full in the revised manuscript whatever they are, including outcomes that contradict claims of the submitted version.
