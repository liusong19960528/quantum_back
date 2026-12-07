"""Preconditioners for gradient-based optimization.

This module provides various preconditioners (e.g., Hessian, Natural Gradient)
that can be used to improve convergence of gradient-based optimizers.
"""

from typing import Callable, Optional
from ...utils.backend import global_device

xp = global_device.lib
_BACKEND = global_device.backend


def identity_preconditioner(params, grads):
    """Identity preconditioner (no preconditioning).
    
    Args:
        params: Current parameters
        grads: Gradients
    
    Returns:
        Unmodified gradients
    """
    return grads


def hessian_preconditioner(cost_func: Callable, tikhonov_delta: float = 1e-4):
    """Create Hessian-based preconditioner (Newton's method).
    
    Uses regularized inverse Hessian: (H + δI)^(-1) @ grad
    
    Args:
        cost_func: Cost function
        tikhonov_delta: Tikhonov regularization parameter
    
    Returns:
        Preconditioner function
    
    Note:
        Only available for JAX backend due to automatic Hessian computation.
    """
    if _BACKEND != 'jax':
        raise NotImplementedError("Hessian preconditioner only available for JAX")
    
    from jax import hessian
    import jax.numpy as jnp
    
    def preconditioner(params, grads):
        """Apply Hessian preconditioning."""
        reg_hess = hessian(cost_func)(params) + tikhonov_delta * jnp.identity(len(params))
        return jnp.linalg.inv(reg_hess) @ grads
    
    return preconditioner


def sparse_hessian_preconditioner(cost_func: Callable, tikhonov_delta: float = 1e-4):
    """Create sparse Hessian preconditioner using conjugate gradient.
    
    Uses Hessian-vector product (HVP) with CG solver to avoid explicit Hessian.
    More efficient for large parameter spaces.
    
    Args:
        cost_func: Cost function
        tikhonov_delta: Tikhonov regularization parameter
    
    Returns:
        Preconditioner function
    
    Note:
        Only available for JAX backend.
    """
    if _BACKEND != 'jax':
        raise NotImplementedError("Sparse Hessian preconditioner only available for JAX")
    
    from jax import jvp, grad
    import jax
    
    def hvp(f, primals, tangents):
        """Hessian-vector product."""
        return jvp(grad(f), (primals,), (tangents,))[1]
    
    def preconditioner(params, grads):
        """Apply sparse Hessian preconditioning via CG."""
        sol = jax.scipy.sparse.linalg.cg(
            lambda x: hvp(cost_func, params, x) + tikhonov_delta * x,
            grads
        )[0]
        return sol
    
    return preconditioner


def natural_gradient_preconditioner(u_func: Callable, tikhonov_delta: float = 1e-4):
    """Create natural gradient preconditioner using Fubini-Study metric.
    
    Uses quantum geometric tensor (Fubini-Study metric) for preconditioning:
    (G + δI)^(-1) @ grad, where G is the Fubini-Study metric tensor.
    
    Args:
        u_func: Function that computes unitary from parameters
        tikhonov_delta: Tikhonov regularization parameter
    
    Returns:
        Preconditioner function
    
    Note:
        Requires fubini_study function from matrix_analysis module.
    """
    if _BACKEND == 'jax':
        import jax.numpy as jnp
        from ...utils.matrix_analysis import fubini_study
        
        def preconditioner(params, grads):
            """Apply natural gradient preconditioning."""
            g = fubini_study(u_func, params) + tikhonov_delta * jnp.identity(len(grads))
            return jnp.linalg.inv(g) @ grads
        
        return preconditioner
    
    elif _BACKEND == 'torch':
        import torch
        from ...utils.matrix_analysis import fubini_study
        
        def preconditioner(params, grads):
            """Apply natural gradient preconditioning."""
            g = fubini_study(u_func, params) + tikhonov_delta * torch.eye(len(grads), device=params.device)
            return torch.linalg.inv(g) @ grads
        
        return preconditioner
    
    else:
        raise NotImplementedError("Natural gradient preconditioner not available for NumPy")


