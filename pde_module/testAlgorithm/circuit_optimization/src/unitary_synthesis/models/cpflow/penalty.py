"""Penalty functions for CPFlow optimization.

This module provides penalty functions that encourage CP gate angles
to converge to 0 or π, which correspond to Identity or CZ gates.

The penalty functions are backend-agnostic (JAX/PyTorch/NumPy).
"""

import numpy as np
from ....utils.backend import global_device

xp = global_device.lib
_BACKEND = global_device.backend


def _line(x, x0, y0, x1, y1):
    """Linear interpolation between two points.
    
    Args:
        x: Input value
        x0, y0: First point coordinates
        x1, y1: Second point coordinates
    
    Returns:
        Interpolated value at x
    """
    return (y1 - y0) / (x1 - x0) * x + (x0 * y1 - x1 * y0) / (x0 - x1)


def cp_penalty_linear(a, xmax, ymax, plato_0, plato_1, plato_2):
    """Piecewise linear penalty function for CP gate angles.
    
    This penalty function encourages CP angles to be near 0 or π:
    - Penalty = 0 near a = 0 (Identity gate)
    - Penalty = 1 near a = π (CZ gate)
    - Penalty = ymax at a = xmax (typically π/2)
    
    The function is symmetric around π and periodic with period 2π.
    
    Args:
        a: CP gate angle (scalar or array)
        xmax: Position of penalty peak (typically π/2)
        ymax: Height of penalty peak (typically 2.0)
        plato_0: Flat region width near 0 (typically 0.05)
        plato_1: Flat region width near π (typically 0.05)
        plato_2: Flat region width near peak (typically 0.05)
    
    Returns:
        Penalty value(s) in range [0, 1]
    
    Example:
        >>> # Default CPFlow parameters
        >>> penalty = cp_penalty_linear(
        ...     a=np.pi/4,
        ...     xmax=np.pi/2,
        ...     ymax=2.0,
        ...     plato_0=0.05,
        ...     plato_1=0.05,
        ...     plato_2=0.05
        ... )
    """
    # Normalize angle to [0, 2π)
    if _BACKEND == 'jax':
        import jax.numpy as jnp
        a_norm = a % (2 * jnp.pi)
        pi = jnp.pi
        
        # Define segments
        segments = [
            a_norm <= plato_0,
            (plato_0 < a_norm) & (a_norm <= (xmax - plato_2)),
            ((xmax - plato_2) < a_norm) & (a_norm <= (xmax + plato_2)),
            ((xmax + plato_2) < a_norm) & (a_norm <= (pi - plato_1)),
            ((pi - plato_1) < a_norm) & (a_norm <= (pi + plato_1)),
            ((pi + plato_1) < a_norm) & (a_norm <= (pi + xmax - plato_2)),
            ((pi + xmax - plato_2) < a_norm) & (a_norm <= (pi + xmax + plato_2)),
            ((pi + xmax + plato_2) < a_norm) & (a_norm <= (2 * pi - plato_0)),
            ((2 * pi - plato_0) < a_norm) & (a_norm <= 2 * pi),
            (2 * pi < a_norm) & (a_norm <= 3 * pi)  # Workaround for vmap bug
        ]
        
        # Define functions for each segment (as lambdas for piecewise)
        functions = [
            lambda x: _line(x, 0, 0, plato_0, 0),
            lambda x: _line(x, plato_0, 0, xmax - plato_2, ymax),
            lambda x: _line(x, xmax - plato_2, ymax, xmax + plato_2, ymax),
            lambda x: _line(x, xmax + plato_2, ymax, pi - plato_1, 1),
            lambda x: jnp.ones_like(x),  # Constant 1 region
            lambda x: _line(x, pi + plato_1, 1, pi + xmax - plato_2, ymax),
            lambda x: _line(x, pi + xmax - plato_2, ymax, pi + xmax + plato_2, ymax),
            lambda x: _line(x, pi + xmax + plato_2, ymax, 2 * pi - plato_0, 0),
            lambda x: _line(x, 2 * pi - plato_0, 0, 2 * pi, 0),
            lambda x: jnp.ones_like(x),  # Workaround for vmap bug
        ]
        
        return jnp.piecewise(a_norm, segments, functions)
    
    elif _BACKEND == 'torch':
        import torch
        a_norm = a % (2 * torch.pi)
        pi = torch.pi
        
        # PyTorch doesn't have piecewise, use manual conditions
        result = torch.zeros_like(a_norm)
        
        # Segment 1: [0, plato_0]
        mask = a_norm <= plato_0
        result = torch.where(mask, _line(a_norm, 0, 0, plato_0, 0), result)
        
        # Segment 2: (plato_0, xmax - plato_2]
        mask = (plato_0 < a_norm) & (a_norm <= (xmax - plato_2))
        result = torch.where(mask, _line(a_norm, plato_0, 0, xmax - plato_2, ymax), result)
        
        # Segment 3: (xmax - plato_2, xmax + plato_2]
        mask = ((xmax - plato_2) < a_norm) & (a_norm <= (xmax + plato_2))
        result = torch.where(mask, _line(a_norm, xmax - plato_2, ymax, xmax + plato_2, ymax), result)
        
        # Segment 4: (xmax + plato_2, π - plato_1]
        mask = ((xmax + plato_2) < a_norm) & (a_norm <= (pi - plato_1))
        result = torch.where(mask, _line(a_norm, xmax + plato_2, ymax, pi - plato_1, 1), result)
        
        # Segment 5: (π - plato_1, π + plato_1]
        mask = ((pi - plato_1) < a_norm) & (a_norm <= (pi + plato_1))
        result = torch.where(mask, torch.ones_like(a_norm), result)
        
        # Segment 6: (π + plato_1, π + xmax - plato_2]
        mask = ((pi + plato_1) < a_norm) & (a_norm <= (pi + xmax - plato_2))
        result = torch.where(mask, _line(a_norm, pi + plato_1, 1, pi + xmax - plato_2, ymax), result)
        
        # Segment 7: (π + xmax - plato_2, π + xmax + plato_2]
        mask = ((pi + xmax - plato_2) < a_norm) & (a_norm <= (pi + xmax + plato_2))
        result = torch.where(mask, _line(a_norm, pi + xmax - plato_2, ymax, pi + xmax + plato_2, ymax), result)
        
        # Segment 8: (π + xmax + plato_2, 2π - plato_0]
        mask = ((pi + xmax + plato_2) < a_norm) & (a_norm <= (2 * pi - plato_0))
        result = torch.where(mask, _line(a_norm, pi + xmax + plato_2, ymax, 2 * pi - plato_0, 0), result)
        
        # Segment 9: (2π - plato_0, 2π]
        mask = ((2 * pi - plato_0) < a_norm) & (a_norm <= 2 * pi)
        result = torch.where(mask, torch.zeros_like(a_norm), result)
        
        return result
    
    else:  # NumPy
        a_norm = a % (2 * np.pi)
        pi = np.pi
        
        # Define segments
        segments = [
            a_norm <= plato_0,
            (plato_0 < a_norm) & (a_norm <= (xmax - plato_2)),
            ((xmax - plato_2) < a_norm) & (a_norm <= (xmax + plato_2)),
            ((xmax + plato_2) < a_norm) & (a_norm <= (pi - plato_1)),
            ((pi - plato_1) < a_norm) & (a_norm <= (pi + plato_1)),
            ((pi + plato_1) < a_norm) & (a_norm <= (pi + xmax - plato_2)),
            ((pi + xmax - plato_2) < a_norm) & (a_norm <= (pi + xmax + plato_2)),
            ((pi + xmax + plato_2) < a_norm) & (a_norm <= (2 * pi - plato_0)),
            ((2 * pi - plato_0) < a_norm) & (a_norm <= 2 * pi),
        ]
        
        # Define functions for each segment
        functions = [
            lambda x: _line(x, 0, 0, plato_0, 0),
            lambda x: _line(x, plato_0, 0, xmax - plato_2, ymax),
            lambda x: _line(x, xmax - plato_2, ymax, xmax + plato_2, ymax),
            lambda x: _line(x, xmax + plato_2, ymax, pi - plato_1, 1),
            lambda x: 1.0,
            lambda x: _line(x, pi + plato_1, 1, pi + xmax - plato_2, ymax),
            lambda x: _line(x, pi + xmax - plato_2, ymax, pi + xmax + plato_2, ymax),
            lambda x: _line(x, pi + xmax + plato_2, ymax, 2 * pi - plato_0, 0),
            lambda x: _line(x, 2 * pi - plato_0, 0, 2 * pi, 0),
        ]
        
        return np.piecewise(a_norm, segments, functions)


