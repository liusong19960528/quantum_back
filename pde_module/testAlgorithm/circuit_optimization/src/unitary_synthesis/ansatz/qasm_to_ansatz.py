"""Build ansatz from QASM circuit files.

This module provides tools to parse QASM files and create parameterized
ansatz classes that inherit from BaseAnsatz.

Key Features:
- Parse QASM format (rz, rx, ry, cz gates)
- Parameterize single-qubit gates
- Optionally parameterize CZ gates as CP gates
- Backend-agnostic (JAX, PyTorch, NumPy)
- Efficient tensor operations (pre-reshape gates)
"""

import numpy as np
from qiskit import QuantumCircuit
from typing import List, Dict, Tuple, Optional, Any

from .base_ansatz import BaseAnsatz
from ...utils.backend import global_device
from ...utils.matrix import RZ as rz_mat, RX as rx_mat, RY as ry_mat, CP as cp_mat, CZ as cz_mat, _eye
from ...utils.circuit_to_unitary import apply_gate_to_tensor

# Backend-agnostic numeric module
xp = global_device.lib
_BACKEND = global_device.backend


def parse_qasm_line(line: str) -> Optional[Dict]:
    """Parse a single QASM line to extract gate information.
    
    Supported gates: rz, rx, ry, cz
    
    Args:
        line: QASM line string
    
    Returns:
        Dict with gate info or None if line should be skipped
        - For single-qubit: {'type': 'rz'/'rx'/'ry', 'param': float, 'qubit': int}
        - For CZ: {'type': 'cz', 'qubits': [int, int]}
    
    Example:
        >>> parse_qasm_line("rz(pi) q[0];")
        {'type': 'rz', 'param': 3.14159..., 'qubit': 0}
        >>> parse_qasm_line("cz q[0], q[1];")
        {'type': 'cz', 'qubits': [0, 1]}
    """
    line = line.strip()
    
    # Skip comments and empty lines
    if not line or line.startswith('//') or line.startswith('#'):
        return None
    
    # Parse single-qubit rotation gates
    if line.startswith(('rz(', 'rx(', 'ry(')):
        gate_type = line[:2]
        
        # Extract parameter
        param_start = line.find('(') + 1
        param_end = line.find(')')
        param_str = line[param_start:param_end]
        
        # Handle special values
        if param_str == 'pi':
            param_value = np.pi
        elif param_str == '-pi':
            param_value = -np.pi
        else:
            param_value = float(param_str)
        
        # Extract qubit index
        qubit_start = line.find('q[') + 2
        qubit_end = line.find(']')
        qubit_index = int(line[qubit_start:qubit_end])
        
        return {
            'type': gate_type,
            'param': param_value,
            'qubit': qubit_index
        }
    
    # Parse CZ gate
    elif line.startswith('cz'):
        # Extract qubit indices
        qubit1_start = line.find('q[') + 2
        qubit1_end = line.find(']')
        qubit1 = int(line[qubit1_start:qubit1_end])
        
        qubit2_start = line.find('q[', qubit1_end) + 2
        qubit2_end = line.find(']', qubit2_start)
        qubit2 = int(line[qubit2_start:qubit2_end])
        
        return {
            'type': 'cz',
            'qubits': [qubit1, qubit2]
        }
    
    return None


