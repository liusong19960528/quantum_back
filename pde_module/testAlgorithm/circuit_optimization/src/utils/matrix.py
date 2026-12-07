"""Backend-agnostic matrix helpers and quantum gate matrices.

This module provides:
- Backend-agnostic array creation helpers (_array, _eye, _asarray, etc.)
- Basic Pauli matrices (X, Y, Z)
- Single-qubit rotation matrices (RX, RY, RZ)
- Two-qubit gate matrices (CX, CZ, CP)
- Multi-qubit gates (Toffoli)

Precision control:
- Set COMPLEX_DTYPE environment variable to "64" or "128" (default: "64")
- JAX only supports complex64 (will use complex64 regardless of setting)
- PyTorch and NumPy support both complex64 and complex128
"""

import math
import os
from .backend import global_device

# Backend-agnostic numeric module (JAX/NumPy/Torch)
xp = global_device.lib
_BACKEND = global_device.backend
_DEVICE = global_device.device

# Determine complex dtype based on backend and environment variable
_PRECISION = os.getenv("COMPLEX_DTYPE", "64")

if _BACKEND == "jax":
    # JAX only supports complex64 in most operations
    _CDTYPE = xp.complex64
    _RDTYPE = xp.float32
elif _BACKEND == "torch":
    if _PRECISION == "128":
        _CDTYPE = xp.complex128
        _RDTYPE = xp.float64
    else:
        _CDTYPE = xp.complex64
        _RDTYPE = xp.float32
else:  # numpy
    if _PRECISION == "128":
        _CDTYPE = xp.complex128
        _RDTYPE = xp.float64
    else:
        _CDTYPE = xp.complex64
        _RDTYPE = xp.float32


# ========== Backend-agnostic helpers ==========

def _eye(n: int):
    """Create an n×n identity matrix."""
    if _BACKEND == "torch":
        return xp.eye(n, dtype=_CDTYPE, device=_DEVICE)
    return xp.identity(n, dtype=_CDTYPE)


def _ones(shape):
    """Create an array of ones."""
    if _BACKEND == "torch":
        return xp.ones(shape, dtype=_CDTYPE, device=_DEVICE)
    return xp.ones(shape, dtype=_CDTYPE)


def _zeros(shape):
    """Create an array of zeros."""
    if _BACKEND == "torch":
        return xp.zeros(shape, dtype=_CDTYPE, device=_DEVICE)
    return xp.zeros(shape, dtype=_CDTYPE)


def _asarray(a, dtype=None):
    """Convert input to array/tensor (for scalars and existing arrays)."""
    if _BACKEND == "torch":
        return xp.as_tensor(a, dtype=dtype or _CDTYPE, device=_DEVICE)
    return xp.asarray(a, dtype=dtype or _CDTYPE)


def _array(a, dtype=None):
    """Create a new array/tensor from nested lists."""
    if _BACKEND == "torch":
        return xp.tensor(a, dtype=dtype or _CDTYPE, device=_DEVICE)
    return xp.array(a, dtype=dtype or _CDTYPE)


def _kron(a, b):
    """Kronecker product."""
    return xp.kron(a, b)


def _allclose(a, b, atol=1e-6):
    if _BACKEND == "torch":
        return bool(xp.allclose(a, b, atol=atol))
    return xp.allclose(a, b, atol=atol)


# ========== Pauli matrices ==========

X = _array([[0, 1],
            [1, 0]], dtype=_CDTYPE)

Y = _array([[0, -1j],
            [1j, 0]], dtype=_CDTYPE)

Z = _array([[1, 0],
            [0, -1]], dtype=_CDTYPE)


# ========== Single-qubit rotation gates ==========

def _rotation_matrix(pauli_mat, angle):
    """Generic rotation: exp(-i * angle/2 * pauli_mat)."""
    a = _asarray(angle)
    return xp.cos(a / 2) * _eye(2) - 1j * pauli_mat * xp.sin(a / 2)


def RX(angle):
    """Rotation around X-axis."""
    return _rotation_matrix(X, angle)


def RY(angle):
    """Rotation around Y-axis."""
    return _rotation_matrix(Y, angle)


def RZ(angle):
    """Rotation around Z-axis."""
    return _rotation_matrix(Z, angle)


# ========== Two-qubit gates ==========

CX = _array([[1, 0, 0, 0],
             [0, 1, 0, 0],
             [0, 0, 0, 1],
             [0, 0, 1, 0]], dtype=_CDTYPE)

CZ = _array([[1, 0, 0, 0],
             [0, 1, 0, 0],
             [0, 0, 1, 0],
             [0, 0, 0, -1]], dtype=_CDTYPE)


