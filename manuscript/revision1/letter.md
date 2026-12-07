---
title: 'Response to the reviewers'
---

::: {custom-style="Author"}
Manuscript MLST-105986, revision 1
:::

::: {custom-style="Author"}
Ömer Doğan and İlyas Özer, Bandırma Onyedi Eylül University
:::

Dear Editor,

We thank the four referees for careful reports. Referees 3 and 4 found errors of interpretation that we had not seen, and the revision is built around them. Before writing any new text we registered three additional studies on the Open Science Framework (doi:10.17605/OSF.IO/QB7NV, filed 5 December 2026) and ran all 350 runs on the TRUBA cluster. The main changes are these.

1. **Title and structure.** The paper is retitled "Pre-training diagnostics do not predict training outcomes across data encodings: a preregistered benchmark of variational quantum classifiers" and restructured as a validation study with a negative result. The methodological recommendations now come first (Section 1), all registered hypotheses and their decisions are collected in one table (Table 3), and claims that the first version made and later withdrew are no longer presented in that order.

2. **Twelve-qubit encoding reversal.** Study R1 crossed preprocessing with register size. With inputs scaled to [0, 1], angle and re-uploading encodings reach 0.877 mean validation accuracy at twelve qubits; with unscaled mean-centered inputs they fall to 0.512 at eight. The reversal was caused by preprocessing, and we withdraw it as a scale effect (Section 7.2, Table 8, Figure 4).

3. **Readout light cone.** We report the live parameters of every configuration (Section 5.3, Table 4, Figure 2, Appendix B), recompute D1 and D4 over live parameters, and add a global-readout control (study R2, Section 7.3).

4. **Second task.** Study R3 ran the 4-vs-9 task at all three register sizes (Section 7.4, Table 9).

5. **Reanalyses.** Per-fold, per-scale, permutation-null and register-size baselines for both pooled AUROCs (Table 5); within-scale, scale-stratified and scale-adjusted correlations replacing the former Table 5 (Table 10); a noise-robust failure decomposition (Table 6); continuous outcomes for H2b and H9; the pre-specified single-diagnostic ablation and tree-based classifier, which the first version did not report (Table 5); a tuned random-Fourier-feature baseline and a re-selected twelve-qubit test (Table 11).

6. **Self-containment.** Appendix A gives every formula and sampling budget; Appendix B gives the diagnostic values of all 36 configurations.

In the highlighted manuscript, new or changed text is colored by the referee whose comment it answers (Referee 1 green, Referee 2 purple, Referee 3 orange, Referee 4 red), and a small bracketed tag after each change gives the comment number used below. Where one change answers several referees, it carries the color of the referee whose comment it answers most directly and the tag lists all of them. Headings are left in black. Section, table and figure numbers below refer to the revised manuscript. A clean version is supplied separately.

Yours sincerely,
Ömer Doğan (corresponding author), on behalf of both authors

# Referee 1

*The related-work section should be reviewed and updated to ensure adequate coverage of the most recent 2025–2026 literature. [...] the authors are encouraged to reduce reliance on arXiv/preprint references where peer-reviewed journal or conference versions are available.*

We updated Section 2, which is now divided into trainability (2.1), encodings and kernels (2.2), benchmarking practice (2.3) and the gap addressed (2.4). Six peer-reviewed works are added, together with the preprint of Bowles et al. [35] discussed below: the 2025 review of barren plateaus by Larocca et al. in Nature Reviews Physics [36], the Lie-algebraic theory of Ragone et al. in Nature Communications (2024) [37], exponential concentration in quantum kernels by Thanasilp et al. in Nature Communications (2024) [38], the perspective of Cerezo et al. on barren plateaus and classical simulability in Nature Communications (2025) [39], the result of Bermejo et al. that QCNNs are effectively classically simulable in PRX Quantum (2026) [40], and the kernel benchmarking study of Schnabel and Roth in Quantum Machine Intelligence (2025) [41]. Each is used where it bears on our results, for example [38] in explaining the near-identity kernels of Section 7.2 and [40] in the limitations of the QCNN results (Section 9.2).

