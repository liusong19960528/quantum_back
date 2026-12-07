"""CP gate projection utilities for CPFlow algorithm.

This module provides utilities for projecting CP gates to CZ/Identity gates
and counting the resulting CZ gates in the circuit.
"""

import numpy as np
import jax.numpy as jnp
from jax import vmap
from functools import partial
from typing import Tuple, List, Any


def project_cp_angle(angle: float, threshold: float = 0.2) -> float:
    """Project a CP gate angle to CZ (π) or Identity (0) if close enough.
    
    Args:
        angle: CP gate angle
        threshold: Distance threshold for projection
    
    Returns:
        Projected angle:
        - π if |angle - π| < threshold
        - 0 if |angle - 0| < threshold or |angle - 2π| < threshold
        - angle (unchanged) otherwise
    
    Example:
        >>> project_cp_angle(3.14, threshold=0.2)  # Close to π
        3.141592653589793
        >>> project_cp_angle(0.1, threshold=0.2)   # Close to 0
        0.0
        >>> project_cp_angle(1.5, threshold=0.2)   # Far from both
        1.5
    """
    angle = angle % (2 * np.pi)
    
    if abs(angle - np.pi) < threshold:
        return np.pi
    elif abs(angle) < threshold or abs(angle - 2 * np.pi) < threshold:
        return 0.0
    else:
        return angle


def cz_value(angle: float, threshold: float = 1e-2) -> int:
    """Classify CP angle as Identity (0), CZ (1), or general CP (2).
    
    This function uses JAX-compatible operations (no Python if statements)
    so it can be used with vmap.
    
    Args:
        angle: CP gate angle
        threshold: Distance threshold for classification
    
    Returns:
        0 if angle ≈ 0 (Identity)
        1 if angle ≈ π (CZ gate)
        2 otherwise (general CP gate)
    """
    angle_norm = angle % (2 * jnp.pi)
    
    # Check if close to 0 or 2π (Identity)
    is_identity = (angle_norm < threshold) | (jnp.abs(angle_norm - 2 * jnp.pi) < threshold)
    
    # Check if close to π (CZ)
    is_cz = jnp.abs(angle_norm - jnp.pi) < threshold
    
    # Use jnp.where for conditional logic (JAX-compatible)
    # Priority: Identity (0) > CZ (1) > CP (2)
    result = jnp.where(is_identity, 0, jnp.where(is_cz, 1, 2))
    
    return int(result)


def count_cz(cp_angles: Any, threshold: float = 0.2) -> int:
    """Count the number of CZ gates after projection.
    
    Args:
        cp_angles: Array of CP gate angles
        threshold: Threshold for classifying as CZ or Identity
    
    Returns:
        Number of CZ gates (angles close to π)
    
    Example:
        >>> import jax.numpy as jnp
        >>> angles = jnp.array([0.1, 3.14, 1.5, 3.15])
        >>> count_cz(angles, threshold=0.2)
        2  # Two angles close to π
    """
    # Vectorized computation: check which angles are close to π
    angle_norm = cp_angles % (2 * jnp.pi)
    is_cz = jnp.abs(angle_norm - jnp.pi) < threshold
    return int(jnp.sum(is_cz))


def get_projection_info(angles: Any, cp_mask: Any, threshold: float = 0.2) -> Tuple[List[int], List[float], List[int]]:
    """Get information about which CP angles will be projected.
    
    Args:
        angles: All angles in the ansatz
        cp_mask: Binary mask indicating which angles are CP angles (1) vs others (0)
        threshold: Projection threshold
    
    Returns:
        Tuple of (projected_indices, projected_values, free_indices):
        - projected_indices: Indices of angles that will be projected (fixed)
        - projected_values: Values (0 or π) that projected angles will take
        - free_indices: Indices of angles that remain free parameters
    
    Example:
        >>> angles = jnp.array([0.5, 0.1, 1.0, 3.14, 0.8])  # 5 angles
        >>> cp_mask = jnp.array([0, 1, 0, 1, 0])            # angles 1,3 are CP
        >>> proj_idx, proj_val, free_idx = get_projection_info(angles, cp_mask, 0.2)
        >>> # angle[1]=0.1 → 0, angle[3]=3.14 → π, others stay free
    """
    # Get indices of CP angles
    cp_indices = jnp.where(cp_mask == 1)[0]
    cp_angles = angles[cp_indices]
    
    # Project CP angles
    projected_cp_angles = jnp.array([project_cp_angle(float(a), threshold) for a in cp_angles])
    
    # Identify which CP angles are projected (to 0 or π)
    is_projected = (projected_cp_angles == 0) | (projected_cp_angles == np.pi)
    
    # Get projected indices and values
    projected_indices = [int(cp_indices[i]) for i in range(len(cp_indices)) if is_projected[i]]
    projected_values = [float(projected_cp_angles[i]) for i in range(len(projected_cp_angles)) if is_projected[i]]
    
    # Get free indices (all angles except projected ones)
    free_indices = [i for i in range(len(angles)) if i not in projected_indices]
    
    return projected_indices, projected_values, free_indices


