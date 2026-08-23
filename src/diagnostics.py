"""
Pre-training diagnostics D1 and D2 (Section 3.2 of the manuscript).

D1 — Gradient variance at initialization (barren-plateau indicator).
D2 — Expressibility: KL divergence between the ansatz fidelity
     distribution and the Haar fidelity distribution (Sim et al., 2019).

Every function returns (value(s), ledger) where `ledger` is a dict
counting circuit evaluations, so the C_diag <= 0.05 * C_train constraint
of Section 3.3 can be audited.
"""

import numpy as np
import pennylane as qml
from pennylane import numpy as pnp

from ansatze import ANSATZE
from data_encodings import ENCODINGS

RNG = np.random.default_rng

def _grad_wrt_params(fn):
    """Version-compatible gradient w.r.t. first argument
    (PennyLane >=0.40 uses argnums; older versions use argnum)."""
    try:
        return qml.grad(fn, argnums=0)
    except TypeError:
        return qml.grad(fn, argnum=0)



# ----------------------------------------------------------------------
# Model builder: encoding + ansatz -> QNode returning <Z_0>
# ----------------------------------------------------------------------
def build_model(ansatz_name, encoding_name, n_qubits, depth,
                reupload_blocks=3, device_name="default.qubit", shots=None):
    """
    Returns (qnode, param_shape). For 'reupload' encoding the trainable
    parameters are split across `reupload_blocks` interleaved blocks,
    so total params = block_params * reupload_blocks.
    """
    A = ANSATZE[ansatz_name]
    E = ENCODINGS[encoding_name]
    dev = qml.device(device_name, wires=n_qubits, shots=shots)
    wires = list(range(n_qubits))

    if E["reupload"]:
        block_shape = A["shape"](n_qubits, depth)
        param_shape = (reupload_blocks,) + tuple(block_shape)

        @qml.qnode(dev)
        def circuit(params, x):
            for b in range(reupload_blocks):
                E["fn"](x, wires)
                A["fn"](params[b], wires)
            return qml.expval(qml.PauliZ(0))
    else:
        param_shape = A["shape"](n_qubits, depth)

        @qml.qnode(dev)
        def circuit(params, x):
            E["fn"](x, wires)
            A["fn"](params, wires)
            return qml.expval(qml.PauliZ(0))

    return circuit, param_shape


# ----------------------------------------------------------------------
# D1 — Gradient variance at initialization
# ----------------------------------------------------------------------
def d1_gradient_variance(ansatz_name, encoding_name, n_qubits, depth,
                         X, n_inits=50, n_probe_params=8, seed=0):
    """
    Estimate Var over random initializations of dC/dtheta_k for a probe
    set of parameter indices, averaged over a data batch X.

    Cost model: parameter-shift needs 2 evaluations per (init, probe
    parameter, sample). Ledger reports the exact count.
    """
    rng = RNG(seed)
    circuit, pshape = build_model(ansatz_name, encoding_name, n_qubits, depth)
    P = int(np.prod(pshape))
    probe = rng.choice(P, size=min(n_probe_params, P), replace=False)

    grads = np.zeros((n_inits, len(probe)))
    for r in range(n_inits):
        theta = pnp.array(
            rng.uniform(-np.pi, np.pi, size=pshape), requires_grad=True)
        x = X[rng.integers(len(X))]
        g = _grad_wrt_params(circuit)(theta, x)
        grads[r] = np.asarray(g).ravel()[probe]

    var_per_param = grads.var(axis=0)
    ledger = {
        "circuit_evals": 2 * n_inits * len(probe),
        "n_inits": n_inits,
        "n_probe_params": len(probe),
        "total_params": P,
    }
    return {
        "grad_var_mean": float(var_per_param.mean()),
        "grad_var_median": float(np.median(var_per_param)),
        "grad_var_per_param": var_per_param.tolist(),
        "grad_abs_mean": float(np.abs(grads).mean()),
    }, ledger


