"""CPFlow synthesis model.

CPFlow (Continuous-Parameter Flow) is a multi-stage synthesis algorithm:
1. Stage 1: Optimize with CP gates + penalty (relaxed)
2. Stage 2: Project CP → CZ/Identity
3. Stage 3: Re-optimize single-qubit gates (fixed CZ structure)

This approach finds circuits with fewer gates by allowing continuous
relaxation during optimization, then discretizing to CZ gates.
"""

from typing import Dict, Any, Optional, List, Tuple
from qiskit import QuantumCircuit
import numpy as np

from ..base_model import BaseSynthesisModel
from ...ansatz import Ansatz, ring_layer, chain_layer, connected_layer
from ...ansatz import QASMAnsatz
from ....utils.backend import global_device
from ....utils.distance import cost_HST
from .penalty import cp_penalty_linear, cp_penalty_L1
from .cp_utils import extract_free_angles, count_cz

xp = global_device.lib
_BACKEND = global_device.backend


class CPFlowModel(BaseSynthesisModel):
    """CPFlow synthesis model with CP-gate relaxation.
    
    This model implements the CPFlow algorithm for quantum circuit synthesis:
    - Uses CP gates (parameterized CZ) for continuous optimization
    - Applies penalty to encourage CP angles → 0 or π
    - Projects CP gates to CZ/Identity after optimization
    - Re-optimizes remaining single-qubit gates
    
    Args:
        num_qubits: Number of qubits
        config: Configuration dictionary
            # Ansatz configuration
            - ansatz_type: 'layered' or 'qasm' (default: 'layered')
            - depth: Circuit depth for layered ansatz (default: 20)
            - topology: Topology for layered ansatz (default: 'ring')
            - rotation_gates: Single-qubit rotation types (default: 'xyz')
            - qasm_file: Path to QASM file (if ansatz_type='qasm')
            
            # Penalty configuration
            - penalty_type: 'linear' or 'L1' (default: 'linear')
            - penalty_strength: λ for penalty term (default: 0.00055)
            - penalty_xmax: x position of penalty peak (default: π/2)
            - penalty_ymax: y value of penalty peak (default: 2.0)
            - penalty_plato_0: flat region near 0 (default: 0.05)
            - penalty_plato_1: flat region near π (default: 0.05)
            - penalty_plato_2: flat region near peak (default: 0.05)
            
            # Projection configuration
            - projection_threshold: Threshold for CP→CZ projection (default: 0.2)
            - entry_threshold: Max loss to pass stage 1 (default: 1e-3)
    
    Example:
        >>> # Use default configuration (matching original CPFlow)
        >>> model = CPFlowModel(num_qubits=3)
        >>> 
        >>> # Or customize configuration
        >>> config = {
        ...     'depth': 15,
        ...     'topology': 'ring',
        ...     'penalty_strength': 0.001,  # Increase penalty
        ...     'projection_threshold': 0.2
        ... }
        >>> model = CPFlowModel(num_qubits=3, config=config)
        >>> # Stage 1: Optimize with CP + penalty
        >>> params = model.initialize_params()
        >>> # ... optimize using model.loss() ...
        >>> # Stage 2: Project and get free angles
        >>> free_params, proj_info = model.project_cp_gates(params)
        >>> # Stage 3: Re-optimize free parameters
        >>> # ... optimize using model.loss_fixed_cz() ...
    """
    
    @classmethod
    def get_recommended_training_config(cls, stage: int = 1, 
                                       user_hints: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Get recommended training configuration for CPFlow.
        
        This method provides stage-specific training configurations that match
        the original CPFlow paper's recommendations. Users can override these
        with their own hints.
        
        Args:
            stage: Training stage (1, 2, or 3)
                - Stage 1: CP optimization with penalty
                - Stage 2: Projection (no training)
                - Stage 3: Re-optimization with fixed CZ structure
            user_hints: Optional user-provided hints to override defaults
        
        Returns:
            Training configuration dict for TrainManager
        
        Example:
            >>> # Get default config for stage 1
            >>> config = CPFlowModel.get_recommended_training_config(stage=1)
            >>> trainer = TrainManager(model, config)
            >>> 
            >>> # Override some settings
            >>> hints = {'learning_rate': 0.05, 'num_restarts': 50}
            >>> config = CPFlowModel.get_recommended_training_config(stage=1, user_hints=hints)
        """
        user_hints = user_hints or {}
        
        if stage == 1:
            # Stage 1: CP optimization with penalty
            # Original CPFlow: 100 restarts, 2000 iterations, lr=0.1
            config = {
                'method': 'adam',
                'learning_rate': 0.1,
                'max_iterations': 2000,
                'num_restarts': 100,
                'target_loss': 1e-3,  # entry_loss threshold
                'log_interval': 100,
                'verbose': True,
                'use_colors': True,
                'save_best': True,
                'checkpoint_interval': 500,
            }
        elif stage == 2:
            # Stage 2: Projection (no training needed)
            # This is just a parameter transformation
            config = {
                'method': 'projection',  # Special marker
                'projection_threshold': 0.2,
            }
        elif stage == 3:
            # Stage 3: Re-optimization with fixed CZ structure
            # Original CPFlow: 1 restart (from projected params), 5000 iterations, lr=0.01
            config = {
                'method': 'adam',
                'learning_rate': 0.01,
                'max_iterations': 5000,
                'num_restarts': 1,
                'target_loss': 1e-6,  # Final convergence threshold
                'log_interval': 100,
                'verbose': True,
                'use_colors': True,
                'save_best': True,
                'checkpoint_interval': 1000,
            }
        else:
            raise ValueError(f"Invalid stage: {stage}. Must be 1, 2, or 3.")
        
        # Apply user hints (override defaults)
        config.update(user_hints)
        
        return config
    
    def __init__(self, num_qubits: int, config: Optional[Dict[str, Any]] = None):
        """Initialize CPFlow model."""
        super().__init__(num_qubits, config)
        
        # Configuration (matching original CPFlow defaults)
        self.ansatz_type = self.config.get('ansatz_type', 'layered')
        self.depth = self.config.get('depth', 20)
        self.topology = self.config.get('topology', 'ring')
        self.rotation_gates = self.config.get('rotation_gates', 'xyz')
        
        # Penalty configuration (matching RegularizationOptions)
        self.penalty_type = self.config.get('penalty_type', 'linear')
        self.penalty_strength = self.config.get('penalty_strength', 0.00055)  # Original: r=0.00055
        
        # Projection configuration (matching BasicOptions)
        self.projection_threshold = self.config.get('projection_threshold', 0.2)  # threshold_cp
        self.entry_threshold = self.config.get('entry_threshold', 1e-3)  # entry_loss
        
        # Create ansatz with CP gates
        if self.ansatz_type == 'qasm':
            qasm_file = self.config.get('qasm_file')
            if not qasm_file:
                raise ValueError("qasm_file must be specified for qasm ansatz type")
            self.ansatz = QASMAnsatz(qasm_file, entangling_gate='cp')
        else:
            # Create layered ansatz with CP gates
            topology_map = {
                'ring': ring_layer,
                'linear': chain_layer,
                'all': connected_layer
            }
            layer = topology_map[self.topology](num_qubits)
            placements = {'layers': [layer, self.depth], 'free': []}
            self.ansatz = Ansatz(
                num_qubits=num_qubits,
                entangling_gate_name='cp',  # Use CP gates
                placements=placements,
                rotation_gates=self.rotation_gates
            )
        
        self.num_params = self.ansatz.num_parameters
        
        # Get CP mask (which parameters are CP angles)
        if hasattr(self.ansatz, 'cp_mask'):
            self.cp_mask = self.ansatz.cp_mask
        else:
            # For QASMAnsatz, need to identify CP angles
            # This is a simplified version - may need adjustment
            self.cp_mask = self._identify_cp_mask()
        
        # Setup penalty function
        self._setup_penalty_function()
        
        # Storage for projected circuit info
        self.projected_indices = None
        self.projected_values = None
        self.free_indices = None
    
    def _identify_cp_mask(self) -> Any:
        """Identify which parameters are CP angles (for QASMAnsatz)."""
        # For QASMAnsatz, check gate_info for CP gates
        if hasattr(self.ansatz, 'gate_info'):
            mask = np.zeros(self.num_params)
            for gate in self.ansatz.gate_info:
                if gate['type'] == 'cp':
                    mask[gate['param_index']] = 1
            if _BACKEND == 'jax':
                import jax.numpy as jnp
                return jnp.array(mask)
            elif _BACKEND == 'torch':
                import torch
                return torch.tensor(mask, dtype=torch.float32)
            else:
                return mask
        else:
            # Fallback: assume no CP gates
            return xp.zeros(self.num_params)
    
    def _setup_penalty_function(self):
        """Setup the penalty function for CP angles."""
        if self.penalty_type == 'linear':
            # Piecewise linear penalty (matching original CPFlow RegularizationOptions)
            xmax = self.config.get('penalty_xmax', np.pi / 2)  # Original: π/2
            ymax = self.config.get('penalty_ymax', 2.0)         # Original: 2
            plato_0 = self.config.get('penalty_plato_0', 0.05)  # Original: 0.05
            plato_1 = self.config.get('penalty_plato_1', 0.05)  # Original: 0.05
            plato_2 = self.config.get('penalty_plato_2', 0.05)  # Original: 0.05
            
            self.penalty_func = lambda a: cp_penalty_linear(
                a, xmax, ymax, plato_0, plato_1, plato_2
            )
        elif self.penalty_type == 'L1':
            self.penalty_func = cp_penalty_L1
        else:
            raise ValueError(f"Unknown penalty type: {self.penalty_type}")
    
    def initialize_params(self) -> Any:
        """Initialize random parameters.
        
        Returns:
            Random angles (backend-specific array)
        """
        return self.ansatz.random_angles(seed=0)
    
    def forward(self, params: Any) -> Any:
        """Compute unitary from parameters (differentiable).
        
        Args:
            params: Model parameters
        
        Returns:
            Unitary matrix
        """
        return self.ansatz.unitary(params, differentiable=True)
    
    def compute_penalty(self, params: Any) -> Any:
        """Compute penalty term for CP angles.
        
        Args:
            params: Model parameters
        
        Returns:
            Penalty value (scalar)
        """
        # Ensure cp_mask is on the same device as params (for PyTorch)
        if _BACKEND == 'torch':
            cp_mask = self.cp_mask.to(params.device)
        else:
            cp_mask = self.cp_mask
        
        # Extract CP angles
        cp_angles = params * cp_mask
        
        # Apply penalty function to each CP angle
        if _BACKEND == 'jax':
            from jax import vmap
            penalties = vmap(self.penalty_func)(cp_angles)
            return xp.sum(penalties * cp_mask)  # Only sum over CP angles
        elif _BACKEND == 'torch':
            # PyTorch doesn't have vmap, use list comprehension
            penalties = xp.stack([self.penalty_func(a) for a in cp_angles])
            return xp.sum(penalties * cp_mask)
        else:
            # NumPy
            penalties = np.array([self.penalty_func(float(a)) for a in cp_angles])
            return np.sum(penalties * cp_mask)
    
    def loss(self, params: Any, target_unitary: Any) -> Any:
        """Compute loss with penalty (Stage 1).
        
        Loss = HST_distance + λ * penalty
        
        Args:
            params: Model parameters
            target_unitary: Target unitary matrix
        
        Returns:
            Total loss (HST + penalty)
        """
        u = self.forward(params)
        hst_loss = cost_HST(u, target_unitary)
        penalty = self.compute_penalty(params)
        
        return hst_loss + self.penalty_strength * penalty
    
    def loss_hst_only(self, params: Any, target_unitary: Any) -> Any:
        """Compute HST loss without penalty (for evaluation).
        
        Args:
            params: Model parameters
            target_unitary: Target unitary matrix
        
        Returns:
            HST distance only
        """
        u = self.forward(params)
        return cost_HST(u, target_unitary)
    
    def project_cp_gates(self, params: Any, threshold: Optional[float] = None) -> Tuple[Any, Dict]:
        """Project CP gates to CZ/Identity (Stage 2).
        
        Args:
            params: Optimized parameters from Stage 1
            threshold: Projection threshold (default: use config value)
        
        Returns:
            Tuple of (free_params, projection_info):
            - free_params: Reduced parameter array (only free parameters)
            - projection_info: Dict with 'projected_indices', 'projected_values', 
                              'free_indices', 'num_cz'
        """
        if threshold is None:
            threshold = self.projection_threshold
        
        # Convert to numpy for projection
        if _BACKEND == 'jax':
            params_np = np.array(params)
            cp_mask_np = np.array(self.cp_mask)
        elif _BACKEND == 'torch':
            params_np = params.detach().cpu().numpy()
            cp_mask_np = self.cp_mask.detach().cpu().numpy()
        else:
            params_np = params
            cp_mask_np = self.cp_mask
        
        # Extract free angles and projection info
        import jax.numpy as jnp
        free_angles_jax, proj_indices, proj_values = extract_free_angles(
            jnp.array(params_np), jnp.array(cp_mask_np), threshold
        )
        
        # Convert to NumPy for compatibility
        free_angles_np = np.array(free_angles_jax)
        
        # Count CZ gates
        cp_angles = params_np * cp_mask_np
        num_cz = count_cz(jnp.array(cp_angles[cp_mask_np == 1]), threshold)
        
        # Convert back to backend-specific array
        if _BACKEND == 'jax':
            free_params = jnp.array(free_angles_np)
        elif _BACKEND == 'torch':
            import torch
            # Ensure we're creating from a regular NumPy array
            free_params = torch.tensor(free_angles_np.copy(), dtype=torch.float32, 
                                      device=params.device, requires_grad=True)
        else:
            free_params = np.array(free_angles_np)
        
        # Store projection info
        self.projected_indices = proj_indices
        self.projected_values = proj_values
        self.free_indices = [i for i in range(len(params)) if i not in proj_indices]
        
        projection_info = {
            'projected_indices': proj_indices,
            'projected_values': proj_values,
            'free_indices': self.free_indices,
            'num_cz': num_cz,
            'num_params_before': len(params),
            'num_params_after': len(free_params)
        }
        
        return free_params, projection_info
    
    def reconstruct_full_params(self, free_params: Any) -> Any:
        """Reconstruct full parameter array from free parameters.
        
        Args:
            free_params: Free parameters (after projection)
        
        Returns:
            Full parameter array with projected values inserted
        """
        if self.projected_indices is None:
            raise ValueError("Must call project_cp_gates() first")
        
        # Create full array
        if _BACKEND == 'jax':
            import jax.numpy as jnp
            full_params = jnp.zeros(self.num_params)
        elif _BACKEND == 'torch':
            import torch
            full_params = torch.zeros(self.num_params, dtype=free_params.dtype, device=free_params.device)
        else:
            full_params = np.zeros(self.num_params)
        
        # Insert free parameters
        if _BACKEND == 'jax':
            # Convert list to array for JAX indexing
            import jax.numpy as jnp
            free_indices_array = jnp.array(self.free_indices)
            full_params = full_params.at[free_indices_array].set(free_params)
            for idx, val in zip(self.projected_indices, self.projected_values):
                full_params = full_params.at[idx].set(val)
        elif _BACKEND == 'torch':
            # PyTorch can use list indexing, but array is safer
            import torch
            free_indices_tensor = torch.tensor(self.free_indices, dtype=torch.long)
            full_params[free_indices_tensor] = free_params
            for idx, val in zip(self.projected_indices, self.projected_values):
                full_params[idx] = val
        else:
            # NumPy can use list indexing
            full_params[self.free_indices] = free_params
            for idx, val in zip(self.projected_indices, self.projected_values):
                full_params[idx] = val
        
        return full_params
    
    def loss_fixed_cz(self, free_params: Any, target_unitary: Any) -> Any:
        """Compute loss with fixed CZ structure (Stage 3).
        
        This is used for re-optimization after projection.
        
        Args:
            free_params: Free parameters (single-qubit gates only)
            target_unitary: Target unitary matrix
        
        Returns:
            HST distance
        """
        # Reconstruct full parameters
        full_params = self.reconstruct_full_params(free_params)
        
        # Compute unitary and loss
        u = self.forward(full_params)
        return cost_HST(u, target_unitary)
    
    def to_circuit(self, params: Any) -> QuantumCircuit:
        """Convert to Qiskit circuit.
        
        Args:
            params: Model parameters (can be full or free)
        
        Returns:
            Qiskit QuantumCircuit
        """
        # If params are free parameters, reconstruct full
        if self.projected_indices is not None and len(params) < self.num_params:
            params = self.reconstruct_full_params(params)
        
        # Convert to numpy
        if _BACKEND == 'jax':
            params_np = np.array(params)
        elif _BACKEND == 'torch':
            params_np = params.detach().cpu().numpy()
        else:
            params_np = params
        
        return self.ansatz.circuit(params_np)


__all__ = [
    "CPFlowModel",
]


if __name__ == "__main__":
    print("[cpflow_model] self-test start")
    print(f"Backend: {_BACKEND}")
    global_device.info()
    
    # Test 1: Model creation
    print("\n--- Test 1: Model creation ---")
    config = {
        'depth': 2,
        'topology': 'ring',
        'penalty_type': 'linear',
        'penalty_strength': 0.01,
        'projection_threshold': 0.2
    }
    model = CPFlowModel(num_qubits=2, config=config)
    print(f"Model: {model}")
    print(f"Num params: {model.num_params}")
    print(f"CP mask shape: {model.cp_mask.shape}")
    print(f"Num CP gates: {int(xp.sum(model.cp_mask))}")
    
    # Test 2: Parameter initialization
    print("\n--- Test 2: Parameter initialization ---")
    params = model.initialize_params()
    print(f"Params shape: {params.shape}")
    
    # Test 3: Forward pass
    print("\n--- Test 3: Forward pass ---")
    u = model.forward(params)
    print(f"Unitary shape: {u.shape}")
    
    # Check unitarity
    if _BACKEND == 'torch':
        u_dag = xp.conj(u).T
    else:
        u_dag = xp.conj(u.T)
    
    identity_check = u_dag @ u
    from ....utils.matrix import _eye
    identity_expected = _eye(2 ** model.num_qubits)
    
    if _BACKEND == 'torch':
        max_error = float(xp.max(xp.abs(identity_check - identity_expected)).item())
    else:
        max_error = float(xp.max(xp.abs(identity_check - identity_expected)))
    
    print(f"Is unitary: {max_error < 1e-5} (error: {max_error:.2e})")
    
    # Test 4: Penalty computation
    print("\n--- Test 4: Penalty computation ---")
    penalty = model.compute_penalty(params)
    print(f"Penalty: {float(penalty):.2e}")
    
    # Test 5: Loss with penalty (Stage 1)
    print("\n--- Test 5: Loss with penalty (Stage 1) ---")
    target = _eye(2 ** model.num_qubits)
    loss_with_penalty = model.loss(params, target)
    loss_hst_only = model.loss_hst_only(params, target)
    print(f"HST loss: {float(loss_hst_only):.2e}")
    print(f"Penalty: {float(penalty):.2e}")
    print(f"Total loss: {float(loss_with_penalty):.2e}")
    print(f"Verify: {abs(float(loss_with_penalty) - float(loss_hst_only) - model.penalty_strength * float(penalty)) < 1e-6}")
    
    # Test 6: CP gate projection (Stage 2)
    print("\n--- Test 6: CP gate projection (Stage 2) ---")
    free_params, proj_info = model.project_cp_gates(params)
    print(f"Projection info:")
    print(f"  Params before: {proj_info['num_params_before']}")
    print(f"  Params after: {proj_info['num_params_after']}")
    print(f"  Num CZ gates: {proj_info['num_cz']}")
    print(f"  Projected indices: {proj_info['projected_indices']}")
    print(f"  Projected values: {[f'{v:.2f}' for v in proj_info['projected_values']]}")
    
    # Test 7: Reconstruct full parameters
    print("\n--- Test 7: Reconstruct full parameters ---")
    reconstructed = model.reconstruct_full_params(free_params)
    print(f"Free params shape: {free_params.shape}")
    print(f"Reconstructed shape: {reconstructed.shape}")
    
    # Test 8: Loss with fixed CZ (Stage 3)
    print("\n--- Test 8: Loss with fixed CZ (Stage 3) ---")
    loss_fixed = model.loss_fixed_cz(free_params, target)
    print(f"Loss (fixed CZ): {float(loss_fixed):.2e}")
    
    # Test 9: Circuit generation
    print("\n--- Test 9: Circuit generation ---")
    circuit = model.to_circuit(params)
    print(f"Circuit qubits: {circuit.num_qubits}")
    print(f"Circuit depth: {circuit.depth()}")
    print(f"Circuit gates: {len(circuit.data)}")
    
    # Test 10: Circuit from free parameters
    print("\n--- Test 10: Circuit from free parameters ---")
    circuit_projected = model.to_circuit(free_params)
    print(f"Projected circuit gates: {len(circuit_projected.data)}")
    
    print("\n✅ [cpflow_model] self-test done")

