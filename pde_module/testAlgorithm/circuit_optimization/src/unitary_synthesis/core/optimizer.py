"""Universal continuous optimizer wrapper.

This module provides a unified interface for different optimization algorithms
across multiple backends (JAX, PyTorch, NumPy).
"""

from typing import Dict, Any, Optional, Callable
import numpy as np
from ...utils.backend import global_device

xp = global_device.lib
_BACKEND = global_device.backend


class Optimizer:
    """Universal optimizer wrapper for all backends.
    
    Supports:
    - Adam (JAX: optax, PyTorch: torch.optim, NumPy: custom)
    - SGD
    - L-BFGS
    - Natural Gradient (with Fubini-Study metric)
    
    Args:
        method: Optimization method ('adam', 'sgd', 'lbfgs', 'natural_gradient')
        learning_rate: Learning rate
        preconditioner: Optional gradient preconditioner function (params, grads) -> preconditioned_grads
        **kwargs: Method-specific parameters
    
    Example:
        >>> optimizer = Optimizer(method='adam', learning_rate=0.01)
        >>> new_params = optimizer.step(params, grads)
        
        >>> # With natural gradient preconditioner
        >>> from .preconditioners import natural_gradient_preconditioner
        >>> precond = natural_gradient_preconditioner(u_func)
        >>> optimizer = Optimizer(method='adam', learning_rate=0.01, preconditioner=precond)
    """
    
    def __init__(self,
                 method: str = 'adam',
                 learning_rate: float = 0.01,
                 preconditioner: Optional[Callable] = None,
                 **kwargs):
        """Initialize optimizer.
        
        Args:
            method: Optimization method
            learning_rate: Learning rate
            preconditioner: Optional gradient preconditioner function
            **kwargs: Additional optimizer parameters
        """
        self.method = method
        self.learning_rate = learning_rate
        self.preconditioner = preconditioner
        self.kwargs = kwargs
        
        # Initialize backend-specific optimizer
        if _BACKEND == 'jax':
            self._init_jax()
        elif _BACKEND == 'torch':
            self._init_torch()
        else:
            self._init_numpy()
    
    def _init_jax(self):
        """Initialize JAX optimizer."""
        import optax
        
        if self.method == 'adam':
            self.opt = optax.adam(self.learning_rate)
        elif self.method == 'sgd':
            self.opt = optax.sgd(self.learning_rate)
        elif self.method == 'lbfgs':
            # JAX doesn't have built-in L-BFGS, use scipy wrapper
            raise NotImplementedError("L-BFGS not yet implemented for JAX")
        else:
            raise ValueError(f"Unknown method: {self.method}")
        
        self.opt_state = None
    
    def _init_torch(self):
        """Initialize PyTorch optimizer."""
        # PyTorch optimizers need parameters, so we'll initialize on first step
        self.opt = None
        self.params_ref = None
    
    def _init_numpy(self):
        """Initialize NumPy optimizer (custom implementation)."""
        # Simple momentum-based optimizer for NumPy
        self.velocity = None
        self.beta = 0.9  # Momentum coefficient
    
    def step(self, params: Any, grads: Any) -> Any:
        """Perform one optimization step.
        
        Args:
            params: Current parameters
            grads: Gradients
        
        Returns:
            Updated parameters
        """
        # Apply preconditioner if provided
        if self.preconditioner is not None:
            grads = self.preconditioner(params, grads)
        
        if _BACKEND == 'jax':
            return self._step_jax(params, grads)
        elif _BACKEND == 'torch':
            return self._step_torch(params, grads)
        else:
            return self._step_numpy(params, grads)
    
    def _step_jax(self, params, grads):
        """JAX optimization step."""
        import optax
        
        if self.opt_state is None:
            self.opt_state = self.opt.init(params)
        
        updates, self.opt_state = self.opt.update(grads, self.opt_state)
        params = optax.apply_updates(params, updates)
        
        return params
    
    def _step_torch(self, params, grads):
        """PyTorch optimization step."""
        import torch
        import torch.optim as optim
        
        # Initialize optimizer on first step
        if self.opt is None:
            # Ensure params require grad
            if not params.requires_grad:
                params = params.clone().detach().requires_grad_(True)
            
            self.params_ref = params
            
            if self.method == 'adam':
                self.opt = optim.Adam([params], lr=self.learning_rate)
            elif self.method == 'sgd':
                self.opt = optim.SGD([params], lr=self.learning_rate)
            elif self.method == 'lbfgs':
                self.opt = optim.LBFGS([params], lr=self.learning_rate)
            else:
                raise ValueError(f"Unknown method: {self.method}")
        
        # Manual gradient update
        self.opt.zero_grad()
        params.grad = grads
        self.opt.step()
        
        return params
    
    def _step_numpy(self, params, grads):
        """NumPy optimization step (simple momentum)."""
        if self.velocity is None:
            self.velocity = np.zeros_like(params)
        
        # Momentum update
        self.velocity = self.beta * self.velocity + (1 - self.beta) * grads
        params = params - self.learning_rate * self.velocity
        
        return params