# ----------------------------------------------------------------------
# D2 — Expressibility (KL to Haar fidelity distribution)
# ----------------------------------------------------------------------
def _haar_pdf(F, dim):
    """Analytic Haar fidelity density  (d-1)(1-F)^(d-2)."""
    return (dim - 1) * (1 - F) ** (dim - 2)


def d2_expressibility(ansatz_name, n_qubits, depth,
                      n_pairs=500, n_bins=75, seed=0):
    """
    Sample fidelities |<psi(theta)|psi(theta')>|^2 for random parameter
    pairs (data-independent: encoding fixed to |0..0>), histogram them,
    and compute KL(P_ansatz || P_Haar).

    Lower KL  -> more expressive (closer to Haar) -> higher plateau risk
    per Holmes et al. (2022).
    """
    rng = RNG(seed)
    A = ANSATZE[ansatz_name]
    pshape = A["shape"](n_qubits, depth)
    dev = qml.device("default.qubit", wires=n_qubits)
    wires = list(range(n_qubits))

    @qml.qnode(dev)
    def state(params):
        A["fn"](params, wires)
        return qml.state()

    fids = np.empty(n_pairs)
    for i in range(n_pairs):
        t1 = rng.uniform(-np.pi, np.pi, size=pshape)
        t2 = rng.uniform(-np.pi, np.pi, size=pshape)
        s1, s2 = state(t1), state(t2)
        fids[i] = np.abs(np.vdot(s1, s2)) ** 2

    # Histogram estimate of the ansatz fidelity distribution
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    counts, _ = np.histogram(fids, bins=edges)
    p_hat = counts / counts.sum()

    # Haar probabilities per bin (integrate analytic density)
    dim = 2 ** n_qubits
    cdf = lambda F: 1 - (1 - F) ** (dim - 1)
    q = np.diff([cdf(e) for e in edges])
    q = np.clip(q, 1e-12, None)

    mask = p_hat > 0
    kl = float(np.sum(p_hat[mask] * np.log(p_hat[mask] / q[mask])))

    ledger = {"circuit_evals": 2 * n_pairs, "n_pairs": n_pairs, "n_bins": n_bins}
    return {
        "expressibility_kl": kl,
        "fidelity_mean": float(fids.mean()),
        "fidelity_std": float(fids.std()),
    }, ledger


# ----------------------------------------------------------------------
# D5 — Kernel-target alignment (per encoding)
# ----------------------------------------------------------------------
def _encoding_states(encoding_name, X, n_qubits, reupload_blocks=3):
    """Statevectors produced by the encoding circuit alone (no trainables)."""
    E = ENCODINGS[encoding_name]
    dev = qml.device("default.qubit", wires=n_qubits)
    wires = list(range(n_qubits))

    @qml.qnode(dev)
    def state(x):
        if E["reupload"]:
            for _ in range(reupload_blocks):
                E["fn"](x, wires)
        else:
            E["fn"](x, wires)
        return qml.state()

    return np.stack([np.asarray(state(x)) for x in X])


def d5_kernel_target_alignment(encoding_name, X, y, n_qubits,
                               n_sub=100, seed=0, reupload_blocks=3):
    """
    KTA between the encoding-induced fidelity kernel
    K(x,x') = |<phi(x)|phi(x')>|^2 and the label Gram matrix,
    on a stratified subsample of size n_sub.

    Binary labels use T = yy^T with y in {-1,+1}; multi-class uses the
    one-hot Gram T = Y Y^T. Both raw and centered KTA are reported
    (Cristianini et al., 2001).

    Ledger reports simulator state preparations AND the
    hardware-equivalent overlap-circuit count n(n-1)/2, since on a
    device each kernel entry costs one circuit.
    """
    rng = RNG(seed)
    # --- stratified subsample ---
    idx = []
    for c in np.unique(y):
        ci = np.where(y == c)[0]
        take = max(1, int(round(n_sub * len(ci) / len(y))))
        idx.extend(rng.choice(ci, size=min(take, len(ci)), replace=False))
    idx = np.array(idx); rng.shuffle(idx)
    Xs, ys = X[idx], y[idx]
    n = len(idx)

    # --- kernel matrix from statevectors ---
    S = _encoding_states(encoding_name, Xs, n_qubits, reupload_blocks)
    G = S @ S.conj().T
    K = np.abs(G) ** 2

    # --- target Gram ---
    classes = np.unique(ys)
    if len(classes) == 2:
        t = np.where(ys == classes[0], -1.0, 1.0)
        T = np.outer(t, t)
    else:
        Y = np.eye(len(classes))[np.searchsorted(classes, ys)]
        T = Y @ Y.T

    def _kta(A, B):
        return float(np.sum(A * B) /
                     (np.linalg.norm(A) * np.linalg.norm(B) + 1e-12))

    H = np.eye(n) - np.ones((n, n)) / n          # centering matrix
    Kc, Tc = H @ K @ H, H @ T @ H

    ledger = {
        "simulator_state_preps": n,
        "hardware_equiv_overlap_circuits": n * (n - 1) // 2,
        "n_sub": n,
    }
    return {
        "kta_raw": _kta(K, T),
        "kta_centered": _kta(Kc, Tc),
        "kernel_mean": float(K[np.triu_indices(n, 1)].mean()),
        "kernel_std": float(K[np.triu_indices(n, 1)].std()),
    }, ledger