On preprints: reference [18] (Wang et al.) has a peer-reviewed version at NeurIPS 2026 under the title "Beyond MNIST: Limitations of amplitude encoding on quantum classification", and we now cite it. Two preprints remain. Bowles, Ahmed and Schuld [35] has, as far as we could find, no peer-reviewed version, and Referees 3 and 4 asked for it explicitly. PennyLane [34] is cited for the software, for which the arXiv paper is the standard reference.

# Referee 2

**Comment 2-1.** *Clarify the distinction between trainability, optimization failure, and generalization failure.*

We agree, and the distinction turned out to separate the failures in our data cleanly. Section 3.4 now defines three outcomes: optimization failure (full-training-set loss decreases by less than 5%), limited fitting (loss decreases but training accuracy stays below the majority rate plus 0.05), and generalization failure (training accuracy above that margin, validation accuracy below it). "Trainability" is used only for the first two. The 350 revision runs record full-training-set loss and training accuracy, so their 121 failures can be classified (Section 6.4). Amplitude-encoded failures are optimization failures or limited fitting (20 of 21 at eight qubits, 17 of 18 at twelve), while failures of angle and re-uploading encodings with unscaled inputs are generalization failures (28 of 30 at eight qubits, 42 of 49 at twelve). The registered full-training-set variant of the success label is also reported (Section 6.4). The trajectory audit (Section 8.3) now uses the same terms: the eight-qubit audit failures are limited fitting and the twelve-qubit ones generalization failures. Sections 2.1 and 9.1 state that the landscape diagnostics bear on the first regime only, and we removed wording that tied the negative result to barren plateaus.

**Comment 2-2.** *Qualify the interpretation of the scale-dependent encoding reversal.*

Your caution was justified, and the new evidence goes further than a qualification. Referee 4 (M2) identified the preprocessing change between scales as the likely cause, and the preregistered study R1 confirmed it: with min-max inputs angle and re-uploading reach 0.877 at twelve qubits, and with mean-centered inputs they reach 0.512 at eight (Section 7.2, Table 8, Figure 4). With bounded inputs the twelve-qubit ranking equals the eight-qubit ranking. We have therefore withdrawn the reversal and the resource-scaling interpretation. To remove the budget confound you mention, all cross-scale comparisons now use the four-qubit reverse-budget runs, which have the same budget as the larger registers (Section 4.4). Section 7.2 ends by stating what remains associated with register size under matched protocols (the amplitude failure) and lists the cross-scale differences that remain: the number of amplitude features, the growing share of parameters outside the readout light cone, and the larger D4 data sample at twelve qubits.

**Comment 2-3.** *Re-examine the pooled D2/D3 interpretation while controlling for register size.*

We ran the analysis you proposed (Section 7.5, final paragraph). After removing scale-specific means from both diagnostic and accuracy, and resampling the nine ansatz–scale clusters, the correlation is r = 0.14 [0.04, 0.23] for D2 and r = −0.21 [−0.26, −0.06] for D3; with register size as a categorical covariate, the standardized slopes are 0.13 and −0.16. The directions agree with the pooled values, but the associations explain 2–4% of the within-scale variance, and Table 10 shows that the within-scale rank correlations change sign across scales. Following your suggestion we present this as a sensitivity check and conclude that the pooled associations were mostly between-scale differences. Referee 4 (M4) also showed that D2 saturates at twelve qubits, so we add a frame-potential version of D2, which gives the same conclusion.

**Comment 2-4.** *Strengthen the interpretation of the preprocessing result.*

Section 6.1 now states this directly: mean-centering restored the amplitude kernel (effective rank 2.2 to 94.6 of 120), yet two of three ansatz families still failed, so a non-collapsed geometry is not sufficient for learning, and a kernel descriptor such as D5 cannot stand in for trainability on its own. Two new results sharpen the point. The global-readout control (Section 7.3) shows that the dependence on the ansatz is not explained by which qubits the readout sees. Study R1 shows the converse case: bounded preprocessing removed the failures of rotation encodings that a kernel descriptor would have flagged. Section 9.1 builds the discussion on this interaction between encoding geometry and circuit structure.

**Comment 2-5.** *Expand the Discussion and Conclusion to synthesize the findings rather than primarily restating them, and make the proposed next step more concrete.*

