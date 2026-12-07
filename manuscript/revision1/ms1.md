---
title: 'Pre-training diagnostics do not predict training outcomes across data encodings: a preregistered benchmark of variational quantum classifiers ⟪R4|new title: R4-M10, R3⟫'
---

::: {custom-style="Author"}
Ömer Doğan¹\*, İlyas Özer¹
:::

::: {custom-style="Author"}
¹ Department of Computer Engineering, Bandırma Onyedi Eylül University, Balıkesir, Turkey
:::

::: {custom-style="Author"}
\*Corresponding author: odogan@bandirma.edu.tr
:::

<!--HLONLY-->
::: {custom-style="Author"}
⟦R4|Revision 1, prepared in response to the reviewer reports on MLST-105986. In this copy, new or changed text is coloured by the reviewer whose comment it answers: Referee 1 green, Referee 2 purple, Referee 3 orange, Referee 4 red. Bracketed tags give the comment number used in the response letter.⟧
:::
<!--/HLONLY-->

# Abstract

⟦R4|Choosing an ansatz and a data encoding for a variational quantum classifier usually requires training every candidate. We tested whether six inexpensive pre-training diagnostics (gradient variance, expressibility, entangling capability, effective dimension, kernel-target alignment and Fourier richness) can replace that search. The evidence comprises 1,610 simulated training runs of three ansatz families and four encodings at four, eight and twelve qubits on two binary MNIST tasks; 1,070 of these runs were preregistered. The answer is negative. An exploratory leave-one-configuration-out AUROC of 0.99 reflected encoding identity. When a whole encoding was held out, the battery reached 0.467 on a pool of four- and eight-qubit runs and 0.573 on a pool spanning all three register sizes, where register size alone scored 0.867. Within-scale correlations between diagnostics and accuracy changed sign between the two tasks. Two artefacts of the design explain results that had looked like mechanisms. With the single-qubit readout ⟨Z₀⟩ and depth 4, the hardware-efficient and MPS circuits depend on at most 19 and 36 parameters at every register size, so much of the apparent fall in gradient variance with scale is dilution by parameters whose gradient is identically zero. The apparent reversal of the encoding ranking at twelve qubits was caused by unscaled mean-centred inputs, not by register size: with inputs scaled to [0, 1], angle and re-uploading encodings reached 0.877 mean validation accuracy at twelve qubits, and with mean-centred inputs they fell to 0.512 at eight. The diagnostics cost 0.05, 0.20 and 3.1 times one training run at the three sizes, and the selected quantum model trailed the best classical model on held-out test data at every size. Benchmarks of this kind need category-held-out validation with register-size baselines, readouts whose light cone covers the register, bounded and harmonized preprocessing, and an explicit account of the training cost that a diagnostic saves.⟧ ⟪R4|R4-M10, M2, M3, M8; R3; R2-2⟫

**Keywords:** quantum machine learning; variational quantum classifiers; barren plateaus; trainability diagnostics; data encoding; benchmarking; negative results; preregistration

# 1. Introduction

Hybrid quantum-classical machine learning (QML) is a widely studied paradigm for exploring what noisy intermediate-scale quantum (NISQ) devices may contribute to learning tasks before fault-tolerant hardware becomes available [1]. In the standard workflow, a parametrized quantum circuit encodes classical data into quantum states, applies trainable unitary operations, and returns measured expectation values to a classical optimizer that updates the circuit parameters [2]. Variants of this loop underlie quantum neural networks, variational classifiers, and quantum kernel methods [3], [4].

A persistent obstacle in this workflow is that its two most consequential design decisions, the choice of ansatz and the choice of data encoding, are typically made before any evidence about their suitability is available, and are validated only by running the full, expensive training loop. Barren plateaus cause gradients to vanish exponentially in qubit count for broad classes of random circuits [5], ⟦R1|and recent work has reviewed their sources [36] and unified expressiveness, entanglement, observable locality and noise in a Lie-algebraic theory [37]⟧ ⟪R1|R1; R3⟫, with cost-function locality [6], hardware noise [7], and optimization traps [8] further constraining the region of configurations that can actually be trained. Expressibility analyses show that highly expressive circuit families are the ones most prone to flat optimization landscapes [9], [10], and encoding studies show that the data map alone can change the accessible function class of the model even when the trainable ansatz is held fixed [11], [12], [13].

