"""Abstract base class for quantum circuit ansatz.

This module defines the interface that all ansatz implementations should follow.
An ansatz is a parameterized quantum circuit template used for variational algorithms.
"""

from abc import ABC, abstractmethod
from typing import Optional, List, Tuple, Any
import numpy as np


class BaseAnsatz(ABC):
    """Abstract base class for parameterized quantum circuit ansatz.
    
    All concrete ansatz implementations should inherit from this class and implement
    the required methods. This ensures a consistent interface across different ansatz types.
    
    Attributes:
        num_qubits (int): Number of qubits in the ansatz
        num_parameters (int): Total number of parameters in the ansatz
        backend (str): Backend used for computation ('jax', 'torch', or 'numpy')
    
    Example:
        >>> class MyAnsatz(BaseAnsatz):
        ...     def __init__(self, num_qubits):
        ...         super().__init__(num_qubits)
        ...         self.num_parameters = 3 * num_qubits
        ...     
        ...     def unitary(self, angles):
        ...         # Implement circuit evaluation
        ...         pass
        ...     
        ...     def circuit(self, angles=None):
        ...         # Implement Qiskit circuit generation
        ...         pass
    """
    
    def __init__(self, num_qubits: int):
        """Initialize the base ansatz.
        
        Args:
            num_qubits: Number of qubits in the quantum circuit
        
        Raises:
            ValueError: If num_qubits < 1
        """
        if num_qubits < 1:
            raise ValueError(f"Number of qubits must be at least 1, got {num_qubits}")
        
        self.num_qubits = num_qubits
        self.num_parameters = 0  # Should be set by subclasses
        
        # Detect backend from utils
        from ...utils.backend import global_device
        self.backend = global_device.backend
        self._xp = global_device.lib
    
    def unitary(self, angles: Any, differentiable: bool = False):
        """Compute the unitary matrix for given parameters.
        
        Args:
            angles: Array of parameters (backend-specific: jax.numpy, torch.Tensor, or numpy.ndarray)
            differentiable: If True, use differentiable implementation (if available).
                          If False (default), use fast Qiskit Operator.
        
        Returns:
            Unitary matrix of shape (2^num_qubits, 2^num_qubits)
        
        Note:
            - Default implementation uses Qiskit Operator (fast, not differentiable)
            - Subclasses can override to provide differentiable implementation
            - For gradient optimization, pass differentiable=True and ensure
              subclass implements it using apply_gate_to_tensor()
        """
        if differentiable:
            # Try to use differentiable implementation
            # Subclasses should override unitary_differentiable() method
            if hasattr(self, 'unitary_differentiable'):
                return self.unitary_differentiable(angles)
            else:
                raise NotImplementedError(
                    f"{self.__class__.__name__} does not provide a differentiable "
                    f"unitary() implementation. Either set differentiable=False or "
                    f"implement the unitary_differentiable() method."
                )
        
        # Default: Use Qiskit Operator (fast but not differentiable)
        # Convert angles to numpy for Qiskit circuit generation
        if self.backend == 'jax':
            angles_np = np.array(angles)
        elif self.backend == 'torch':
            angles_np = angles.detach().cpu().numpy()
        else:
            angles_np = np.asarray(angles)
        
        # Get Qiskit circuit with concrete parameter values
        qc = self.circuit(angles_np)
        
        # Convert to unitary using Qiskit Operator
        from qiskit.quantum_info import Operator
        unitary_np = Operator(qc.reverse_bits()).data
        
        # Convert to backend-specific array
        from ...utils.matrix import _asarray
        return _asarray(unitary_np)
    
    @abstractmethod
    def circuit(self, angles: Optional[np.ndarray] = None):
        """Generate a Qiskit QuantumCircuit representation.
        
        If angles are provided, returns a concrete circuit with fixed parameters.
        If angles is None, returns a parametrized circuit with Parameter objects.
        
        Args:
            angles: Optional array of parameter values. If None, returns parametrized circuit.
        
        Returns:
            qiskit.QuantumCircuit: The quantum circuit representation
        
        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement the circuit() method")
    
    def validate_angles(self, angles: Any) -> None:
        """Validate that the provided angles match the expected number of parameters.
        
        Args:
            angles: Array of parameters
        
        Raises:
            ValueError: If the number of angles doesn't match num_parameters
        """
        if hasattr(angles, 'shape'):
            num_angles = angles.shape[0] if len(angles.shape) > 0 else 1
        else:
            num_angles = len(angles) if hasattr(angles, '__len__') else 1
        
        if num_angles != self.num_parameters:
            raise ValueError(
                f"Expected {self.num_parameters} parameters, got {num_angles}. "
                f"Ansatz with {self.num_qubits} qubits requires {self.num_parameters} parameters."
            )
    
    def random_angles(self, seed: Optional[int] = None, distribution: str = 'uniform'):
        """Generate random initial angles for the ansatz.
        
        Args:
            seed: Random seed for reproducibility
            distribution: Distribution type ('uniform' or 'normal')
        
        Returns:
            Array of random angles compatible with the current backend
        """
        rng = np.random.default_rng(seed)
        
        if distribution == 'uniform':
            angles_np = rng.uniform(-np.pi, np.pi, size=self.num_parameters)
        elif distribution == 'normal':
            angles_np = rng.normal(0, np.pi/3, size=self.num_parameters)
        else:
            raise ValueError(f"Unknown distribution: {distribution}")
        
        # Convert to backend-specific array with correct device
        if self.backend == 'jax':
            import jax.numpy as jnp
            return jnp.array(angles_np)
        elif self.backend == 'torch':
            import torch
            from ...utils.backend import global_device
            device = global_device.device
            return torch.tensor(angles_np, dtype=torch.float32, device=device)
        else:  # numpy
            return angles_np
    
    def qasm(self, angles: Optional[np.ndarray] = None, include_measurements: bool = False) -> str:
        """Generate QASM string representation of the circuit.
        
        Args:
            angles: Optional parameter values. If None, uses random angles.
            include_measurements: If True, add measurements on all qubits (default: False)
        
        Returns:
            QASM string (OpenQASM 2.0 format)
        """
        if angles is None:
            angles = self.random_angles()
        
        # Convert to numpy if needed
        if isinstance(angles, np.ndarray):
            angles_np = angles
        elif self.backend == 'jax':
            angles_np = np.array(angles)
        elif self.backend == 'torch':
            if hasattr(angles, 'detach'):
                angles_np = angles.detach().cpu().numpy()
            else:
                angles_np = np.asarray(angles)
        else:
            angles_np = np.asarray(angles)
        
        circuit = self.circuit(angles_np)
        
        # Add measurements if requested
        if include_measurements:
            circuit = circuit.copy()
            circuit.measure_all()
        
        # Use Qiskit's qasm2 module for OpenQASM 2.0 export
        from qiskit import qasm2
        return qasm2.dumps(circuit)
    
    def qasm_file(self, filepath: str, angles: Optional[np.ndarray] = None, 
                  include_measurements: bool = False) -> None:
        """Save circuit as QASM file.
        
        Args:
            filepath: Output file path
            angles: Optional parameter values. If None, uses random angles.
            include_measurements: If True, add measurements on all qubits (default: False)
        """
        qasm_str = self.qasm(angles, include_measurements=include_measurements)
        with open(filepath, 'w') as f:
            f.write(qasm_str)
    
    def count_gates(self, angles: Optional[np.ndarray] = None) -> int:
        """Count the number of gates in the circuit.
        
        Args:
            angles: Optional parameter values. If None, uses random angles.
        
        Returns:
            Number of gates (excluding measurements)
        """
        if angles is None:
            angles = self.random_angles()
        
        # Convert to numpy if needed
        if isinstance(angles, np.ndarray):
            angles_np = angles
        elif self.backend == 'jax':
            angles_np = np.array(angles)
        elif self.backend == 'torch':
            if hasattr(angles, 'detach'):
                angles_np = angles.detach().cpu().numpy()
            else:
                angles_np = np.asarray(angles)
        else:
            angles_np = np.asarray(angles)
        
        circuit = self.circuit(angles_np)
        return len(circuit.data)
    
    def __repr__(self) -> str:
        """String representation of the ansatz."""
        return (f"{self.__class__.__name__}(num_qubits={self.num_qubits}, "
                f"num_parameters={self.num_parameters}, backend={self.backend})")


__all__ = [
    "BaseAnsatz",
]


if __name__ == "__main__":
    print("[base_ansatz] self-test start")
    
    # Test 1: Cannot instantiate abstract class directly
    print("\n--- Test 1: Abstract class instantiation ---")
    try:
        base = BaseAnsatz(num_qubits=3)
        print("FAIL: Should not be able to instantiate abstract class")
    except TypeError as e:
        print(f"Error (as expected): Cannot instantiate abstract class ({type(e).__name__})")
    
    # Test 2: Create a minimal concrete implementation
    print("\n--- Test 2: Minimal concrete implementation ---")
    class MinimalAnsatz(BaseAnsatz):
        def __init__(self, num_qubits):
            super().__init__(num_qubits)
            self.num_parameters = num_qubits  # One angle per qubit
        
        def circuit(self, angles=None):
            """Simple implementation: RY gates on all qubits."""
            from qiskit import QuantumCircuit
            qc = QuantumCircuit(self.num_qubits)
            if angles is not None:
                for i in range(self.num_qubits):
                    qc.ry(angles[i], i)
            return qc
    
    ansatz = MinimalAnsatz(num_qubits=3)
    print(f"Created: {ansatz}")
    print(f"  Num qubits: {ansatz.num_qubits}")
    print(f"  Num parameters: {ansatz.num_parameters}")
    print(f"  Backend: {ansatz.backend}")
    
    # Test 3: Random angle generation
    print("\n--- Test 3: Random angle generation ---")
    angles_uniform = ansatz.random_angles(seed=42, distribution='uniform')
    angles_normal = ansatz.random_angles(seed=42, distribution='normal')
    print(f"Uniform angles shape: {angles_uniform.shape}")
    print(f"Normal angles shape: {angles_normal.shape}")
    print(f"Uniform angles (first 3): {angles_uniform[:3]}")
    print(f"Normal angles (first 3): {angles_normal[:3]}")
    
    # Test 4: Angle validation
    print("\n--- Test 4: Angle validation ---")
    correct_angles = ansatz.random_angles(seed=0)
    ansatz.validate_angles(correct_angles)
    print(f"PASS: Correct number of angles ({len(correct_angles)}) validated")
    
    try:
        # Create wrong number of angles (2 instead of 3)
        wrong_angles = ansatz.random_angles(seed=0)[:2]
        ansatz.validate_angles(wrong_angles)
        print(f"FAIL: Should have raised ValueError for wrong number of angles")
    except ValueError as e:
        print(f"Error (as expected): {e}")
    
    # Test 5: Invalid num_qubits
    print("\n--- Test 5: Invalid initialization ---")
    try:
        bad_ansatz = MinimalAnsatz(num_qubits=0)
        print("FAIL: Should not allow num_qubits=0")
    except ValueError as e:
        print(f"Error (as expected): {e}")
    
    # Test 6: Default unitary() implementation
    print("\n--- Test 6: Default unitary() implementation ---")
    test_angles = ansatz.random_angles(seed=123)
    unitary = ansatz.unitary(test_angles)
    print(f"Unitary shape: {unitary.shape}")
    print(f"Expected shape: ({2**ansatz.num_qubits}, {2**ansatz.num_qubits})")
    print(f"Shape correct: {unitary.shape == (2**ansatz.num_qubits, 2**ansatz.num_qubits)}")
    
    # Test 7: QASM output
    print("\n--- Test 7: QASM output ---")
    
    # Without measurements
    qasm_str = ansatz.qasm(test_angles)
    num_gates = ansatz.count_gates(test_angles)
    # Count meaningful gate lines (skip header declarations)
    gate_lines = [l.strip() for l in qasm_str.split('\n') 
                  if l.strip() and not l.startswith('OPENQASM') 
                  and not l.startswith('include') 
                  and not l.startswith('qreg') 
                  and not l.startswith('creg')]
    print(f"Without measurements:")
    print(f"  Gate count: {num_gates}")
    print(f"  QASM gate lines: {len(gate_lines)}")
    print(f"  First gate: {gate_lines[0] if gate_lines else 'No gates'}")
    
    # With measurements
    qasm_str_meas = ansatz.qasm(test_angles, include_measurements=True)
    gate_lines_meas = [l.strip() for l in qasm_str_meas.split('\n') 
                       if l.strip() and not l.startswith('OPENQASM') 
                       and not l.startswith('include') 
                       and not l.startswith('qreg') 
                       and not l.startswith('creg')]
    meas_count = sum(1 for l in gate_lines_meas if 'measure' in l)
    print(f"\nWith measurements:")
    print(f"  Total QASM lines: {len(gate_lines_meas)}")
    print(f"  Gate lines: {len(gate_lines_meas) - meas_count}")
    print(f"  Measurement lines: {meas_count}")
    
    print("\n[base_ansatz] self-test done")

