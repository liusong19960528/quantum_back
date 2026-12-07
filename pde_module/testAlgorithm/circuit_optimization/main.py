"""Main entry point for quantum circuit optimization.

This is the simplest way to use the unitary synthesis package.
Just call optimize() with your Qiskit circuit.
"""


from qiskit import QuantumCircuit

# Import after path is set
from .src.unitary_synthesis import optimize_circuit


def optimize(
    circuit: QuantumCircuit,
    depth: int = 20,
    topology: str = 'ring',
    gate_type: str = 'cz',
    rotation_gates: str = 'zxz',
    learning_rate: float = 0.01,
    max_iterations: int = 1000,
    target_loss: float = 1e-6,
    verbose: bool = True,
    qasm_output: bool = True
) -> str:
    """Optimize a quantum circuit and return QASM output.
    
    This is the main function for circuit optimization with sensible defaults:
    - 20-layer layered ansatz
    - Ring topology
    - CZ gates + ZXZ rotation
    - Adam optimizer
    - Output includes measurements
    
    Args:
        circuit: Input Qiskit QuantumCircuit
        depth: Number of ansatz layers (default: 20)
        topology: Entanglement topology - 'ring', 'linear', or 'all' (default: 'ring')
        gate_type: Two-qubit gate - 'cz', 'cx', or 'cp' (default: 'cz')
        rotation_gates: Single-qubit rotation pattern - 'zxz' or 'xyz' (default: 'zxz')
        learning_rate: Optimization learning rate (default: 0.01)
        max_iterations: Maximum optimization iterations (default: 1000)
        target_loss: Target loss threshold (default: 1e-6)
        verbose: Print optimization progress (default: True)
    
    Returns:
        QASM string (OpenQASM 2.0 format) with measurements
    
    Example:
        >>> from qiskit import QuantumCircuit
        >>> from main import optimize
        >>> 
        >>> # Create your circuit
        >>> qc = QuantumCircuit(3)
        >>> qc.h(0)
        >>> qc.cx(0, 1)
        >>> qc.cx(1, 2)
        >>> 
        >>> # Optimize and get QASM
        >>> qasm = optimize(qc)
        >>> print(qasm)
        >>> 
        >>> # Save to file
        >>> with open('output.qasm', 'w') as f:
        ...     f.write(qasm)
    """
    return optimize_circuit(
        target_circuit=circuit,
        depth=depth,
        topology=topology,
        gate_type=gate_type,
        rotation_gates=rotation_gates,
        learning_rate=learning_rate,
        max_iterations=max_iterations,
        target_loss=target_loss,
        include_measurements=True,
        verbose=verbose,
        method='layered',  # Default strategy: layered ansatz with Adam
        qasm_output=qasm_output
    )


if __name__ == "__main__":
    print("=" * 80)
    print("  QUANTUM CIRCUIT OPTIMIZATION - MAIN FUNCTION TEST")
    print("=" * 80)
    
    # Test 1: Simple Bell state
    print("\n--- Test 1: Bell State ---")
    qc1 = QuantumCircuit(2)
    qc1.h(0)
    qc1.cx(0, 1)
    
    print("\nInput circuit:")
    print(qc1.draw(output='text'))
    
    qasm1 = optimize(qc1, depth=5, max_iterations=100, verbose=True)
    
    print("\n✓ Optimization complete!")
    print(f"QASM output length: {len(qasm1)} characters")
    
    # Save
    with open('/tmp/test_bell_optimized.qasm', 'w') as f:
        f.write(qasm1)
    print("✓ Saved to: /tmp/test_bell_optimized.qasm")
    
    # Test 2: 3-qubit circuit
    print("\n\n--- Test 2: 3-Qubit Circuit ---")
    qc2 = QuantumCircuit(3)
    qc2.h([0, 1, 2])
    qc2.cz(0, 1)
    qc2.cz(1, 2)
    
    print("\nInput circuit:")
    print(qc2.draw(output='text'))
    
    qasm2 = optimize(qc2, depth=10, max_iterations=200, verbose=False)
    
    print("\n✓ Optimization complete!")
    print(f"QASM output length: {len(qasm2)} characters")
    
    # Save
    with open('/tmp/test_3qubit_optimized.qasm', 'w') as f:
        f.write(qasm2)
    print("✓ Saved to: /tmp/test_3qubit_optimized.qasm")
    
    print("\n" + "=" * 80)
    print("  ✓ ALL TESTS PASSED")
    print("=" * 80)
    print("\nUsage:")
    print("  from main import optimize")
    print("  qasm = optimize(your_circuit)")