Section 9 is rewritten. Section 9.1 develops the interpretation you proposed: learning depended jointly on representation geometry, circuit structure, scale, preprocessing, readout and the definition of success, so scalar descriptors of one component could not track it, and the negative result shows which design properties create or hide diagnostic signal. It also introduces net computational utility explicitly. With $N$ candidates, a diagnostic cost of $r$ training runs each and $k$ candidates rejected, the saving is $(k - rN)$ training runs, which is negative for any rule at twelve qubits (r = 3.1). Section 9.3 describes the benchmark that would settle the question in five concrete points, including task-, encoding- and ansatz-held-out validation under harmonized protocols, converged estimators and reporting of net utility. The Conclusion (Section 10) now states what the study adds rather than repeating numbers.

# Referee 3

We number the points of the report in order.

**3-1.** *The framework does not achieve its purpose (AUROC 0.467 and 0.573; diagnostics cost 3.1 times training at twelve qubits).*

We agree, and the paper now says so from the title on. We submitted it as a benchmark because the negative result, and the reasons for it, are what a reader can use. The revised Section 6.3 and Section 7.7 make the result stronger than in the first version: the battery is below a register-size-only baseline (0.867), and within single register sizes it scores 0.66 at four qubits, 0.03 at eight and 0.34 at twelve. The cost result is now part of the argument (Sections 3.3 and 9.1): at twelve qubits no selection rule could save training cost.

**3-2.** *The remaining findings are largely known.*

Several individual effects are indeed expected from theory, such as gradient dilution, kernel concentration and amplitude concentration, and the revision cites the work that predicts them [18], [36]–[38]. Section 2.4 now states the contribution accordingly. It is to measure, under preregistration, how much these known effects leave for a pre-training selection rule in a realistic benchmark, and to show which design choices make such benchmarks misleading. The second part turned out to be the larger contribution. Identity confounds, pooling bias, readout light cones, saturated estimators and preprocessing that differs across scales each produced an apparent result in our first analysis, and we document each one with the control that removes it (Section 1, list of five practices).

**3-3.** *The encoding reversal is confounded by preprocessing and training budget; the ⟨Z₀⟩ light cone covers only about five qubits for HEA and MPS.*

Both points are confirmed and addressed. The reversal is withdrawn after the preregistered study R1 (Section 7.2); the budget confound is removed by using matched-budget runs at every scale (Section 4.4, Table 8). The light cone is reported for every configuration (Section 5.3, Table 4, Appendix B), and the global-readout control (Section 7.3) shows that the amplitude failures persist when the readout covers the register. Details are in our responses to Referee 4, M1 and M2.

**3-4.** *The success label mostly measures generalization, while the diagnostics target optimization trainability.*

Section 3.4 now separates optimization failure, limited fitting and generalization failure, and Section 6.4 shows that both kinds of failure occur in our data, split by encoding. See also our response to Referee 2, comment 2-1.

**3-5.** *The pooled correlations mix scales with different budgets and preprocessing and are not scale-adjusted.*

The pooled correlations are recomputed on a matched-budget pool and reported alongside within-scale, scale-stratified and scale-adjusted values (Section 7.5, Table 10). None of the stratified correlations excludes zero, and we withdraw the interpretation based on the pooled values. See also Referee 2 (2-3) and Referee 4 (M4).

**3-6.** *All results rest on a single binary MNIST task.*

We ran the prepared 4-vs-9 task for all configurations at all three register sizes (180 preregistered runs; Section 7.4). Encoding ranks agree with 3-vs-5 at eight and twelve qubits but not at four, and the within-scale diagnostic correlations do not replicate across tasks (Table 9). Both tasks come from one corpus, which is stated as a limitation (Section 9.2), and the title restricts the claim to variational quantum classifiers.

**3-7.** *Internal inconsistencies: QCNN amplitude success counts, wrong cross-references, unreported analyses from Section 4.6, near-chance random Fourier features.*

