"""Simple one-function API for unitary synthesis.

This module provides a simplified interface for quick circuit synthesis
with sensible defaults. Perfect for users who just want to optimize a circuit
without worrying about configuration details.

Example:
    >>> from qiskit import QuantumCircuit
    >>> from unitary_synthesis.simple_api import optimize_circuit
    >>> 
    >>> # Create your circuit
    >>> qc = QuantumCircuit(3)
    >>> qc.h(0)
    >>> qc.cx(0, 1)
    >>> qc.cx(1, 2)
    >>> 
    >>> # One-line optimization
    >>> qasm_output = optimize_circuit(qc)
    >>> print(qasm_output)
"""

from typing import Optional, Dict, Any
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator
import numpy as np

from .synthesizer import synthesize, SynthesisResult
from ..utils.backend import global_device


def optimize_circuit(
    target_circuit: QuantumCircuit,
    depth: int = 20,
    topology: str = 'ring',
    gate_type: str = 'cz',
    rotation_gates: str = 'zxz',
    learning_rate: float = 0.01,
    max_iterations: int = 1000,
    target_loss: float = 1e-6,
    include_measurements: bool = True,
    verbose: bool = True,
    method: str = 'layered',
    qasm_output: bool = True,
    **kwargs
) -> str:
    """Optimize a quantum circuit and return QASM output (one-line API).
    
    This is the simplest way to use the unitary synthesis package.
    It takes a Qiskit circuit and returns optimized QASM with sensible defaults.
    
    Args:
        target_circuit: Input Qiskit QuantumCircuit to optimize
        depth: Number of ansatz layers (default: 20)
        topology: Entanglement topology (default: 'ring')
            - 'ring': Ring topology (each qubit connects to next, last to first)
            - 'linear': Linear/chain topology (each qubit connects to next)
            - 'all': All-to-all connectivity
        gate_type: Two-qubit gate type (default: 'cz')
            - 'cz': Controlled-Z gate
            - 'cx': CNOT gate
            - 'cp': Controlled-Phase gate
        rotation_gates: Single-qubit rotation pattern (default: 'zxz')
            - 'zxz': RZ-RX-RZ decomposition (standard)
            - 'xyz': RX-RY-RZ decomposition
        learning_rate: Optimization learning rate (default: 0.01)
        max_iterations: Maximum optimization iterations (default: 1000)
        target_loss: Target loss threshold for early stopping (default: 1e-6)
        include_measurements: Add measurements to output QASM (default: True)
        verbose: Print optimization progress (default: True)
        method: Synthesis method (default: 'layered')
            - 'layered': Standard layered ansatz (recommended for most cases)
            - 'auto': Automatic method selection
            - 'cpflow': CPFlow multi-stage (best for gate reduction)
        **kwargs: Additional configuration passed to synthesizer
    
    Returns:
        QASM string (OpenQASM 2.0 format) with optimized circuit
    
    Example:
        >>> from qiskit import QuantumCircuit
        >>> from unitary_synthesis.simple_api import optimize_circuit
        >>> 
        >>> # Simple 2-qubit Bell state
        >>> qc = QuantumCircuit(2)
        >>> qc.h(0)
        >>> qc.cx(0, 1)
        >>> 
        >>> # Optimize with defaults
        >>> qasm = optimize_circuit(qc)
        >>> print(qasm)
        >>> 
        >>> # Customize parameters
        >>> qasm = optimize_circuit(
        ...     qc,
        ...     depth=10,
        ...     topology='linear',
        ...     learning_rate=0.05,
        ...     max_iterations=500,
        ...     verbose=False
        ... )
        >>> 
        >>> # Save to file
        >>> with open('output.qasm', 'w') as f:
        ...     f.write(qasm)
    
    Notes:
        - The function automatically selects the best backend (PyTorch > JAX > NumPy)
        - For large circuits (>6 qubits), consider using method='cpflow'
        - Increase depth if final loss is high
        - Decrease learning_rate if optimization is unstable
    """
    # Build configuration
    config = {
        'topology': topology,
        'depth': depth,
        'gate_type': gate_type,
        'rotation_gates': rotation_gates,
        'learning_rate': learning_rate,
        'max_iterations': max_iterations,
        'target_loss': target_loss,
        'verbose': verbose,
        **kwargs
    }
    
    if verbose:
        print("=" * 80)
        print("  UNITARY SYNTHESIS - CIRCUIT OPTIMIZATION")
        print("=" * 80)
        print(f"\nInput Circuit:")
        print(f"  Qubits: {target_circuit.num_qubits}")
        print(f"  Depth: {target_circuit.depth()}")
        print(f"  Gates: {target_circuit.count_ops()}")
        print(f"\nOptimization Settings:")
        print(f"  Method: {method}")
        print(f"  Ansatz depth: {depth}")
        print(f"  Topology: {topology}")
        print(f"  Gate type: {gate_type}")
        print(f"  Rotation gates: {rotation_gates}")
        print(f"  Learning rate: {learning_rate}")
        print(f"  Max iterations: {max_iterations}")
        print(f"  Target loss: {target_loss:.2e}")
        print(f"  Backend: {global_device.backend}")
        print("\nStarting optimization...")
        print("-" * 80)
    
    # Run synthesis
    result = synthesize(
        target_circuit=target_circuit,
        method=method,
        config=config
    )
    
    if verbose:
        print("-" * 80)
        print("\n✓ Optimization Complete!")
        print(f"  Final loss: {result.final_loss:.2e}")
        print(f"  Iterations: {result.metadata.get('iterations', 'N/A')}")
        print(f"  Converged: {result.metadata.get('converged', 'N/A')}")
        print(f"\nOutput Circuit:")
        print(f"  Qubits: {result.circuit.num_qubits}")
        print(f"  Depth: {result.circuit.depth()}")
        print(f"  Gates: {result.circuit.count_ops()}")
        
        # Compute fidelity if possible
        try:
            from ..utils.distance import cost_HST
            target_u = Operator(target_circuit.reverse_bits()).data
            synth_u = Operator(result.circuit.reverse_bits()).data
            distance = cost_HST(target_u, synth_u)
            fidelity = 1.0 - distance
            print(f"\nFidelity: {fidelity:.6f}")
            print(f"HST Distance: {distance:.2e}")
        except:
            pass
        
        print("\n" + "=" * 80)
    
    if qasm_output:
        # Return QASM string
        return result.qasm(include_measurements=include_measurements)
    else:
        # Return SynthesisResult object
        return result