def cp_penalty_L1(a):
    """Simple L1 penalty for CP gate angles.
    
    This is a simpler alternative to the piecewise linear penalty.
    It linearly penalizes deviation from 0.
    
    Args:
        a: CP gate angle (scalar or array)
    
    Returns:
        Absolute value of angle
    
    Example:
        >>> penalty = cp_penalty_L1(np.pi/4)
    """
    return xp.abs(a)


__all__ = [
    "cp_penalty_linear",
    "cp_penalty_L1",
]


if __name__ == "__main__":
    print("[penalty] self-test start")
    print(f"Backend: {_BACKEND}")
    global_device.info()
    
    # Test 1: Linear penalty at key points
    print("\n--- Test 1: Linear penalty at key points ---")
    
    # Default CPFlow parameters
    xmax = np.pi / 2
    ymax = 2.0
    plato_0 = 0.05
    plato_1 = 0.05
    plato_2 = 0.05
    
    # Test at key angles
    test_angles = [0.0, 0.01, np.pi/4, np.pi/2, 3*np.pi/4, np.pi, 5*np.pi/4, 3*np.pi/2, 2*np.pi]
    
    print(f"Testing cp_penalty_linear with default CPFlow parameters:")
    print(f"  xmax={xmax:.3f}, ymax={ymax:.3f}")
    print(f"  plato_0={plato_0:.3f}, plato_1={plato_1:.3f}, plato_2={plato_2:.3f}")
    print()
    
    for angle in test_angles:
        if _BACKEND == 'jax':
            import jax.numpy as jnp
            angle_backend = jnp.array(angle)
        elif _BACKEND == 'torch':
            import torch
            angle_backend = torch.tensor(angle)
        else:
            angle_backend = np.array(angle)
        
        penalty = cp_penalty_linear(angle_backend, xmax, ymax, plato_0, plato_1, plato_2)
        
        if _BACKEND == 'torch':
            penalty_val = float(penalty.item())
        elif _BACKEND == 'jax':
            penalty_val = float(penalty)
        else:
            penalty_val = float(penalty)
        
        print(f"  angle = {angle:6.3f} rad ({angle*180/np.pi:6.1f}°) → penalty = {penalty_val:.4f}")
    
    # Test 2: Verify symmetry
    print("\n--- Test 2: Verify symmetry around π ---")
    
    test_offsets = [0.1, 0.5, 1.0]
    for offset in test_offsets:
        angle1 = np.pi - offset
        angle2 = np.pi + offset
        
        if _BACKEND == 'jax':
            import jax.numpy as jnp
            a1 = jnp.array(angle1)
            a2 = jnp.array(angle2)
        elif _BACKEND == 'torch':
            import torch
            a1 = torch.tensor(angle1)
            a2 = torch.tensor(angle2)
        else:
            a1 = np.array(angle1)
            a2 = np.array(angle2)
        
        p1 = cp_penalty_linear(a1, xmax, ymax, plato_0, plato_1, plato_2)
        p2 = cp_penalty_linear(a2, xmax, ymax, plato_0, plato_1, plato_2)
        
        if _BACKEND == 'torch':
            p1_val = float(p1.item())
            p2_val = float(p2.item())
        elif _BACKEND == 'jax':
            p1_val = float(p1)
            p2_val = float(p2)
        else:
            p1_val = float(p1)
            p2_val = float(p2)
        
        diff = abs(p1_val - p2_val)
        print(f"  π ± {offset:.1f}: penalty({angle1:.3f}) = {p1_val:.4f}, penalty({angle2:.3f}) = {p2_val:.4f}, diff = {diff:.6f}")
        
        if diff > 1e-5:
            print(f"    WARNING: Asymmetry detected!")
    
    # Test 3: L1 penalty
    print("\n--- Test 3: L1 penalty ---")
    
    test_angles_l1 = [0.0, np.pi/4, np.pi/2, np.pi, 2*np.pi]
    
    for angle in test_angles_l1:
        if _BACKEND == 'jax':
            import jax.numpy as jnp
            angle_backend = jnp.array(angle)
        elif _BACKEND == 'torch':
            import torch
            angle_backend = torch.tensor(angle)
        else:
            angle_backend = np.array(angle)
        
        penalty = cp_penalty_L1(angle_backend)
        
        if _BACKEND == 'torch':
            penalty_val = float(penalty.item())
        elif _BACKEND == 'jax':
            penalty_val = float(penalty)
        else:
            penalty_val = float(penalty)
        
        print(f"  angle = {angle:6.3f} rad → L1 penalty = {penalty_val:.4f}")
    
    # Test 4: Batch processing
    print("\n--- Test 4: Batch processing ---")
    
    angles_batch = np.array([0.0, np.pi/4, np.pi/2, np.pi])
    
    if _BACKEND == 'jax':
        import jax.numpy as jnp
        angles_batch = jnp.array(angles_batch)
    elif _BACKEND == 'torch':
        import torch
        angles_batch = torch.tensor(angles_batch)
    
    penalties = cp_penalty_linear(angles_batch, xmax, ymax, plato_0, plato_1, plato_2)
    
    print(f"  Batch input: {len(angles_batch)} angles")
    print(f"  Batch output: {penalties.shape}")
    
    if _BACKEND == 'torch':
        penalties_np = penalties.detach().cpu().numpy()
    elif _BACKEND == 'jax':
        penalties_np = np.array(penalties)
    else:
        penalties_np = penalties
    
    for i, (angle, penalty) in enumerate(zip(angles_batch, penalties_np)):
        if _BACKEND == 'torch':
            angle_val = float(angle.item())
        elif _BACKEND == 'jax':
            angle_val = float(angle)
        else:
            angle_val = float(angle)
        print(f"    [{i}] angle = {angle_val:.3f} → penalty = {penalty:.4f}")
    
    # Test 5: Verify penalty properties
    print("\n--- Test 5: Verify penalty properties ---")
    
    # Property 1: Penalty at 0 should be ~0
    if _BACKEND == 'jax':
        import jax.numpy as jnp
        zero_angle = jnp.array(0.0)
        pi_angle = jnp.array(np.pi)
        half_pi_angle = jnp.array(np.pi/2)
    elif _BACKEND == 'torch':
        import torch
        zero_angle = torch.tensor(0.0)
        pi_angle = torch.tensor(np.pi)
        half_pi_angle = torch.tensor(np.pi/2)
    else:
        zero_angle = np.array(0.0)
        pi_angle = np.array(np.pi)
        half_pi_angle = np.array(np.pi/2)
    
    p_zero = cp_penalty_linear(zero_angle, xmax, ymax, plato_0, plato_1, plato_2)
    p_zero_val = float(p_zero.item() if hasattr(p_zero, 'item') else p_zero)
    print(f"  Penalty at 0: {p_zero_val:.6f} (should be ~0)")
    
    # Property 2: Penalty at π should be ~1
    p_pi = cp_penalty_linear(pi_angle, xmax, ymax, plato_0, plato_1, plato_2)
    p_pi_val = float(p_pi.item() if hasattr(p_pi, 'item') else p_pi)
    print(f"  Penalty at π: {p_pi_val:.6f} (should be ~1)")
    
    # Property 3: Penalty at π/2 should be ~ymax
    p_half_pi = cp_penalty_linear(half_pi_angle, xmax, ymax, plato_0, plato_1, plato_2)
    p_half_pi_val = float(p_half_pi.item() if hasattr(p_half_pi, 'item') else p_half_pi)
    print(f"  Penalty at π/2: {p_half_pi_val:.6f} (should be ~{ymax})")
    
    # Verify
    checks = [
        ("Penalty at 0 is near 0", p_zero_val < 0.1),
        ("Penalty at π is near 1", abs(p_pi_val - 1.0) < 0.1),
        ("Penalty at π/2 is near ymax", abs(p_half_pi_val - ymax) < 0.5),
    ]
    
    all_passed = True
    for check_name, check_result in checks:
        status = "✓" if check_result else "✗"
        print(f"  {status} {check_name}")
        if not check_result:
            all_passed = False
    
    if all_passed:
        print("\n✅ [penalty] self-test done - ALL TESTS PASSED")
    else:
        print("\n⚠️  [penalty] self-test done - SOME TESTS FAILED")