class QASMAnsatz(BaseAnsatz):
    """Ansatz created from QASM circuit file.
    
    This class parses a QASM file and creates a parameterized ansatz
    that can be optimized. Supports both fixed CZ gates and parameterized CP gates.
    
    Args:
        qasm_file_path: Path to QASM file
        entangling_gate: 'cz' or 'cp'
            - 'cz': CZ gates remain fixed
            - 'cp': CZ gates become trainable CP gates (initial angle π)
        init_mode: How to initialize parameters
            - 'from_qasm': Use angles from QASM file
            - 'random': Randomly initialize angles in [-π, π]
        seed: Random seed when init_mode='random'
    
    Example:
        >>> ansatz = QASMAnsatz("circuit.qasm", entangling_gate='cp')
        >>> angles = ansatz.random_angles()
        >>> unitary = ansatz.unitary(angles)
        >>> circuit = ansatz.circuit(angles)
    """
    
    def __init__(self,
                 qasm_file_path: str,
                 entangling_gate: str = 'cz',
                 init_mode: str = 'from_qasm',
                 seed: Optional[int] = None):
        """Initialize QASM ansatz.
        
        Args:
            qasm_file_path: Path to QASM file
            entangling_gate: 'cz' or 'cp'
            init_mode: 'from_qasm' or 'random'
            seed: Random seed for random initialization
        """
        # Parse QASM file first to get num_qubits
        self._parse_qasm_file(qasm_file_path, entangling_gate, init_mode, seed)
        
        # Initialize base class
        super().__init__(self.num_qubits)
        
        # Set number of parameters
        self.num_parameters = len(self.initial_params)
        
        # Pre-reshape gates for efficiency (for differentiable mode)
        self._preprocess_gates()
    
    def _parse_qasm_file(self, qasm_file_path, entangling_gate, init_mode, seed):
        """Parse QASM file and extract gate information."""
        # Read QASM file
        with open(qasm_file_path, 'r') as f:
            qasm_lines = f.readlines()
        
        # Extract number of qubits
        self.num_qubits = None
        for line in qasm_lines:
            if line.strip().startswith('qreg'):
                start = line.find('[') + 1
                end = line.find(']')
                self.num_qubits = int(line[start:end])
                break
        
        if self.num_qubits is None:
            raise ValueError("Could not determine number of qubits from QASM file!")
        
        # Parse gates and extract parameters
        self.initial_params = []
        self.gate_info = []
        param_index = 0
        
        parameterization_strategy = 'cp' if entangling_gate == 'cp' else 'single_qubit'
        
        for line in qasm_lines:
            gate = parse_qasm_line(line)
            if gate is None:
                continue
            
            if gate['type'] in ['rz', 'rx', 'ry']:
                self.initial_params.append(gate['param'])
                gate['param_index'] = param_index
                param_index += 1
                self.gate_info.append(gate)
                
            elif gate['type'] == 'cz':
                if parameterization_strategy == 'cp':
                    # Convert CZ to parameterized CP with initial angle π
                    gate['type'] = 'cp'
                    self.initial_params.append(np.pi)
                    gate['param_index'] = param_index
                    param_index += 1
                self.gate_info.append(gate)
        
        # Adjust initial parameters based on init_mode
        if init_mode == 'random':
            rng = np.random.default_rng(seed)
            self.initial_params = rng.uniform(
                low=-np.pi, high=np.pi, size=len(self.initial_params)
            ).tolist()
    
    def _preprocess_gates(self):
        """Pre-reshape gate matrices for efficient tensor operations."""
        # Pre-reshape CZ gate (only need to do this once)
        self.cz_gate_tensor = cz_mat.reshape(2, 2, 2, 2)
        
        # Store gate matrix functions (not pre-computed since they depend on angles)
        self.gate_matrix_funcs = {
            'rz': rz_mat,
            'rx': rx_mat,
            'ry': ry_mat,
            'cp': lambda angle: cp_mat(angle).reshape(2, 2, 2, 2)
        }
    
    def unitary_differentiable(self, angles: Any):
        """Compute unitary matrix using differentiable tensor operations.
        
        This method is called when unitary(angles, differentiable=True) is used.
        It uses apply_gate_to_tensor for gradient-based optimization.
        
        Args:
            angles: Array of parameters
        
        Returns:
            Unitary matrix of shape (2^num_qubits, 2^num_qubits)
        """
        # Initialize identity tensor (rank 2n)
        u_tensor = _eye(2 ** self.num_qubits)
        u_tensor = u_tensor.reshape([2] * (2 * self.num_qubits))
        
        for gate in self.gate_info:
            if gate['type'] in ['rz', 'rx', 'ry']:
                angle = angles[gate['param_index']]
                qubit = gate['qubit']
                
                # Get gate matrix (2x2)
                gate_matrix = self.gate_matrix_funcs[gate['type']](angle)
                
                # Apply single-qubit gate
                u_tensor = apply_gate_to_tensor(gate_matrix, u_tensor, [qubit])
                
            elif gate['type'] == 'cp':
                angle = angles[gate['param_index']]
                qubit1, qubit2 = gate['qubits']
                
                # Get CP gate tensor (already reshaped)
                cp_gate_tensor = self.gate_matrix_funcs['cp'](angle)
                u_tensor = apply_gate_to_tensor(cp_gate_tensor, u_tensor, [qubit1, qubit2])
                
            elif gate['type'] == 'cz':
                qubit1, qubit2 = gate['qubits']
                
                # Use pre-reshaped CZ gate
                u_tensor = apply_gate_to_tensor(self.cz_gate_tensor, u_tensor, [qubit1, qubit2])
        
        return u_tensor.reshape(2 ** self.num_qubits, 2 ** self.num_qubits)
    
    def circuit(self, angles: Optional[np.ndarray] = None):
        """Generate Qiskit circuit with given parameters.
        
        Args:
            angles: Array of parameter values. If None, uses initial parameters.
        
        Returns:
            QuantumCircuit
        """
        if angles is None:
            angles = self.initial_params
        
        qc = QuantumCircuit(self.num_qubits)
        
        for gate in self.gate_info:
            if gate['type'] in ['rz', 'rx', 'ry']:
                angle = angles[gate['param_index']]
                qubit = gate['qubit']
                
                if gate['type'] == 'rz':
                    qc.rz(angle, qubit)
                elif gate['type'] == 'rx':
                    qc.rx(angle, qubit)
                elif gate['type'] == 'ry':
                    qc.ry(angle, qubit)
                    
            elif gate['type'] == 'cp':
                angle = angles[gate['param_index']]
                qubit1, qubit2 = gate['qubits']
                qc.cp(angle, qubit1, qubit2)
                
            elif gate['type'] == 'cz':
                qubit1, qubit2 = gate['qubits']
                qc.cz(qubit1, qubit2)
        
        return qc