All are corrected; details are under Referee 4, m1–m4, m8 and M8. The two analyses specified in Section 4.6 of the first version but not reported, the single-diagnostic ablation and the gradient-boosted-tree variant of the classifier, have now been run on both registered pools and are reported in Table 5 (Sections 6.3 and 7.7). They do not change the conclusion. On the four- and eight-qubit pool the tree variant scores 0.185 and single diagnostics 0.04–0.67. On the three-scale pool the tree variant scores 0.709 and a battery without D4 (whose data sample differs at twelve qubits) 0.670; both stay below register size alone (0.867), the battery without D4 scores at most 0.48 within any single register size, and the best single diagnostics (D2 0.79, D3 0.66, D1 0.62) are the ones that change most with register size. We state openly that these unregistered variants cross the registered support threshold of 0.65, and explain why we do not read them as diagnostic signal. The random-Fourier-feature baseline is now tuned and scores 0.873, 0.945 and 0.940 (Table 11).

**3-8.** *The manuscript reads as a research log, with claims made and later withdrawn.*

This was a fair criticism. The revision states each result once, in its final form, with the control that supports it. Table 3 collects all hypotheses, their registered decisions and our current reading in one place, and Section 1 gives the conclusions and recommendations before the evidence. Where a claim of the submitted version is withdrawn (the twelve-qubit reversal, the "proceeds but does not generalize" summary at eight qubits, the pooled correlations), the text says so once and explains why, so that readers of the first version can follow the change.

**3-9.** *Missing references: Bowles et al. (2024), Larocca et al. (2025), Ragone et al. (2024), Thanasilp et al. (2024), Cerezo et al. (2025).*

All five are added and discussed [35]–[39]; see our response to Referee 1.

# Referee 4

We are grateful for a report that rested on simulating our released circuits; several of its findings could only have come from that work.

## Technical soundness

**M1. Readout causal cone makes register size partly nominal.**

We confirm your numbers. Our light-cone computation (results/revision_lightcone.json) gives 19 live HEA parameters at 4, 8 and 12 qubits with features on qubits 0–3, and 33, 36 and 36 live MPS parameters with qubits 0–4 at eight and twelve; every QCNN parameter is live. In response to (c):

- *Light cone per configuration:* Table 4 (summary), Figure 2, and Appendix B (all 36 configurations).
- *D1 and D4 over live parameters:* D1 over live HEA parameters is about 0.037 at all three sizes and over live MPS parameters between 0.08 and 0.09, so the threefold fall was dilution (Section 5.3). Genuine declines appear only where the cone covers the register: QCNN and data re-uploading. D4 divided by live parameters does not fall for basis or angle encoding but still falls for amplitude encoding between four and eight qubits, so the amplitude-specific decline survives the correction (Section 5.3). Absolute initial gradient norms are reported (Table 4, Table 13).
- *Global-readout control:* study R2 (preregistered, 80 runs) repeated HEA and MPS with $\frac{1}{n}\sum_k Z_k$ at eight and twelve qubits (Section 7.3). The eight-qubit amplitude failure persists (9 of 10 runs fail, against 10 of 10 with ⟨Z₀⟩), so the simpler explanation you suggested does not account for it, and the other encodings train as before even though D1 drops by one to two orders of magnitude. We did not run a depth-scaling control and say so in Section 9.2.

The text claiming a "uniform threefold" D1 drop as evidence of scale-related suppression and the D4 interpretation in Section 5.2 are corrected, and Section 3.1 now explains the light cone when the model is defined.

**M2. The twelve-qubit encoding reversal is confounded with a preprocessing change.**

Your diagnosis is correct. We confirm the kernel statistics (mean off-diagonal entry 2.2 × 10⁻⁴ for angle encoding at twelve qubits; centered alignment 0.100). Study R1 ran exactly the cells you requested: angle and re-uploading (with basis as a reference) at twelve qubits with min-max inputs and at eight qubits with mean-centered inputs, 90 preregistered runs. The registered decision rule supported the preprocessing explanation: 0.877 [0.851, 0.899] at twelve qubits with min-max inputs and 0.512 [0.502, 0.523] at eight qubits with centered inputs. The failed centered runs memorize (training accuracy up to 0.84, validation about 0.51), as you predicted. Table 4 of the first version is replaced by Table 8, which shows both preprocessings at eight and twelve qubits and uses matched-budget four-qubit runs; the abstract, Section 7.2, the audit interpretation (Section 8.3), the Discussion and the Conclusion are revised, and the resource-scaling interpretation is withdrawn. Section 4.2 now defines both pipelines and notes the range of the unscaled inputs. We also reapplied the registered selection rule to all twelve-qubit runs; it now selects HEA with re-uploading and min-max inputs, which reaches 0.892 on the test split against 0.944 for the best classical model. The gap of −0.200 reported in the first version came mostly from the preprocessing (Section 8.1, Table 11).

