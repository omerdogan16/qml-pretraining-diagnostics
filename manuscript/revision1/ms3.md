# 8. Held-out testing, hardware check and trajectory audit

## 8.1 Held-out test ⟪R4|R4-M8, M2; R3⟫

All accuracies up to this point are validation accuracies. The registered test protocol selects one configuration per register size on validation accuracy alone under condition N0, retrains it with three seeds, evaluates it once on the untouched test split, and trains six classical models on the identical subsample, evaluated on the identical test examples at the same feature count. The selection rule chose HEA with re-uploading at four qubits (validation 0.872) and QCNN with re-uploading at depth 2 at eight qubits (0.878). At twelve qubits it chose MPS with basis encoding (0.757) from the mean-centred campaign. ⟦R4|Because the twelve-qubit campaign was confounded by preprocessing (Section 7.2), we applied the same rule to all twelve-qubit runs including the min-max runs of revision study R1. It selects HEA with re-uploading and min-max inputs (validation 0.910), which we retrained and tested in the same way; both twelve-qubit results are reported. The random-Fourier-feature baseline of the submitted version used the default bandwidth and scored near chance; its bandwidth and regularization are now tuned by the same three-fold cross-validation as the other classical models (γ ∈ {0.003, 0.01, 0.03, 0.1, 0.3, 1}, C ∈ {0.1, 1, 10}, 500 random features).⟧

Table: Table 11. Held-out test accuracy. Quantum values are the mean ± standard deviation over three seeds of the configuration selected on validation; classical models are tuned by three-fold cross-validation on the training subsample and evaluated on the same test examples.

| Model | 4 qubits | 8 qubits | 12 qubits, centred (as submitted) | ⟦R4|12 qubits, min-max (reselected)⟧ |
|:------------------------------|:---------------|:---------------|:--------------------|:--------------------|
| Selected quantum configuration | 0.8734 ± 0.0079 | 0.8740 ± 0.0043 | 0.7528 ± 0.0047 | ⟦R4|0.8917 ± 0.0103⟧ |
| Logistic regression | 0.8696 | 0.8922 | 0.9116 | ⟦R4|0.9075⟧ |
| RBF-kernel SVM | 0.8800 | 0.9454 | 0.9517 | ⟦R4|0.9435⟧ |
| Polynomial SVM | 0.8733 | 0.9394 | 0.9279 | ⟦R4|0.9428⟧ |
| Random forest | 0.8681 | 0.9201 | 0.9234 | ⟦R4|0.9234⟧ |
| Multilayer perceptron | 0.8722 | 0.9212 | 0.9528 | ⟦R4|0.9164⟧ |
| Random Fourier features, tuned | ⟦R4|0.8733⟧ | ⟦R4|0.9446⟧ | ⟦R4|0.9402⟧ | ⟦R4|0.9402⟧ |
| Quantum minus best classical | −0.007 | −0.071 | −0.200 | ⟦R4|−0.052⟧ |

The selected quantum configuration does not exceed the best classical model at any register size (Table 11). ⟦R4|With tuning, random Fourier features reach 0.873, 0.945 and 0.940 (previously 0.855, 0.591 and 0.518), in line with the other classical models. With bounded inputs the twelve-qubit quantum model reaches 0.892 on the test split, 0.052 below the best classical model; the larger deficit of −0.200 in the submitted version came mostly from the preprocessing of the twelve-qubit campaign.⟧ On a PCA-compressed binary MNIST task, at every register size we could simulate, hybrid models selected by our own criterion are outperformed by standard classical models given the same data and comparable tuning effort, in line with the systematic comparison of Bowles et al. [35]. Nothing in this study supports a claim of quantum advantage on this task.

## 8.2 Hardware check of encoding kernels ⟪R4|R4-M8, m14⟫

We measured the encoding-induced kernel of angle and basis encoding on IBM Marrakesh, a 156-qubit Heron r2 processor. For a balanced ten-sample subset of the 3-vs-5 task at four qubits, each pair was evaluated with the overlap circuit $E(x_1)$ followed by $E(x_2)^\dagger$, whose probability of returning the all-zero string is the fidelity $\left|\left\langle\phi(x_2)\,\middle|\,\phi(x_1)\right\rangle\right|^2$. This gives 45 circuits per encoding at 1024 shots. The same kernels were computed exactly in simulation (Table 12).

Table: Table 12. Encoding kernels measured in simulation and on ibm_marrakesh (4 qubits, 10 samples, 45 pairs per encoding, 1024 shots). ⟦R4|Class separation is the mean between-class kernel entry minus the mean within-class kernel entry (negative values mean that same-class pairs are more similar).⟧

| Quantity | Angle (sim) | Angle (hardware) | Basis (sim) | Basis (hardware) |
|:----------------------------------------|---------------:|---------------:|---------------:|---------------:|
| Centred kernel-target alignment | +0.6418 | +0.6454 | +0.4159 | +0.4186 |
| Class separation | −0.2541 | −0.2536 | −0.1600 | −0.1612 |
| Mean off-diagonal kernel entry | 0.4135 | 0.4007 | 0.1111 | 0.1122 |
| Pearson correlation of kernel entries, simulation vs hardware | | 0.9987 | | 0.9999 |

⟦R4|The agreement is close, but it tests little. Neither overlap circuit contains an entangling gate: for angle encoding $E(x_1)E(x_2)^\dagger$ reduces to one single-qubit rotation per qubit, and the basis-encoding kernel takes only the values 0 and 1 (the mean off-diagonal entry 0.1111 is 5/45). The correlations above 0.998 therefore measure single-qubit gate and readout fidelity on a small device region. They do not show that the geometry of entangling encodings, or the trainability of the variational circuits, transfers to hardware, and we have removed the hardware result from the abstract. An informative hardware check would include an entangling encoding, for example data re-uploading with a short ansatz.⟧

## 8.3 Registered post-hoc trajectory audit ⟪R2|R2-1; R4-M5, m11, m16⟫