Inexpensive model selection before training is not new. Training-free quantum architecture search has combined path- and expressibility-based proxies [14], and later work fused multiple proxies across tasks and search spaces [15]. Complementary work studies entanglement–trainability relationships and initialization strategies [16], [17], and recent theory shows that amplitude encoding can concentrate class-averaged states and keep predictions close to random guessing [18]. ⟦R4|The question we ask is narrower: whether a fixed battery of such descriptors, computed before training, can tell a practitioner which ansatz–encoding combinations will train when the encoding being evaluated was not part of the data used to build the selection rule.⟧ ⟪R4|R4-M10⟫

⟦R4|We answer it with a preregistered benchmark and report a negative result. Three ansatz families and four encodings are crossed at four, eight and twelve qubits on two binary MNIST tasks. Six diagnostics are recorded for every training run, together with their hardware-equivalent cost, and their predictive value is tested against held-out encodings, identity baselines and a register-size baseline. Several findings that looked like mechanisms in our first analysis turned out to be properties of the experimental design. We report them as such, because the same design choices are common in the literature.⟧ ⟪R4|R4-M10; R3⟫

⟦R4|The study leads to five practices for benchmarks of pre-training diagnostics, which we place here because they are the main methodological result:⟧ ⟪R4|R4-M10⟫

1. ⟦R4|Validate by holding out whole categories (encodings, ansätze, tasks), and compare against a register-size-only baseline and a permutation null computed under the same pooling. Pooling predictions across folds with different base rates biases the area under the ROC curve (AUROC) downwards, so below-chance identity baselines are a property of the procedure (Section 6.3).⟧ ⟪R4|R4-M3⟫

2. ⟦R4|Report the backward light cone of the readout observable. With ⟨Z₀⟩ and fixed depth, most parameters of the hardware-efficient and MPS ansätze have identically zero gradient, and register size becomes partly nominal (Section 5.3).⟧ ⟪R4|R4-M1⟫

3. ⟦R4|Use bounded preprocessing for rotation encodings and keep it identical across scales. Unscaled mean-centred inputs sent to RY(πx) gates produced a near-identity kernel, memorization and chance-level validation accuracy at both eight and twelve qubits (Section 7.2).⟧ ⟪R4|R4-M2⟫

4. ⟦R2|Separate optimization failure, limited fitting and generalization failure, and define each with a noise-robust criterion. In our runs, amplitude-encoded failures were optimization or fitting failures and the failures of rotation encodings with unscaled inputs were generalization failures. Diagnostics motivated by the optimization landscape cannot be expected to predict the second kind (Sections 3.4 and 6.4).⟧ ⟪R2|R2-1; R4-M5⟫

5. ⟦R2|Charge the diagnostics to the same ledger as training and state the net saving. At twelve qubits the battery, with an effective-dimension budget large enough to converge, cost 3.1 training runs per configuration, more than any selection rule could save (Sections 3.3 and 9.1).⟧ ⟪R2|R2-5; R3⟫

⟦R4|Section 2 reviews related work. Section 3 defines the diagnostics, the cost ledger and the outcome definitions, and Section 4 the design and the five registrations. Section 5 reports the exploratory four- and eight-qubit campaigns and the light-cone analysis, Section 6 the preregistered confirmatory controls at eight qubits, and Section 7 the twelve-qubit extension together with the controls added in this revision. Section 8 reports held-out testing, the hardware check and the trajectory audit, and Section 9 discusses what the results imply. Appendix A gives every definition needed to reproduce the analysis and Appendix B the diagnostic values of every configuration.⟧ ⟪R4|R4-M9, M10⟫

# 2. Related work

## 2.1 Barren plateaus and trainability

Barren-plateau theory links exponentially vanishing cost-function gradients to sufficiently random circuits, global costs, depth, noise, and data-dependent constructions [5]–[8]. ⟦R1|A recent review organizes these sources and the methods proposed to avoid them [36], and a Lie-algebraic theory gives the loss variance of deep circuits in terms of the dimension of the dynamical Lie algebra of the generators, covering expressiveness, initial-state entanglement, observable locality and certain noise models in one expression [37]. The same structure that removes barren plateaus often confines the computation to a small subspace that can be simulated classically [39]; quantum convolutional neural networks (QCNNs), one of our three ansatz families, have been shown to be effectively classically simulable on the datasets on which they are usually benchmarked [40].⟧ ⟪R1|R1; R3⟫ Expressibility and entangling capability were introduced as training-free ansatz descriptors [9], while subsequent work showed that excessive expressibility can coincide with gradient concentration [10]. ⟦R4|These results concern the optimization landscape. Our outcome label also depends on validation accuracy, so Section 3.4 separates the two.⟧ ⟪R2|R2-1⟫

