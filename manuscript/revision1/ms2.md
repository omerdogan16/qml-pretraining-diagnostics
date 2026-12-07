# 5. Exploratory results at four and eight qubits

The four-qubit campaign comprises all 360 pre-specified cells (3 ansatz families × 4 encodings × 3 conditions × 10 seeds). The eight-qubit campaign comprises all 180 cells (5 seeds per cell) and uses the reduced training budget of 12 epochs on 240 training points; absolute accuracies are therefore not comparable between these two campaigns.

## 5.1 Four qubits

All 360 four-qubit runs succeeded under both pre-specified criteria. Because the outcome was constant, AUROC was undefined. Encoding, rather than ansatz or synthetic noise condition, explained most of the variation in validation accuracy (figure 1(a)): pooled over ansätze and conditions, re-uploading reached 0.870 ± 0.022, angle 0.851 ± 0.023, amplitude 0.831 ± 0.059 and basis 0.757 ± 0.050. Ansatz means differed by at most 0.005 (HEA 0.825, MPS 0.830, QCNN 0.827) and condition means by at most 0.002 (N0 0.8275, N1 0.8278, N2 0.8263); the layer-wise depolarizing model with readout error neither degraded these shallow circuits measurably nor left room for zero-noise extrapolation to help. ⟦R3|The best configurations exceed the tuned RBF-SVM baseline of 0.845 on the validation split, but that comparison selects the best of twelve configurations on the data used for selection; the protected test of Section 8.1 replaces it.⟧ ⟪R4|R4-m9, m12; R3⟫ The diagnostic-to-training cost ratio averaged 0.051 (range 0.028–0.069).

![Figure 1. Validation accuracy by encoding in the exploratory campaigns at (a) four and (b) eight qubits, all three execution conditions pooled, against the tuned RBF-SVM parity baseline on the same validation split (dashed). At eight qubits all failures are amplitude-encoded.](figs/fig1.png){width=100%}

## 5.2 Eight qubits and the identity confound

Of 180 eight-qubit runs, 140 succeeded and 40 failed (success rate 0.778). Every failure is amplitude-encoded ⟦R4|(figure 1(b); configuration-level values in Appendix B)⟧ ⟪R4|R4-m2⟫: amplitude encoding fails in 40 of 45 runs, while basis, angle and re-uploading succeed in all 135. ⟦R4|Within amplitude encoding, HEA and MPS fail in all 15 of their runs each, and all five successes belong to QCNN (5 of 15, 0.33).⟧ ⟪R4|R4-m1; R3⟫ Failure rates do not differ between conditions (0.23, 0.22, 0.22 for N0, N1, N2). Pooled encoding means are re-uploading 0.892, angle 0.852, basis 0.736 and amplitude 0.574, and amplitude-encoded runs sit at 0.51–0.68 against a majority baseline near 0.5. Under the published label, 28 of the 40 failures meet the early-loss-drop criterion but not the accuracy margin, 9 meet the accuracy margin but not the loss-drop criterion, and 3 fail both; ⟦R4|Section 6.4 shows that this split depends on mini-batch noise⟧ ⟪R4|R4-M5⟫.

Two diagnostics change materially between the scales. Gradient variance D1, averaged over the eight probe parameters, falls by a factor of about three for every family (HEA 2.51 × 10⁻² → 8.30 × 10⁻³; MPS 5.11 × 10⁻² → 1.44 × 10⁻²; QCNN 4.99 × 10⁻² → 1.58 × 10⁻²). ⟦R4|Section 5.3 shows that for HEA and MPS this fall is almost entirely dilution by parameters outside the light cone of the readout.⟧ ⟪R4|R4-M1; R3⟫ Within each scale, D1 does not separate the configurations that failed: its run-level correlation with accuracy at eight qubits is negative and modest (ρ = −0.30, −0.26, −0.26 for N0, N1, N2), ⟦R4|and at four qubits its configuration-level correlation is ρ = −0.62 [−0.91, 0.02] (Section 7.5), the sign inversion referred to in the submitted version⟧ ⟪R4|R4-m8⟫.

The normalized effective dimension D4 declines more steeply for amplitude encoding (0.295 at four qubits to 0.086 at eight) than for the other encodings (basis 0.375 → 0.262, angle 0.342 → 0.228, re-uploading 0.365 → 0.213), and at eight qubits it is the strongest run-level correlate of accuracy (ρ = +0.465, +0.496, +0.458; p ≤ 0.0002 in all three conditions), ⟦R4|whereas at four qubits its configuration-level correlation is null (ρ = −0.02 [−0.59, 0.55]; Section 7.5)⟧ ⟪R4|R4-m8⟫. ⟦R4|Two qualifications apply. The ratio divides by all $P$ parameters, including those with zero gradient, so it falls mechanically as $P$ grows (Section 5.3); and it was computed with 32 data points, inside the non-converged regime of the estimator (Section 6.2). Neither number can be read as a fraction of distinguishable parameters.⟧ ⟪R4|R4-M1; R3⟫

Leave-one-configuration-out validation yielded AUROC 0.992 (0.989, 0.980 and 0.980 for N0, N1 and N2). This value is confounded: D6 is essentially constant within an encoding, all 40 failures are amplitude-encoded, and ⟦R4|all five amplitude successes belong to QCNN⟧ ⟪R4|R4-m1⟫. A classifier can reach it by recognizing encoding and ansatz family. Holding out an entire encoding produced degenerate folds because failures occupied one encoding; within amplitude runs, an ansatz-only QCNN indicator achieved AUROC 0.875 and exceeded D4. The 540 exploratory runs represent only 24 distinct ansatz–encoding configurations across two scales, and resampling these configurations placed all diagnostic–outcome associations across zero.

## 5.3 The readout light cone ⟪R4|R4-M1, m16; R3⟫

