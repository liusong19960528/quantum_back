"""Utility functions for quantum circuit ansatz design and analysis.

This module provides helper functions for ansatz construction:
- Theoretical bounds on gate counts
- Circuit complexity analysis
"""


def theoretical_lower_bound(n):
    """Minimum number of CNOT gates to decompose arbitrary n-qubit unitary.
    
    This is a theoretical lower bound based on the dimension of the unitary group.
    The formula is derived from counting the degrees of freedom in an n-qubit
    unitary matrix and the number of parameters a CNOT gate can control.
    
    Args:
        n: Number of qubits
    
    Returns:
        Theoretical lower bound on CNOT count
    
    Reference:
        The bound is derived from (4^n - 3n - 1)/4 + 1
        
    Examples:
        >>> theoretical_lower_bound(2)
        3
        >>> theoretical_lower_bound(3)
        14
        >>> theoretical_lower_bound(4)
        59
    """
    return int((4**n - 3*n - 1) / 4 + 1)


__all__ = [
    "theoretical_lower_bound",
]


if __name__ == "__main__":
    print("[ansatz_utils] self-test start")
    
    print("\n--- Theoretical CNOT lower bounds ---")
    for n in range(2, 9):
        bound = theoretical_lower_bound(n)
        print(f"n={n}: {bound} CNOTs")
    
    print("\n[ansatz_utils] self-test done")