__all__ = [
    "parse_qasm_line",
    "QASMAnsatz",
]


if __name__ == "__main__":
    print("[qasm_to_ansatz] self-test start")
    print(f"Backend: {_BACKEND}")
    global_device.info()  # Show device info
    
    # Create a test QASM file
    print("\n--- Creating test QASM file ---")
    test_qasm = """OPENQASM 2.0;
include "qelib1.inc";
qreg q[2];
rz(1.5708) q[0];
rx(0.7854) q[1];
cz q[0], q[1];
rz(-1.5708) q[0];
"""
    
    test_file = "/tmp/test_circuit.qasm"
    with open(test_file, 'w') as f:
        f.write(test_qasm)
    print(f"Created: {test_file}")
    
    # Test 1: Create ansatz from QASM
    print("\n--- Test 1: Create ansatz from QASM (CZ gates) ---")
    ansatz = QASMAnsatz(test_file, entangling_gate='cz', init_mode='from_qasm')
    print(f"Ansatz: {ansatz}")
    print(f"Number of parameters: {ansatz.num_parameters}")
    
    angles = ansatz.random_angles(seed=42)
    
    # Check device placement
    if _BACKEND == "torch":
        print(f"Angles device: {angles.device}")
    
    # Test 1a: Differentiable mode (for gradient optimization)
    print("\n--- Test 1a: Differentiable unitary ---")
    # Warmup run (for JIT compilation)
    _ = ansatz.unitary(angles, differentiable=True)
    
    import time
    start = time.perf_counter()
    u_diff = ansatz.unitary(angles, differentiable=True)
    time_diff = time.perf_counter() - start
    print(f"Unitary shape: {u_diff.shape}")
    if _BACKEND == "torch":
        print(f"Unitary device: {u_diff.device}")
    print(f"Time (differentiable, after warmup): {time_diff*1000:.3f} ms")
    
    # Test 1b: Non-differentiable mode (faster, for evaluation)
    print("\n--- Test 1b: Non-differentiable unitary (fast) ---")
    start = time.perf_counter()
    u_fast = ansatz.unitary(angles, differentiable=False)  # or just ansatz.unitary(angles)
    time_fast = time.perf_counter() - start
    print(f"Unitary shape: {u_fast.shape}")
    print(f"Time (Qiskit): {time_fast*1000:.3f} ms")
    print(f"Speedup: {time_diff/time_fast:.2f}x")
    
    # Verify they produce the same result
    from ...utils.distance import cost_HST
    distance = float(cost_HST(u_diff, u_fast))
    print(f"HST distance: {distance:.2e} (should be ~0)")
    
    # Test 2: Create ansatz with CP gates (parameterized)
    print("\n--- Test 2: CP gates (parameterized) ---")
    ansatz_cp = QASMAnsatz(test_file, entangling_gate='cp', init_mode='from_qasm')
    print(f"Ansatz: {ansatz_cp}")
    print(f"Number of parameters: {ansatz_cp.num_parameters}")
    print(f"Initial parameters (CP angle added): {ansatz_cp.initial_params}")
    
    # Test 3: Random initialization
    print("\n--- Test 3: Random initialization ---")
    ansatz_rand = QASMAnsatz(test_file, entangling_gate='cp', init_mode='random', seed=42)
    print(f"Random parameters: {ansatz_rand.initial_params}")
    
    # Test 4: QASM output
    print("\n--- Test 4: QASM output ---")
    qasm_str = ansatz.qasm(angles)
    gate_count = ansatz.count_gates(angles)
    print(f"Gate count: {gate_count}")
    print(f"QASM preview (first 100 chars): {qasm_str[:100]}...")
    
    print("\n[qasm_to_ansatz] self-test done")