# ----------------------------------------------------------------------
# D3 — Entangling capability (Meyer-Wallach)
# ----------------------------------------------------------------------
def _meyer_wallach(state, n_qubits):
    """
    Q = 2 * (1 - mean_k Tr[rho_k^2]), rho_k = single-qubit reduced
    density matrix. Q=0 for product states, Q=1 for maximally
    entangled (e.g. GHZ) states.
    """
    psi = state.reshape([2] * n_qubits)
    purities = []
    for k in range(n_qubits):
        # move qubit k to front, flatten rest
        perm = [k] + [i for i in range(n_qubits) if i != k]
        m = np.transpose(psi, perm).reshape(2, -1)
        rho = m @ m.conj().T                     # 2x2 reduced dm
        purities.append(np.real(np.trace(rho @ rho)))
    return 2.0 * (1.0 - float(np.mean(purities)))


def d3_entangling_capability(ansatz_name, n_qubits, depth,
                             n_samples=200, seed=0):
    """
    Mean Meyer-Wallach entanglement of ansatz output states over
    uniformly random parameters (Sim et al., 2019). Ansatz applied to
    |0...0> (data-independent descriptor, consistent with D2).
    """
    rng = RNG(seed)
    A = ANSATZE[ansatz_name]
    pshape = A["shape"](n_qubits, depth)
    dev = qml.device("default.qubit", wires=n_qubits)
    wires = list(range(n_qubits))

    @qml.qnode(dev)
    def state(params):
        A["fn"](params, wires)
        return qml.state()

    qs = np.empty(n_samples)
    for i in range(n_samples):
        theta = rng.uniform(-np.pi, np.pi, size=pshape)
        qs[i] = _meyer_wallach(np.asarray(state(theta)), n_qubits)

    ledger = {"circuit_evals": n_samples, "n_samples": n_samples}
    return {
        "entangling_capability_mean": float(qs.mean()),
        "entangling_capability_std": float(qs.std()),
    }, ledger