## 2.2 Encodings, kernels and concentration

Encoding is part of the hypothesis class rather than neutral preprocessing: Fourier analyses characterize accessible function classes [11], [12], and quantum-kernel work shows that data maps determine geometry, concentration, and learnability [13], [20]. ⟦R1|Fidelity kernels can concentrate exponentially in the number of qubits through expressive embeddings, global measurements, entanglement and noise, in which case an exponential number of shots is needed to resolve kernel entries [38]. Amplitude encoding has a related concentration effect on class-averaged states that holds regardless of training [18]. A large benchmarking study of fidelity and projected quantum kernels identified the feature-scaling (bandwidth) hyperparameter as one of the most important for performance [41].⟧ ⟪R1|R1; R3; R4-m15⟫ ⟦R4|The last point bears directly on our twelve-qubit results, where the scale of the inputs, not the register size, decided whether rotation encodings learned (Section 7.2).⟧ ⟪R4|R4-M2⟫ Information-geometric approaches connect gradients and effective dimension to optimization, capacity, and generalization [21], [22], [23], [24], although numerical estimates depend on sampling.

## 2.3 Benchmarking practice

Perspective and benchmarking work has emphasized that claims of practical quantum advantage require careful comparison with strong classical alternatives and explicit attention to the role of data [19], [21]. ⟦R1|A systematic study of popular QML models on a common set of tasks found that out-of-the-box classical models outperformed the quantum classifiers and that removing entanglement often gave equal or better performance, and it showed how much such conclusions depend on benchmark design choices [35].⟧ ⟪R1|R1; R3; R4-m15⟫ Noise and mitigation further change both outcomes and evaluation cost [7], [25], [26], [27], and shot-frugal training [28] shows why measurement budgets belong in model selection.

## 2.4 The gap addressed by this work

The literature supplies training-free search procedures, performance predictors, and multi-proxy methods [14], [15], as well as theory on encoding-induced concentration [18], [38]. What remains insufficiently tested is whether a fixed diagnostic battery transfers across heterogeneous ansatz–encoding categories when its own cost, estimator convergence, protected testing, and identity confounds are audited together. ⟦R3|Many of the individual effects we observe are expected from the theory above (gradient dilution, kernel concentration, amplitude concentration). The contribution is to measure, under preregistration, how much these known effects leave for a pre-training selection rule to exploit in a realistic benchmark, and to show which design choices make such benchmarks misleading.⟧ ⟪R3|R3⟫

# 3. Diagnostic framework

## 3.1 Model, readout and light cone

We consider supervised classification with a training set $\{(x_i, y_i)\}_{i=1}^{n}$, $x_i \in \mathbb{R}^d$. A configuration is a pair $(A, E)$ of an ansatz family $A$ and an encoding $E$, instantiated at a given qubit count $n_q$ and depth $L$. The model prepares the state $\rho(x;\theta) = U(\theta) E(x) \rho_0 E(x)^\dagger U(\theta)^\dagger$, where $E(x)$ is the encoding circuit, $U(\theta)$ the trainable circuit with parameter vector $\theta \in \mathbb{R}^P$, and $\rho_0 = \left|0\ldots0\right\rangle\left\langle0\ldots0\right|$. The scalar model output is

$$f(x;\theta) = \mathrm{Tr}\left[Z_0\, \rho(x;\theta)\right] \in [-1, 1],$$

where $Z_0$ is the Pauli-Z observable on the first qubit; binary labels $y \in \{0,1\}$ are mapped to targets $t = 2y-1$ and the decision rule is $\mathrm{sign}(f)$. For the data re-uploading encoding, the circuit interleaves $R = 3$ encoding blocks with $R$ trainable blocks, so $P$ is multiplied by $R$. Training minimizes the empirical risk $\hat{R}(\theta) = \frac{1}{n}\sum_i (f(x_i;\theta) - t_i)^2$.

⟦R4|Because the output is a single-qubit expectation value, only gates inside the backward light cone of $Z_0$ can change it. For a circuit $U$ built from nearest-neighbour two-qubit gates, the light cone grows by at most one qubit per entangling layer. A parameter outside the cone has an identically zero gradient, and an input feature loaded on a qubit outside the cone cannot influence the prediction. We call the parameters inside the cone live. Their number, and the qubits the cone covers, are reported for every configuration (Section 5.3, Appendix B). To test whether conclusions depend on this readout, the revision repeats the hardware-efficient and MPS runs with the global readout $\bar{Z} = \frac{1}{n_q}\sum_k Z_k$ (Section 7.3).⟧ ⟪R4|R4-M1; R3⟫