⟦R4|Table 4 and figure 2 summarize the light-cone analysis; Appendix B gives the values for every configuration. For single-pass encodings (basis, angle, amplitude), the output of HEA depends on 19 parameters at all three register sizes, out of 32, 64 and 96, and on input features loaded on qubits 0–3. MPS depends on 33 of 48 parameters at four qubits and on 36 parameters and qubits 0–4 at eight and twelve qubits. Every QCNN parameter is live, because the pooling hierarchy routes information from the whole register to qubit 0. For data re-uploading, the three stacked blocks give twelve entangling layers, so the cone covers the whole register for all three ansätze, although a large share of parameters is still dead (for HEA, 135 of 192 parameters are live at eight qubits and 155 of 288 at twelve).⟧

Table: ⟦R4|Table 4. Light cone of the ⟨Z₀⟩ readout (3-vs-5 task, depth 4, five seeds). P: number of parameters; live: parameters with non-zero gradient. D1 values are means over the three single-pass encodings; ‖g₀‖ is the mean Euclidean norm of the initial gradient. RU: data re-uploading, given as live/P and D1 over live parameters; n: qubits; Cone: qubits inside the light cone. Twelve-qubit values use the mean-centred inputs of study T1.⟧

| Ansatz | n | P | Live | Cone | D1 probe | D1 live | ‖g₀‖ | RU live/P | RU D1 live |
|:------|---:|----:|----:|:-----|-------:|-------:|-----:|:--------|-------:|
| ⟦R4|HEA⟧ | ⟦R4|4⟧ | ⟦R4|32⟧ | ⟦R4|19⟧ | ⟦R4|0–3⟧ | ⟦R4|0.0270⟧ | ⟦R4|0.0372⟧ | ⟦R4|0.83⟧ | ⟦R4|83/96⟧ | ⟦R4|0.0269⟧ |
| ⟦R4|HEA⟧ | ⟦R4|8⟧ | ⟦R4|64⟧ | ⟦R4|19⟧ | ⟦R4|0–3⟧ | ⟦R4|0.0107⟧ | ⟦R4|0.0362⟧ | ⟦R4|0.82⟧ | ⟦R4|135/192⟧ | ⟦R4|0.0020⟧ |
| ⟦R4|HEA⟧ | ⟦R4|12⟧ | ⟦R4|96⟧ | ⟦R4|19⟧ | ⟦R4|0–3⟧ | ⟦R4|0.0087⟧ | ⟦R4|0.0379⟧ | ⟦R4|0.84⟧ | ⟦R4|155/288⟧ | ⟦R4|0.0012⟧ |
| ⟦R4|MPS⟧ | ⟦R4|4⟧ | ⟦R4|48⟧ | ⟦R4|33⟧ | ⟦R4|0–3⟧ | ⟦R4|0.0564⟧ | ⟦R4|0.0913⟧ | ⟦R4|1.70⟧ | ⟦R4|129/144⟧ | ⟦R4|0.0275⟧ |
| ⟦R4|MPS⟧ | ⟦R4|8⟧ | ⟦R4|112⟧ | ⟦R4|36⟧ | ⟦R4|0–4⟧ | ⟦R4|0.0184⟧ | ⟦R4|0.0790⟧ | ⟦R4|1.65⟧ | ⟦R4|245/336⟧ | ⟦R4|0.0041⟧ |
| ⟦R4|MPS⟧ | ⟦R4|12⟧ | ⟦R4|176⟧ | ⟦R4|36⟧ | ⟦R4|0–4⟧ | ⟦R4|0.0172⟧ | ⟦R4|0.0798⟧ | ⟦R4|1.66⟧ | ⟦R4|297/528⟧ | ⟦R4|0.0040⟧ |
| ⟦R4|QCNN⟧ | ⟦R4|4⟧ | ⟦R4|18⟧ | ⟦R4|18⟧ | ⟦R4|all⟧ | ⟦R4|0.0603⟧ | ⟦R4|0.0603⟧ | ⟦R4|1.02⟧ | ⟦R4|54/54⟧ | ⟦R4|0.0248⟧ |
| ⟦R4|QCNN⟧ | ⟦R4|8⟧ | ⟦R4|42⟧ | ⟦R4|42⟧ | ⟦R4|all⟧ | ⟦R4|0.0202⟧ | ⟦R4|0.0198⟧ | ⟦R4|0.89⟧ | ⟦R4|126/126⟧ | ⟦R4|0.0036⟧ |
| ⟦R4|QCNN⟧ | ⟦R4|12⟧ | ⟦R4|66⟧ | ⟦R4|66⟧ | ⟦R4|all⟧ | ⟦R4|0.0101⟧ | ⟦R4|0.0085⟧ | ⟦R4|0.72⟧ | ⟦R4|198/198⟧ | ⟦R4|0.0010⟧ |

![⟦R4|Figure 2. Light cone of the ⟨Z₀⟩ readout. (a) Fraction of parameters with non-zero gradient for single-pass encodings. (b) D1 over live parameters (solid) and over the eight probe parameters used in the campaigns (dashed), averaged over the single-pass encodings. (c) D1 over live parameters for data re-uploading, whose light cone covers the whole register. Values in Table 4.⟧](figs/fig_lightcone.png){width=100%}

⟦R4|The variance over live HEA parameters is about 0.037 at all three register sizes, and over live MPS parameters between 0.08 and 0.09 at all three. The threefold fall of the probe-based D1 for these two families therefore measures how often the eight probe parameters land outside the cone, not a change of the landscape. The initial gradient norm of HEA and MPS is also constant with register size (about 0.83 and 1.7). A genuine decline appears only where the cone covers the register: for QCNN, D1 falls from 0.060 to 0.020 and 0.0085, and for data re-uploading it falls by more than an order of magnitude between four and eight qubits for all three ansätze (HEA 0.027 → 0.0020 → 0.0012), with initial gradient norms falling from 1.50 to 0.43 for HEA. At twelve qubits D1 over live parameters therefore ranges from 0.001 (re-uploading) to 0.08 (single-pass MPS).⟧ ⟪R4|R4-M1, m16⟫

