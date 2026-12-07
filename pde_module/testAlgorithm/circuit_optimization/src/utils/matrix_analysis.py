"""Backend-agnostic analysis of single matrix properties and structure.

This module provides tools for analyzing properties of a single unitary matrix:
- Tensor structure analysis (identity/diagonal on specific wires)
- Wire reordering and manipulation
- Block-diagonal structure detection
- Matrix shifting operations
- Support for JAX, PyTorch, and NumPy backends
"""

from .backend import global_device
from .matrix import _eye, _ones, _zeros

# Backend-agnostic numeric module
xp = global_device.lib
_BACKEND = global_device.backend


# ========== Wire operations ==========

def reorder_wires(wires, num_qubits):
    """Reorder wire indices to move specified wires to the front.
    
    Example: wires = [1, 3], num_qubits = 5 returns [1, 3, 0, 2, 4]
    
    Args:
        wires: List of wire indices to move to front
        num_qubits: Total number of qubits
    
    Returns:
        Reordered list of wire indices
    """
    all_wires = list(range(num_qubits))
    new_wires_order = wires + [w for w in all_wires if w not in wires]
    return new_wires_order


def move_wires_up(u, num_qubits, wires):
    """Transpose wires in tensor so specified wires appear first.
    
    Useful for analyzing whether a unitary acts as identity on certain qubits.
    
    Args:
        u: Unitary matrix
        num_qubits: Number of qubits
        wires: List of wire indices to move to front
    
    Returns:
        Transposed unitary matrix
    """
    u = u.reshape([2] * (2 * num_qubits))
    transposition_input_legs = reorder_wires(wires, num_qubits)
    transposition_output_legs = [w + num_qubits for w in transposition_input_legs]

    transposition = transposition_input_legs + transposition_output_legs

    # Torch uses permute() instead of transpose() for multi-dimensional arrays
    if _BACKEND == "torch":
        return u.permute(transposition).reshape(2 ** num_qubits, 2 ** num_qubits)
    else:
        return xp.transpose(u, axes=transposition).reshape(2 ** num_qubits, 2 ** num_qubits)


# ========== Matrix shifting operations ==========

def shifting_matrix(n):
    """Create cyclic shift matrix: 0->1, 1->2, ..., (n-1)->0.
    
    Example: n=3 gives [[0,1,0],[0,0,1],[1,0,0]]
    
    Args:
        n: Matrix dimension
    
    Returns:
        Cyclic shift matrix
    """
    m = _zeros((n, n))
    for i in range(n):
        if _BACKEND == "jax":
            m = m.at[(i, (i + 1) % n)].set(1)
        else:
            m[i, (i + 1) % n] = 1
    return m


def shift_matrix(u):
    """Shift eigenvalues of diagonal matrix cyclically.
    
    Example: diag(1,2,3,4) -> diag(2,3,4,1)
    
    Args:
        u: Diagonal matrix
    
    Returns:
        Matrix with shifted eigenvalues
    """
    k = u.shape[0]
    x = shifting_matrix(k)
    return x @ u @ xp.linalg.inv(x)


def shift_block_diagonal_matrix(u, m):
    """Shift blocks of a block-diagonal matrix cyclically.
    
    For a matrix that is block diagonal with equal-sized blocks (m×m),
    this shifts the order of the blocks.
    
    Example:
        u = [[0,1,0,0,0,0],
             [2,3,0,0,0,0],
             [0,0,4,5,0,0],
             [0,0,6,7,0,0],
             [0,0,0,0,8,9],
             [0,0,0,0,10,11]]
        shift_block_diagonal_matrix(u, 2) shifts the 2×2 blocks
    
    Args:
        u: Block diagonal matrix
        m: Size of each block
    
    Returns:
        Matrix with shifted blocks
    """
    k = int(u.shape[0] / m)
    x = xp.kron(shifting_matrix(k), _eye(m))
    return x @ u @ xp.linalg.inv(x)


