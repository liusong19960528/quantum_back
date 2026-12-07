"""Entanglement blocks and layer topologies for quantum circuit ansatz.

This module provides:
- Topology definitions (chain, ring, connected)
- EntanglingBlock: Two-qubit entangling building blocks
- Ansatz: Full parameterized circuit based on entanglement layers
- Backend-agnostic implementation (JAX, PyTorch, NumPy)
"""

import numpy as np
from qiskit.circuit import Parameter
from qiskit import QuantumCircuit
from typing import List, Dict, Tuple, Optional, Any

from ...utils.backend import global_device
from ...utils.gates import Gate
from ...utils.circuit_to_unitary import apply_gate_to_tensor
from ...utils.matrix import RX as rx_mat, RY as ry_mat, RZ as rz_mat
from .base_ansatz import BaseAnsatz

# Backend-agnostic numeric module
xp = global_device.lib
_BACKEND = global_device.backend


# ========== Layer topology definitions ==========

def connected_layer(num_qubits: int) -> List[List[int]]:
    """All-to-all connectivity: every pair of qubits is connected.
    
    Args:
        num_qubits: Number of qubits
    
    Returns:
        List of qubit pairs [[i, j], ...] where i < j
    
    Example:
        >>> connected_layer(3)
        [[0, 1], [0, 2], [1, 2]]
    """
    return [[i, j] for i in range(num_qubits) for j in range(i + 1, num_qubits)]


def chain_layer(num_qubits: int) -> List[List[int]]:
    """Linear chain connectivity: nearest-neighbor pairs.
    
    Args:
        num_qubits: Number of qubits
    
    Returns:
        List of adjacent qubit pairs [[0,1], [1,2], ...]
    
    Example:
        >>> chain_layer(4)
        [[0, 1], [1, 2], [2, 3]]
    """
    return [[i, i+1] for i in range(num_qubits-1)]


def ring_layer(num_qubits: int) -> List[List[int]]:
    """Ring connectivity: chain with periodic boundary.
    
    Args:
        num_qubits: Number of qubits
    
    Returns:
        List of qubit pairs with periodic boundary
    
    Example:
        >>> ring_layer(4)
        [[0, 1], [1, 2], [2, 3], [3, 0]]
    """
    return [[i, (i + 1) % num_qubits] for i in range(num_qubits)]


def fill_layers(layer: List[List[int]], depth: int) -> Dict:
    """Fill a layer pattern to desired depth.
    
    Args:
        layer: Base layer pattern (list of qubit pairs)
        depth: Total number of entangling gates desired
    
    Returns:
        Dict with 'layers': [layer, num_complete_layers] and 'free': incomplete_layer
    
    Example:
        >>> layer = [[0,1], [1,2]]
        >>> fill_layers(layer, 5)
        {'layers': [[[0,1], [1,2]], 2], 'free': [[0,1]]}
    """
    num_complete_layers = depth // len(layer)
    complete_layers = [layer, num_complete_layers]
    incomplete_layer = layer[:depth % len(layer)]
    
    return {'layers': complete_layers, 'free': incomplete_layer}


def num_qubits_from_layer(layer: List[List[int]]) -> int:
    """Infer number of qubits from layer definition.
    
    Args:
        layer: List of qubit pairs
    
    Returns:
        Number of qubits (maximum index + 1)
    """
    return max([item for sublist in layer for item in sublist]) + 1


# ========== Entangling block ==========

