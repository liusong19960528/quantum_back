"""Backend-agnostic distance metrics between two unitary matrices.

This module provides distance and discrepancy measures for comparing two matrices:
- Trace product: Tr(U†V)
- Discrepancy: normalized trace product distance
- Hilbert-Schmidt Test (HST): squared trace product distance
- Permutation-aware distances
- Modulo identity/diagonal comparisons
- Support for JAX, PyTorch, and NumPy backends
"""

from itertools import permutations
from qiskit.circuit.library import PermutationGate
from qiskit.quantum_info import Operator

from .backend import global_device

# Backend-agnostic numeric module
xp = global_device.lib
_BACKEND = global_device.backend


# ========== Basic distance metrics ==========

def trace_prod(u, v):
    """Scalar product of two matrices defined by Tr(U†V).
    
    Note: Computing full matrix product is unnecessary.
    Element-wise product is sufficient.
    
    Args:
        u: First matrix
        v: Second matrix
    
    Returns:
        Trace of U†V (complex scalar)
    """
    if _BACKEND == "torch":
        return (xp.conj(u) * v).sum()
    return (u.conj() * v).sum()


def disc(u, u_target):
    """Discrepancy between two unitary matrices based on trace product.
    
    Normalized so that disc(u,u)=0, disc(u,v)=1 when u,v are orthogonal.
    
    Args:
        u: First unitary matrix
        u_target: Second unitary matrix (target)
    
    Returns:
        Discrepancy measure in [0, 1]
    """
    n = u_target.shape[0]
    return 1 - xp.abs(trace_prod(u, u_target)) / n


def cost_HST(u, u_target):
    """Hilbert-Schmidt Test (HST) distance between two unitary matrices.
    
    Discrepancy proportional to the trace product squared.
    Normalized so that cost_HST(u,u)=0, cost_HST(u,v)=1 when orthogonal.
    
    This is the most commonly used distance metric for unitary optimization.
    
    Args:
        u: First unitary matrix
        u_target: Second unitary matrix (target)
    
    Returns:
        HST distance in [0, 1]
    """
    n = u_target.shape[0]
    if _BACKEND == "torch":
        trace_val = (u * xp.conj(u_target)).sum()
    else:
        trace_val = (u * u_target.conj()).sum()
    return 1 - xp.abs(trace_val) ** 2 / n ** 2


# ========== Permutation-aware distances ==========

def disc2_swap(u, u_target, num_qubits):
    """Discrepancy considering all permutations of qubits.
    
    Computes the product of HST distances over all qubit permutations.
    Useful for comparing circuits that may have different qubit orderings.
    
    Args:
        u: Unitary matrix
        u_target: Target unitary matrix
        num_qubits: Number of qubits
    
    Returns:
        Product of HST distances over all permutations
    """
    # Generate permutation matrices (returns numpy arrays from Qiskit)
    perms_np = [Operator(PermutationGate(p)).data for p in permutations(list(range(num_qubits)))]
    
    # Convert to backend arrays
    if _BACKEND == "torch":
        perms = [xp.tensor(p, dtype=xp.complex64, device=global_device.device) for p in perms_np]
    else:
        perms = [xp.array(p, dtype=xp.complex64) for p in perms_np]
    
    costs = [cost_HST(m @ u, u_target) for m in perms]
    
    # Convert costs to array and compute product
    if _BACKEND == "torch":
        return xp.prod(xp.tensor(costs))
    else:
        return xp.prod(xp.array(costs))


# ========== Modulo transformations ==========

def disc_modulo_identity(u_target, u, num_qubits, wires):
    """Discrepancy between u and u_target modulo identity on wires.
    
    Returns 0 if u is equivalent to u_target up to a transformation
    acting as identity on specified wires.
    
    Useful for comparing circuits that differ only in gates on specific qubits.
    
    Args:
        u_target: Target unitary matrix
        u: Unitary matrix to compare
        num_qubits: Number of qubits
        wires: Wire indices to check for identity
    
    Returns:
        Discrepancy value (0 if equivalent modulo identity)
    """
    from .matrix_analysis import tensor_identity_loss
    
    if _BACKEND == "torch":
        diff = xp.conj(u @ u_target).T
    else:
        diff = (u @ u_target).conj().T
    return tensor_identity_loss(diff, num_qubits, wires)