def extract_free_angles(angles: Any, cp_mask: Any, threshold: float = 0.2) -> Tuple[Any, List[int], List[float]]:
    """Extract free (non-projected) angles and projection information.
    
    This is the main function for CP → CZ projection. It identifies which
    CP angles should be fixed (projected to 0 or π) and returns the remaining
    free angles.
    
    Args:
        angles: All angles in the ansatz
        cp_mask: Binary mask for CP angles
        threshold: Projection threshold
    
    Returns:
        Tuple of (free_angles, projected_indices, projected_values):
        - free_angles: Array of angles that remain as free parameters
        - projected_indices: Indices of projected angles in original array
        - projected_values: Values (0 or π) for projected angles
    
    Example:
        >>> angles = jnp.array([0.5, 0.1, 1.0, 3.14, 0.8])
        >>> cp_mask = jnp.array([0, 1, 0, 1, 0])
        >>> free_angs, proj_idx, proj_val = extract_free_angles(angles, cp_mask, 0.2)
        >>> # Returns: free_angs=[0.5, 1.0, 0.8], proj_idx=[1,3], proj_val=[0, π]
    """
    projected_indices, projected_values, free_indices = get_projection_info(angles, cp_mask, threshold)
    
    # Extract free angles
    free_angles = angles[jnp.array(free_indices)]
    
    return free_angles, projected_indices, projected_values


__all__ = [
    "project_cp_angle",
    "cz_value",
    "count_cz",
    "get_projection_info",
    "extract_free_angles",
]


if __name__ == "__main__":
    print("[cp_utils] self-test start")
    
    # Test 1: project_cp_angle
    print("\n--- Test 1: project_cp_angle ---")
    test_angles = [0.05, 0.5, 1.5, 3.14, 3.2, 6.28]
    print("Angle → Projected (threshold=0.2)")
    for angle in test_angles:
        projected = project_cp_angle(angle, threshold=0.2)
        print(f"  {angle:.2f} → {projected:.2f}")
    
    # Test 2: cz_value
    print("\n--- Test 2: cz_value ---")
    print("Angle → Classification (0=Identity, 1=CZ, 2=CP)")
    for angle in test_angles:
        classification = cz_value(angle, threshold=0.2)
        labels = {0: "Identity", 1: "CZ", 2: "CP"}
        print(f"  {angle:.2f} → {classification} ({labels[classification]})")
    
    # Test 3: count_cz
    print("\n--- Test 3: count_cz ---")
    cp_angles = jnp.array([0.1, 3.14, 1.5, 3.15, 0.05, 3.13])
    cz_count = count_cz(cp_angles, threshold=0.2)
    print(f"CP angles: {cp_angles}")
    print(f"Number of CZ gates (threshold=0.2): {cz_count}")
    print(f"Expected: 3 (angles close to π)")
    
    # Test 4: get_projection_info
    print("\n--- Test 4: get_projection_info ---")
    # Create test case: 5 angles, 2 of them are CP
    all_angles = jnp.array([0.5, 0.1, 1.0, 3.14, 0.8])
    cp_mask = jnp.array([0, 1, 0, 1, 0])  # angles 1 and 3 are CP
    
    proj_idx, proj_val, free_idx = get_projection_info(all_angles, cp_mask, threshold=0.2)
    
    print(f"All angles: {all_angles}")
    print(f"CP mask: {cp_mask}")
    print(f"Projected indices: {proj_idx}")
    print(f"Projected values: {proj_val}")
    print(f"Free indices: {free_idx}")
    
    # Test 5: extract_free_angles
    print("\n--- Test 5: extract_free_angles ---")
    free_angs, proj_idx, proj_val = extract_free_angles(all_angles, cp_mask, threshold=0.2)
    
    print(f"Original angles: {all_angles}")
    print(f"Free angles: {free_angs}")
    print(f"Projected: indices={proj_idx}, values={proj_val}")
    print(f"Reduction: {len(all_angles)} → {len(free_angs)} free parameters")
    
    # Test 6: Verify projection correctness
    print("\n--- Test 6: Verify projection ---")
    # Reconstruct full angles from free + projected
    reconstructed = jnp.zeros(len(all_angles))
    # Convert lists to arrays for JAX indexing
    free_idx_array = jnp.array(free_idx)
    reconstructed = reconstructed.at[free_idx_array].set(free_angs)
    for idx, val in zip(proj_idx, proj_val):
        reconstructed = reconstructed.at[idx].set(val)
    
    print(f"Original: {all_angles}")
    print(f"Reconstructed: {reconstructed}")
    
    # Check: non-projected angles should match
    for idx in free_idx:
        diff = abs(float(all_angles[idx]) - float(reconstructed[idx]))
        assert diff < 1e-6, f"Mismatch at index {idx}: {diff}"
    print("✓ Non-projected angles match")
    
    # Check: projected angles should be 0 or π
    for idx in proj_idx:
        val = float(reconstructed[idx])
        is_valid = (val == 0) or (abs(val - np.pi) < 1e-6)
        assert is_valid, f"Invalid projected value at {idx}: {val}"
    print("✓ Projected angles are 0 or π")
    
    print("\n✅ [cp_utils] self-test done")