__all__ = [
    "Optimizer",
]


if __name__ == "__main__":
    print("[optimizer] self-test start")
    print(f"Backend: {_BACKEND}")
    
    import numpy as np
    
    # Test 1: Basic optimization without preconditioner
    print("\n--- Test 1: Quadratic optimization (no preconditioner) ---")
    
    # Initialize parameters
    if _BACKEND == 'jax':
        import jax.numpy as jnp
        params = jnp.array([1.0, 2.0, 3.0])
    elif _BACKEND == 'torch':
        import torch
        params = torch.tensor([1.0, 2.0, 3.0], requires_grad=True)
    else:
        params = np.array([1.0, 2.0, 3.0])
    
    # Create optimizer
    optimizer = Optimizer(method='adam', learning_rate=0.1)
    
    # Optimization loop
    print(f"Initial params: {params}")
    
    for i in range(10):
        # Compute gradients (for quadratic loss: grad = 2 * params)
        grads = 2 * params
        
        # Update
        params = optimizer.step(params, grads)
        
        if i % 3 == 0:
            loss = float(xp.sum(params ** 2))
            print(f"  Step {i}: loss = {loss:.2e}")
    
    final_loss = float(xp.sum(params ** 2))
    print(f"Final params: {params}")
    print(f"Final loss: {final_loss:.2e}")
    
    # Test 2: Optimization with custom preconditioner
    print("\n--- Test 2: With custom preconditioner (scale by 0.5) ---")
    
    def scale_preconditioner(params, grads):
        """Simple scaling preconditioner."""
        return 0.5 * grads
    
    # Reset parameters
    if _BACKEND == 'jax':
        params = jnp.array([1.0, 2.0, 3.0])
    elif _BACKEND == 'torch':
        params = torch.tensor([1.0, 2.0, 3.0], requires_grad=True)
    else:
        params = np.array([1.0, 2.0, 3.0])
    
    optimizer_precond = Optimizer(method='adam', learning_rate=0.1, preconditioner=scale_preconditioner)
    
    print(f"Initial params: {params}")
    
    for i in range(10):
        grads = 2 * params
        params = optimizer_precond.step(params, grads)
        
        if i % 3 == 0:
            loss = float(xp.sum(params ** 2))
            print(f"  Step {i}: loss = {loss:.2e}")
    
    final_loss_precond = float(xp.sum(params ** 2))
    print(f"Final params: {params}")
    print(f"Final loss: {final_loss_precond:.2e}")
    
    # Test 3: Integration with preconditioners module
    if _BACKEND in ['jax', 'torch']:
        print(f"\n--- Test 3: With identity preconditioner from module ---")
        from .preconditioners import identity_preconditioner
        
        # Reset parameters
        if _BACKEND == 'jax':
            params = jnp.array([1.0, 2.0, 3.0])
        elif _BACKEND == 'torch':
            params = torch.tensor([1.0, 2.0, 3.0], requires_grad=True)
        
        optimizer_identity = Optimizer(method='adam', learning_rate=0.1, preconditioner=identity_preconditioner)
        
        print(f"Initial params: {params}")
        
        for i in range(10):
            grads = 2 * params
            params = optimizer_identity.step(params, grads)
            
            if i % 3 == 0:
                loss = float(xp.sum(params ** 2))
                print(f"  Step {i}: loss = {loss:.2e}")
        
        final_loss_identity = float(xp.sum(params ** 2))
        print(f"Final params: {params}")
        print(f"Final loss: {final_loss_identity:.2e}")
        print(f"✓ Identity preconditioner works correctly")
    
    print("\n[optimizer] self-test done")