**M3. The pooled leave-one-encoding-out AUROC is compared with the wrong null and lacks a scale baseline.**

All three points are confirmed and the argument is rebuilt (Section 6.3, Section 7.7, Table 5). The composition of each pool is now stated: the 240-run pool is S2b (180 four-qubit runs) plus S4 (60 eight-qubit runs), and the value 0.467 is no longer called an eight-qubit result in the abstract or anywhere else. Your feature-free predictor reproduces the encoding-identity baseline exactly in both pools (0.121 and 0.244), and we now explain that below-chance identity baselines are produced by pooling. As requested, Table 5 reports per-fold and per-scale AUROCs, a within-fold permutation null (0.159 and 0.432 on average; the battery exceeds them with p = 0.001 and p = 0.047), and a register-size-only baseline (0.220 and 0.867), plus battery with register size. Within the twelve-qubit runs the battery scores 0.340. The sentence claiming that the battery "exceeds chance and both identity baselines simultaneously" is removed, and H6 and H10 are reinterpreted in Table 3. Recomputing the ansatz-identity baseline on the 375-run pool gave 0.376 rather than the 0.402 of the first version; the corrected value is reported.

**M4. Pooled rank correlations are driven by between-scale differences and by saturation of D2.**

We were unable to regenerate the former Table 5 from the released cards, and the pool behind it was not specified. It is replaced by Table 10, computed by the released script on an explicitly defined matched-budget pool (36 configurations), with within-scale, pooled and scale-stratified correlations as requested. None of the stratified intervals excludes zero, D1 changes sign between within-scale and pooled analyses, and we withdraw the interpretation that structured, low-entanglement circuits do better as the register grows. We confirm the saturation of D2 (KL exactly zero for every twelve-qubit HEA run and for 80% of MPS and QCNN runs) and add the frame-potential ratio as a non-saturating expressibility measure (Appendix A); its pooled correlation has the opposite sign (−0.29). D4, computed with different data samples across scales, is no longer pooled. The scale-adjusted analysis requested by Referee 2 is also reported (Section 7.5).

**M5. The early-loss-drop criterion is sensitive to mini-batch noise.**

$L_{\mathrm{early}}$ is now defined (Section 3.4): the minimum mini-batch loss over the first quarter of steps, compared with the first mini-batch loss. Table 6 repeats the decomposition with a moving average over one epoch. We confirm your finding: of the 247 eight-qubit failures labeled "loss-drop met, accuracy missed", 127 show a smoothed decrease below 5%, and the smoothed rule assigns most eight-qubit failures to "both criteria missed" (241 of 384). The statement that optimization "proceeds but does not generalise" at eight qubits is withdrawn, and Section 6.4 adds a classification based on full-training-set loss and training accuracy for the 350 revision runs (see Referee 2, 2-1). The audit threshold sensitivity is restated without the general summary (Section 8.3).

## Experimental rigor

**M6. Single task and limited independent configurations.**

We ran the 4-vs-9 task for the noiseless condition at all three register sizes (study R3, 180 preregistered runs; Section 7.4). The encoding ranks agree with 3-vs-5 at eight and twelve qubits (Spearman 1.0) but not at four (0.2), and the exploratory comparison of diagnostic correlations (Table 9) shows that no diagnostic has a within-scale association that replicates across tasks. We also restricted the title to variational quantum classifiers and list the small number of configurations per scale as a limitation (Section 9.2).

**M7. Controls whose outcomes are determined by ansatz identity.**

Both hypotheses are now analyzed on validation accuracy with intervals. For H9 (Section 7.6), accuracy at 256, 512 and 784 components changes by at most 0.006 within each ansatz (HEA 0.530 throughout; QCNN 0.733 to 0.739), and we state that the binary outcome could not respond because it coincides with ansatz family. For H2b (Section 6.1), the reduced budget changes four-qubit accuracy by −0.010 [−0.021, 0.000], so budget has a negligible effect and the three failures are threshold crossings. Table 3 gives both formal decisions next to this reading and notes that the registered thresholds were too coarse.