def block_diagonal_split(u, num_qubits, n):
    """Split matrix into block-diagonal, shifted block-diagonal, and off-block-diagonal parts.
    
    Useful for analyzing tensor product structure.
    
    Example usage:
        u = xp.arange(2**6).reshape(2**3, 2**3)
        u_diag, u_diag_shifted, u_off_diag = block_diagonal_split(u, 3, 1)
    
    Args:
        u: Matrix to split
        num_qubits: Number of qubits
        n: Block size (in qubits)
    
    Returns:
        tuple: (block_diagonal, shifted_block_diagonal, off_block_diagonal)
    """
    identity_dim = num_qubits - n
    block_diagonal_mask = xp.kron(_eye(2 ** identity_dim), _ones((2 ** n, 2 ** n)))
    block_diagonal_mask_complement = 1 - block_diagonal_mask

    u_diag = block_diagonal_mask * u
    u_off_diag = block_diagonal_mask_complement * u

    return u_diag, shift_block_diagonal_matrix(u_diag, 2 ** n), u_off_diag


# ========== Tensor structure analysis ==========

def tensor_identity_loss_frobenius(u, num_qubits, wires):
    """Frobenius-norm based loss for tensor identity check.
    
    Returns 0 if the unitary acts as identity on specified wires, positive otherwise.
    Uses Frobenius norm for direct comparison.
    
    Args:
        u: Unitary matrix
        num_qubits: Number of qubits
        wires: Wire indices that should act as identity
    
    Returns:
        Loss value (0 if identity on wires)
    """
    u = move_wires_up(u, num_qubits, wires)

    block_size = num_qubits - len(wires)
    u_diag, u_diag_shifted, u_off_diag = block_diagonal_split(u, num_qubits, block_size)

    loss_off_diag = (xp.abs(u_off_diag) ** 2).sum()
    loss_diag = (xp.abs(u_diag - u_diag_shifted) ** 2).sum()

    return loss_diag + loss_off_diag


def tensor_identity_loss(u, num_qubits, wires):
    """Check if unitary acts as identity on specified wires.
    
    Returns 0 if the unitary acts as identity on specified wires, positive otherwise.
    
    The implementation:
    1) Move specified wires up so u should have form I ⊗ V
    2) Split u into diagonal and off-diagonal blocks
    3) Check if off-diagonal blocks are zero
    4) Check if all diagonal blocks are identical using shifted comparison
    
    Args:
        u: Unitary matrix
        num_qubits: Number of qubits
        wires: Wire indices that should act as identity
    
    Returns:
        Loss value (0 if identity on wires)
    """
    u = move_wires_up(u, num_qubits, wires)

    block_size = num_qubits - len(wires)
    u_diag, u_diag_shifted, u_off_diag = block_diagonal_split(u, num_qubits, block_size)

    if _BACKEND == "torch":
        scalar_product_matrix = u_diag * xp.conj(u_diag_shifted)
    else:
        scalar_product_matrix = u_diag * u_diag_shifted.conj()
    
    scalar_product_vector = scalar_product_matrix.sum(axis=1)
    scalar_product_total = xp.abs(scalar_product_vector.sum())

    loss_off_diag = (xp.abs(u_off_diag) ** 2).sum()
    loss_diag = 1 - scalar_product_total / 2 ** num_qubits

    return loss_diag + loss_off_diag


def tensor_diagonal_loss(u, num_qubits, wires):
    """Check if unitary applies only diagonal gate on specified wires.
    
    Returns 0 if the unitary applies only a diagonal gate to specified wires, positive otherwise.
    
    Similar to tensor_identity_loss but accounts for possible phases from diagonal gates
    by taking absolute values of row-wise scalar products.
    
    Args:
        u: Unitary matrix
        num_qubits: Number of qubits
        wires: Wire indices that should only have diagonal gates
    
    Returns:
        Loss value (0 if only diagonal on wires)
    """
    u = move_wires_up(u, num_qubits, wires)

    block_size = num_qubits - len(wires)
    u_diag, u_diag_shifted, u_off_diag = block_diagonal_split(u, num_qubits, block_size)

    loss_off_diag = (xp.abs(u_off_diag) ** 2).sum()

    if _BACKEND == "torch":
        scalar_product_matrix = u_diag * xp.conj(u_diag_shifted)
    else:
        scalar_product_matrix = u_diag * u_diag_shifted.conj()
    
    scalar_product_vector = scalar_product_matrix.sum(axis=1)
    scalar_product_vector_up_to_phases = xp.abs(scalar_product_vector)
    scalar_product_total = (scalar_product_vector_up_to_phases ** 2).sum()

    loss_diag = 1 - scalar_product_total / 2 ** num_qubits

    return loss_diag + loss_off_diag