⟦R4|The same correction changes the reading of D4. Divided by live rather than all parameters, the effective-dimension ratio of HEA with basis or angle encoding does not fall with scale (basis 0.55 → 0.61 → 0.75; angle 0.53 → 0.63 → 1.09), whereas for amplitude encoding it still falls between four and eight qubits (HEA 0.51 → 0.24; MPS 0.31 → 0.15; QCNN 0.36 → 0.14). The amplitude-specific decline of Section 5.2 therefore survives the correction at eight qubits, while the decline of the other encodings does not. Twelve-qubit D4 values were computed with a larger data sample and are compared only within that scale.⟧ ⟪R4|R4-M1, M4⟫

⟦R4|One explanation for the amplitude failures follows from the light cone: HEA and MPS read a four- or five-qubit marginal of a state whose information is spread over all $2^{n_q}$ amplitudes, while QCNN, the only family that survives, reads the whole register. Section 7.3 tests this explanation with a global readout and does not support it.⟧ ⟪R4|R4-M1⟫

# 6. Preregistered confirmatory controls at eight qubits

The exploratory campaigns left five explanations for the eight-qubit amplitude failures entangled: the preprocessing pipeline, the reduced training budget, the learning rate, the unequal allocation of features and parameters across encodings, and a possible sampling artefact in the effective-dimension estimator. We designed a confirmatory study that varies each factor separately, preregistered it with numerical predictions and falsification thresholds at https://osf.io/ncrx6 before any of its data were generated, and executed all 585 planned runs on TÜBİTAK ULAKBİM (TRUBA) resources. Table 3 states each outcome against the threshold fixed in advance. Outcomes between the support and falsification thresholds are reported as inconclusive.

## 6.1 Preprocessing, budget, learning-rate and resource controls (H1–H4)

Replacing min-max scaling with mean-centring, holding everything else fixed, raises the success rate of eight-qubit amplitude-encoded models from 0.122 to 0.467 (figure 3), which falls between the preregistered thresholds; H1 is inconclusive. Under min-max scaling, HEA and MPS fail in every one of their 60 runs and only QCNN succeeds at all (0.37); under mean-centring, QCNN succeeds in every run (1.00) while HEA reaches 0.13 and MPS 0.27. Cluster-robust intervals over configurations are wide (min-max [0.000, 0.367]; mean-centred [0.133, 1.000]), as expected when only three configurations are resampled, and noise condition is again irrelevant (N0/N1/N2: 0.50/0.47/0.43 under centring).

⟦R2|The geometry measurements that motivated H1 show what this result means. In a training-free analysis at 256 features on 120 class-balanced samples, the min-max pipeline produces an amplitude kernel with mean off-diagonal fidelity 0.898 and an entropy-based effective rank of 2.2 out of 120, whereas mean-centring gives 0.043 and 94.6.⟧ ⟪R4|R4-m10⟫ ⟦R2|All min-max feature vectors lie in the positive orthant, so after L2 normalization they point in nearly the same direction; centring removes the common component and the states become distinguishable. Restoring a non-collapsed geometry was not enough for two of the three ansatz families to learn from it. A kernel descriptor such as D5 measures exactly the property that centring repaired, so this result limits what any encoding-geometry descriptor can say on its own: whether the repaired geometry is used depends on the ansatz that reads it. Section 7.3 shows that the dependence is not explained by the readout light cone alone.⟧ ⟪R2|R2-4⟫ Across accuracy margins {0.02, 0.05, 0.10, 0.15} crossed with loss-drop thresholds {0.05, 0.10, 0.20, 0.30}, the centred-minus-min-max difference in success rate stays positive in all sixteen combinations (+0.08 to +0.38).

Re-running the failing eight-qubit amplitude cells at the full four-qubit budget (30 epochs on 400 training points, ten seeds) raises the success rate from 0.122 to 0.133, an increase of 0.011 against a falsification threshold of 0.10; H2 is falsified (cluster-robust interval [0.000, 0.300]). The failures are not an artefact of the shortened schedule. In the reverse control, training four-qubit configurations at the reduced budget produced three failures in 180 runs (0.017), all amplitude-encoded, which formally supports H2b. ⟦R4|The registered threshold (any non-zero failure rate) is too coarse to carry this conclusion. On validation accuracy, the reduced budget changes the four-qubit mean by −0.010 (cluster interval [−0.021, 0.000]; amplitude −0.004 [−0.019, 0.018], angle −0.011, basis −0.017 [−0.062, 0.008], re-uploading −0.007). Budget therefore has a negligible effect at four qubits, and the three failures are threshold crossings by runs that were already near the margin.⟧ ⟪R4|R4-M7⟫

Sweeping the learning rate over {0.005, 0.01, 0.05, 0.1, 0.3} for eight-qubit amplitude-encoded models yields success rates of 0.00, 0.00, 0.07, 0.13 and 0.00. The best value, 0.133 at lr = 0.1, does not reach the falsification threshold of 0.20; H3 is falsified for the tested range, and other optimizer settings are not ruled out.

When all four encodings are compared at equal feature count, equal parameter count and equal circuit depth (study S4, depth 2), the range of mean validation accuracy across encodings falls from 0.318 to 0.231, a reduction of 27.4%; H4 is inconclusive. Under matching the order is re-uploading 0.870, angle 0.758, basis 0.694, amplitude 0.639, with success rates 1.00, 1.00, 0.93 and 0.33. ⟦R4|Amplitude remains the weakest encoding, and failures now occur in two encodings (basis 0.07, amplitude 0.67).⟧ ⟪R4|R4-m5⟫

![Figure 3. Training-loss curves (mini-batch loss) of eight-qubit amplitude-encoded runs in study S1 under (a) min-max scaling and (b) mean-centring, coloured by the published success label.](figs/fig3_ab.png){width=100%}

## 6.2 Estimator validity (H5)