def optimize_circuit_advanced(
    target_circuit: QuantumCircuit,
    save_to: Optional[str] = None,
    return_result: bool = False,
    **kwargs
) -> str:
    """Advanced version with file saving and result object return.
    
    Args:
        target_circuit: Input Qiskit QuantumCircuit
        save_to: Optional file path to save QASM (default: None)
        return_result: If True, return SynthesisResult instead of QASM string (default: False)
        **kwargs: All arguments from optimize_circuit()
    
    Returns:
        QASM string (or SynthesisResult if return_result=True)
    
    Example:
        >>> # Save to file
        >>> qasm = optimize_circuit_advanced(qc, save_to='output.qasm')
        >>> 
        >>> # Get full result object
        >>> result = optimize_circuit_advanced(qc, return_result=True)
        >>> print(result.final_loss)
        >>> print(result.metadata)
    """
    # Extract special parameters
    include_measurements = kwargs.pop('include_measurements', True)
    
    # Get QASM
    qasm_output = optimize_circuit(target_circuit, include_measurements=include_measurements, **kwargs)
    
    # Save to file if requested
    if save_to is not None:
        with open(save_to, 'w') as f:
            f.write(qasm_output)
        if kwargs.get('verbose', True):
            print(f"\n✓ Saved QASM to: {save_to}")
    
    # Return result object if requested
    if return_result:
        # Re-run to get result object (TODO: optimize this)
        result = synthesize(
            target_circuit=target_circuit,
            method=kwargs.get('method', 'layered'),
            config=kwargs
        )
        return result
    
    return qasm_output


__all__ = [
    "optimize_circuit",
    "optimize_circuit_advanced",
]


if __name__ == "__main__":
    print("[simple_api] self-test start")
    
    from qiskit import QuantumCircuit
    
    # Test 1: Simple 2-qubit circuit
    print("\n--- Test 1: Simple 2-qubit Bell state ---")
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)
    
    print("\nTarget circuit:")
    print(qc.draw(output='text'))
    
    # Optimize with defaults
    qasm_output = optimize_circuit(
        qc,
        depth=5,
        max_iterations=100,
        target_loss=1e-4,
        verbose=True
    )
    
    print("\n--- QASM Output (first 20 lines) ---")
    lines = qasm_output.split('\n')
    for line in lines[:20]:
        print(line)
    if len(lines) > 20:
        print(f"... ({len(lines) - 20} more lines)")
    
    # Test 2: Save to file
    print("\n\n--- Test 2: Save to file ---")
    qc2 = QuantumCircuit(3)
    qc2.h([0, 1, 2])
    qc2.cz(0, 1)
    qc2.cz(1, 2)
    
    qasm_output2 = optimize_circuit_advanced(
        qc2,
        save_to='/tmp/test_simple_api.qasm',
        depth=3,
        topology='ring',
        max_iterations=50,
        verbose=False
    )
    
    print("✓ Saved to /tmp/test_simple_api.qasm")
    
    # Test 3: Return result object
    print("\n--- Test 3: Return result object ---")
    result = optimize_circuit_advanced(
        qc,
        return_result=True,
        depth=3,
        max_iterations=50,
        verbose=False
    )
    
    print(f"Result type: {type(result)}")
    print(f"Final loss: {result.final_loss:.2e}")
    print(f"Metadata: {result.metadata}")
    
    print("\n✅ [simple_api] self-test done")