class EntanglingBlock:
    """Two-qubit entangling block: entangling gate + single-qubit rotations.
    
    Structure:
        Entangling gate (CZ/CP/CX) followed by single-qubit rotations on both qubits.
        
    Args:
        entangling_gate_name: Type of entangling gate ('cz', 'cx', 'cp')
        rotation_gates: String specifying rotation types, e.g., 'xyz', 'xz'
        angles: Array of angles for the block
    
    Attributes:
        num_angles: Total number of angles required
    
    Example:
        >>> block = EntanglingBlock('cz', 'xz', angles=[0.1, 0.2, 0.3, 0.4])
        >>> u = block.unitary()  # 4x4 unitary matrix
        >>> qc = block.circuit()  # Qiskit circuit
    """
    
    @staticmethod
    def get_num_angles(entangling_gate_name: str, rotation_gates: str) -> int:
        """Calculate number of angles needed for this block type.
        
        Args:
            entangling_gate_name: 'cz', 'cx', or 'cp'
            rotation_gates: e.g., 'xyz' (3 rotations per qubit = 6 angles)
        
        Returns:
            Total number of angles (2*len(rotation_gates) + 1 if CP else 0)
        """
        return 2 * len(rotation_gates) + (entangling_gate_name == 'cp')
    
    def __init__(self, entangling_gate_name: str, rotation_gates: str, angles: Any):
        """Initialize entangling block.
        
        Args:
            entangling_gate_name: 'cz', 'cx', or 'cp'
            rotation_gates: String like 'xyz', 'xz', etc.
            angles: Array of parameter values
        """
        self.entangling_gate_name = entangling_gate_name
        self.angles = angles
        self.rotation_gates = rotation_gates
        
        self.num_angles = EntanglingBlock.get_num_angles(entangling_gate_name, rotation_gates)
        self.entangling_gate = Gate.from_name(self.entangling_gate_name)
        
        # Split angles for two qubits (interleaved)
        self._up_angles = self.angles[::2]  # Angles for qubit 0
        self._down_angles = self.angles[1::2][:len(self._up_angles)]  # Angles for qubit 1
        
        if self.entangling_gate_name == 'cp':
            self._cp_angle = self.angles[-1]
    
    def circuit(self) -> QuantumCircuit:
        """Generate Qiskit circuit for this block.
        
        Returns:
            QuantumCircuit with 2 qubits
        """
        qc = QuantumCircuit(2)
        
        # Apply entangling gate
        if self.entangling_gate_name in ['cx', 'cz']:
            qc.append(self.entangling_gate.qiskit_gate(), [0, 1])
        elif self.entangling_gate_name == 'cp':
            # Convert to numpy scalar for Qiskit
            cp_angle_scalar = np.array([self._cp_angle])[0]
            qc.append(self.entangling_gate.qiskit_gate(cp_angle_scalar), [0, 1])
        
        # Apply single-qubit rotations
        up_angles = np.array(self._up_angles)
        down_angles = np.array(self._down_angles)
        
        for xyz, angle0, angle1 in zip(self.rotation_gates, up_angles, down_angles):
            gate = Gate.from_name('r' + xyz)
            qc.append(gate.qiskit_gate(angle0), [0])
            qc.append(gate.qiskit_gate(angle1), [1])
        
        return qc
    
    def unitary(self) -> Any:
        """Compute 4x4 unitary matrix for this block.
        
        Returns:
            Backend-specific array (JAX/Torch/NumPy)
        """
        # Get entangling gate matrix
        if self.entangling_gate_name in ['cx', 'cz']:
            entangling_matrix = self.entangling_gate.matrix()
        elif self.entangling_gate_name == 'cp':
            entangling_matrix = self.entangling_gate.matrix(self.angles[-1])
        
        u = entangling_matrix
        
        # Apply single-qubit rotations
        for xyz, angle0, angle1 in zip(self.rotation_gates, self._up_angles, self._down_angles):
            gate = Gate.from_name('r' + xyz)
            u = xp.kron(gate.matrix(angle0), gate.matrix(angle1)) @ u
        
        return u


# ========== Angle management ==========

def split_angles(angles: Any, 
                 num_qubits: int, 
                 num_block_angles: int, 
                 layer_len: int = 0, 
                 num_layers: int = 0) -> Dict:
    """Split flat angle array into structured components.
    
    Args:
        angles: Flat array of all angles
        num_qubits: Number of qubits
        num_block_angles: Angles per entangling block
        layer_len: Length of each layer
        num_layers: Number of complete layers
    
    Returns:
        Dict with keys:
        - 'surface angles': (num_qubits, 3) initial rotations
        - 'block angles': All block angles reshaped
        - 'layers angles': Angles for complete layers
        - 'free block angles': Angles for incomplete layer
        - 'cp angles': CP gate angles if applicable
    """
    surface_angles = angles[:3 * num_qubits].reshape(num_qubits, 3)
    block_angles = angles[3 * num_qubits:].reshape(-1, num_block_angles)
    
    if num_layers is None:
        layers_angles = []
    else:
        layers_angles = block_angles[:layer_len * num_layers].reshape(
            num_layers, layer_len, num_block_angles
        )
    
    free_block_angles = block_angles[layer_len * num_layers:]
    
    # Extract CP angles if present
    if num_block_angles % 2 == 1:  # CP blocks
        cp_angles = [b[-1] for b in block_angles]
    else:
        cp_angles = []
    
    return {
        'surface angles': surface_angles,
        'block angles': block_angles,
        'layers angles': layers_angles,
        'free block angles': free_block_angles,
        'cp angles': cp_angles
    }


