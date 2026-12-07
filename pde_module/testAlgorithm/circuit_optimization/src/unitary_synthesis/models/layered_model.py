"""Layered ansatz synthesis model.

This is a simple baseline model using standard layered ansatz
with rotation gates and entangling layers. It wraps the Ansatz class
from the ansatz module.
"""

from typing import Dict, Any, Optional
from qiskit import QuantumCircuit
import numpy as np

from .base_model import BaseSynthesisModel
from ..ansatz import Ansatz, ring_layer, chain_layer, connected_layer
from ...utils.backend import global_device
from ...utils.distance import cost_HST

xp = global_device.lib
_BACKEND = global_device.backend


class LayeredModel(BaseSynthesisModel):
    """Standard layered ansatz model.
    
    This model wraps the Ansatz class to provide a simple baseline
    for quantum circuit synthesis using layered entangling blocks.
    
    Architecture:
    - Initial surface rotations (RZ-RX-RZ on each qubit)
    - Repeated layers of entangling blocks (CZ/CX + rotations)
    - Configurable topology and depth
    
    Args:
        num_qubits: Number of qubits
        config: Configuration dictionary
            - depth: Number of layers (default: 2)
            - topology: Entanglement topology ('ring', 'linear', 'all') (default: 'ring')
            - gate_type: Entangling gate type ('cz', 'cx', 'cp') (default: 'cz')
            - rotation_gates: Single-qubit rotation types (default: 'xyz')
    
    Example:
        >>> model = LayeredModel(num_qubits=3, config={'depth': 2, 'topology': 'ring'})
        >>> params = model.initialize_params()
        >>> unitary = model.forward(params)
        >>> circuit = model.to_circuit(params)
    """
    
    @classmethod
    def get_recommended_training_config(cls, user_hints: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Get recommended training configuration for LayeredModel.
        
        This method provides a standard training configuration for the layered ansatz.
        Unlike CPFlow, LayeredModel uses a single-stage optimization without penalty.
        
        Args:
            user_hints: Optional user-provided hints to override defaults
        
        Returns:
            Training configuration dict for TrainManager
        
        Example:
            >>> config = LayeredModel.get_recommended_training_config()
            >>> trainer = TrainManager(model, config)
            >>> 
            >>> # Override some settings
            >>> hints = {'learning_rate': 0.05, 'max_iterations': 1000}
            >>> config = LayeredModel.get_recommended_training_config(user_hints=hints)
        """
        user_hints = user_hints or {}
        
        # Standard configuration for layered ansatz
        config = {
            'method': 'adam',
            'learning_rate': 0.01,
            'max_iterations': 1000,
            'num_restarts': 10,
            'target_loss': 1e-6,
            'log_interval': 50,
            'verbose': True,
            'use_colors': True,
            'save_best': True,
            'checkpoint_interval': 200,
        }
        
        # Apply user hints (override defaults)
        config.update(user_hints)
        
        return config
    
    def __init__(self, num_qubits: int, config: Optional[Dict[str, Any]] = None):
        """Initialize layered model."""
        super().__init__(num_qubits, config)
        
        # Configuration
        self.depth = self.config.get('depth', 2)
        self.topology = self.config.get('topology', 'ring')
        self.gate_type = self.config.get('gate_type', 'cz')
        self.rotation_gates = self.config.get('rotation_gates', 'xyz')
        
        # Create topology layer
        topology_map = {
            'ring': ring_layer,
            'linear': chain_layer,
            'all': connected_layer
        }
        
        if self.topology not in topology_map:
            raise ValueError(f"Unknown topology: {self.topology}. Choose from {list(topology_map.keys())}")
        
        layer = topology_map[self.topology](num_qubits)
        
        # Create ansatz using the Ansatz class
        placements = {'layers': [layer, self.depth], 'free': []}
        self.ansatz = Ansatz(
            num_qubits=num_qubits,
            entangling_gate_name=self.gate_type,
            placements=placements,
            rotation_gates=self.rotation_gates
        )
        
        # Set number of parameters
        self.num_params = self.ansatz.num_parameters
    
    def initialize_params(self) -> Any:
        """Initialize random parameters using the ansatz.
        
        Returns:
            Random angles (backend-specific array)
        """
        return self.ansatz.random_angles(seed=0)
    
    def forward(self, params: Any) -> Any:
        """Compute unitary from parameters using differentiable mode.
        
        Args:
            params: Model parameters
        
        Returns:
            Unitary matrix (shape: [2^n, 2^n])
        """
        return self.ansatz.unitary(params, differentiable=True)
    
    def loss(self, params: Any, target_unitary: Any) -> Any:
        """Compute HST distance loss.
        
        Args:
            params: Model parameters
            target_unitary: Target unitary matrix
        
        Returns:
            HST distance (scalar)
        """
        u = self.forward(params)
        return cost_HST(u, target_unitary)
    
    def to_circuit(self, params: Any) -> QuantumCircuit:
        """Convert to Qiskit circuit.
        
        Args:
            params: Model parameters
        
        Returns:
            Qiskit QuantumCircuit
        """
        # Convert params to numpy if needed
        if _BACKEND == 'jax':
            params_np = np.array(params)
        elif _BACKEND == 'torch':
            params_np = params.detach().cpu().numpy()
        else:
            params_np = params
        
        return self.ansatz.circuit(params_np)


__all__ = [
    "LayeredModel",
]


if __name__ == "__main__":
    print("[layered_model] self-test start")
    print(f"Backend: {_BACKEND}")
    global_device.info()
    
    # Test 1: Model creation with different topologies
    print("\n--- Test 1: Model creation ---")
    configs = [
        {'depth': 1, 'topology': 'linear', 'gate_type': 'cz'},
        {'depth': 2, 'topology': 'ring', 'gate_type': 'cz'},
        {'depth': 1, 'topology': 'all', 'gate_type': 'cx'},
    ]
    
    for i, config in enumerate(configs):
        model = LayeredModel(num_qubits=3, config=config)
        print(f"  Config {i+1}: {config}")
        print(f"    Model: {model}")
        print(f"    Num params: {model.num_params}")
    
    # Use first model for remaining tests
    model = LayeredModel(num_qubits=2, config={'depth': 2, 'topology': 'linear'})
    
    # Test 2: Parameter initialization
    print("\n--- Test 2: Parameter initialization ---")
    params = model.initialize_params()
    print(f"Params shape: {params.shape}")
    print(f"Expected: {model.num_params}")
    print(f"Match: {params.shape[0] == model.num_params}")
    
    # Test 3: Forward pass (unitary computation)
    print("\n--- Test 3: Forward pass ---")
    u = model.forward(params)
    print(f"Unitary shape: {u.shape}")
    
    # Check unitarity
    if _BACKEND == 'torch':
        u_dag = xp.conj(u).T
    else:
        u_dag = xp.conj(u.T)
    
    identity_check = u_dag @ u
    from ...utils.matrix import _eye
    identity_expected = _eye(2 ** model.num_qubits)
    
    if _BACKEND == 'torch':
        max_error = float(xp.max(xp.abs(identity_check - identity_expected)).item())
    else:
        max_error = float(xp.max(xp.abs(identity_check - identity_expected)))
    
    print(f"Is unitary: {max_error < 1e-5} (error: {max_error:.2e})")
    
    # Test 4: Loss computation
    print("\n--- Test 4: Loss computation ---")
    target = _eye(2 ** model.num_qubits)
    loss = model.loss(params, target)
    print(f"Loss vs identity: {float(loss):.2e}")
    
    # Test 5: Circuit generation
    print("\n--- Test 5: Circuit generation ---")
    circuit = model.to_circuit(params)
    print(f"Circuit qubits: {circuit.num_qubits}")
    print(f"Circuit depth: {circuit.depth()}")
    print(f"Circuit gates: {len(circuit.data)}")
    
    # Test 6: Verify circuit matches unitary
    print("\n--- Test 6: Circuit-Unitary consistency ---")
    from qiskit.quantum_info import Operator
    u_from_circuit = Operator(circuit.reverse_bits()).data
    from ...utils.matrix import _asarray
    u_from_circuit_backend = _asarray(u_from_circuit)
    
    distance = float(cost_HST(u, u_from_circuit_backend))
    print(f"HST distance (forward vs circuit): {distance:.2e}")
    print(f"Consistent: {distance < 1e-5}")
    
    # Test 7: Loss and grad (for optimization)
    print("\n--- Test 7: Loss and gradients ---")
    loss_val, grads = model.loss_and_grad(params, target)
    print(f"Loss: {float(loss_val):.2e}")
    print(f"Grads shape: {grads.shape}")
    print(f"Grads norm: {float(xp.linalg.norm(grads)):.2e}")
    
    print("\n✅ [layered_model] self-test done")