## 3.2 The six diagnostics

We compute six diagnostics before training. D1 is the variance of parameter gradients over 50 random initializations and eight probe parameters [5], [6]. D2 is the Kullback–Leibler (KL) divergence between 500 sampled ansatz-state fidelities and the Haar fidelity distribution; lower values mean greater expressibility [9]. D3 is the mean Meyer–Wallach entanglement over 200 parameter draws [9]. D4 is the normalized effective dimension derived from the empirical Fisher information of the model output over random parameters and data [22]. D5 is centred kernel-target alignment for the encoding-induced fidelity kernel on 100 stratified samples [20]. D6 counts significant non-zero Fourier components of one-feature response scans [11], [12]. ⟦R4|D2 and D3 are computed on the ansatz alone and D5 on the encoding alone. D1, D4 and D6 are computed on the full model, but in our design D6 is determined almost entirely by the encoding: it is constant across ansätze for basis encoding, nearly constant for amplitude encoding, and varies by less than one frequency across ansätze for angle and re-uploading encodings (Appendix B).⟧ ⟪R4|R4-m6⟫ ⟦R4|Formulae, sampling budgets and hardware-equivalent costs are given in Appendix A. The revision adds three variants: D1 over all and over live parameters only, the effective dimension divided by the number of live parameters, and the frame-potential ratio as an expressibility measure that does not saturate at twelve qubits (Section 7.5).⟧ ⟪R4|R4-M9, M1, M4⟫

## 3.3 Cost normalization

Each diagnostic is assigned a fixed sampling budget, and its cost is expressed relative to the full-training budget $C_{\mathrm{train}}$, defined as the total hardware-equivalent circuit evaluations of ⟦R4|the training updates of one complete run (forward pass plus parameter-shift gradient, $1 + 2P$ evaluations per sample per step; validation and test evaluations are not included)⟧ ⟪R4|R4-m7⟫:

$$C_{\mathrm{diag}} = \sum_{d} C_d, \qquad \text{normalized cost} = C_{\mathrm{diag}} / C_{\mathrm{train}}.$$

Our initial design target was $C_{\mathrm{diag}} \le 0.05\, C_{\mathrm{train}}$. This target is approximately reached at four qubits (mean 0.051, range 0.028–0.069) and not met at eight qubits (mean 0.198, range 0.113–0.250), because the diagnostic sampling budgets were held fixed across scales for comparability while the eight-qubit training budget was reduced (Section 4.4). The dominant term at eight qubits is D4, whose hardware-equivalent cost $2 P\, n_\theta\, n_{\mathrm{data}}$ grows linearly in parameter count; for the eight-qubit HEA/angle configuration it accounts for 81,920 of the ⟦R4|371,520 evaluations of one training run ($12 \times 240 \times (1 + 2 \cdot 64)$), i.e. 22%⟧ ⟪R4|R4-m7⟫. At twelve qubits, where the D4 budget was raised after the convergence study of Section 6.2, the ratio averaged 3.1. ⟦R2|The relevant quantity for a practitioner is the net saving, the training cost avoided by not training configurations that the diagnostics reject minus the cost of computing the diagnostics for all candidates. We return to it in Section 9.⟧ ⟪R2|R2-5⟫ The total experimental ledger decomposes as $C_{\mathrm{total}} = C_{\mathrm{diag}} + C_{\mathrm{train}} + C_{\mathrm{mitigation}} + C_{\mathrm{classical}}$, with each term reported separately in the released records.

## 3.4 Outcome definitions ⟪R2|R2-1; R4-M5, R3⟫

⟦R4|Every run carries the binary label fixed before the experiments were executed:⟧

$$\text{success} \iff \left[A_{\mathrm{val,final}} \ge A_{\mathrm{majority}} + 0.05\right] \wedge \left[(L_0 - L_{\mathrm{early}})/L_0 \ge 0.10\right],$$