# ----------------------------------------------------------------------
# D4 — Effective dimension (Abbas et al., 2021)
# ----------------------------------------------------------------------
def d4_effective_dimension(ansatz_name, encoding_name, n_qubits, depth,
                           X, n_theta=20, n_data=32, gamma=1.0, seed=0,
                           n_dataset=None):
    """
    Effective dimension from the empirical Fisher information of the
    model output f(x; theta) = <Z_0>:

        F(theta)   = E_x[ grad_f grad_f^T ]        (P x P)
        F_hat      = P * F / mean_trace            (normalized)
        d_eff      = 2 * log( E_theta[ sqrt(det(I + kappa*F_hat)) ] )
                     / log(kappa),
        kappa      = gamma * n / (2*pi*log n)

    where n is the dataset size the model is meant to be trained on.
    Reported alongside d_eff / P (fraction of parameters that are
    statistically distinguishable at this data scale).

    Gradients are computed with simulator backprop; the ledger reports
    the hardware-equivalent parameter-shift cost (2P evals per sample).
    """
    rng = RNG(seed)
    circuit, pshape = build_model(ansatz_name, encoding_name,
                                  n_qubits, depth)
    P = int(np.prod(pshape))
    n = int(n_dataset if n_dataset is not None else len(X))
    kappa = gamma * n / (2 * np.pi * np.log(n))

    logdets = []
    trace_acc = 0.0
    fishers = []
    for _ in range(n_theta):
        theta = pnp.array(rng.uniform(-np.pi, np.pi, size=pshape),
                          requires_grad=True)
        xs = X[rng.choice(len(X), size=min(n_data, len(X)),
                          replace=False)]
        G = np.stack([np.asarray(
                _grad_wrt_params(circuit)(theta, x)).ravel()
                for x in xs])                      # (n_data, P)
        F = G.T @ G / len(xs)
        fishers.append(F)
        trace_acc += np.trace(F)

    mean_trace = trace_acc / n_theta
    vals = []
    for F in fishers:
        F_hat = P * F / (mean_trace + 1e-12)
        sign, logdet = np.linalg.slogdet(
            np.eye(P) + kappa * F_hat)
        vals.append(0.5 * logdet)                  # log sqrt(det)
    # log E[sqrt(det)] via log-sum-exp for stability
    m = max(vals)
    log_mean = m + np.log(np.mean(np.exp(np.array(vals) - m)))
    d_eff = 2.0 * log_mean / np.log(kappa)

    ledger = {
        "simulator_grad_calls": n_theta * min(n_data, len(X)),
        "hardware_equiv_evals": 2 * P * n_theta * min(n_data, len(X)),
        "n_theta": n_theta, "n_data": n_data, "kappa": float(kappa),
    }
    return {
        "effective_dimension": float(d_eff),
        "n_params": P,
        "d_eff_ratio": float(d_eff / P),
    }, ledger


# ----------------------------------------------------------------------
# D6 — Fourier-spectrum richness
# ----------------------------------------------------------------------
def d6_fourier_richness(ansatz_name, encoding_name, n_qubits, depth,
                        X, n_theta=8, n_grid=64, probe_dim=0, seed=0,
                        reupload_blocks=3):
    """
    Empirical estimate of the frequency content accessible to the
    UNTRAINED model (Schuld et al., 2021: variational models are
    partial Fourier series fixed by the encoding).

    Probe: g(t) = f(x0 with feature `probe_dim` set to t), t on a
    uniform grid in [0,1]; FFT of g; power spectrum averaged over
    random parameter draws. Reported:
      - n_significant_freqs : #nonzero-frequency components carrying
                              >1% of total AC power
      - spectral_entropy    : Shannon entropy of the normalized AC
                              power spectrum (higher = richer)
    """
    rng = RNG(seed)
    circuit, pshape = build_model(ansatz_name, encoding_name,
                                  n_qubits, depth,
                                  reupload_blocks=reupload_blocks)
    x0 = X[rng.integers(len(X))].copy()
    ts = np.linspace(0.0, 1.0, n_grid, endpoint=False)

    power = np.zeros(n_grid // 2)
    for _ in range(n_theta):
        theta = pnp.array(rng.uniform(-np.pi, np.pi, size=pshape),
                          requires_grad=False)
        g = np.empty(n_grid)
        for i, t in enumerate(ts):
            x = x0.copy(); x[probe_dim] = t
            g[i] = float(circuit(theta, x))
        spec = np.abs(np.fft.rfft(g - g.mean()))[1:n_grid // 2 + 1] ** 2
        power += spec[:n_grid // 2]
    power /= n_theta

    total = power.sum() + 1e-12
    p = power / total
    n_sig = int(np.sum(p > 0.01))
    mask = p > 0
    entropy = float(-(p[mask] * np.log(p[mask])).sum())

    ledger = {"circuit_evals": n_theta * n_grid,
              "n_theta": n_theta, "n_grid": n_grid}
    return {
        "n_significant_freqs": n_sig,
        "spectral_entropy": entropy,
        "total_ac_power": float(total),
    }, ledger