# ========== Ansatz class ==========

class Ansatz(BaseAnsatz):
    """Parameterized quantum circuit ansatz based on entanglement layers.
    
    This ansatz consists of:
    1. Initial layer of single-qubit rotations (surface)
    2. Repeated layers of entangling blocks
    3. Optional free entangling blocks
    
    Args:
        num_qubits: Number of qubits
        entangling_gate_name: 'cz', 'cx', or 'cp'
        placements: Dict with 'layers': [layer_pattern, num_layers] and 'free': free_blocks
        rotation_gates: String specifying single-qubit rotations (default: 'xyz')
    
    Example:
        >>> # 3-qubit ring ansatz with 2 layers
        >>> placements = {'layers': [ring_layer(3), 2], 'free': []}
        >>> ansatz = Ansatz(3, 'cz', placements, rotation_gates='xyz')
        >>> angles = ansatz.random_angles(seed=42)
        >>> u = ansatz.unitary(angles)
        >>> qc = ansatz.circuit(angles)
    """
    
    def __init__(self, 
                 num_qubits: int,
                 entangling_gate_name: str,
                 placements: Dict,
                 rotation_gates: str = 'xyz'):
        super().__init__(num_qubits)
        
        self.entangling_gate_name = entangling_gate_name
        self.rotation_gates = rotation_gates
        
        # Set defaults for placements
        placements.setdefault('layers', [[], 0])
        placements.setdefault('free', [])
        self.placements = placements
        
        self.layer, self.num_layers = placements['layers']
        self.free_placements = placements['free']
        
        self.all_placements = self.layer * self.num_layers + self.free_placements
        self.num_blocks = len(self.all_placements)
        
        # Calculate total number of parameters
        num_block_angles = EntanglingBlock.get_num_angles(entangling_gate_name, rotation_gates)
        self.num_parameters = 3 * num_qubits + num_block_angles * len(self.all_placements)
        
        # For CP gates: create mask to identify CP angles
        if self.entangling_gate_name == 'cp':
            sample_angles = xp.arange(self.num_parameters) if _BACKEND != 'torch' else \
                           xp.arange(self.num_parameters, dtype=xp.float32)
            cp_angles_dict = split_angles(sample_angles, self.num_qubits, num_block_angles, 0, 0)
            cp_angles = cp_angles_dict['cp angles']
            
            # Create mask (use tensor for PyTorch, array for others)
            mask_list = [1 if float(a) in [float(x) for x in cp_angles] else 0 
                        for a in sample_angles]
            if _BACKEND == 'torch':
                # Ensure mask is on the same device as sample_angles
                self.cp_mask = xp.tensor(mask_list, dtype=xp.float32, device=sample_angles.device)
            else:
                self.cp_mask = xp.array(mask_list)
    
    def unitary_differentiable(self, angles: Any) -> Any:
        """Compute the unitary matrix using differentiable tensor operations.
        
        This method is called when unitary(angles, differentiable=True) is used.
        It directly constructs the circuit by applying gates via apply_gate_to_tensor().
        
        Args:
            angles: Array of parameters (backend-specific)
        
        Returns:
            Unitary matrix of shape (2^num_qubits, 2^num_qubits)
        """
        from ...utils.matrix import _eye
        
        self.validate_angles(angles)
        
        # Split angles into components
        num_block_angles = EntanglingBlock.get_num_angles(
            self.entangling_gate_name, self.rotation_gates
        )
        angles_dict = split_angles(
            angles, self.num_qubits, num_block_angles, 
            len(self.layer), self.num_layers
        )
        
        surface_angles = angles_dict['surface angles']
        layers_angles = angles_dict['layers angles']
        free_block_angles = angles_dict['free block angles']
        
        # Initialize as identity tensor (rank 2n)
        u = _eye(2 ** self.num_qubits)
        u = u.reshape([2] * self.num_qubits * 2)
        
        # Apply initial surface rotations (RZ-RX-RZ on each qubit)
        for i, a in enumerate(surface_angles):
            gate = rz_mat(a[2]) @ rx_mat(a[1]) @ rz_mat(a[0])
            u = apply_gate_to_tensor(gate, u, [i])
        
        # Apply complete layers of entangling blocks
        if _BACKEND == 'jax':
            # JAX: use fori_loop for efficiency
            from jax import lax
            
            layers_angles = layers_angles.reshape(
                self.num_layers, len(self.layer), num_block_angles
            )
            
            def apply_layer(i, u_state):
                angles_for_layer = layers_angles[i]
                for block_angles, placement in zip(angles_for_layer, self.layer):
                    block = EntanglingBlock(
                        self.entangling_gate_name, 
                        self.rotation_gates, 
                        block_angles
                    )
                    gate = block.unitary().reshape(2, 2, 2, 2)
                    u_state = apply_gate_to_tensor(gate, u_state, placement)
                return u_state
            
            if self.num_layers > 0:
                u = lax.fori_loop(0, self.num_layers, apply_layer, u)
        else:
            # PyTorch/NumPy: use regular loop
            for i in range(self.num_layers):
                angles_for_layer = layers_angles[i]
                for block_angles, placement in zip(angles_for_layer, self.layer):
                    block = EntanglingBlock(
                        self.entangling_gate_name,
                        self.rotation_gates,
                        block_angles
                    )
                    gate = block.unitary().reshape(2, 2, 2, 2)
                    u = apply_gate_to_tensor(gate, u, placement)
        
        # Apply free (incomplete layer) blocks
        for block_angles, placement in zip(free_block_angles, self.free_placements):
            block = EntanglingBlock(
                self.entangling_gate_name,
                self.rotation_gates,
                block_angles
            )
            gate = block.unitary().reshape(2, 2, 2, 2)
            u = apply_gate_to_tensor(gate, u, placement)
        
        return u.reshape(2 ** self.num_qubits, 2 ** self.num_qubits)
    
    def circuit(self, angles: Optional[np.ndarray] = None) -> QuantumCircuit:
        """Generate Qiskit circuit representation.
        
        Args:
            angles: If None, returns parametrized circuit. Otherwise, concrete circuit.
        
        Returns:
            QuantumCircuit object
        """
        if angles is None:
            angles = np.array([Parameter(f"a_{{{i}}}") for i in range(self.num_parameters)])
            parametrized = True
        else:
            parametrized = False
            angles = np.array(angles)  # Convert from backend array to numpy
        
        num_block_angles = EntanglingBlock.get_num_angles(
            self.entangling_gate_name, self.rotation_gates
        )
        angles_dict = split_angles(
            angles, self.num_qubits, num_block_angles, len(self.layer), self.num_layers
        )
        
        surface_angles = angles_dict['surface angles']
        block_angles = angles_dict['block angles']
        
        qc = QuantumCircuit(self.num_qubits)
        
        # Initial round of single-qubit gates
        for n, a in enumerate(surface_angles):
            if not parametrized:
                a = list(map(float, a))
            
            qc.rz(a[0], n)
            qc.rx(a[1], n)
            qc.rz(a[2], n)
        
        # Entangling gates according to placements
        for a, p in zip(block_angles, self.all_placements):
            qc_block = EntanglingBlock(self.entangling_gate_name, self.rotation_gates, a).circuit()
            qc = qc.compose(qc_block, p)
        
        return qc