⟦R4|where $A_{\mathrm{majority}}$ is the majority-class rate of the validation set, $L_0$ is the loss of the first mini-batch (16 samples) and $L_{\mathrm{early}}$ is the minimum mini-batch loss over the first quarter of the optimizer steps. Because $L_0$ and $L_{\mathrm{early}}$ are single mini-batch values, the loss-drop condition is sensitive to sampling noise. All decompositions of failures in this revision are therefore also reported with a noise-robust version computed on smoothed curves (Section 6.4).⟧ ⟪R4|R4-M5⟫

⟦R2|The label mixes optimization and generalization. Where the full-training-set loss and training accuracy were recorded (the 350 revision runs and the 108 audit runs), we split failed runs into three outcomes. An optimization failure is a run whose full-training-set loss decreases by less than 5% over training. Limited fitting is a run whose loss decreases by at least 5% but whose training accuracy stays below $A_{\mathrm{majority}} + 0.05$. A generalization failure is a run that fits the training subsample above that margin while its validation accuracy does not reach it. We use "trainability" only for the first two outcomes. The diagnostics D1 to D4 were motivated by the optimization landscape, so they bear on optimization failures and limited fitting; D5 describes the kernel geometry of the encoding and bears more on generalization.⟧ ⟪R2|R2-1⟫

# 4. Experimental design

## 4.1 Ansatz families

Three families are studied, chosen to span the structural spectrum documented in the literature; parameter counts at $n_q = 4$ are given for concreteness.

(i) Hardware-efficient ansatz (HEA) [29]: $L$ layers, each applying RY and RZ rotations to every qubit followed by a nearest-neighbour CNOT ladder; $P = 2 n_q L$ (32 parameters at $n_q = 4$, $L = 4$). HEA is the unstructured baseline known to be plateau-prone with depth and qubit count [5], [10].

(ii) MPS-inspired ansatz [30]: $L$ left-to-right staircase sweeps of two-qubit blocks (RY–RY, CNOT, RY–RY), giving $P = 4(n_q - 1)L$ (48 parameters at $n_q = 4$, $L = 4$). The staircase bounds effective bond dimension and thus entanglement growth.

(iii) QCNN ansatz [31]: ⟦R4|a hierarchy of convolution and pooling layers until one active qubit remains. Each convolution layer applies independent four-parameter blocks (RY–RY, CNOT, RY–RY) to non-overlapping adjacent pairs of the active qubits; parameters are not shared between blocks. Each pooling layer applies CRZ and CRX rotations (two parameters per pair) controlled by the discarded qubit and acting on the retained one. With $\lfloor m/2 \rfloor$ pairs among $m$ active qubits, $P = 6 \sum_{\ell} \lfloor m_\ell/2 \rfloor$, which gives 18, 42 and 66 parameters at 4, 8 and 12 qubits⟧ ⟪R4|R4-M9⟫; $P$ is fixed by $n_q$ alone and the circuit depth grows as $O(\log n_q)$. QCNNs avoid barren plateaus under random initialization [32] ⟦R1|but are effectively classically simulable on locally easy data [40]⟧ ⟪R1|R1⟫.

HEA and MPS use depth $L = 4$ throughout. ⟦R4|With the ⟨Z₀⟩ readout, the light cone of HEA covers qubits 0–3 and that of MPS qubits 0–4 for single-pass encodings at every register size, while every QCNN parameter is live (Section 5.3).⟧ ⟪R4|R4-M1⟫ All parameters are initialized independently and uniformly in $[-\pi, \pi]$ ⟪R4|R4-M9⟫.

## 4.2 Encodings and preprocessing

Four encodings are fully crossed with every ansatz. Basis encoding thresholds each feature at 0.5 and writes the resulting bits with a basis-state preparation. Angle encoding applies RY($\pi x_i$) on qubit $i$, one feature per qubit. Amplitude encoding embeds the L2-normalized, zero-padded feature vector into the $2^{n_q}$ state amplitudes. Data re-uploading interleaves $R = 3$ encoding blocks (RY($\pi x_i$) followed by RZ($\pi x_i$) per qubit) with $R$ trainable ansatz blocks [12].

⟦R4|Features are principal components of the flattened 28 × 28 images, with the principal component analysis (PCA) fitted on the training split. Two preprocessing pipelines are used. Min-max scaling maps each component to [0, 1] with training-set minima and maxima. Mean-centring subtracts the training-set mean of each component and applies no rescaling, so the values are raw PCA scores; on the twelve-feature 3-vs-5 data they range from −5.8 to +6.4, which makes RY($\pi x$) wrap the Bloch sphere several times. Amplitude encoding is invariant to a global rescaling of its input, so mean-centring changes only the direction of its feature vector, whereas for basis, angle and re-uploading encodings it changes the gate arguments themselves. The number of features is $n_q$ for basis, angle and re-uploading encodings. Amplitude encoding uses 16 features at four qubits, 256 at eight qubits and 784 (all pixels, after PCA rotation) in the main twelve-qubit sub-study; the twelve-qubit component sweep of Section 7.6 uses 256, 512 and 784.⟧ ⟪R4|R4-M9, M2⟫

