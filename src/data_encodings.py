"""
Encoding strategies (Section 4.2 of the manuscript).

Each encoder has signature  encoder(x, wires)  and a companion
`features(n_qubits)` giving the number of input features it consumes.
"""

import pennylane as qml
import numpy as np


def basis_features(n_qubits): return n_qubits
def basis_encode(x, wires):
    """Basis encoding: x thresholded to bits."""
    bits = (np.asarray(x) > 0.5).astype(int)
    qml.BasisState(bits, wires=wires)


def angle_features(n_qubits): return n_qubits
def angle_encode(x, wires):
    """Angle encoding: one feature per qubit RY rotation."""
    for i, w in enumerate(wires):
        qml.RY(np.pi * x[i], wires=w)


def amplitude_features(n_qubits): return 2 ** n_qubits
def amplitude_encode(x, wires):
    """Amplitude encoding with automatic normalization + padding."""
    qml.AmplitudeEmbedding(x, wires=wires, normalize=True, pad_with=0.0)


def reupload_features(n_qubits): return n_qubits
def reupload_encode(x, wires):
    """
    One re-uploading *sub-block* (RY(x)+RZ(x) per qubit).
    The re-uploading model interleaves this with trainable blocks
    R times; the interleaving is handled by the model builder in
    diagnostics.py / training code, not here.
    """
    for i, w in enumerate(wires):
        qml.RY(np.pi * x[i], wires=w)
        qml.RZ(np.pi * x[i], wires=w)


ENCODINGS = {
    "basis":     {"fn": basis_encode,     "features": basis_features,     "reupload": False},
    "angle":     {"fn": angle_encode,     "features": angle_features,     "reupload": False},
    "amplitude": {"fn": amplitude_encode, "features": amplitude_features, "reupload": False},
    "reupload":  {"fn": reupload_encode,  "features": reupload_features,  "reupload": True},
}