Recomputing the effective dimension at sample sizes {16, 32, 64, 128, 256, 512, 1024} shows that the value at n = 1024 exceeds the value at n = 32 by a median factor of 1.235 across ⟦R4|the twelve eight-qubit configurations (1.119 across the twelve four-qubit configurations), above the preregistered threshold of 1.20; H5 is supported. Seven of twelve eight-qubit configurations and three of twelve four-qubit configurations fail the convergence criterion, ten of twenty-four in all. In 19 of the 36 eight-qubit measurements at n ≤ 64 (twelve configurations × three sample sizes), and likewise in 19 of 36 at four qubits, the estimated Fisher-matrix rank equals the sample size⟧ ⟪R4|R4-m4⟫, so the estimator is bounded by its sampling budget rather than by the model. The exploratory D4 values are lower-bound, budget-dependent estimates.

## 6.3 Cross-encoding prediction (H6) ⟪R4|R4-M3; R3⟫

⟦R4|H6 was tested by leave-one-encoding-out validation on the multi-encoding runs of the confirmatory study. This pool is not an eight-qubit pool. It consists of the 180 four-qubit reverse-budget runs of S2b (success rate 0.983, three failures) and the 60 eight-qubit matched-resource runs of S4 (success rate 0.817), 240 runs with a base success rate of 0.942. Table 5 gives the battery's AUROC together with the baselines and the decomposition requested in review.⟧

Table: ⟦R4|Table 5. Leave-one-encoding-out AUROC on the two registered pools. The feature-free predictor outputs the success rate of the training folds; the permutation null shuffles labels within each held-out fold (1,000 permutations). Per-fold values are undefined where the held-out encoding has no failures.⟧

| Quantity | H6 pool: S2b (4 q) + S4 (8 q), 240 runs | H10 pool: S2b + S4 + T1/T3/T4 (12 q), 375 runs |
|:---|:---|:---|
| ⟦R4|Base success rate⟧ | ⟦R4|0.942⟧ | ⟦R4|0.709⟧ |
| ⟦R4|Six-diagnostic battery⟧ | ⟦R4|0.467⟧ | ⟦R4|0.573 (cluster CI 0.443–0.677)⟧ |
| ⟦R4|Encoding identity⟧ | ⟦R4|0.121⟧ | ⟦R4|0.244⟧ |
| ⟦R4|Feature-free fold rate⟧ | ⟦R4|0.121⟧ | ⟦R4|0.244⟧ |
| ⟦R4|Ansatz identity⟧ | ⟦R4|0.235⟧ | ⟦R4|0.376⟧ |
| ⟦R4|Register size only⟧ | ⟦R4|0.220⟧ | ⟦R4|0.867⟧ |
| ⟦R4|Battery + register size⟧ | ⟦R4|0.476⟧ | ⟦R4|0.705⟧ |
| ⟦R4|Battery, per held-out encoding⟧ | ⟦R4|amplitude 0.794, basis 0.814, angle and re-uploading undefined⟧ | ⟦R4|amplitude 0.628, angle 0.546, basis 0.712, re-uploading 0.501⟧ |
| ⟦R4|Battery, per register size⟧ | ⟦R4|4 q 0.034, 8 q 0.460⟧ | ⟦R4|4 q 0.661, 8 q 0.028, 12 q 0.340⟧ |
| ⟦R4|Permutation null, mean [2.5%, 97.5%]⟧ | ⟦R4|0.159 [0.084, 0.285], p = 0.001⟧ | ⟦R4|0.432 [0.305, 0.594], p = 0.047⟧ |

⟦R4|The feature-free predictor reproduces the encoding-identity baseline exactly in both pools. Below-chance identity baselines are therefore a property of pooling predictions across folds whose base rates differ, not evidence that identity "anti-predicts" success, and the registered comparison of the battery against them is not interpretable. The permutation null has the same bias (mean 0.159), and the battery lies above it (p = 0.001). The per-fold values show where that margin comes from: within the amplitude and basis folds the battery ranks runs with AUROC 0.79–0.81, and in both folds success coincides largely with ansatz family (QCNN for amplitude). Within the four-qubit part of the pool the battery ranks the three failures almost last (0.034). We therefore do not count H6 as support for a transferable diagnostic signal, and we no longer describe the value 0.467 as an eight-qubit result.⟧

## 6.4 Failure decomposition and the loss-drop criterion ⟪R4|R4-M5, m11; R2-1⟫

⟦R4|Table 6 repeats the decomposition of failures with the published mini-batch rule and with a noise-robust rule in which the mini-batch loss curve is first smoothed with a moving average over one epoch. With the published rule, 247 of the 328 eight-qubit failures (all 585 runs) are "accuracy-only": the loss-drop condition is met and the accuracy margin is missed. With the smoothed rule only 50 are, and 241 fail both conditions. Of the 247 runs labelled accuracy-only by the published rule, 127 show a smoothed decrease of less than 5% from the start to the end of training. The statement in the submitted version that optimization at eight qubits "proceeds but does not generalise" rested on mini-batch noise and is withdrawn. At twelve qubits the published rule gives 73 accuracy-only failures among 95 and the smoothed rule 22 among 109; 26 of the 73 show a smoothed decrease below 5%. The audit reruns of Section 8.3, which record the full-training-set loss, find 24 of 25 twelve-qubit failures meeting the published loss criterion; both figures are reported because they come from different runs and different rules.⟧

Table: ⟦R4|Table 6. Success and failure counts under the published mini-batch rule and under a smoothed rule (moving average over one epoch of mini-batch losses, otherwise identical thresholds). "Accuracy only": loss criterion met, accuracy margin missed; "loss only": the reverse.⟧

