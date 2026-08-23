"""
Ansatz families for the pre-training diagnostics study.

Implements the three families defined in Section 4.1 of the manuscript:
  - HEA  : hardware-efficient ansatz (Kandala et al., 2017)
  - MPS  : matrix-product-state-inspired staircase ansatz (Huggins et al., 2019)
  - QCNN : quantum convolutional ansatz (Cong et al., 2019; Pesah et al., 2021)

Each builder has the signature:
    builder(params, wires)  ->  applies gates in-place (PennyLane convention)
and a companion  shape(n_qubits, depth) -> tuple  giving the parameter shape.
"""

import pennylane as qml
import numpy as np


# ----------------------------------------------------------------------
# 1. Hardware-efficient ansatz (HEA)
# ----------------------------------------------------------------------
def hea_shape(n_qubits: int, depth: int):
    """Each layer: RY+RZ on every qubit -> (depth, n_qubits, 2)."""
    return (depth, n_qubits, 2)


def hea(params, wires):
    """Alternating single-qubit rotations and nearest-neighbour CNOT ladder."""
    depth = params.shape[0]
    n = len(wires)
    for l in range(depth):
        for i, w in enumerate(wires):
            qml.RY(params[l, i, 0], wires=w)
            qml.RZ(params[l, i, 1], wires=w)
        for i in range(n - 1):
            qml.CNOT(wires=[wires[i], wires[i + 1]])


# ----------------------------------------------------------------------
# 2. MPS-inspired staircase ansatz
# ----------------------------------------------------------------------
def mps_shape(n_qubits: int, depth: int):
    """depth sweeps; each sweep has (n_qubits-1) two-qubit blocks of 4 params."""
    return (depth, n_qubits - 1, 4)


def _two_qubit_block(p, w0, w1):
    """SU(4)-restricted block: RY-RY, CNOT, RY-RY (bounded entangling power)."""
    qml.RY(p[0], wires=w0)
    qml.RY(p[1], wires=w1)
    qml.CNOT(wires=[w0, w1])
    qml.RY(p[2], wires=w0)
    qml.RY(p[3], wires=w1)


def mps(params, wires):
    """Staircase sweep left->right, repeated `depth` times."""
    depth = params.shape[0]
    for l in range(depth):
        for i in range(len(wires) - 1):
            _two_qubit_block(params[l, i], wires[i], wires[i + 1])


# ----------------------------------------------------------------------
# 3. QCNN ansatz (convolution + pooling, log-depth)
# ----------------------------------------------------------------------
def qcnn_shape(n_qubits: int, depth: int = None):
    """
    Parameter count is fixed by qubit number (depth argument ignored,
    kept for API symmetry). Each conv layer: pairs of 2-qubit blocks (4 params);
    each pool layer: one controlled rotation (2 params) per surviving pair.
    Returns total flat parameter count as (P,) shape.
    """
    n = n_qubits
    total = 0
    while n > 1:
        pairs = n // 2
        total += pairs * 4           # convolution blocks
        total += pairs * 2           # pooling rotations
        n = (n + 1) // 2
    return (total,)


def qcnn(params, wires):
    """Convolution-pooling hierarchy until one active qubit remains."""
    active = list(wires)
    idx = 0
    while len(active) > 1:
        # --- convolution on adjacent pairs
        for i in range(0, len(active) - 1, 2):
            _two_qubit_block(params[idx:idx + 4], active[i], active[i + 1])
            idx += 4
        # --- pooling: measure-free conditional rotation, discard odd qubits
        new_active = []
        for i in range(0, len(active) - 1, 2):
            ctrl, tgt = active[i + 1], active[i]
            qml.CRZ(params[idx], wires=[ctrl, tgt]); idx += 1
            qml.CRX(params[idx], wires=[ctrl, tgt]); idx += 1
            new_active.append(tgt)
        if len(active) % 2 == 1:
            new_active.append(active[-1])
        active = new_active


# ----------------------------------------------------------------------
# Registry
# ----------------------------------------------------------------------
ANSATZE = {
    "hea":  {"fn": hea,  "shape": hea_shape},
    "mps":  {"fn": mps,  "shape": mps_shape},
    "qcnn": {"fn": qcnn, "shape": qcnn_shape},
}


def n_params(name: str, n_qubits: int, depth: int) -> int:
    return int(np.prod(ANSATZE[name]["shape"](n_qubits, depth)))