def disc_modulo_diagonal(u_target, u, num_qubits, wires):
    """Discrepancy between u and u_target modulo diagonal on wires.
    
    Returns 0 if u is equivalent to u_target times a diagonal transformation
    followed by arbitrary transformations not touching specified wires.
    
    Useful for comparing circuits up to local phase gates.
    
    Args:
        u_target: Target unitary matrix
        u: Unitary matrix to compare
        num_qubits: Number of qubits
        wires: Wire indices to check for diagonal
    
    Returns:
        Discrepancy value (0 if equivalent modulo diagonal)
    """
    from .matrix_analysis import tensor_diagonal_loss
    
    if _BACKEND == "torch":
        diff = xp.conj(u @ u_target).T
    else:
        diff = (u @ u_target).conj().T
    return tensor_diagonal_loss(diff, num_qubits, wires)


__all__ = [
    # Basic distance metrics (two matrices)
    "trace_prod",
    "disc",
    "cost_HST",
    # Permutation-aware distances (two matrices)
    "disc2_swap",
    # Modulo transformations (two matrices)
    "disc_modulo_identity",
    "disc_modulo_diagonal",
]


# ========== Self-test ==========

if __name__ == "__main__":
    print("[distance] self-test start")
    global_device.info()
    
    import numpy as np
    from scipy.stats import unitary_group
    
    # Create test matrices
    u1_np = unitary_group.rvs(4, random_state=42)
    u2_np = unitary_group.rvs(4, random_state=123)
    
    if _BACKEND == "torch":
        u1 = xp.tensor(u1_np, dtype=xp.complex64, device=global_device.device)
        u2 = xp.tensor(u2_np, dtype=xp.complex64, device=global_device.device)
    else:
        u1 = xp.array(u1_np, dtype=xp.complex64)
        u2 = xp.array(u2_np, dtype=xp.complex64)
    
    # Test trace_prod
    print("\n--- trace_prod ---")
    tp = trace_prod(u1, u2)
    print(f"trace_prod(u1, u2) = {tp}")
    
    # Test disc
    print("\n--- disc ---")
    d = disc(u1, u2)
    print(f"disc(u1, u2) = {float(d):.6f}")
    print(f"disc(u1, u1) = {float(disc(u1, u1)):.2e}")
    
    # Test cost_HST
    print("\n--- cost_HST ---")
    cost = cost_HST(u1, u2)
    print(f"cost_HST(u1, u2) = {float(cost):.6f}")
    print(f"cost_HST(u1, u1) = {float(cost_HST(u1, u1)):.2e}")
    
    # # Test permutation_matrices
    # print("\n--- permutation_matrices ---")
    # perms = permutation_matrices(2)
    # print(f"permutation_matrices(2): {len(perms)} matrices")
    
    # Test disc2_swap
    print("\n--- disc2_swap ---")
    swap = disc2_swap(u1, u2, 2)
    print(f"disc2_swap(u1, u2, 2) = {float(swap):.6f}")
    
    # Test disc_modulo_identity
    print("\n--- disc_modulo_identity ---")
    try:
        mod_id = disc_modulo_identity(u1, u2, 2, [0])
        print(f"disc_modulo_identity(u1, u2, 2, [0]) = {float(mod_id):.6f}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test disc_modulo_diagonal
    print("\n--- disc_modulo_diagonal ---")
    try:
        mod_diag = disc_modulo_diagonal(u1, u2, 2, [0])
        print(f"disc_modulo_diagonal(u1, u2, 2, [0]) = {float(mod_diag):.6f}")
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n[distance] self-test done")