| Qubits (runs) | Rule | Success | Accuracy only | Loss only | Both |
|:---|:---|---:|---:|---:|---:|
| ⟦R4|4 (540)⟧ | ⟦R4|published⟧ | ⟦R4|537⟧ | ⟦R4|0⟧ | ⟦R4|3⟧ | ⟦R4|0⟧ |
| ⟦R4|4 (540)⟧ | ⟦R4|smoothed⟧ | ⟦R4|531⟧ | ⟦R4|0⟧ | ⟦R4|9⟧ | ⟦R4|0⟧ |
| ⟦R4|8 (585)⟧ | ⟦R4|published⟧ | ⟦R4|257⟧ | ⟦R4|247⟧ | ⟦R4|37⟧ | ⟦R4|44⟧ |
| ⟦R4|8 (585)⟧ | ⟦R4|smoothed⟧ | ⟦R4|201⟧ | ⟦R4|50⟧ | ⟦R4|93⟧ | ⟦R4|241⟧ |
| ⟦R4|12 (135)⟧ | ⟦R4|published⟧ | ⟦R4|40⟧ | ⟦R4|73⟧ | ⟦R4|0⟧ | ⟦R4|22⟧ |
| ⟦R4|12 (135)⟧ | ⟦R4|smoothed⟧ | ⟦R4|26⟧ | ⟦R4|22⟧ | ⟦R4|14⟧ | ⟦R4|73⟧ |

⟦R2|The binary decomposition still mixes the three outcomes of Section 3.4, because neither rule looks at training accuracy. The revision runs record the full-training-set loss and training accuracy, so their 121 failures can be classified directly. Two regimes appear, and they are separated by encoding. Amplitude-encoded failures are optimization failures or limited fitting: at eight qubits with min-max inputs, 13 of 21 are optimization failures and 7 limited fitting; at twelve qubits with centred inputs, 8 and 9 of 18. Failures of angle and re-uploading encodings with unscaled mean-centred inputs are generalization failures: 28 of 30 at eight qubits and 42 of 49 at twelve, with training accuracies of 0.62–0.88 against validation accuracies near 0.50. Barren-plateau arguments and the landscape diagnostics D1–D4 speak to the first regime. The second regime is explained by the input scaling, as Section 7.2 shows.⟧ ⟪R2|R2-1⟫

## 6.5 Cost accounting

Across the 585 confirmatory runs, the realized diagnostic-to-training ratio averaged 0.191 (range 0.028–0.286), far above the five-percent design target. Restoring the target at larger registers would require scaling the D4 sampling budget with parameter count, a change that Section 6.2 shows would also be needed for the estimator to converge.

# 7. Twelve qubits and the revision controls

## 7.1 Feasibility measurement and registered deviation

Before generating twelve-qubit data we measured what such simulations cost (Table 7). Noiseless cells are inexpensive: a full diagnostic evaluation takes 0.6 s at 130 MB, and a short training run 6.6 s at 181 MB. A single forward pass under condition N1 takes 172 s at 693 MB, and a deliberately minimal noisy training run (one epoch, eight training points, batch size four) takes 2.5 hours and peaks at 94.7 GB. A production N1 cell (12 epochs, 240 points) is roughly ninety times that workload, and at 94.7 GB only one such cell fits on a 192 GB node; the planned 36-cell noisy sub-study would have required on the order of a year of dedicated node time. We therefore invoked the deviation clause registered for this contingency and dropped sub-study T2, evaluating H7 and H10 on noiseless data alone. The four- and eight-qubit campaigns found no difference between noise conditions, so the cost of this deviation to the conclusions is small. The remaining 135 cells (T1, T3 and T4) were completed in full.

Table: Table 7. Measured cost of twelve-qubit cells (single cell, peak resident memory).

| Scenario | Wall time | Peak memory |
|:---|---:|---:|
| N0, full diagnostic battery | 0.6 s | 130 MB |
| N0, short training run | 6.6 s | 181 MB |
| N1, single forward pass | 172 s | 693 MB |
| N1, minimal training run (1 epoch, 8 points) | 9,070 s | 94,744 MB |

At twelve qubits the realized diagnostic-to-training cost ratio averaged 3.129 (range 1.835–4.887): the battery cost more than training under the hardware-equivalent ledger, driven by the larger D4 sampling budget adopted after the convergence study.

## 7.2 Encoding ranking and preprocessing (H7, H-R1) ⟪R4|R4-M2; R2-2; R3⟫

Under condition N0 with mean-centred inputs, twelve-qubit failure rates were 1.00 for re-uploading, 0.93 for angle, 0.67 for amplitude and 0.07 for basis encoding (15 runs each). The maximum non-amplitude failure rate exceeded the registered support threshold of 0.20, so H7 was formally supported, and the ranking of the encodings appeared to invert relative to eight qubits. ⟦R4|The twelve-qubit extension, however, used mean-centred inputs for every encoding, whereas the four- and eight-qubit campaigns used min-max inputs. Mean-centring applies no rescaling (Section 4.2), so angle and re-uploading gates receive raw PCA scores. The resulting encoding kernels are close to the identity: for angle encoding at twelve qubits the mean off-diagonal kernel entry is 2.2 × 10⁻⁴, close to the Haar value 1/4096 = 2.4 × 10⁻⁴, and the centred kernel-target alignment is 0.100, the value $1/\sqrt{n-1}$ expected for an identity kernel on $n = 100$ samples. With min-max inputs the same quantities are 0.239 and 0.261.⟧

⟦R4|The preregistered revision study R1 crossed preprocessing with register size for basis, angle and re-uploading encodings: twelve qubits with min-max inputs and eight qubits with mean-centred inputs, 90 new runs, compared with the published cells of the opposite combination. Table 8 and figure 4 give the result. With min-max inputs, angle and re-uploading encodings reach a mean validation accuracy of 0.877 [0.851, 0.899] at twelve qubits, and all 45 twelve-qubit min-max runs succeed. With mean-centred inputs they fall to 0.512 [0.502, 0.523] at eight qubits, and all 30 such runs fail. H-R1a, the preprocessing explanation, is supported and H-R1b, the register-size explanation, is not. The training accuracies of the failed runs (0.63–0.66 for angle and 0.80–0.84 for re-uploading at eight qubits, against validation accuracies of 0.49–0.53) show memorization of a near-identity kernel. Basis encoding is almost unaffected by the choice of preprocessing because it thresholds its inputs.⟧

Table: ⟦R4|Table 8. Mean validation accuracy (failure rate) by encoding, register size and preprocessing, 3-vs-5 task, condition N0, depth 4, 240 training samples and 12 epochs in every cell; 15 runs per cell (three ansätze × five seeds) unless noted. Four-qubit values are from the reverse-budget study S2b, which matches the training budget of the larger registers.⟧

