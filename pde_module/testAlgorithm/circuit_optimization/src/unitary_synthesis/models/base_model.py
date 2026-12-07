"""Base class for all synthesis models.

This module defines the unified interface that all synthesis algorithms
must implement.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Tuple
from qiskit import QuantumCircuit
import numpy as np

from ...utils.backend import global_device

xp = global_device.lib
_BACKEND = global_device.backend


class BaseSynthesisModel(ABC):
    """Abstract base class for synthesis models.
    
    All synthesis algorithms (CPFlow, DARTS, etc.) must inherit from this
    class and implement the required methods.
    
    Required methods:
    - initialize_params(): Initialize model parameters
    - forward(params): Compute unitary from parameters
    - loss(params, target): Compute loss
    - to_circuit(params): Convert to Qiskit circuit
    
    Optional methods:
    - project(params): Project parameters to valid space
    - loss_and_grad(params, target): Compute loss and gradients
    """
    
    def __init__(self, num_qubits: int, config: Optional[Dict[str, Any]] = None):
        """Initialize synthesis model.
        
        Args:
            num_qubits: Number of qubits
            config: Model-specific configuration
        """
        self.num_qubits = num_qubits
        self.config = config if config else {}
    
    @abstractmethod
    def initialize_params(self) -> Any:
        """Initialize model parameters.
        
        Returns:
            Initial parameters (backend-specific array)
        """
        pass
    
    @abstractmethod
    def forward(self, params: Any) -> Any:
        """Compute unitary matrix from parameters.
        
        Args:
            params: Model parameters
        
        Returns:
            Unitary matrix (backend-specific array)
        """
        pass
    
    @abstractmethod
    def loss(self, params: Any, target_unitary: Any) -> Any:
        """Compute loss between model output and target.
        
        Args:
            params: Model parameters
            target_unitary: Target unitary matrix
        
        Returns:
            Loss value (scalar)
        """
        pass
    
    @abstractmethod
    def to_circuit(self, params: Any) -> QuantumCircuit:
        """Convert parameters to Qiskit circuit.
        
        Args:
            params: Model parameters
        
        Returns:
            Qiskit QuantumCircuit
        """
        pass
    
    def project(self, params: Any) -> Any:
        """Project parameters to valid space (optional).
        
        Some models may need to project parameters to ensure validity
        (e.g., probability constraints, angle ranges).
        
        Args:
            params: Model parameters
        
        Returns:
            Projected parameters
        """
        return params
    
    def loss_and_grad(self, params: Any, target_unitary: Any) -> Tuple[Any, Any]:
        """Compute loss and gradients (with automatic differentiation).
        
        Args:
            params: Model parameters
            target_unitary: Target unitary matrix
        
        Returns:
            Tuple of (loss, gradients)
        """
        if _BACKEND == 'jax':
            from jax import value_and_grad
            loss_fn = lambda p: self.loss(p, target_unitary)
            return value_and_grad(loss_fn)(params)
        
        elif _BACKEND == 'torch':
            import torch
            
            # Ensure params require grad
            if not params.requires_grad:
                params = params.clone().detach().requires_grad_(True)
            
            # Zero existing gradients
            if params.grad is not None:
                params.grad.zero_()
            
            loss = self.loss(params, target_unitary)
            
            # Check if loss requires grad
            if not loss.requires_grad:
                # If loss doesn't require grad, use numerical gradients
                grads = self._numerical_gradient(params.detach().cpu().numpy(), 
                                                target_unitary.detach().cpu().numpy() if hasattr(target_unitary, 'detach') else target_unitary)
                return loss.detach(), torch.tensor(grads, dtype=params.dtype, device=params.device)
            
            loss.backward()
            
            return loss.detach(), params.grad.clone()
        
        else:
            # NumPy: use numerical gradients
            loss = self.loss(params, target_unitary)
            grads = self._numerical_gradient(params, target_unitary)
            return loss, grads
    
    def _numerical_gradient(self, params: Any, target_unitary: Any, eps: float = 1e-5) -> Any:
        """Compute numerical gradients for NumPy backend.
        
        Args:
            params: Model parameters
            target_unitary: Target unitary
            eps: Finite difference step size
        
        Returns:
            Numerical gradients
        """
        grads = np.zeros_like(params)
        
        for i in range(len(params)):
            params_plus = params.copy()
            params_plus[i] += eps
            loss_plus = self.loss(params_plus, target_unitary)
            
            params_minus = params.copy()
            params_minus[i] -= eps
            loss_minus = self.loss(params_minus, target_unitary)
            
            grads[i] = (loss_plus - loss_minus) / (2 * eps)
        
        return grads
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(num_qubits={self.num_qubits})"


__all__ = [
    "BaseSynthesisModel",
]


if __name__ == "__main__":
    print("[base_model] self-test start")
    
    # Create a simple test model
    class SimpleModel(BaseSynthesisModel):
        def initialize_params(self):
            if _BACKEND == 'jax':
                import jax.numpy as jnp
                return jnp.zeros(4)
            elif _BACKEND == 'torch':
                import torch
                return torch.zeros(4, requires_grad=True)
            else:
                return np.zeros(4)
        
        def forward(self, params):
            # Dummy: just return identity
            dim = 2 ** self.num_qubits
            if _BACKEND == 'jax':
                import jax.numpy as jnp
                return jnp.eye(dim, dtype=jnp.complex64)
            elif _BACKEND == 'torch':
                import torch
                return torch.eye(dim, dtype=torch.complex64)
            else:
                return np.eye(dim, dtype=np.complex64)
        
        def loss(self, params, target_unitary):
            u = self.forward(params)
            diff = u - target_unitary
            return xp.sum(xp.abs(diff) ** 2)
        
        def to_circuit(self, params):
            from qiskit import QuantumCircuit
            qc = QuantumCircuit(self.num_qubits)
            return qc
    
    # Test model
    print(f"Backend: {_BACKEND}")
    model = SimpleModel(num_qubits=2)
    print(f"Model: {model}")
    
    # Test initialization
    params = model.initialize_params()
    print(f"Initial params shape: {params.shape}")
    
    # Test forward
    u = model.forward(params)
    print(f"Unitary shape: {u.shape}")
    
    # Test loss
    target = xp.eye(4)
    if _BACKEND == 'torch':
        target = target.to(dtype=xp.complex64)
    loss = model.loss(params, target)
    print(f"Loss: {loss}")
    
    # Test loss_and_grad
    print("\n--- Test: loss_and_grad ---")
    loss, grads = model.loss_and_grad(params, target)
    print(f"Loss: {loss}")
    print(f"Grads shape: {grads.shape}")
    
    # Test to_circuit
    circuit = model.to_circuit(params)
    print(f"Circuit: {circuit}")
    
    print("\n[base_model] self-test done")