## 4.3 Tasks, datasets, and classical baselines

The tasks are derived from the MNIST handwritten-digit corpus [33] (70,000 images of 28 × 28 pixels, pooled from the canonical train and test partitions and re-split with seed 42 into 60/20/20 stratified train, validation and test partitions). ⟦R4|All campaign runs up to the twelve-qubit extension use the binary pair 3-vs-5. The revision adds the binary pair 4-vs-9 for the noiseless condition at all three register sizes (Section 7.4). The four-class subset {0, 1, 2, 3} was prepared but not run, because the single-observable readout is binary by construction.⟧ ⟪R4|R4-M6; R3⟫

Table: Table 1. Task datasets after preprocessing (MNIST source; split seed 42; PCA and scalers fitted on the training split only). The 256-component variants used by amplitude encoding at eight qubits retain 98.4–98.6% of the variance.

| Task | Classes | Train / validation / test | PCA variance explained (f = 4 / 8 / 16) | Used |
|:------------|:----------|:----------------------|:------------------------------|:--------------------------|
| 3-vs-5 | 3, 5 | 8072 / 2691 / 2691 | 0.33 / 0.47 / 0.62 | all studies |
| 4-vs-9 | 4, 9 | 8269 / 2756 / 2757 | 0.34 / 0.49 / 0.65 | ⟦R4|revision study R3⟧ |
| Four-class | 0–3 | 17346 / 5782 / 5783 | 0.38 / 0.52 / 0.66 | not run |

The modest variance retained at $f = 4$ (about 33%) makes the four-qubit tasks deliberately difficult. Classical parity baselines, an RBF-kernel support-vector machine tuned by three-fold cross-validated grid search over $C \in \{0.1, 1, 10\}$ and $\gamma \in \{\text{scale}, 0.5, 2.0\}$, are trained on the identical subsamples and splits used by each quantum cell. The held-out test comparison of Section 8.1 uses six classical models with the same tuning procedure ⟦R4|(random Fourier features now included with a tuned bandwidth)⟧ ⟪R4|R4-M8⟫.

## 4.4 Training protocol

Every (A, E, condition, seed) cell trains the squared-loss objective with Adam (step size 0.05, batch size 16). In the exploratory four-qubit campaign the budget is 30 epochs on a stratified subsample of 400 training and 200 validation points; ⟦R4|every other study, including all twelve-qubit and revision runs, uses 12 epochs on 240/200 points⟧ ⟪R2|R2-2⟫. The reduction of the exploratory eight-qubit training budget after inspection of the four-qubit results is a protocol deviation, tested directly by the registered full-budget and reverse-budget controls of Section 6.1. Seeds control initialization, subsampling and batching. Gradients are exact backpropagated derivatives on the simulator; the ledger records the hardware-equivalent parameter-shift cost of $(1 + 2P)$ evaluations per sample per step. Circuits, automatic differentiation and simulation were implemented in PennyLane [34]. ⟦R2|Because the four-qubit exploratory budget differs, cross-scale comparisons in this revision use the four-qubit reverse-budget runs (study S2b, Section 6.1), which were trained with the same 240/200 points and 12 epochs as the eight- and twelve-qubit runs.⟧ ⟪R2|R2-2; R4-M2⟫

The primary benchmark cards retain the mini-batch loss trajectory and final validation accuracy. ⟦R4|Epoch-resolved full-training-set loss, training accuracy and gradient norms were recorded in two later sets of runs: the 108 reruns of the registered trajectory audit (Section 8.3) and the 350 runs of the revision studies (Section 7).⟧ ⟪R4|R4-m12⟫

## 4.5 Execution conditions

In the exploratory four- and eight-qubit campaigns, three conditions are applied to every configuration. N0 is noiseless statevector simulation with analytic expectation values. N1 applies a deliberately simplified, synthetic layer-wise noise model on a density-matrix simulator: a single-qubit depolarizing channel with rate $p = 0.01$ on every qubit after each ansatz layer, and a readout bit-flip with probability 0.02 on the measured qubit. It is not a calibrated model of a specific device. N2 is N1 combined with linear zero-noise extrapolation. At twelve qubits only N0 was run, because the planned noisy sub-study was infeasible (Section 7.1), and all revision studies are noiseless.