def fubini_study(u_func, x, relative_coeff=1):
    """Fubini-Study metric tensor for parameterized unitaries.
    
    Computes the Riemannian metric on the space of unitary matrices,
    useful for natural gradient descent and geometric optimization.
    
    This is a property of a single parameterized unitary, not a distance between two matrices.
    
    Supports JAX and PyTorch backends with automatic differentiation.
    NumPy backend is not supported as it lacks autodiff.
    
    Args:
        u_func: Function that takes parameters and returns unitary matrix
        x: Parameters at which to evaluate the metric (array/tensor)
        relative_coeff: Relative coefficient (default: 1)
    
    Returns:
        Fubini-Study metric tensor (real Hermitian matrix)
    
    Raises:
        RuntimeError: If backend is NumPy (no autodiff support)
    
    Example:
        >>> # JAX example
        >>> import jax.numpy as jnp
        >>> def u_param(theta):
        ...     return jnp.array([[jnp.cos(theta[0]), -jnp.sin(theta[0])],
        ...                       [jnp.sin(theta[0]),  jnp.cos(theta[0])]])
        >>> metric = fubini_study(u_param, jnp.array([0.5]))
        
        >>> # PyTorch example
        >>> import torch
        >>> def u_param(theta):
        ...     return torch.stack([torch.stack([torch.cos(theta[0]), -torch.sin(theta[0])]),
        ...                         torch.stack([torch.sin(theta[0]),  torch.cos(theta[0])])])
        >>> metric = fubini_study(u_param, torch.tensor([0.5], requires_grad=True))
    """
    if _BACKEND == "numpy":
        raise RuntimeError("fubini_study requires JAX or PyTorch backend for automatic differentiation")
    
    from .distance import trace_prod
    
    if _BACKEND == "jax":
        from jax import jacfwd
        
        u = u_func(x)
        u_norm2 = xp.abs(trace_prod(u, u))
        u_jac = jacfwd(u_func)(x)

        dudu = xp.tensordot(u_jac, u_jac.conj(), axes=[[0, 1], [0, 1]])
        udu = xp.tensordot(u_jac, u.conj(), axes=[[0, 1], [0, 1]])

        Gij = dudu/u_norm2 - relative_coeff*xp.outer(udu.conj(), udu)/u_norm2**2
        gij = xp.real(Gij)

    elif _BACKEND == "torch":
        from torch.autograd.functional import jacobian
        
        # PyTorch doesn't support complex autodiff, so we split into real and imaginary parts
        def u_func_real(x_input):
            """Returns real part of unitary."""
            return xp.real(u_func(x_input))
        
        def u_func_imag(x_input):
            """Returns imaginary part of unitary."""
            return xp.imag(u_func(x_input))
        
        u = u_func(x)
        u_norm2 = xp.abs(trace_prod(u, u))
        
        # Compute Jacobians for real and imaginary parts
        # jacobian returns shape: (output_shape..., input_shape...)
        jac_real = jacobian(u_func_real, x)  # (rows, cols, n_params)
        jac_imag = jacobian(u_func_imag, x)  # (rows, cols, n_params)
        
        # Reconstruct complex Jacobian and reshape
        # (rows, cols, n_params) -> (n_params, rows, cols)
        u_jac = (jac_real + 1j * jac_imag).permute(2, 0, 1)
        
        # Compute metric components
        dudu = xp.tensordot(u_jac, u_jac.conj(), dims=[[1, 2], [1, 2]])
        udu = xp.tensordot(u_jac, u.conj(), dims=[[1, 2], [0, 1]])
        
        Gij = dudu/u_norm2 - relative_coeff*xp.outer(udu.conj(), udu)/u_norm2**2
        gij = xp.real(Gij)
    
    return gij