__all__ = [
    "identity_preconditioner",
    "hessian_preconditioner",
    "sparse_hessian_preconditioner",
    "natural_gradient_preconditioner",
]


if __name__ == "__main__":
    print("[preconditioners] self-test start")
    print(f"Backend: {_BACKEND}")
    
    # Test 1: Identity preconditioner
    print("\n--- Test 1: Identity preconditioner ---")
    import numpy as np
    
    params = np.array([1.0, 2.0, 3.0])
    grads = np.array([0.1, 0.2, 0.3])
    
    precond_grads = identity_preconditioner(params, grads)
    print(f"Original grads: {grads}")
    print(f"Preconditioned grads: {precond_grads}")
    print(f"Are equal: {np.allclose(grads, precond_grads)}")
    
    # Test 2: Hessian preconditioner (JAX only)
    if _BACKEND == 'jax':
        print("\n--- Test 2: Hessian preconditioner (JAX) ---")
        import jax.numpy as jnp
        
        def quadratic_loss(p):
            """Simple quadratic loss."""
            return jnp.sum(p ** 2)
        
        params_jax = jnp.array([1.0, 2.0, 3.0])
        grads_jax = 2 * params_jax  # Gradient of quadratic
        
        hess_precond = hessian_preconditioner(quadratic_loss, tikhonov_delta=0.1)
        precond_grads_jax = hess_precond(params_jax, grads_jax)
        
        print(f"Original grads: {grads_jax}")
        print(f"Hessian-preconditioned grads: {precond_grads_jax}")
        print(f"Norm ratio: {float(jnp.linalg.norm(precond_grads_jax) / jnp.linalg.norm(grads_jax)):.3f}")
    else:
        print("\n--- Test 2: Hessian preconditioner ---")
        print("Skipped (only available for JAX)")
    
    # Test 3: Natural gradient preconditioner
    if _BACKEND in ['jax', 'torch']:
        print(f"\n--- Test 3: Natural gradient preconditioner ({_BACKEND.upper()}) ---")
        
        if _BACKEND == 'jax':
            import jax.numpy as jnp
            
            def simple_unitary(angles):
                """Simple 2x2 unitary."""
                theta = angles[0]
                return jnp.array([[jnp.cos(theta), -jnp.sin(theta)],
                                  [jnp.sin(theta), jnp.cos(theta)]])
            
            params_ng = jnp.array([0.5])
            grads_ng = jnp.array([0.1])
            
            try:
                ng_precond = natural_gradient_preconditioner(simple_unitary, tikhonov_delta=0.1)
                precond_grads_ng = ng_precond(params_ng, grads_ng)
                print(f"Original grads: {grads_ng}")
                print(f"Natural gradient: {precond_grads_ng}")
            except Exception as e:
                print(f"Note: {e}")
        
        elif _BACKEND == 'torch':
            import torch
            
            def simple_unitary(angles):
                """Simple 2x2 unitary."""
                theta = angles[0]
                return torch.stack([
                    torch.stack([torch.cos(theta), -torch.sin(theta)]),
                    torch.stack([torch.sin(theta), torch.cos(theta)])
                ])
            
            params_ng = torch.tensor([0.5])
            grads_ng = torch.tensor([0.1])
            
            try:
                ng_precond = natural_gradient_preconditioner(simple_unitary, tikhonov_delta=0.1)
                precond_grads_ng = ng_precond(params_ng, grads_ng)
                print(f"Original grads: {grads_ng}")
                print(f"Natural gradient: {precond_grads_ng}")
            except Exception as e:
                print(f"Note: {e}")
    else:
        print("\n--- Test 3: Natural gradient preconditioner ---")
        print("Skipped (not available for NumPy)")
    
    print("\n[preconditioners] self-test done")