## 4.6 Evidence base, registrations and hypotheses ⟪R4|R4-M10, M3; R3⟫

⟦R4|Table 2 lists every set of runs, its register size and its registration. The exploratory campaigns were specified in code before they were run but were not externally registered. Every later study was registered on the Open Science Framework (OSF) before its data were generated. The revision studies (R1–R3) answer reviewer requests and were registered on 5 December 2026, before any of their runs were executed.⟧

Table: ⟦R4|Table 2. Evidence base. Runs are simulated training runs; all use depth 4 except the matched-resource sub-study S4 (depth 2). Revision runs use condition N0.⟧

| Study | Qubits | Runs | Purpose | Registration |
|:--------------|:----------|--------:|:------------------------------|:--------------------------------------|
| Exploratory | 4, 8 | 540 | 3 ansätze × 4 encodings × N0–N2 | none (pre-specified in code) |
| S1 | 8 | 180 | preprocessing (H1) | osf.io/ncrx6 |
| S2, S2b | 8, 4 | 90, 180 | training budget, reverse budget (H2, H2b) | osf.io/ncrx6 |
| S3 | 8 | 75 | learning rate (H3) | osf.io/ncrx6 |
| S4 | 8 | 60 | matched resources (H4) | osf.io/ncrx6 |
| T1, T3, T4 | 12 | 135 | twelve-qubit extension (H7–H10) | osf.io/8v3xb |
| ⟦R4|R1⟧ | ⟦R4|8, 12⟧ | ⟦R4|90⟧ | ⟦R4|preprocessing × register size⟧ | ⟦R4|doi:10.17605/OSF.IO/QB7NV⟧ |
| ⟦R4|R2⟧ | ⟦R4|8, 12⟧ | ⟦R4|80⟧ | ⟦R4|global readout⟧ | ⟦R4|doi:10.17605/OSF.IO/QB7NV⟧ |
| ⟦R4|R3⟧ | ⟦R4|4, 8, 12⟧ | ⟦R4|180⟧ | ⟦R4|second task (4-vs-9)⟧ | ⟦R4|doi:10.17605/OSF.IO/QB7NV⟧ |
| Trajectory audit | 4, 8, 12 | 108 | epoch-resolved mechanism check | osf.io/tfzdx (post hoc, descriptive) |
| Held-out test | 4, 8, 12 | 9 + ⟦R4|3⟧ | protected test split | osf.io/ncrx6 (protocol)⟦R4|; the 3 revision runs follow the same protocol⟧ |

⟦R4|The 1,610 runs in the abstract are the 540 exploratory runs, the 585 confirmatory runs, the 135 twelve-qubit runs and the 350 revision runs; 1,070 of them were preregistered. Table 3 states every registered hypothesis, the decision under its registered threshold, and how we read the result after the reanalyses of this revision. Where the formal decision and the substantive reading differ, the text explains why.⟧ ⟪R4|R4-M10, M3, M7; R3⟫

Table: ⟦R4|Table 3. Registered hypotheses, decisions under the registered thresholds, and the reading adopted in this revision. Values for H6 and H10 are leave-one-encoding-out AUROCs.⟧