def CP(angle):
    """Controlled-phase gate.
    
    For angle=0 or 2π: identity
    For angle=π: equivalent to CZ
    """
    a = _asarray(angle)
    phase = _array([[1, 0], [0, xp.exp(1j * a)]], dtype=_CDTYPE)
    proj0 = _array([[1, 0], [0, 0]], dtype=_CDTYPE)
    proj1 = _array([[0, 0], [0, 1]], dtype=_CDTYPE)
    return _kron(proj0, _eye(2)) + _kron(proj1, phase)


# ========== Multi-qubit gates (from Qiskit) ==========

def _build_toffoli5():
    """5-qubit Toffoli: 4 controls, 1 target."""
    from qiskit import QuantumCircuit
    from qiskit.circuit.library import MCXGate
    from qiskit.quantum_info import Operator
    
    qc = QuantumCircuit(5)
    qc.append(MCXGate(4), [0, 1, 2, 3, 4])
    u_np = Operator(qc.reverse_bits()).data
    return _asarray(u_np, dtype=_CDTYPE)


TOFFOLI5 = _build_toffoli5()


__all__ = [
    # Helpers
    "_eye", "_ones", "_zeros", "_asarray", "_array", "_kron", "_allclose",
    # Pauli
    "X", "Y", "Z",
    # Rotations
    "RX", "RY", "RZ",
    # Two-qubit
    "CX", "CZ", "CP",
    # Multi-qubit
    "TOFFOLI5",
]


# ========== Self-test ==========

if __name__ == "__main__":
    print("[matrix] self-test start")
    global_device.info()
    print(f"[Precision] Complex dtype: {_CDTYPE}, Real dtype: {_RDTYPE}")
    
    # Test Pauli matrices
    print("\n--- Pauli matrices ---")
    print("X shape:", tuple(X.shape), "dtype:", X.dtype)
    print("Y shape:", tuple(Y.shape), "dtype:", Y.dtype)
    print("Z shape:", tuple(Z.shape), "dtype:", Z.dtype)
    
    # Test rotation matrices
    print("\n--- Rotation matrices ---")
    angle = 1.234
    rx = RX(angle)
    ry = RY(angle)
    rz = RZ(angle)
    print("RX(1.234) shape:", tuple(rx.shape))
    print("RY(1.234) shape:", tuple(ry.shape))
    print("RZ(1.234) shape:", tuple(rz.shape))
    
    # Test two-qubit gates
    print("\n--- Two-qubit gates ---")
    print("CX shape:", tuple(CX.shape))
    print("CZ shape:", tuple(CZ.shape))
    cp_pi = CP(math.pi)
    print("CP(π) shape:", tuple(cp_pi.shape))
    print("CP(π) ≈ CZ:", _allclose(cp_pi, CZ, atol=1e-5))
    
    # Test Toffoli
    print("\n--- Multi-qubit gates ---")
    print("TOFFOLI5 shape:", tuple(TOFFOLI5.shape))
    
    # Test unitarity (U† U = I)
    print("\n--- Unitarity check ---")
    if _BACKEND == "torch":
        rx_dag = xp.conj(rx).T
    else:
        rx_dag = xp.conj(rx.T)
    
    identity_check = rx_dag @ rx
    identity_expected = _eye(2)
    
    # Calculate error metrics
    diff = identity_check - identity_expected
    if _BACKEND == "torch":
        max_error = float(xp.max(xp.abs(diff)).item())
        frobenius_error = float(xp.norm(diff).item())
    else:
        max_error = float(xp.max(xp.abs(diff)))
        frobenius_error = float(xp.linalg.norm(diff))
    
    is_unitary_1e5 = _allclose(identity_check, identity_expected, atol=1e-5)
    is_unitary_1e6 = _allclose(identity_check, identity_expected, atol=1e-6)
    is_unitary_1e7 = _allclose(identity_check, identity_expected, atol=1e-7)
    
    print(f"RX is unitary (atol=1e-5): {is_unitary_1e5}")
    print(f"RX is unitary (atol=1e-6): {is_unitary_1e6}")
    print(f"RX is unitary (atol=1e-7): {is_unitary_1e7}")
    print(f"Max error |U†U - I|: {max_error:.2e}")
    print(f"Frobenius norm ||U†U - I||: {frobenius_error:.2e}")
    
    # Multi-backend and precision testing instructions
    print("\n\n" + "="*60)
    print("Testing with different backends and precision")
    print("="*60)
    print("\nBackend control:")
    print("  BACKEND=jax python -m src.utils.matrix")
    print("  BACKEND=torch python -m src.utils.matrix")
    print("  BACKEND=numpy python -m src.utils.matrix")
    print("\nPrecision control (for torch/numpy):")
    print("  COMPLEX_DTYPE=64 BACKEND=torch python -m src.utils.matrix")
    print("  COMPLEX_DTYPE=128 BACKEND=torch python -m src.utils.matrix")
    print("  COMPLEX_DTYPE=128 BACKEND=numpy python -m src.utils.matrix")
    print("\nNote: JAX only supports complex64")
    
    print("\n[matrix] self-test done")