__all__ = [
    # Topology functions
    "connected_layer",
    "chain_layer",
    "ring_layer",
    "fill_layers",
    "num_qubits_from_layer",
    # Blocks and ansatz
    "EntanglingBlock",
    "Ansatz",
    # Utilities
    "split_angles",
]


if __name__ == "__main__":
    print("[entanglement_block] self-test start")
    print(f"Backend: {_BACKEND}")
    global_device.info()
    
    # Test 1: Topology functions
    print("\n--- Test 1: Topology structure ---")
    print(f"chain_layer(4): {chain_layer(4)}")
    print(f"ring_layer(4): {ring_layer(4)}")
    print(f"connected_layer(3): {connected_layer(3)}")
    print(f"num_qubits_from_layer([[0,1], [1,2]]): {num_qubits_from_layer([[0,1], [1,2]])}")
    
    # Test 2: EntanglingBlock (basic building block)
    print("\n--- Test 2: EntanglingBlock ---")
    block_angles = np.array([0.1, 0.2, 0.3, 0.4])
    block = EntanglingBlock('cz', 'xz', block_angles)
    print(f"Block type: CZ + XZ rotations")
    print(f"Block num_angles: {block.num_angles} (expected: 4)")
    
    u_block = block.unitary()
    print(f"Block unitary shape: {u_block.shape} (expected: (4, 4))")
    
    # Check block is unitary
    if _BACKEND == 'torch':
        u_dag = xp.conj(u_block).T
    else:
        u_dag = xp.conj(u_block.T)
    identity_check = u_dag @ u_block
    from ...utils.matrix import _eye
    identity_expected = _eye(4)
    max_error = float(xp.max(xp.abs(identity_check - identity_expected)))
    print(f"Block is unitary: {max_error < 1e-5} (error: {max_error:.2e})")
    
    # Test 3: Ansatz construction
    print("\n--- Test 3: Ansatz (ring topology, 2 layers) ---")
    num_qubits = 3
    placements = {'layers': [ring_layer(num_qubits), 2], 'free': [[0, 1]]}
    ansatz = Ansatz(num_qubits, 'cz', placements, rotation_gates='xyz')
    
    print(f"Ansatz: {ansatz}")
    print(f"  Structure: 3 qubits, ring topology, 2 complete layers + 1 free block")
    print(f"  Total blocks: {ansatz.num_blocks}")
    print(f"  Total parameters: {ansatz.num_parameters}")
    
    # Test 4: Unitary correctness (differentiable mode)
    print("\n--- Test 4: Unitary correctness ---")
    test_angles = ansatz.random_angles(seed=42)
    
    # Check device placement (for torch)
    if _BACKEND == 'torch':
        print(f"Angles device: {test_angles.device}")
    
    u_diff = ansatz.unitary(test_angles, differentiable=True)
    print(f"Differentiable unitary shape: {u_diff.shape}")
    
    # Check unitarity
    if _BACKEND == 'torch':
        u_dag = xp.conj(u_diff).T
    else:
        u_dag = xp.conj(u_diff.T)
    
    identity_check = u_dag @ u_diff
    identity_expected = _eye(2 ** num_qubits)
    diff = identity_check - identity_expected
    
    if _BACKEND == 'torch':
        max_error = float(xp.max(xp.abs(diff)).item())
    else:
        max_error = float(xp.max(xp.abs(diff)))
    
    print(f"Is unitary: {max_error < 1e-5} (error: {max_error:.2e})")
    
    # Test 5: Differentiable vs non-differentiable consistency
    print("\n--- Test 5: Mode consistency ---")
    u_fast = ansatz.unitary(test_angles, differentiable=False)
    
    from ...utils.distance import cost_HST
    distance = float(cost_HST(u_diff, u_fast))
    print(f"HST distance (diff vs fast): {distance:.2e}")
    print(f"Modes consistent: {distance < 1e-5}")
    
    # Test 6: BaseAnsatz interface (validate_angles, random_angles)
    print("\n--- Test 6: BaseAnsatz interface ---")
    try:
        wrong_angles = ansatz.random_angles(seed=0)[:5]  # Wrong number
        ansatz.validate_angles(wrong_angles)
        print("FAIL: Should have raised ValueError")
    except ValueError as e:
        print(f"Error (as expected): Angle validation works")
    
    # Test different distributions
    angles_uniform = ansatz.random_angles(seed=123, distribution='uniform')
    angles_normal = ansatz.random_angles(seed=123, distribution='normal')
    print(f"Random angles (uniform): shape={angles_uniform.shape}")
    print(f"Random angles (normal): shape={angles_normal.shape}")
    
    print("\n[entanglement_block] self-test done")