__all__ = [
    # Wire operations
    "reorder_wires",
    "move_wires_up",
    # Matrix shifting
    "shifting_matrix",
    "shift_matrix",
    "shift_block_diagonal_matrix",
    "block_diagonal_split",
    # Tensor structure analysis
    "tensor_identity_loss_frobenius",
    "tensor_identity_loss",
    "tensor_diagonal_loss",
    # Geometric properties
    "fubini_study",
]


# ========== Self-test ==========

if __name__ == "__main__":
    print("[matrix_analysis] self-test start")
    global_device.info()
    
    import numpy as np
    
    # Test wire operations
    print("\n--- Wire operations ---")
    wires = [1, 3]
    num_qubits = 5
    reordered = reorder_wires(wires, num_qubits)
    print(f"reorder_wires({wires}, {num_qubits}): {reordered}")
    
    # Test shifting matrix
    print("\n--- Shifting matrix ---")
    shift_mat = shifting_matrix(3)
    print(f"shifting_matrix(3) shape: {shift_mat.shape}")
    print(f"shifting_matrix(3):\n{shift_mat}")
    
    # Test tensor identity loss
    print("\n--- Tensor structure analysis ---")
    identity_4 = _eye(4)
    
    loss_identity = tensor_identity_loss(identity_4, 2, [0])
    print(f"tensor_identity_loss(I, 2, [0]): {float(loss_identity):.2e}")
    
    # Test with non-identity
    from scipy.stats import unitary_group
    u1_np = unitary_group.rvs(4, random_state=42)
    
    if _BACKEND == "torch":
        u1 = xp.tensor(u1_np, dtype=xp.complex64, device=global_device.device)
    else:
        u1 = xp.array(u1_np, dtype=xp.complex64)
    
    loss_non_identity = tensor_identity_loss(u1, 2, [0])
    print(f"tensor_identity_loss(u1, 2, [0]): {float(loss_non_identity):.6f}")
    
    # Test Frobenius version
    loss_frob = tensor_identity_loss_frobenius(identity_4, 2, [0])
    print(f"tensor_identity_loss_frobenius(I, 2, [0]): {float(loss_frob):.2e}")
    
    # Test diagonal loss
    print("\n--- Diagonal structure ---")
    loss_diag = tensor_diagonal_loss(identity_4, 2, [0])
    print(f"tensor_diagonal_loss(I, 2, [0]): {float(loss_diag):.2e}")
    
    # Test fubini_study (JAX and Torch)
    print("\n--- Fubini-Study metric ---")
    if _BACKEND == "jax":
        try:
            import jax.numpy as jnp
            def u_param(theta):
                return jnp.array([[jnp.cos(theta[0]), -jnp.sin(theta[0])],
                                  [jnp.sin(theta[0]),  jnp.cos(theta[0])]], dtype=jnp.complex64)
            metric = fubini_study(u_param, jnp.array([0.5]))
            print(f"JAX: fubini_study metric shape: {metric.shape}")
            print(f"JAX: fubini_study metric value:\n{metric}")
        except Exception as e:
            print(f"JAX Error: {e}")
    elif _BACKEND == "torch":
        try:
            import torch
            def u_param(theta):
                c = xp.cos(theta[0])
                s = xp.sin(theta[0])
                return xp.stack([xp.stack([c, -s]), xp.stack([s, c])]).to(dtype=xp.complex64)
            theta_test = xp.tensor([0.5], requires_grad=True, device=global_device.device)
            metric = fubini_study(u_param, theta_test)
            print(f"Torch: fubini_study metric shape: {metric.shape}")
            print(f"Torch: fubini_study metric value:\n{metric}")
        except Exception as e:
            print(f"Torch Error: {e}")
    else:
        print(f"NumPy does not support automatic differentiation")
        print(f"Use JAX or PyTorch backend for fubini_study")
    
    print("\n[matrix_analysis] self-test done")