The separately registered descriptive audit (https://osf.io/tfzdx, registered after the primary results were known) reran the N0 cells for all 36 ansatz–encoding–seed combinations at each of 4, 8 and 12 qubits (three seeds; 108 runs) with the original scale-specific schedules, and recorded full training loss, training and validation accuracy, gradient L2 and RMS norms on the first eight observations of the seeded training subset, and parameter norm at every epoch. ⟦R4|The twelve-qubit reruns used the mean-centred inputs of the extension, so their angle and re-uploading runs are affected by the preprocessing artefact of Section 7.2.⟧ All q4 reruns succeeded, compared with 28/36 at q8 and 11/36 at q12 (Table 13). Mean final validation accuracy declined from 0.822 to 0.761 and 0.580, and mean improvement from epoch 0 declined from +0.329 to +0.269 and +0.076 (figures 5 and 6).

Table: Table 13. Registered post-hoc trajectory audit by register size. Values are mean ± SD across 36 runs except the gradient ratio, which is the median of final-to-initial gradient RMS⟦R4|, and the initial gradient norm, which is the median absolute L2 norm of the loss gradient at epoch 0⟧. Validation gain is final minus epoch-0 validation accuracy.

| Qubits | Success | Final validation accuracy | Validation gain | Relative loss drop | Gradient-RMS ratio | ⟦R4|Initial gradient L2⟧ |
|--------:|:---------|:------------------|:------------------|:------------------|--------------:|---------------:|
| 4 | 36/36 | 0.822 ± 0.066 | +0.329 ± 0.127 | 0.489 ± 0.170 | 0.487 | ⟦R4|0.76⟧ |
| 8 | 28/36 | 0.761 ± 0.146 | +0.269 ± 0.163 | 0.453 ± 0.207 | 0.792 | ⟦R4|0.79⟧ |
| 12 | 11/36 | 0.580 ± 0.115 | +0.076 ± 0.133 | 0.272 ± 0.138 | 1.118 | ⟦R4|0.60⟧ |

At q8, seven of eight failures met the early-loss-drop criterion but missed the accuracy margin; at q12, 24 of 25 failures did. ⟦R4|In the primary twelve-qubit campaign the corresponding figure is 73 of 95 under the published rule and 22 of 109 under the smoothed rule (Section 6.4).⟧ ⟪R4|R4-m11⟫ The median final-to-initial gradient-RMS ratio was 0.487 at q4, 0.792 at q8 and 1.118 at q12, ⟦R4|and the absolute initial gradient norm did not fall with register size (medians 0.76, 0.79 and 0.60)⟧ ⟪R4|R4-m16⟫. Gradients therefore did not collapse during training at the scale where failures were most frequent. These traces do not rule out localized or initialization-dependent plateaus.

⟦R2|The recorded training accuracies separate the outcomes of Section 3.4. At q8 the seven failing runs reach a training accuracy of 0.544 against a validation accuracy of 0.519 (gap +0.025): they fit their training subsample little, which is limited fitting. At q12 the failing runs reach 0.685 against 0.510 (gap +0.175): they partly fit the training subsample and transfer almost nothing, which is generalization failure. With the evidence of Section 7.2, the q12 pattern is memorization of a near-identity kernel produced by unscaled inputs.⟧ ⟪R2|R2-1; R4-M2⟫ Across accuracy margins {0.02, 0.05, 0.10, 0.15} crossed with early-loss-drop thresholds {0.05, 0.10, 0.20, 0.30}, the overall success rate of the audit moves only between 0.602 and 0.750. ⟦R4|The share of failures that are accuracy-only is threshold-sensitive (93–97% at loss-drop thresholds of 0.05 and 0.10, 28–40% at 0.30), so we no longer summarize failures as predominantly accuracy failures.⟧ ⟪R4|R4-M5⟫ The complete 4 × 4 matrices are retained in results/manuscript_audit.json.

![Figure 5. Validation-accuracy trajectories in the registered post-hoc audit. Lines show means across nine runs per encoding (three ansätze × three seeds); shaded bands show the observed minimum-to-maximum range. The dashed line marks the nominal 0.55 accuracy threshold above a balanced majority baseline. Different training schedules were used at q4 (30 epochs) and q8/q12 (12 epochs), matching the corresponding primary campaigns. ⟦R4|Twelve-qubit runs use unscaled mean-centred inputs (Section 7.2).⟧](figs/fig4.png){width=100%}

![Figure 6. Epoch-resolved trajectories for all 108 audited runs: (a) training loss, (b) training accuracy, (c) validation accuracy, (d) gradient L2 norm on a logarithmic scale. Runs are coloured by outcome class (success, accuracy-only failure, other).](figs/fig5.png){width=100%}

# 9. Discussion ⟪R2|R2-5; R3; R4-M10⟫

## 9.1 What the results imply

⟦R2|The six diagnostics fail as a cross-encoding selection rule, and the reasons are more informative than the failure. Whether a configuration learned in this benchmark depended jointly on the geometry of the encoded data, the structure of the circuit that reads it, the register size, the preprocessing, the readout, and the operational definition of success. A scalar descriptor computed on one of these components cannot be expected to track an outcome that is decided by their interaction, and the results show this interaction directly. Mean-centring repaired the amplitude kernel, but only QCNN learned from the repaired states (Section 6.1); a global readout made every HEA and MPS parameter live, but amplitude encoding still failed (Section 7.3); bounded inputs removed the twelve-qubit failures of angle and re-uploading encodings that an encoding-geometry descriptor would have flagged, while leaving the amplitude failures untouched (Section 7.2). Each diagnostic describes one component, and in our data the outcome changed when another component changed.⟧

⟦R2|The two failure regimes in the data also explain why landscape-based diagnostics did poorly. Amplitude-encoded failures were optimization failures or limited fitting, the regime that barren-plateau arguments address [5], [36], [37], yet D1 did not separate them because, under the ⟨Z₀⟩ readout, the variance of HEA and MPS gradients does not change with register size (Section 5.3), and under a global readout models with gradient variances below 10⁻³ trained normally (Section 7.3). The failures of rotation encodings with unscaled inputs were generalization failures caused by kernel concentration, here produced by unbounded rotation angles rather than by depth or entanglement, which is one of the routes to concentration analysed by Thanasilp et al. [38]; D5 detects this concentration at twelve qubits (its within-scale correlation with accuracy is 0.75 on 3-vs-5), but the same correlation is 0.05 on 4-vs-9 (Table 9). A diagnostic that is informative for one failure regime on one task carries no guarantee for the next.⟧

⟦R3|The negative result is therefore informative in a specific way. A fixed set of scalar pre-training descriptors did not transfer across heterogeneous ansatz–encoding categories, and several of the apparent successes and failures of such descriptors in our first analysis were properties of the experimental design: identity confounds in leave-one-configuration-out validation, pooling bias in leave-one-encoding-out validation, readout light cones, saturated estimators, and preprocessing that differed across scales. These design properties are common in published QML benchmarks, and each one can create or hide an apparent diagnostic signal.⟧

⟦R2|Cost sharpens the conclusion. Suppose $N$ candidate configurations are screened, each diagnosed at a cost of $r\,C_{\mathrm{train}}$, and a selection rule rejects $k$ of them without training. The net saving is $(k - rN)\,C_{\mathrm{train}}$, which is positive only if the rule safely rejects more than a fraction $r$ of the candidates. With our battery $r$ was 0.05, 0.20 and 3.1 at four, eight and twelve qubits. At twelve qubits no rule, however accurate, could save training cost, because diagnosing a configuration cost more than training it. At eight qubits a rule would have to reject more than one candidate in five while never rejecting the best one, and a battery at chance level cannot do so. A diagnostic framework should report this net computational utility next to its predictive accuracy.⟧

## 9.2 Limitations

⟦R4|The study uses two binary tasks derived from one image corpus, twelve ansatz–encoding configurations per register size, at most twelve qubits, and noiseless simulation beyond eight qubits. Cluster intervals over twelve configurations are wide, and the analyses that respect the grouping of D2 and D3 have only nine clusters. HEA and MPS were run at fixed depth 4, so at eight and twelve qubits their outputs depend on a minority of their parameters; we tested a global readout but not a depth that scales with the register. The QCNN family, the only one that succeeded with amplitude encoding, is effectively classically simulable on data of this kind [40], so its success says little about a possible quantum advantage. The twelve-qubit extension and the trajectory audit used unscaled mean-centred inputs, and the revision corrects their interpretation with additional preregistered runs rather than by rerunning them. The hardware check is limited to non-entangling four-qubit encoding circuits.⟧ ⟪R4|R4-M6, M1, M8; R3⟫

## 9.3 A benchmark that could settle the question ⟪R2|R2-5⟫

⟦R2|A decisive test of pre-training diagnostics would differ from ours in five concrete ways. First, it would validate on held-out tasks, held-out encodings and held-out ansätze, each under a harmonized training protocol (one budget, one preprocessing rule with bounded inputs for rotation encodings, one optimizer) across register sizes. Second, it would use readouts whose light cone covers the register, or report the live parameters of each configuration. Third, it would compute every diagnostic with an estimator shown to have converged at the register size in question, and with an expressibility measure that does not saturate, such as the frame potential. Fourth, it would report each predictor against register-size, identity and permutation baselines computed with the same folds. Fifth, it would state the net computational utility of Section 9.1 for the screening scenario it targets. Our code and per-run cards are released so that such a benchmark can start from the configurations studied here.⟧

# 10. Conclusion ⟪R2|R2-5; R4-M10⟫

⟦R2|We asked whether six pre-training diagnostics can tell, before training, which ansatz–encoding combinations of a variational quantum classifier will train, and preregistered the tests that would decide it. They cannot in this benchmark: when an encoding is held out, the battery is close to chance, below a baseline that knows only the register size, and its within-scale associations do not replicate on a second task. The diagnostics also cost more than they could save at twelve qubits. The more lasting results concern how such benchmarks mislead. A ⟨Z₀⟩ readout at fixed depth left most HEA and MPS parameters without gradient and turned register size into a partly nominal variable. Unscaled inputs to rotation encodings produced near-identity kernels and an encoding reversal that disappeared once inputs were bounded. Pooled cross-validation produced below-chance baselines that made a chance-level predictor look useful. Restoring the geometry of amplitude-encoded data was not sufficient for training unless the ansatz could use it. Benchmarks that hold out categories, harmonize preprocessing, report light cones, check estimator convergence and account for the net cost of diagnosis can test pre-training diagnostics in a way that ours, in its first form, did not.⟧

# Acknowledgements and declarations

**Funding:** The authors declare that no funds, grants, or other support were received during the preparation of this manuscript.

**Ethics statement:** This study uses only the public MNIST dataset and simulated or hardware quantum circuits; it involves no human participants, personal data or animals, and no ethical approval was required.

**Conflict of interest:** The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

**Use of generative AI-assisted tools:** During the preparation of this manuscript, the authors used Anthropic Claude and OpenAI ChatGPT/Codex for programming support, literature organization, language editing, consistency checking, and drafting assistance. These tools were not used as scientific sources, to generate experimental data, determine statistical results, or make autonomous scientific decisions. The authors reviewed and independently verified all AI-assisted output and retain full responsibility for the research questions, hypotheses, experimental design, preregistration content, analyses, interpretations, references, accuracy, and integrity of the work.

**Acknowledgement of computing and hardware resources:** The preregistered confirmatory study, the twelve-qubit extension ⟦R4|and the revision studies R1–R3⟧ were performed using TÜBİTAK ULAKBİM High Performance and Grid Computing Center (TRUBA) resources. The four-qubit hardware circuits were executed through IBM Quantum Services on IBM Marrakesh. IBM provided access to the quantum computing infrastructure but had no role in the study design, analysis, interpretation, or preparation of the manuscript.

**Preregistration:** The confirmatory study in Section 6 is preregistered at https://osf.io/ncrx6, and the twelve-qubit extension in Section 7 at https://osf.io/8v3xb. ⟦R4|The revision studies R1–R3 (Sections 7.2–7.4) are preregistered at https://doi.org/10.17605/OSF.IO/QB7NV, filed on 5 December 2026 before any of their runs were executed.⟧ All records were filed before their respective data were generated. The separate post-hoc descriptive trajectory-audit protocol was registered at https://osf.io/tfzdx before the 108 trajectory reruns were executed; its results are not treated as confirmatory tests.

# Data availability

Source code, experiment configurations, ⟦R4|all 1,610 machine-readable primary training cards (including the 350 revision cards), the 108 trajectory-audit cards⟧, loss curves, resource ledgers, and the convergence, test-set, feasibility, hardware ⟦R4|and revision-analysis⟧ outputs are openly available at https://github.com/omerdogan16/qml-pretraining-diagnostics ⟦R4|(release v1.2.0) and archived on Zenodo at https://doi.org/10.5281/zenodo.24941668⟧. MNIST-derived arrays are reproduced by the released pipeline using split seed 42; derived datasets are not redistributed. ⟦R4|The scripts src/revision_decisions.py, src/revision_reanalysis.py, src/revision_ablation.py, src/revision_lightcone.py, src/revision_scale_adjusted.py, src/revision_r3c.py, src/revision_testset.py, src/revision_appendix_table.py and src/revision_figures.py regenerate the numbers and figures of Sections 5.3, 6.3, 6.4, 7.2–7.7 and 8.1 and of Appendix B; src/manuscript_audit.py regenerates card counts, outcome decompositions, costs and the threshold-sensitivity grids.⟧ ⟪R4|R4-M4, M9⟫ ⟦R3|The ablation script src/revision_ablation.py and its output were added to the GitHub repository after release v1.2.0.⟧

**Author contributions:** Ö.D. designed the diagnostic framework and experimental protocol, implemented the experiments, curated the benchmark materials, and drafted the manuscript. İ.Ö. supervised the research, contributed to the methodological design, and critically revised the manuscript. Both authors approved the final version.

# Appendix A. Definitions and sampling budgets ⟪R4|R4-M9⟫

⟦R4|Throughout, parameters are drawn independently and uniformly from $[-\pi, \pi]$, $N = 2^{n_q}$ is the Hilbert-space dimension, and costs are hardware-equivalent circuit evaluations (two per parameter-shift derivative). Table A1 lists the budgets.⟧

⟦R4|**D1, gradient variance.** For a fixed set $K$ of eight probe parameter indices, drawn once per run, and 50 initializations $\theta^{(r)}$, each paired with one training input $x^{(r)}$ drawn uniformly,⟧

$$\mathrm{D1} = \frac{1}{|K|}\sum_{k \in K} \mathrm{Var}_r\!\left[\partial_{\theta_k} f\big(x^{(r)}; \theta^{(r)}\big)\right].$$

⟦R4|The revision variants average the same variance over all $P$ parameters or over the live parameters, those whose variance across 20 initializations exceeds $10^{-20}$ (dead parameters have identically zero gradient).⟧

⟦R4|**D2, expressibility.** For 500 pairs $(\theta, \theta')$ of the ansatz alone applied to $\left|0\ldots0\right\rangle$, the fidelities $F = \left|\left\langle\psi(\theta)\,\middle|\,\psi(\theta')\right\rangle\right|^2$ are histogrammed in 75 equal bins on [0, 1] to give $\hat{p}_b$. With the Haar bin probabilities $q_b = (1 - F_{b})^{N-1} - (1 - F_{b+1})^{N-1}$ for bin edges $F_b$,⟧

$$\mathrm{D2} = \sum_{b:\,\hat{p}_b > 0} \hat{p}_b \log\frac{\hat{p}_b}{q_b}.$$

⟦R4|When $N$ is large the Haar distribution concentrates in the first bin and D2 saturates at zero. The frame-potential ratio $\mathrm{D2_{fp}} = \mathbb{E}[F^2] \big/ \mathbb{E}_{\mathrm{Haar}}[F^2] = \tfrac{N(N+1)}{2}\left(\bar{F}^2 + s_F^2\right)$, computed from the mean and standard deviation of the same 500 fidelities, equals 1 for a Haar-random ensemble and grows for less expressive ansätze.⟧

⟦R4|**D3, entangling capability.** The mean over 200 random parameter draws of the Meyer–Wallach measure $Q = 2\left(1 - \frac{1}{n_q}\sum_{k}\mathrm{Tr}\,\rho_k^2\right)$, where $\rho_k$ is the reduced state of qubit $k$ of the ansatz output.⟧

⟦R4|**D4, normalized effective dimension.** For $n_\theta = 20$ parameter draws and $n_{\mathrm{data}}$ training inputs per draw, the empirical Fisher matrix $F(\theta) = \frac{1}{n_{\mathrm{data}}}\sum_i \nabla_\theta f(x_i;\theta)\nabla_\theta f(x_i;\theta)^\top$ is normalized as $\hat{F} = P\,F/\overline{\mathrm{Tr}\,F}$ with the trace averaged over draws, and⟧

$$d_{\mathrm{eff}} = \frac{2 \log \mathbb{E}_\theta\!\left[\sqrt{\det\!\left(I + \kappa \hat{F}(\theta)\right)}\right]}{\log \kappa}, \qquad \kappa = \frac{n}{2\pi \log n},$$

⟦R4|where $n$ is the size of the training split (8072 for 3-vs-5, so $\kappa = 142.8$). The reported D4 is $d_{\mathrm{eff}}/P$; the revision also reports $d_{\mathrm{eff}}/P_{\mathrm{live}}$. The campaigns at four and eight qubits and the revision runs use $n_{\mathrm{data}} = 32$, the twelve-qubit extension $n_{\mathrm{data}} = 384$ after the convergence study.⟧

⟦R4|**D5, centred kernel-target alignment.** On a stratified subsample of $n = 100$ training points, the fidelity kernel of the encoding alone $K_{ij} = \left|\left\langle\phi(x_i)\,\middle|\,\phi(x_j)\right\rangle\right|^2$ and the label matrix $T_{ij} = t_i t_j$ are centred with $H = I - \frac{1}{n}\mathbf{1}\mathbf{1}^\top$, and⟧

$$\mathrm{D5} = \frac{\langle HKH, HTH\rangle_F}{\lVert HKH\rVert_F\,\lVert HTH\rVert_F}.$$

⟦R4|For an identity kernel D5 equals $1/\sqrt{n-1} \approx 0.100$. The kernel-geometry analysis of Section 6.1 uses a separate class-balanced sample of 120 points.⟧ ⟪R4|R4-m10⟫

⟦R4|**D6, Fourier richness.** For one training input $x_0$, feature 0 is replaced by $t = j/64$ for $j = 0, \ldots, 63$, the model output is recorded for 8 parameter draws, and the power spectrum of the mean-removed response is averaged over draws. D6 is the number of non-zero frequencies carrying more than 1% of the total power.⟧

⟦R4|**Preprocessing, success rule and initialization.** Min-max scaling and mean-centring are defined in Section 4.2, the success rule and $L_{\mathrm{early}}$ in Section 3.4, and the QCNN layout in Section 4.1. The smoothed loss-drop rule of Section 6.4 applies the published thresholds to the mini-batch loss curve after a moving average over one epoch of steps (15 steps at 240 samples and batch size 16).⟧

Table: ⟦R4|Table A1. Sampling budgets and hardware-equivalent costs of the diagnostics. P is the number of trainable parameters.⟧

| Diagnostic | Budget | Hardware-equivalent evaluations |
|:---------------|:---------------------------------------------|:----------------------------------------|
| ⟦R4|D1⟧ | ⟦R4|50 initializations × 8 probe parameters⟧ | ⟦R4|800⟧ |
| ⟦R4|D2⟧ | ⟦R4|500 parameter pairs, 75 bins⟧ | ⟦R4|1,000 state preparations⟧ |
| ⟦R4|D3⟧ | ⟦R4|200 parameter draws⟧ | ⟦R4|200 state preparations⟧ |
| ⟦R4|D4⟧ | ⟦R4|20 draws × 32 inputs (384 at 12 qubits)⟧ | ⟦R4|1,280 P (15,360 P at 12 qubits)⟧ |
| ⟦R4|D5⟧ | ⟦R4|100 stratified samples⟧ | ⟦R4|4,950 overlap circuits⟧ |
| ⟦R4|D6⟧ | ⟦R4|8 draws × 64 grid points⟧ | ⟦R4|512⟧ |

# Appendix B. Diagnostic values per configuration ⟪R4|R4-M9, M1⟫

⟦R4|Table B1 gives seed means (five seeds) for the matched-budget pool of Sections 7.2 and 7.5: 3-vs-5, condition N0, depth 4, 240 training samples, 12 epochs, min-max inputs at four and eight qubits and mean-centred inputs at twelve. "Live" is the number of parameters inside the light cone of ⟨Z₀⟩; Table 4 gives the cone qubits. The same values for every run, including the revision studies, are in results/revision_appendix_table.csv and in the per-run cards.⟧

Table: ⟦R4|Table B1. Diagnostics, light cone and outcome per configuration (seed means). n: qubits; amp.: amplitude; re-up.: data re-uploading. D1 is the probe-based campaign value; Acc is mean validation accuracy; Succ is the success rate.⟧

| n | Ansatz | Enc. | P | Live | D1 | D2 | D3 | D4 | D5 | D6 | Acc | Succ |
|----:|:-------|:------|----:|----:|-------:|------:|------:|------:|------:|----:|------:|----:|
| ⟦R4|4⟧ | ⟦R4|HEA⟧ | ⟦R4|basis⟧ | ⟦R4|32⟧ | ⟦R4|19⟧ | ⟦R4|0.0298⟧ | ⟦R4|0.034⟧ | ⟦R4|0.798⟧ | ⟦R4|0.328⟧ | ⟦R4|0.131⟧ | ⟦R4|4.0⟧ | ⟦R4|0.643⟧ | ⟦R4|1.0⟧ |
| ⟦R4|4⟧ | ⟦R4|HEA⟧ | ⟦R4|angle⟧ | ⟦R4|32⟧ | ⟦R4|19⟧ | ⟦R4|0.0278⟧ | ⟦R4|0.034⟧ | ⟦R4|0.798⟧ | ⟦R4|0.317⟧ | ⟦R4|0.288⟧ | ⟦R4|5.8⟧ | ⟦R4|0.844⟧ | ⟦R4|1.0⟧ |
| ⟦R4|4⟧ | ⟦R4|HEA⟧ | ⟦R4|amp.⟧ | ⟦R4|32⟧ | ⟦R4|19⟧ | ⟦R4|0.0234⟧ | ⟦R4|0.034⟧ | ⟦R4|0.798⟧ | ⟦R4|0.303⟧ | ⟦R4|0.227⟧ | ⟦R4|7.0⟧ | ⟦R4|0.840⟧ | ⟦R4|0.8⟧ |
| ⟦R4|4⟧ | ⟦R4|HEA⟧ | ⟦R4|re-up.⟧ | ⟦R4|96⟧ | ⟦R4|83⟧ | ⟦R4|0.0226⟧ | ⟦R4|0.034⟧ | ⟦R4|0.798⟧ | ⟦R4|0.349⟧ | ⟦R4|0.094⟧ | ⟦R4|4.0⟧ | ⟦R4|0.872⟧ | ⟦R4|1.0⟧ |
| ⟦R4|4⟧ | ⟦R4|MPS⟧ | ⟦R4|basis⟧ | ⟦R4|48⟧ | ⟦R4|33⟧ | ⟦R4|0.0570⟧ | ⟦R4|0.178⟧ | ⟦R4|0.657⟧ | ⟦R4|0.281⟧ | ⟦R4|0.131⟧ | ⟦R4|4.0⟧ | ⟦R4|0.772⟧ | ⟦R4|1.0⟧ |
| ⟦R4|4⟧ | ⟦R4|MPS⟧ | ⟦R4|angle⟧ | ⟦R4|48⟧ | ⟦R4|33⟧ | ⟦R4|0.0589⟧ | ⟦R4|0.178⟧ | ⟦R4|0.657⟧ | ⟦R4|0.244⟧ | ⟦R4|0.288⟧ | ⟦R4|5.6⟧ | ⟦R4|0.840⟧ | ⟦R4|1.0⟧ |
| ⟦R4|4⟧ | ⟦R4|MPS⟧ | ⟦R4|amp.⟧ | ⟦R4|48⟧ | ⟦R4|33⟧ | ⟦R4|0.0533⟧ | ⟦R4|0.178⟧ | ⟦R4|0.657⟧ | ⟦R4|0.210⟧ | ⟦R4|0.227⟧ | ⟦R4|7.0⟧ | ⟦R4|0.832⟧ | ⟦R4|1.0⟧ |
| ⟦R4|4⟧ | ⟦R4|MPS⟧ | ⟦R4|re-up.⟧ | ⟦R4|144⟧ | ⟦R4|129⟧ | ⟦R4|0.0240⟧ | ⟦R4|0.178⟧ | ⟦R4|0.657⟧ | ⟦R4|0.247⟧ | ⟦R4|0.094⟧ | ⟦R4|4.6⟧ | ⟦R4|0.863⟧ | ⟦R4|1.0⟧ |
| ⟦R4|4⟧ | ⟦R4|QCNN⟧ | ⟦R4|basis⟧ | ⟦R4|18⟧ | ⟦R4|18⟧ | ⟦R4|0.0612⟧ | ⟦R4|0.078⟧ | ⟦R4|0.462⟧ | ⟦R4|0.503⟧ | ⟦R4|0.131⟧ | ⟦R4|4.0⟧ | ⟦R4|0.780⟧ | ⟦R4|1.0⟧ |
| ⟦R4|4⟧ | ⟦R4|QCNN⟧ | ⟦R4|angle⟧ | ⟦R4|18⟧ | ⟦R4|18⟧ | ⟦R4|0.0618⟧ | ⟦R4|0.078⟧ | ⟦R4|0.462⟧ | ⟦R4|0.449⟧ | ⟦R4|0.288⟧ | ⟦R4|5.4⟧ | ⟦R4|0.839⟧ | ⟦R4|1.0⟧ |
| ⟦R4|4⟧ | ⟦R4|QCNN⟧ | ⟦R4|amp.⟧ | ⟦R4|18⟧ | ⟦R4|18⟧ | ⟦R4|0.0578⟧ | ⟦R4|0.078⟧ | ⟦R4|0.462⟧ | ⟦R4|0.360⟧ | ⟦R4|0.227⟧ | ⟦R4|7.0⟧ | ⟦R4|0.812⟧ | ⟦R4|1.0⟧ |
| ⟦R4|4⟧ | ⟦R4|QCNN⟧ | ⟦R4|re-up.⟧ | ⟦R4|54⟧ | ⟦R4|54⟧ | ⟦R4|0.0244⟧ | ⟦R4|0.078⟧ | ⟦R4|0.462⟧ | ⟦R4|0.505⟧ | ⟦R4|0.094⟧ | ⟦R4|4.0⟧ | ⟦R4|0.854⟧ | ⟦R4|1.0⟧ |
| ⟦R4|8⟧ | ⟦R4|HEA⟧ | ⟦R4|basis⟧ | ⟦R4|64⟧ | ⟦R4|19⟧ | ⟦R4|0.0116⟧ | ⟦R4|0.004⟧ | ⟦R4|0.936⟧ | ⟦R4|0.181⟧ | ⟦R4|0.106⟧ | ⟦R4|4.0⟧ | ⟦R4|0.661⟧ | ⟦R4|1.0⟧ |
| ⟦R4|8⟧ | ⟦R4|HEA⟧ | ⟦R4|angle⟧ | ⟦R4|64⟧ | ⟦R4|19⟧ | ⟦R4|0.0108⟧ | ⟦R4|0.004⟧ | ⟦R4|0.936⟧ | ⟦R4|0.188⟧ | ⟦R4|0.282⟧ | ⟦R4|5.4⟧ | ⟦R4|0.828⟧ | ⟦R4|1.0⟧ |
| ⟦R4|8⟧ | ⟦R4|HEA⟧ | ⟦R4|amp.⟧ | ⟦R4|64⟧ | ⟦R4|19⟧ | ⟦R4|0.0099⟧ | ⟦R4|0.004⟧ | ⟦R4|0.936⟧ | ⟦R4|0.072⟧ | ⟦R4|0.129⟧ | ⟦R4|7.0⟧ | ⟦R4|0.537⟧ | ⟦R4|0.0⟧ |
| ⟦R4|8⟧ | ⟦R4|HEA⟧ | ⟦R4|re-up.⟧ | ⟦R4|192⟧ | ⟦R4|135⟧ | ⟦R4|0.0010⟧ | ⟦R4|0.004⟧ | ⟦R4|0.936⟧ | ⟦R4|0.214⟧ | ⟦R4|0.121⟧ | ⟦R4|3.6⟧ | ⟦R4|0.904⟧ | ⟦R4|1.0⟧ |
| ⟦R4|8⟧ | ⟦R4|MPS⟧ | ⟦R4|basis⟧ | ⟦R4|112⟧ | ⟦R4|36⟧ | ⟦R4|0.0180⟧ | ⟦R4|0.075⟧ | ⟦R4|0.773⟧ | ⟦R4|0.156⟧ | ⟦R4|0.106⟧ | ⟦R4|4.0⟧ | ⟦R4|0.769⟧ | ⟦R4|1.0⟧ |
| ⟦R4|8⟧ | ⟦R4|MPS⟧ | ⟦R4|angle⟧ | ⟦R4|112⟧ | ⟦R4|36⟧ | ⟦R4|0.0216⟧ | ⟦R4|0.075⟧ | ⟦R4|0.773⟧ | ⟦R4|0.138⟧ | ⟦R4|0.282⟧ | ⟦R4|5.2⟧ | ⟦R4|0.864⟧ | ⟦R4|1.0⟧ |
| ⟦R4|8⟧ | ⟦R4|MPS⟧ | ⟦R4|amp.⟧ | ⟦R4|112⟧ | ⟦R4|36⟧ | ⟦R4|0.0155⟧ | ⟦R4|0.075⟧ | ⟦R4|0.773⟧ | ⟦R4|0.049⟧ | ⟦R4|0.129⟧ | ⟦R4|7.0⟧ | ⟦R4|0.513⟧ | ⟦R4|0.0⟧ |
| ⟦R4|8⟧ | ⟦R4|MPS⟧ | ⟦R4|re-up.⟧ | ⟦R4|336⟧ | ⟦R4|245⟧ | ⟦R4|0.0025⟧ | ⟦R4|0.075⟧ | ⟦R4|0.773⟧ | ⟦R4|0.130⟧ | ⟦R4|0.121⟧ | ⟦R4|3.8⟧ | ⟦R4|0.902⟧ | ⟦R4|1.0⟧ |
| ⟦R4|8⟧ | ⟦R4|QCNN⟧ | ⟦R4|basis⟧ | ⟦R4|42⟧ | ⟦R4|42⟧ | ⟦R4|0.0201⟧ | ⟦R4|0.101⟧ | ⟦R4|0.515⟧ | ⟦R4|0.450⟧ | ⟦R4|0.106⟧ | ⟦R4|4.0⟧ | ⟦R4|0.789⟧ | ⟦R4|1.0⟧ |
| ⟦R4|8⟧ | ⟦R4|QCNN⟧ | ⟦R4|angle⟧ | ⟦R4|42⟧ | ⟦R4|42⟧ | ⟦R4|0.0217⟧ | ⟦R4|0.101⟧ | ⟦R4|0.515⟧ | ⟦R4|0.358⟧ | ⟦R4|0.282⟧ | ⟦R4|5.2⟧ | ⟦R4|0.860⟧ | ⟦R4|1.0⟧ |
| ⟦R4|8⟧ | ⟦R4|QCNN⟧ | ⟦R4|amp.⟧ | ⟦R4|42⟧ | ⟦R4|42⟧ | ⟦R4|0.0186⟧ | ⟦R4|0.101⟧ | ⟦R4|0.515⟧ | ⟦R4|0.137⟧ | ⟦R4|0.129⟧ | ⟦R4|7.0⟧ | ⟦R4|0.674⟧ | ⟦R4|0.2⟧ |
| ⟦R4|8⟧ | ⟦R4|QCNN⟧ | ⟦R4|re-up.⟧ | ⟦R4|126⟧ | ⟦R4|126⟧ | ⟦R4|0.0027⟧ | ⟦R4|0.101⟧ | ⟦R4|0.515⟧ | ⟦R4|0.294⟧ | ⟦R4|0.121⟧ | ⟦R4|3.6⟧ | ⟦R4|0.878⟧ | ⟦R4|1.0⟧ |
| ⟦R4|12⟧ | ⟦R4|HEA⟧ | ⟦R4|basis⟧ | ⟦R4|96⟧ | ⟦R4|19⟧ | ⟦R4|0.0083⟧ | ⟦R4|0.000⟧ | ⟦R4|0.958⟧ | ⟦R4|0.149⟧ | ⟦R4|0.103⟧ | ⟦R4|4.0⟧ | ⟦R4|0.658⟧ | ⟦R4|0.8⟧ |
| ⟦R4|12⟧ | ⟦R4|HEA⟧ | ⟦R4|angle⟧ | ⟦R4|96⟧ | ⟦R4|19⟧ | ⟦R4|0.0095⟧ | ⟦R4|0.000⟧ | ⟦R4|0.958⟧ | ⟦R4|0.216⟧ | ⟦R4|0.100⟧ | ⟦R4|5.6⟧ | ⟦R4|0.520⟧ | ⟦R4|0.0⟧ |
| ⟦R4|12⟧ | ⟦R4|HEA⟧ | ⟦R4|amp.⟧ | ⟦R4|96⟧ | ⟦R4|19⟧ | ⟦R4|0.0083⟧ | ⟦R4|0.000⟧ | ⟦R4|0.958⟧ | ⟦R4|0.021⟧ | ⟦R4|0.175⟧ | ⟦R4|7.0⟧ | ⟦R4|0.530⟧ | ⟦R4|0.0⟧ |
| ⟦R4|12⟧ | ⟦R4|HEA⟧ | ⟦R4|re-up.⟧ | ⟦R4|288⟧ | ⟦R4|155⟧ | ⟦R4|0.0009⟧ | ⟦R4|0.000⟧ | ⟦R4|0.958⟧ | ⟦R4|0.495⟧ | ⟦R4|0.100⟧ | ⟦R4|4.0⟧ | ⟦R4|0.505⟧ | ⟦R4|0.0⟧ |
| ⟦R4|12⟧ | ⟦R4|MPS⟧ | ⟦R4|basis⟧ | ⟦R4|176⟧ | ⟦R4|36⟧ | ⟦R4|0.0168⟧ | ⟦R4|0.008⟧ | ⟦R4|0.807⟧ | ⟦R4|0.124⟧ | ⟦R4|0.103⟧ | ⟦R4|4.0⟧ | ⟦R4|0.757⟧ | ⟦R4|1.0⟧ |
| ⟦R4|12⟧ | ⟦R4|MPS⟧ | ⟦R4|angle⟧ | ⟦R4|176⟧ | ⟦R4|36⟧ | ⟦R4|0.0170⟧ | ⟦R4|0.008⟧ | ⟦R4|0.807⟧ | ⟦R4|0.151⟧ | ⟦R4|0.100⟧ | ⟦R4|5.4⟧ | ⟦R4|0.505⟧ | ⟦R4|0.2⟧ |
| ⟦R4|12⟧ | ⟦R4|MPS⟧ | ⟦R4|amp.⟧ | ⟦R4|176⟧ | ⟦R4|36⟧ | ⟦R4|0.0177⟧ | ⟦R4|0.008⟧ | ⟦R4|0.807⟧ | ⟦R4|0.014⟧ | ⟦R4|0.175⟧ | ⟦R4|7.0⟧ | ⟦R4|0.518⟧ | ⟦R4|0.0⟧ |
| ⟦R4|12⟧ | ⟦R4|MPS⟧ | ⟦R4|re-up.⟧ | ⟦R4|528⟧ | ⟦R4|297⟧ | ⟦R4|0.0024⟧ | ⟦R4|0.008⟧ | ⟦R4|0.807⟧ | ⟦R4|0.296⟧ | ⟦R4|0.100⟧ | ⟦R4|4.0⟧ | ⟦R4|0.489⟧ | ⟦R4|0.0⟧ |
| ⟦R4|12⟧ | ⟦R4|QCNN⟧ | ⟦R4|basis⟧ | ⟦R4|66⟧ | ⟦R4|66⟧ | ⟦R4|0.0119⟧ | ⟦R4|0.016⟧ | ⟦R4|0.515⟧ | ⟦R4|0.532⟧ | ⟦R4|0.103⟧ | ⟦R4|4.0⟧ | ⟦R4|0.736⟧ | ⟦R4|1.0⟧ |
| ⟦R4|12⟧ | ⟦R4|QCNN⟧ | ⟦R4|angle⟧ | ⟦R4|66⟧ | ⟦R4|66⟧ | ⟦R4|0.0114⟧ | ⟦R4|0.016⟧ | ⟦R4|0.515⟧ | ⟦R4|0.662⟧ | ⟦R4|0.100⟧ | ⟦R4|5.8⟧ | ⟦R4|0.501⟧ | ⟦R4|0.0⟧ |
| ⟦R4|12⟧ | ⟦R4|QCNN⟧ | ⟦R4|amp.⟧ | ⟦R4|66⟧ | ⟦R4|66⟧ | ⟦R4|0.0071⟧ | ⟦R4|0.016⟧ | ⟦R4|0.515⟧ | ⟦R4|0.341⟧ | ⟦R4|0.175⟧ | ⟦R4|7.0⟧ | ⟦R4|0.739⟧ | ⟦R4|1.0⟧ |
| ⟦R4|12⟧ | ⟦R4|QCNN⟧ | ⟦R4|re-up.⟧ | ⟦R4|198⟧ | ⟦R4|198⟧ | ⟦R4|0.0009⟧ | ⟦R4|0.016⟧ | ⟦R4|0.515⟧ | ⟦R4|0.767⟧ | ⟦R4|0.100⟧ | ⟦R4|4.2⟧ | ⟦R4|0.488⟧ | ⟦R4|0.0⟧ |

# References

[1] J. Preskill, "Quantum computing in the NISQ era and beyond," *Quantum*, vol. 2, p. 79, 2018, doi: 10.22331/q-2018-08-06-79.

[2] K. Mitarai, M. Negoro, M. Kitagawa, and K. Fujii, "Quantum circuit learning," *Phys. Rev. A*, vol. 98, no. 3, p. 032309, 2018, doi: 10.1103/PhysRevA.98.032309.

[3] V. Havlíček, A. D. Córcoles, K. Temme, A. W. Harrow, A. Kandala, J. M. Chow, and J. M. Gambetta, "Supervised learning with quantum-enhanced feature spaces," *Nature*, vol. 567, no. 7747, pp. 209–212, 2019, doi: 10.1038/s41586-019-0980-2.

[4] M. Schuld and N. Killoran, "Quantum machine learning in feature Hilbert spaces," *Phys. Rev. Lett.*, vol. 122, no. 4, p. 040504, 2019, doi: 10.1103/PhysRevLett.122.040504.

[5] J. R. McClean, S. Boixo, V. N. Smelyanskiy, R. Babbush, and H. Neven, "Barren plateaus in quantum neural network training landscapes," *Nat. Commun.*, vol. 9, no. 1, p. 4812, 2018, doi: 10.1038/s41467-018-07090-4.

[6] M. Cerezo, A. Sone, T. Volkoff, L. Cincio, and P. J. Coles, "Cost function dependent barren plateaus in shallow parametrized quantum circuits," *Nat. Commun.*, vol. 12, no. 1, p. 1791, 2021, doi: 10.1038/s41467-021-21728-w.

[7] S. Wang, E. Fontana, M. Cerezo, K. Sharma, A. Sone, L. Cincio, and P. J. Coles, "Noise-induced barren plateaus in variational quantum algorithms," *Nat. Commun.*, vol. 12, no. 1, p. 6961, 2021, doi: 10.1038/s41467-021-27045-6.

[8] E. R. Anschuetz and B. T. Kiani, "Quantum variational algorithms are swamped with traps," *Nat. Commun.*, vol. 13, no. 1, p. 7760, 2022, doi: 10.1038/s41467-022-35364-5.

[9] S. Sim, P. D. Johnson, and A. Aspuru-Guzik, "Expressibility and entangling capability of parameterized quantum circuits for hybrid quantum-classical algorithms," *Adv. Quantum Technol.*, vol. 2, no. 12, p. 1900070, 2019, doi: 10.1002/qute.201900070.

[10] Z. Holmes, K. Sharma, M. Cerezo, and P. J. Coles, "Connecting ansatz expressibility to gradient magnitudes and barren plateaus," *PRX Quantum*, vol. 3, no. 1, p. 010313, 2022, doi: 10.1103/PRXQuantum.3.010313.

[11] M. Schuld, R. Sweke, and J. J. Meyer, "Effect of data encoding on the expressive power of variational quantum-machine-learning models," *Phys. Rev. A*, vol. 103, no. 3, p. 032430, 2021, doi: 10.1103/PhysRevA.103.032430.

[12] A. Pérez-Salinas, A. Cervera-Lierta, E. Gil-Fuster, and J. I. Latorre, "Data re-uploading for a universal quantum classifier," *Quantum*, vol. 4, p. 226, 2020, doi: 10.22331/q-2020-02-06-226.

[13] R. LaRose and B. Coyle, "Robust data encodings for quantum classifiers," *Phys. Rev. A*, vol. 102, no. 3, p. 032420, 2020, doi: 10.1103/PhysRevA.102.032420.

[14] Z. He, M. Deng, S. Zheng, L. Li, and H. Situ, "Training-free quantum architecture search," *Proc. AAAI Conf. Artif. Intell.*, vol. 38, no. 11, pp. 12420–12428, 2024, doi: 10.1609/aaai.v38i11.29135.

[15] Z. He, Z. Li, H. Situ, Q. Li, J. Shi, and L. Li, "Adaptive fusion of training-free proxies for quantum architecture search," *Phys. Rev. Applied*, vol. 24, p. 024074, 2025, doi: 10.1103/rbhx-3fjd.

[16] A. C. Nakhl, T. Quella, and M. Usman, "Calibrating the role of entanglement in variational quantum circuits," *Phys. Rev. A*, vol. 109, no. 3, p. 032413, 2024, doi: 10.1103/PhysRevA.109.032413.

[17] M. H. Cheng, K. E. Khosla, C. N. Self, M. Lin, B. X. Li, A. C. Medina, and M. S. Kim, "Clifford circuit initialization for variational quantum algorithms," *Phys. Rev. A*, vol. 111, no. 6, p. 062413, 2025, doi: 10.1103/PhysRevA.111.062413.

[18] ⟦R1|X. Wang, Y. Wang, and R. Wu, "Beyond MNIST: Limitations of amplitude encoding on quantum classification," in *Advances in Neural Information Processing Systems (NeurIPS 2026)*, 2026; earlier version: X. Wang, Y. Wang, B. Qi, and R. Wu, arXiv:2503.01545, 2025.⟧ ⟪R1|R1⟫

[19] M. Schuld and N. Killoran, "Is quantum advantage the right goal for quantum machine learning?" *PRX Quantum*, vol. 3, no. 3, p. 030101, 2022, doi: 10.1103/PRXQuantum.3.030101.

[20] N. Cristianini, J. Shawe-Taylor, A. Elisseeff, and J. Kandola, "On kernel-target alignment," in *Advances in Neural Information Processing Systems*, vol. 14, MIT Press, 2001, pp. 367–373.

[21] H.-Y. Huang, M. Broughton, M. Mohseni, R. Babbush, S. Boixo, H. Neven, and J. R. McClean, "Power of data in quantum machine learning," *Nat. Commun.*, vol. 12, no. 1, p. 2631, 2021, doi: 10.1038/s41467-021-22539-9.

[22] A. Abbas, D. Sutter, C. Zoufal, A. Lucchi, A. Figalli, and S. Woerner, "The power of quantum neural networks," *Nat. Comput. Sci.*, vol. 1, no. 6, pp. 403–409, 2021, doi: 10.1038/s43588-021-00084-1.

[23] J. Stokes, J. Izaac, N. Killoran, and G. Carleo, "Quantum natural gradient," *Quantum*, vol. 4, p. 269, 2020, doi: 10.22331/q-2020-05-25-269.

[24] E. Gil-Fuster, J. Eisert, and C. Bravo-Prieto, "Understanding quantum machine learning also requires rethinking generalization," *Nat. Commun.*, vol. 15, no. 1, p. 2277, 2024, doi: 10.1038/s41467-024-45882-z.

[25] M. Schuld, V. Bergholm, C. Gogolin, J. Izaac, and N. Killoran, "Evaluating analytic gradients on quantum hardware," *Phys. Rev. A*, vol. 99, no. 3, p. 032331, 2019, doi: 10.1103/PhysRevA.99.032331.

[26] A. Kandala, K. Temme, A. D. Córcoles, A. Mezzacapo, J. M. Chow, and J. M. Gambetta, "Error mitigation extends the computational reach of a noisy quantum processor," *Nature*, vol. 567, no. 7749, pp. 491–495, 2019, doi: 10.1038/s41586-019-1040-7.

[27] J. Liu, F. Wilde, A. A. Mele, X. Jin, L. Jiang, and J. Eisert, "Stochastic noise can be helpful for variational quantum algorithms," *Phys. Rev. A*, vol. 111, no. 5, p. 052441, 2025, doi: 10.1103/PhysRevA.111.052441.

[28] E. Recio-Armengol, J. Eisert, and J. J. Meyer, "Single-shot quantum machine learning," *Phys. Rev. A*, vol. 111, no. 4, p. 042420, 2025, doi: 10.1103/PhysRevA.111.042420.

[29] A. Kandala, A. Mezzacapo, K. Temme, M. Takita, M. Brink, J. M. Chow, and J. M. Gambetta, "Hardware-efficient variational quantum eigensolver for small molecules and quantum magnets," *Nature*, vol. 549, no. 7671, pp. 242–246, 2017, doi: 10.1038/nature23879.

[30] W. Huggins, P. Patil, B. Mitchell, K. B. Whaley, and E. M. Stoudenmire, "Towards quantum machine learning with tensor networks," *Quantum Sci. Technol.*, vol. 4, no. 2, p. 024001, 2019, doi: 10.1088/2058-9565/aaea94.

[31] I. Cong, S. Choi, and M. D. Lukin, "Quantum convolutional neural networks," *Nat. Phys.*, vol. 15, no. 12, pp. 1273–1278, 2019, doi: 10.1038/s41567-019-0648-8.

[32] A. Pesah, M. Cerezo, S. Wang, T. Volkoff, A. T. Sornborger, and P. J. Coles, "Absence of barren plateaus in quantum convolutional neural networks," *Phys. Rev. X*, vol. 11, no. 4, p. 041011, 2021, doi: 10.1103/PhysRevX.11.041011.

[33] Y. LeCun, L. Bottou, Y. Bengio, and P. Haffner, "Gradient-based learning applied to document recognition," *Proc. IEEE*, vol. 86, no. 11, pp. 2278–2324, 1998, doi: 10.1109/5.726791.

[34] V. Bergholm, J. Izaac, M. Schuld, C. Gogolin, and N. Killoran, "PennyLane: Automatic differentiation of hybrid quantum-classical computations," arXiv:1811.04968, 2018, doi: 10.48550/arXiv.1811.04968.

[35] ⟦R1|J. Bowles, S. Ahmed, and M. Schuld, "Better than classical? The subtle art of benchmarking quantum machine learning models," arXiv:2403.07059, 2024, doi: 10.48550/arXiv.2403.07059.⟧ ⟪R1|R1; R3; R4-m15⟫

[36] ⟦R1|M. Larocca, S. Thanasilp, S. Wang, K. Sharma, J. Biamonte, P. J. Coles, L. Cincio, J. R. McClean, Z. Holmes, and M. Cerezo, "Barren plateaus in variational quantum computing," *Nat. Rev. Phys.*, vol. 7, no. 4, pp. 174–189, 2025, doi: 10.1038/s42254-025-00813-9.⟧ ⟪R1|R1; R3⟫

[37] ⟦R1|M. Ragone, B. N. Bakalov, F. Sauvage, A. F. Kemper, C. Ortiz Marrero, M. Larocca, and M. Cerezo, "A Lie algebraic theory of barren plateaus for deep parameterized quantum circuits," *Nat. Commun.*, vol. 15, p. 7172, 2024, doi: 10.1038/s41467-024-49909-3.⟧ ⟪R1|R1; R3⟫

[38] ⟦R1|S. Thanasilp, S. Wang, M. Cerezo, and Z. Holmes, "Exponential concentration in quantum kernel methods," *Nat. Commun.*, vol. 15, p. 5200, 2024, doi: 10.1038/s41467-024-49287-w.⟧ ⟪R1|R1; R3; R4-m15⟫

[39] ⟦R1|M. Cerezo, M. Larocca, D. García-Martín, N. L. Diaz, P. Braccia, E. Fontana, M. S. Rudolph, P. Bermejo, A. Ijaz, S. Thanasilp, E. R. Anschuetz, and Z. Holmes, "Does provable absence of barren plateaus imply classical simulability?" *Nat. Commun.*, vol. 16, p. 7907, 2025, doi: 10.1038/s41467-025-63099-6.⟧ ⟪R1|R1; R3⟫

[40] ⟦R1|P. Bermejo, P. Braccia, M. S. Rudolph, Z. Holmes, L. Cincio, and M. Cerezo, "Quantum convolutional neural networks are effectively classically simulable," *PRX Quantum*, vol. 7, p. 020304, 2026, doi: 10.1103/8qt9-72ts.⟧ ⟪R1|R1⟫

[41] ⟦R1|J. Schnabel and M. Roth, "Quantum kernel methods under scrutiny: a benchmarking study," *Quantum Mach. Intell.*, vol. 7, no. 1, p. 58, 2025, doi: 10.1007/s42484-025-00273-5.⟧ ⟪R1|R1⟫