| Hypothesis | Registered threshold (support / falsification) | Observed | Registered decision | Reading in this revision |
|:----------------------|:----------------------|:------------|:--------------|:------------------------------|
| H1 preprocessing (8 q amplitude) | ≥ 0.50 / < 0.20 success gain | +0.344 | Inconclusive | ⟦R2|Centring restores amplitude geometry but rescues only QCNN (Section 6.1)⟧ |
| H2 training budget | ≥ 0.20 / < 0.10 | +0.011 | Falsified | Unchanged |
| H2b reverse budget | ≠ 0 / = 0 failure rate | 0.017 (3/180) | Supported | ⟦R4|Accuracy change −0.010 [−0.021, 0.000]: negligible (Section 6.1)⟧ |
| H3 learning rate | > 0.50 / ≤ 0.20 | 0.133 | Falsified | Unchanged |
| H4 matched resources | ≥ 30% / < 10% shrink | 27.4% | Inconclusive | Unchanged |
| H5 D4 estimator ceiling | ratio > 1.20 / ≤ 1.20 | 1.235 | Supported | Unchanged; 10 of 24 configurations unconverged |
| H6 battery beyond identity | ≥ 0.05 AUROC gain | 0.467 vs 0.235, 0.121 | Formally met | ⟦R4|Not supported: baselines are biased by pooling; 4 + 8 qubit pool (Section 6.3)⟧ |
| H7 non-amplitude failures at 12 q | ≥ 0.20 (support) | 1.00 | Supported | ⟦R4|Failures caused by unscaled inputs, not register size (Section 7.2)⟧ |
| H8 pooled associations | pooled cluster interval excludes zero | D2 only | Supported | ⟦R4|Not supported within scale or after stratification (Section 7.5)⟧ |
| H9 amplitude components | ≥ 0.20 success change (support) | 0.00 | Falsified | ⟦R4|Accuracy change ≤ 0.006: no effect of input dimension (Section 7.6)⟧ |
| H10 cross-encoding battery | ≥ 0.65 / < 0.55 | 0.573 | Inconclusive | ⟦R4|Below the register-size baseline 0.867 (Section 7.7)⟧ |
| ⟦R4|H-R1a preprocessing explains 12 q reversal⟧ | ⟦R4|A(12, min-max) ≥ 0.70 and A(8, centred) ≤ 0.60⟧ | ⟦R4|0.877, 0.512⟧ | ⟦R4|Supported⟧ | ⟦R4|Reversal withdrawn as a scale effect⟧ |
| ⟦R4|H-R1b register size explains 12 q reversal⟧ | ⟦R4|A(12, min-max) ≤ 0.60 and A(8, centred) ≥ 0.70⟧ | ⟦R4|0.877, 0.512⟧ | ⟦R4|Not supported⟧ | ⟦R4|See H-R1a⟧ |
| ⟦R4|H-R2a amplitude failure under global readout⟧ | ⟦R4|8 q HEA/MPS failure ≥ 0.80 / ≤ 0.40⟧ | ⟦R4|0.90⟧ | ⟦R4|Supported⟧ | ⟦R4|Failure not caused by the light cone⟧ |
| ⟦R4|H-R2b live parameters and D1, both readouts⟧ | ⟦R4|descriptive⟧ | ⟦R4|Section 7.3⟧ | ⟦R4|Reported⟧ | ⟦R4|D1 magnitude does not track training⟧ |
| ⟦R4|H-R3a encoding ranks agree across tasks⟧ | ⟦R4|Spearman ≥ 0.8 at each scale⟧ | ⟦R4|0.2, 1.0, 1.0⟧ | ⟦R4|Not met at 4 q⟧ | ⟦R4|Ranks agree at 8 and 12 q⟧ |
| ⟦R4|H-R3b 12 q order on 4-vs-9⟧ | ⟦R4|basis highest, re-uploading lowest⟧ | ⟦R4|met⟧ | ⟦R4|Supported⟧ | ⟦R4|Same preprocessing artefact on both tasks⟧ |
| ⟦R4|H-R3c diagnostic correlations on 4-vs-9⟧ | ⟦R4|exploratory⟧ | ⟦R4|Table 9⟧ | ⟦R4|Reported⟧ | ⟦R4|No association replicates across tasks⟧ |

## 4.7 Evaluation of predictive value

Three pre-specified analyses quantify whether the diagnostics predict outcomes. (i) Rank correlation: Spearman correlation between each diagnostic and mean final validation accuracy across the ⟦R4|twelve ansatz–encoding configurations of one register size (depth is fixed)⟧ ⟪R4|R4-m13⟫, with bootstrap intervals that resample configurations. (ii) Outcome classification: a logistic-regression classifier with standardized inputs maps the six-dimensional diagnostic vector of a run to its success label and is evaluated by AUROC under leave-one-configuration-out and leave-one-encoding-out cross-validation. (iii) Ablation: the predictive value of each diagnostic alone against the full battery. A gradient-boosted-tree variant of (ii) was specified as a robustness check. ⟦R3|The submitted version did not report (iii) or the tree variant; both are now given for the two registered pools in Table 5 and discussed in Sections 6.3 and 7.7.⟧ ⟪R3|R3-7⟫

⟦R4|For every pooled AUROC this revision reports the per-fold and per-scale values, three baselines computed with the same folds (encoding identity, ansatz identity and register size alone), a feature-free predictor that outputs the training-fold success rate, and a permutation null in which success labels are shuffled within each held-out fold (1,000 permutations).⟧ ⟪R4|R4-M3⟫