| Encoding | 4 q, min-max | 8 q, min-max | 8 q, centred | 12 q, min-max | 12 q, centred |
|:---|:---|:---|:---|:---|:---|
| ⟦R4|basis⟧ | ⟦R4|0.732 (0.00)⟧ | ⟦R4|0.740 (0.00)⟧ | ⟦R4|0.725 (0.00)⟧ | ⟦R4|0.727 (0.00)⟧ | ⟦R4|0.717 (0.07)⟧ |
| ⟦R4|angle⟧ | ⟦R4|0.841 (0.00)⟧ | ⟦R4|0.851 (0.00)⟧ | ⟦R4|0.511 (1.00)⟧ | ⟦R4|0.856 (0.00)⟧ | ⟦R4|0.509 (0.93)⟧ |
| ⟦R4|amplitude⟧ | ⟦R4|0.828 (0.07)⟧ | ⟦R4|0.575 (0.93)⟧ | ⟦R4|0.600 (0.50)ᵃ⟧ | ⟦R4|0.526 (1.00)ᵇ⟧ | ⟦R4|0.596 (0.67)⟧ |
| ⟦R4|re-uploading⟧ | ⟦R4|0.863 (0.00)⟧ | ⟦R4|0.895 (0.00)⟧ | ⟦R4|0.514 (1.00)⟧ | ⟦R4|0.898 (0.00)⟧ | ⟦R4|0.494 (1.00)⟧ |

⟦R4|ᵃ Study S1, N0, ten seeds per ansatz (30 runs). ᵇ Study T4, min-max arm. Values in the centred columns for angle and re-uploading, and in the 12-qubit min-max column for basis, angle and re-uploading, come from the revision study R1.⟧

![⟦R4|Figure 4. Revision study R1: validation accuracy of (a) angle, (b) re-uploading and (c) basis encodings at eight and twelve qubits with min-max (blue) and mean-centred (orange) inputs. Markers are configuration means over five seeds (circle HEA, square MPS, triangle QCNN); lines join the means over ansätze. The dotted line marks the success threshold of 0.55 over a balanced majority baseline.⟧](figs/fig_preprocessing.png){width=100%}

⟦R2|With bounded inputs, the twelve-qubit ranking is re-uploading 0.898, angle 0.856, basis 0.727, amplitude 0.526, the same order as at eight qubits (0.895, 0.851, 0.740, 0.575). We therefore withdraw the claim of a scale-dependent encoding reversal and the resource-scaling interpretation offered for it in the submitted version. What remains associated with register size, under protocols that are otherwise matched, is the amplitude failure: amplitude encoding succeeds at four qubits and fails for HEA and MPS at eight and twelve. That association is still not a clean scale effect, because the number of amplitude features grows with the register (16, 256 and 784) together with the qubit count.⟧ ⟪R2|R2-2; R4-M2⟫

## 7.3 Global readout (H-R2) ⟪R4|R4-M1⟫

⟦R4|Study R2 repeated the HEA and MPS runs with the global readout $\bar{Z} = \frac{1}{n_q}\sum_k Z_k$ for all four encodings at eight qubits (min-max inputs, 256 amplitude features) and twelve qubits (centred inputs, 784 amplitude features), 80 runs in all; QCNN was excluded because it pools onto qubit 0 by construction. With this readout, 56 of 64 HEA parameters are live at eight qubits and 84 of 96 at twelve, and every MPS parameter is live. At eight qubits, HEA and MPS amplitude runs still fail in 9 of 10 cases (mean accuracy 0.568 [0.544, 0.591], against 0.525 and 10 of 10 failures with ⟨Z₀⟩), so H-R2a is supported: the eight-qubit amplitude failure is not caused by the light cone. Basis, angle and re-uploading accuracies are within 0.03 of their ⟨Z₀⟩ values (0.739, 0.849 and 0.886, against 0.715, 0.846 and 0.903). At twelve qubits with centred inputs, the global readout raises amplitude accuracy slightly (0.632, with 2 of 10 successes, against 0.524 and none), and angle and re-uploading still fail in every run.⟧

⟦R4|The global readout also lowers gradient variance by one to two orders of magnitude, to about 6 × 10⁻⁴ over live HEA parameters at eight qubits and 2 × 10⁻⁴ at twelve (MPS 2.6–3.0 × 10⁻³ and 0.7–1.1 × 10⁻³), with initial gradient norms of 0.18 and 0.12 for HEA. Basis, angle and re-uploading models train equally well at these smaller variances. Within the range covered here, the magnitude of D1 does not track whether a configuration trains.⟧ ⟪R4|R4-M1; R2-1⟫

## 7.4 Second task (H-R3) ⟪R4|R4-M6; R3⟫

⟦R4|Study R3 ran the 4-vs-9 task for all twelve configurations at the three register sizes (180 runs), with the same budgets and preprocessing as the corresponding 3-vs-5 cells (min-max at four and eight qubits, centred at twelve). The encoding means on 4-vs-9 are basis 0.625, angle 0.706, amplitude 0.800 and re-uploading 0.679 at four qubits; 0.645, 0.759, 0.532 and 0.818 at eight; and 0.672, 0.510, 0.554 and 0.499 at twelve. The Spearman correlation of the encoding ranks with 3-vs-5 is 1.0 at eight and twelve qubits and 0.2 at four, where amplitude rather than re-uploading is the best encoding on 4-vs-9, so H-R3a holds at two of three scales. H-R3b holds: at twelve qubits with centred inputs basis encoding is best and re-uploading worst on both tasks, as expected if the twelve-qubit pattern is produced by the input scaling rather than by the task.⟧

