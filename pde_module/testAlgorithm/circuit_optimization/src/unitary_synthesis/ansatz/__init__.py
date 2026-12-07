"""Quantum circuit ansatz module.

This module provides tools for constructing parameterized quantum circuits (ansatz)
used in variational quantum algorithms and unitary synthesis.

Main Components:
- BaseAnsatz: Abstract base class for all ansatz implementations
- Ansatz: Layered ansatz based on entanglement blocks
- EntanglingBlock: Two-qubit building blocks
- Layer topologies: chain, ring, connected
- ansatz_utils: Theoretical bounds and utility functions

Example Usage:
    >>> from unitary_synthesis.ansatz import Ansatz, ring_layer
    >>> 
    >>> # Create a 3-qubit ring ansatz with 2 layers
    >>> placements = {'layers': [ring_layer(3), 2], 'free': []}
    >>> ansatz = Ansatz(num_qubits=3, entangling_gate_name='cz', 
    ...                 placements=placements, rotation_gates='xyz')
    >>> 
    >>> # Generate random angles and compute unitary
    >>> angles = ansatz.random_angles(seed=42)
    >>> unitary = ansatz.unitary(angles)
    >>> 
    >>> # Get Qiskit circuit
    >>> circuit = ansatz.circuit(angles)
"""

from .base_ansatz import BaseAnsatz
from .entanglement_block import (
    # Ansatz class
    Ansatz,
    EntanglingBlock,
    # Topology functions
    chain_layer,
    ring_layer,
    connected_layer,
    fill_layers,
    num_qubits_from_layer,
    # Utilities
    split_angles,
)
from .ansatz_utils import theoretical_lower_bound
from .qasm_to_ansatz import QASMAnsatz, parse_qasm_line

__all__ = [
    # Base classes
    "BaseAnsatz",
    
    # Main ansatz
    "Ansatz",
    "EntanglingBlock",
    
    # Topology definitions
    "chain_layer",
    "ring_layer",
    "connected_layer",
    "fill_layers",
    "num_qubits_from_layer",
    
    # Utilities
    "split_angles",
    "theoretical_lower_bound",
    
    # QASM-based ansatz
    "QASMAnsatz",
    "parse_qasm_line",
]