**M8. Hardware validation and one classical baseline.**

We could not add an entangling encoding to the hardware check in the revision period, so we followed your second option and reduced its prominence. The hardware result is removed from the abstract, and Section 8.2 states that neither overlap circuit is entangling, that the basis kernel takes only the values 0 and 1, and that the correlations therefore measure single-qubit gate and readout fidelity. The random-Fourier-feature baseline is tuned by the same cross-validation as the other models (Table 11) and now scores 0.873, 0.945 and 0.940, in line with the other classical models.

## Reproducibility

**M9. The manuscript is not self-contained.**

Appendix A gives the formulas and budgets of D1–D6 and their hardware-equivalent costs (Table A1), together with the frame-potential and live-parameter variants. The other items are in the main text: mean-centering (Section 4.2, including the range of the unscaled inputs), $L_{\mathrm{early}}$ (Section 3.4), initialization (uniform in [−π, π], Section 4.1), the amplitude feature count (784 in the main twelve-qubit sub-study, Section 4.2) and the QCNN layout. You were right about the QCNN: blocks are independent four-parameter blocks on non-overlapping pairs, not shared, and Section 4.1 now gives the parameter count formula. Appendix B lists the diagnostic values, live parameters, accuracy and success rate of all 36 configurations, and results/revision_appendix_table.csv gives them for every run.

## Clarity

**M10. Title and framing do not match the conclusion.**

The title is changed to "Pre-training diagnostics do not predict training outcomes across data encodings: a preregistered benchmark of variational quantum classifiers". The abstract leads with the negative result, Section 1 presents the work as a validation study and places the five methodological recommendations before the evidence, and the cost ratios at the three register sizes are stated in the abstract.

## Minor comments

**m1.** Corrected: HEA and MPS fail in all 15 amplitude runs each, and all five amplitude successes belong to QCNN (Section 5.2).

**m2.** The references are corrected to Figure 1 and Appendix B (Sections 5.1 and 5.2), and all cross-references were rechecked.

**m3.** The reference to a padding measurement is removed (Section 7.6).

**m4.** Corrected: seven of twelve eight-qubit and three of twelve four-qubit configurations fail the convergence criterion, ten of twenty-four in all; the 19 of 36 rank-saturated measurements are twelve configurations × three sample sizes, at each register size (Section 6.2).

**m5.** Corrected: under matched resources failures occur in basis (0.07) and amplitude encoding (Section 6.1). The sentence about failures being confined to one encoding was removed together with the H6 paragraph it belonged to.

**m6.** Section 3.2 now states that D6 is computed on the full model but in our design is determined almost entirely by the encoding.

**m7.** $C_{\mathrm{train}}$ is now defined as the training updates only, consistent with 371,520 = 12 × 240 × (1 + 2·64) (Section 3.3).

**m8.** Both statements are now supported by reported values: D1 at four qubits ρ = −0.62 [−0.91, 0.02] and D4 at four qubits ρ = −0.02 [−0.59, 0.55] (Section 5.2, Table 10).

**m9.** The sentence quoting Section 5.1 is removed; Section 5.1 now describes the validation comparison and points to the protected test.

**m10.** The geometry analysis used a separate class-balanced sample of 120 points, while D5 uses 100; both are now stated (Section 6.1, Appendix A).

**m11.** Both figures are reported, with the rule and the runs each comes from (Sections 6.4 and 8.3); the audit figure is no longer in the abstract.

**m12.** The duplicate audit paragraph in Section 4.4 and the repeated encoding means in Section 5.1 are removed.

**m13.** Section 4.7 now refers to the twelve ansatz–encoding configurations of one register size.

**m14.** Class separation is defined under Table 12 (mean between-class minus mean within-class kernel entry), and Section 7.7 states that the calibration sentence describes the six-diagnostic battery.

**m15.** Both references are added and discussed [35], [38].

**m16.** Absolute initial gradient norms are reported per configuration and scale (Table 4) and for the audit (Table 13), and D1 at twelve qubits is given in Table 4 and Appendix B.