⟦R4|The exploratory part of R3 (H-R3c) asks whether the diagnostics relate to accuracy in the same way on both tasks. Table 9 compares the within-scale configuration-level correlations. Most change sign or magnitude between tasks: D5 goes from −0.23 to +0.97 at four qubits and from +0.75 to +0.05 at twelve; D4 at twelve qubits goes from −0.43 to +0.65; D3 at twelve from +0.10 to −0.53. Only D6 at eight qubits is negative on both tasks (−0.74 and −0.53), and on 4-vs-9 its interval includes zero. None of the six diagnostics has a within-scale association that replicates across the two tasks at all three register sizes.⟧

Table: ⟦R4|Table 9. Within-scale Spearman correlation between each diagnostic and configuration-mean validation accuracy on the two tasks (12 configurations per cell; 95% intervals from 2,000 configuration-bootstrap resamples). Same pools as Table 8 (four-qubit 3-vs-5 values from S2b).⟧

| Diagnostic | 4 q, 3-vs-5 | 4 q, 4-vs-9 | 8 q, 3-vs-5 | 8 q, 4-vs-9 | 12 q, 3-vs-5 | 12 q, 4-vs-9 |
|:---|:---|:---|:---|:---|:---|:---|
| ⟦R4|D1⟧ | ⟦R4|−0.62 [−0.92, 0.01]⟧ | ⟦R4|−0.02 [−0.56, 0.55]⟧ | ⟦R4|−0.31 [−0.82, 0.50]⟧ | ⟦R4|−0.12 [−0.70, 0.55]⟧ | ⟦R4|+0.33 [−0.35, 0.78]⟧ | ⟦R4|+0.24 [−0.37, 0.66]⟧ |
| ⟦R4|D2⟧ | ⟦R4|−0.12 [−0.72, 0.53]⟧ | ⟦R4|+0.07 [−0.64, 0.68]⟧ | ⟦R4|+0.12 [−0.54, 0.68]⟧ | ⟦R4|+0.36 [−0.29, 0.84]⟧ | ⟦R4|−0.10 [−0.77, 0.50]⟧ | ⟦R4|+0.53 [−0.04, 0.86]⟧ |
| ⟦R4|D3⟧ | ⟦R4|+0.19 [−0.45, 0.77]⟧ | ⟦R4|−0.06 [−0.62, 0.54]⟧ | ⟦R4|−0.12 [−0.68, 0.55]⟧ | ⟦R4|−0.36 [−0.84, 0.30]⟧ | ⟦R4|+0.10 [−0.54, 0.77]⟧ | ⟦R4|−0.53 [−0.85, 0.04]⟧ |
| ⟦R4|D4⟧ | ⟦R4|−0.02 [−0.57, 0.53]⟧ | ⟦R4|−0.30 [−0.79, 0.34]⟧ | ⟦R4|+0.47 [−0.27, 0.90]⟧ | ⟦R4|+0.69 [0.09, 0.97]⟧ | ⟦R4|−0.43 [−0.87, 0.24]⟧ | ⟦R4|+0.65 [0.02, 0.92]⟧ |
| ⟦R4|D5⟧ | ⟦R4|−0.23 [−0.75, 0.84]⟧ | ⟦R4|+0.97 [0.91, 0.99]⟧ | ⟦R4|+0.04 [−0.61, 0.63]⟧ | ⟦R4|+0.07 [−0.54, 0.63]⟧ | ⟦R4|+0.75 [0.27, 0.93]⟧ | ⟦R4|+0.05 [−0.63, 0.79]⟧ |
| ⟦R4|D6⟧ | ⟦R4|+0.06 [−0.65, 0.68]⟧ | ⟦R4|+0.84 [0.42, 0.98]⟧ | ⟦R4|−0.74 [−0.94, −0.21]⟧ | ⟦R4|−0.53 [−0.90, 0.22]⟧ | ⟦R4|+0.01 [−0.61, 0.68]⟧ | ⟦R4|−0.41 [−0.90, 0.31]⟧ |

## 7.5 Pooled diagnostic associations (H8) ⟪R4|R4-M4; R2-3; R3⟫

⟦R4|H8 asked whether diagnostic–accuracy associations become detectable when the three register sizes are pooled. The correlations in Table 5 of the submitted version could not be regenerated from the released cards, and the pool behind them was not specified. We replace them with values computed by the released script on an explicitly defined pool: the 36 ansatz–encoding–scale configurations trained with the same budget (S2b at four qubits, the exploratory N0 runs at eight, T1 at twelve; 3-vs-5, depth 4, 240 training samples, 12 epochs). Table 10 reports the within-scale correlations, the pooled correlation, and a scale-stratified correlation computed on ranks within each scale.⟧

Table: ⟦R4|Table 10. Configuration-level Spearman correlations with validation accuracy on the matched-budget pool (36 configurations; 95% intervals from configuration bootstrap). D2fp is the frame-potential ratio, an expressibility measure that does not saturate at twelve qubits (Appendix A).⟧

