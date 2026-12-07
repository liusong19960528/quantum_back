"""Unitary Synthesis Package.

This package provides a comprehensive framework for quantum circuit synthesis
using various optimization algorithms and ansatz structures.

Main Entry Points:
    1. optimize_circuit() - Simple one-line API (recommended for quick use)
    2. synthesize() - Full-featured interface for advanced users

Quick Start:
    >>> from unitary_synthesis import optimize_circuit
    >>> from qiskit import QuantumCircuit
    >>> 
    >>> # Create your circuit
    >>> qc = QuantumCircuit(2)
    >>> qc.h(0)
    >>> qc.cx(0, 1)
    >>> 
    >>> # One-line optimization (returns QASM string)
    >>> qasm_output = optimize_circuit(qc)
    >>> print(qasm_output)

Advanced Usage:
    >>> from unitary_synthesis import synthesize
    >>> 
    >>> # Full control over synthesis
    >>> result = synthesize(qc, method='layered', config={'depth': 2})
    >>> print(result.final_loss)
    >>> result.save_qasm('output.qasm')

Architecture:
    - simple_api.py: Simple one-function API
    - synthesizer.py: Full-featured interface
    - core/: Algorithm-agnostic training infrastructure
    - models/: Specific synthesis algorithms (layered, cpflow, etc.)
    - ansatz/: Circuit structure definitions
    - strategy/: Intelligent model selection and workflow
"""

# Simple API (recommended for most users)
from .simple_api import optimize_circuit, optimize_circuit_advanced

# Full API (for advanced users)
from .synthesizer import synthesize, SynthesisResult

__all__ = [
    # Simple API (one-line optimization)
    "optimize_circuit",
    "optimize_circuit_advanced",
    
    # Full API (advanced control)
    "synthesize",
    "SynthesisResult",
]

__version__ = "0.1.0"