| Diagnostic | 4 q | 8 q | 12 q | Pooled | Scale-stratified |
|:---|:---|:---|:---|:---|:---|
| ⟦R4|D1⟧ | ⟦R4|−0.62 [−0.91, 0.02]⟧ | ⟦R4|−0.31 [−0.84, 0.50]⟧ | ⟦R4|+0.33 [−0.36, 0.79]⟧ | ⟦R4|+0.37 [−0.03, 0.71]⟧ | ⟦R4|−0.20 [−0.54, 0.17]⟧ |
| ⟦R4|D2⟧ | ⟦R4|−0.12 [−0.73, 0.55]⟧ | ⟦R4|+0.12 [−0.51, 0.67]⟧ | ⟦R4|−0.10 [−0.76, 0.56]⟧ | ⟦R4|+0.52 [0.26, 0.72]⟧ | ⟦R4|−0.03 [−0.36, 0.30]⟧ |
| ⟦R4|D2fp⟧ | ⟦R4|−0.12 [−0.71, 0.54]⟧ | ⟦R4|+0.12 [−0.52, 0.67]⟧ | ⟦R4|−0.10 [−0.76, 0.54]⟧ | ⟦R4|−0.29 [−0.59, 0.07]⟧ | ⟦R4|−0.03 [−0.36, 0.32]⟧ |
| ⟦R4|D3⟧ | ⟦R4|+0.19 [−0.47, 0.76]⟧ | ⟦R4|−0.12 [−0.67, 0.53]⟧ | ⟦R4|+0.10 [−0.54, 0.78]⟧ | ⟦R4|−0.32 [−0.59, 0.00]⟧ | ⟦R4|+0.06 [−0.28, 0.38]⟧ |
| ⟦R4|D4⟧ | ⟦R4|−0.02 [−0.59, 0.55]⟧ | ⟦R4|+0.47 [−0.22, 0.91]⟧ | ⟦R4|−0.43 [−0.87, 0.26]⟧ | ⟦R4|not pooledᵃ⟧ | ⟦R4|+0.01 [−0.32, 0.35]⟧ |
| ⟦R4|D5⟧ | ⟦R4|−0.23 [−0.75, 0.83]⟧ | ⟦R4|+0.04 [−0.56, 0.63]⟧ | ⟦R4|+0.75 [0.24, 0.93]⟧ | ⟦R4|+0.31 [−0.05, 0.67]⟧ | ⟦R4|+0.19 [−0.13, 0.51]⟧ |
| ⟦R4|D6⟧ | ⟦R4|+0.06 [−0.72, 0.70]⟧ | ⟦R4|−0.74 [−0.95, −0.18]⟧ | ⟦R4|+0.01 [−0.60, 0.67]⟧ | ⟦R4|−0.28 [−0.58, 0.08]⟧ | ⟦R4|−0.25 [−0.58, 0.13]⟧ |

⟦R4|ᵃ D4 was computed with different data-sample sizes at the three register sizes; its pooled value (+0.06 [−0.31, 0.43]) is not interpreted. The 3-vs-5 point estimates equal those of Table 9; the intervals differ slightly because the two analyses use different bootstrap seeds.⟧

⟦R4|Only D2 has a pooled interval that excludes zero, so H8 is formally met, but none of the scale-stratified intervals excludes zero, and D2 is saturated where accuracy is lowest. With 75 histogram bins and a Hilbert-space dimension of 4096, every sampled fidelity and almost all Haar mass fall in the first bin, so the KL estimate is exactly zero in every twelve-qubit HEA run and in 80% of MPS and QCNN runs. The frame-potential ratio, which remains informative (HEA 1.22, MPS 4.08, QCNN 10.73 at twelve qubits, where 1 is the Haar value), has a pooled correlation of the opposite sign (−0.29). D1 changes sign between the within-scale and pooled analyses. The pooled associations of the submitted version, and the interpretation that structured, less entangling circuits do better as the register grows, reflected differences between scales, together with saturation of D2.⟧ ⟪R4|R4-M4⟫

⟦R2|As a sensitivity check that respects the grouping of D2 and D3 (both depend on the ansatz only, so the four encodings of one ansatz at one scale share a value), we removed scale-specific means from each diagnostic and from accuracy and resampled the nine ansatz–scale clusters (2,000 resamples). The demeaned correlation is r = 0.14 [0.04, 0.23] for D2 (standardized slope with register size as a categorical covariate 0.13), r = 0.18 [0.06, 0.24] for D2fp and r = −0.21 [−0.26, −0.06] for D3 (slope −0.16). The directions agree with the idea that more structured, less entangling ansätze do slightly better within a scale, but the associations explain 2–4% of the within-scale variance of configuration accuracy, and the within-scale rank correlations in Table 10 change sign across scales. With nine clusters this is a sensitivity analysis, not an inferential test; it does not support D2 or D3 as selection criteria.⟧ ⟪R2|R2-3⟫

## 7.6 Amplitude input dimension (H9) ⟪R4|R4-M7, m3⟫

Sweeping the number of PCA components supplied to amplitude encoding at twelve qubits gives success rates of 0.33 at 256, 512 and 784 components, a difference of zero against a support threshold of 0.20, so H9 is falsified. ⟦R4|In these runs success coincides exactly with ansatz family: all QCNN seeds succeed and all HEA and MPS seeds fail in every arm, so the binary outcome cannot respond to input dimension. On validation accuracy, HEA reaches 0.530, 0.530 and 0.530, MPS 0.516, 0.518 and 0.518, and QCNN 0.733, 0.740 and 0.739 at 256, 512 and 784 components; the largest change between 256 and 784 components is 0.006 (QCNN). Input dimension has no detectable effect on accuracy in this range, while the ansatz family changes accuracy by about 0.2.⟧

## 7.7 Cross-encoding prediction across three register sizes (H10) ⟪R4|R4-M3, m14; R3⟫

⟦R4|On the 375-run pool (the H6 pool plus 135 twelve-qubit runs from T1, T3 and T4; base success rate 0.709) the battery attains a leave-one-encoding-out AUROC of 0.573 (cluster interval 0.443–0.677), between the registered thresholds of 0.55 and 0.65, so H10 is inconclusive (Table 5). Register size alone, evaluated with the same folds, scores 0.867, and adding register size to the battery gives 0.705. Within the twelve-qubit runs the battery scores 0.340, and within the eight-qubit runs 0.028. The battery exceeds the pooling-biased permutation null only marginally (p = 0.047). The signal it carries is mostly the register size, which several diagnostics track (D1, D2), and the twelve-qubit failures that create the contrast are largely the preprocessing artefact of Section 7.2.⟧

⟦R4|The classification metrics registered in the analysis plan point the same way. The battery's precision-recall AUC is 0.717 against a base rate of 0.709. At a threshold of 0.5 its sensitivity is 0.850 and its specificity 0.220 (confusion counts TN 24, FP 85, FN 40, TP 226), so it misses about four of every five failures, which are the outcome a practitioner would need to detect. The battery is also poorly calibrated: runs to which it assigns a mean predicted success probability of 0.994 succeed 71% of the time. The identity baselines classify every run as a success (specificity 0). We conclude that the battery carries no actionable cross-encoding information in this benchmark, and we no longer describe the change from 0.467 to 0.573 as the battery "exceeding chance and both identity baselines" for the first time.⟧
