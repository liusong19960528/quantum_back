"""Assembling circuits and unitaries from building blocks.

This module provides backend-agnostic tools to:
- Apply quantum gates to tensor representations of quantum states
- Convert Qiskit circuits to differentiable unitary functions
- Support JAX, PyTorch, and NumPy backends
"""

from qiskit.quantum_info import Operator
from .backend import global_device
from .matrix import RZ as rz_mat, RY as ry_mat, RX as rx_mat, CZ as cz_mat, _eye

# Backend-agnostic numeric module
xp = global_device.lib
_BACKEND = global_device.backend


def gate_transposition(placement):
    """Determine transposition associated with initial placement of gate.
    
    Args:
        placement: List of qubit indices where gate is placed
    
    Returns:
        Transposition list
    """
    position_index = [(placement[i], i) for i in range(len(placement))]
    position_index.sort()
    transposition = [i for _, i in position_index]
    return transposition


def transposition(n_qubits, placement):
    """Return a transposition that relabels tensor axes correctly.
    
    Example: n=6, placement=[1, 3] gives [2, 0, 3, 1, 4, 5]
    Twisted: n=6, placement=[3, 1] gives [2, 1, 3, 0, 4, 5]
    
    Args:
        n_qubits: Total number of qubits
        placement: List of qubit indices where gate is placed
    
    Returns:
        Transposition list for tensor axes
    """
    gate_width = len(placement)
    t = list(range(gate_width, n_qubits))

    for position, insertion in zip(sorted(placement), gate_transposition(placement)):
        t.insert(position, insertion)

    return t


def apply_gate_to_tensor(gate, tensor, placement):
    """Apply quantum gate to a tensor representation of quantum state.
    
    This function performs tensor contraction to apply a gate to specific qubits.
    The tensor is assumed to have shape [2, 2, ..., 2] with 2*n_qubits dimensions,
    where the first n dimensions are output indices and the last n are input indices.
    
    Args:
        gate: Gate tensor with shape [2]*2*gate_width
        tensor: State tensor with shape [2]*2*tensor_width
        placement: List of qubit indices where the gate is applied
    
    Returns:
        Updated tensor after applying the gate
    """
    gate_width = int(len(gate.shape) / 2)
    tensor_width = int(len(tensor.shape) / 2)

    # Contraction axes for `tensor` are input axes (=last half of all axes)
    gate_contraction_axes = list(range(gate_width, 2 * gate_width))

    # Torch uses 'dims' instead of 'axes' for tensordot
    if _BACKEND == "torch":
        contraction = xp.tensordot(gate, tensor, dims=[gate_contraction_axes, placement])
    else:
        contraction = xp.tensordot(gate, tensor, axes=[gate_contraction_axes, placement])

    # Input (=last half) indices are intact
    t = transposition(tensor_width, placement) + list(range(tensor_width, 2 * tensor_width))

    # Torch uses permute() for multi-dimensional transpose
    if _BACKEND == "torch":
        return contraction.permute(t)
    else:
        return xp.transpose(contraction, axes=t)


def qiskit_circ_to_unitary(qc, validate=True):
    """Convert Qiskit circuit to a backend-agnostic differentiable unitary function.
    
    This function creates a parameterized unitary function from a Qiskit circuit.
    The function supports RX, RY, RZ (parameterized or fixed) and CZ (fixed) gates.
    It distinguishes between symbolic parameters (Parameter objects) and constant values.
    
    Args:
        qc: Qiskit QuantumCircuit
        validate: Whether to validate the conversion by comparing with Qiskit (default: True)
    
    Returns:
        tuple: (unitary_func, initial_angles, qubit_wires)
            - unitary_func: Function that takes angles and returns unitary matrix
            - initial_angles: Initial angle values for free parameters (empty if all fixed)
            - qubit_wires: Qubit indices for each free parameter
    
    Raises:
        TypeError: If circuit contains unsupported gates
        AssertionError: If validation fails (when validate=True)
    
    Note:
        If all rotation gates have fixed (non-Parameter) values, the unitary_func
        will not require any input angles (it will ignore the input).
    """
    from qiskit.circuit import Parameter
    num_qubits = len(qc.qubits)

    # Separate free parameters from fixed values
    # Extract angles and wire indices, distinguishing symbolic vs constant
    param_info = []  # List of (param_value, wire_idx, is_free, param_idx)
    unique_params = {}  # Map Parameter object to index
    param_counter = 0
    
    for inst in qc.data:
        if inst.operation.name in ['rx', 'ry', 'rz']:
            param = inst.operation.params[0]
            wire = inst.qubits[0]._index
            
            # Check if it's a symbolic parameter or a constant
            is_free = isinstance(param, Parameter)
            
            if is_free:
                # Track unique Parameter objects (handle parameter reuse)
                if param not in unique_params:
                    unique_params[param] = param_counter
                    param_counter += 1
                param_idx = unique_params[param]
            else:
                param_idx = -1  # Not a free parameter
            
            param_info.append((param, wire, is_free, param_idx))
    
    # Build mapping for unique free parameters
    num_free_params = len(unique_params)
    param_to_idx = unique_params  # Parameter object -> index in angles array
    
    # For validation: collect all parameter values (convert Parameters to 0 for now)
    qc_angles = [0.0 if isinstance(p, Parameter) else float(p) for p, w, _, _ in param_info]
    wires = [w for p, w, _, _ in param_info]

    def u(angles):
        """Parameterized unitary function.
        
        Args:
            angles: Array of rotation angles for free (Parameter) gates.
                   Length should match number of free parameters.
        
        Returns:
            Unitary matrix of shape (2^n, 2^n)
        """
        # Initialize identity tensor
        u0 = _eye(2 ** num_qubits)
        u0 = u0.reshape([2] * (2 * num_qubits))
        
        param_gate_idx = 0   # Index into all parameterized gates
        
        for inst in qc.data:
            gate = inst.operation
            qargs = inst.qubits
            
            if gate.name == 'cz':
                qbit0, qbit1 = qargs
                cz_tensor = cz_mat.reshape(2, 2, 2, 2)
                u0 = apply_gate_to_tensor(cz_tensor, u0, [qbit0._index, qbit1._index])
            elif gate.name in ['rx', 'ry', 'rz']:
                # Select gate matrix function
                if gate.name == 'rx':
                    mat_func = rx_mat
                elif gate.name == 'rz':
                    mat_func = rz_mat
                elif gate.name == 'ry':
                    mat_func = ry_mat
                
                qbit = qargs[0]
                
                # Determine angle value: free parameter or fixed constant
                param_val, _, is_free, param_idx = param_info[param_gate_idx]
                if is_free:
                    # Use the parameter index to get the correct angle value
                    angle_val = angles[param_idx]
                else:
                    angle_val = float(param_val)
                
                gate_mat = mat_func(angle_val)
                u0 = apply_gate_to_tensor(gate_mat, u0, [qbit._index])
                param_gate_idx += 1
            else:
                raise TypeError(f"Gate `{gate.name}` not supported. Supported gates: ['rx', 'ry', 'rz', 'cz']")

        return u0.reshape(2 ** num_qubits, 2 ** num_qubits)

    # Validate conversion if requested
    if validate:
        try:
            from .distance import cost_HST
            from .matrix import _asarray
            
            # For validation: use zeros for free parameters
            free_angles_for_validation = [0.0] * num_free_params
            computed_unitary = u(free_angles_for_validation)
            
            # Bind free parameters to 0 in the circuit for Qiskit comparison
            if num_free_params > 0:
                qc_bound = qc.copy()
                param_dict = {p: 0.0 for p in unique_params.keys()}
                qc_bound = qc_bound.assign_parameters(param_dict)
                expected_unitary_np = Operator(qc_bound.reverse_bits()).data
            else:
                expected_unitary_np = Operator(qc.reverse_bits()).data
            
            # Convert to backend array to ensure type compatibility
            expected_unitary = _asarray(expected_unitary_np)
            cost = cost_HST(computed_unitary, expected_unitary)
            # Relax tolerance to 1e-4 to account for backend numerical differences
            assert cost < 1e-4, f'Error in converting circuit to unitary: HST distance {cost:.2e} too high.'
        except ImportError:
            print("[Warning] cost_HST not available, skipping validation")

    # Return only free parameter information
    # Note: free_angles are just default values (zeros), actual values should be provided when calling u()
    free_angles = [0.0] * num_free_params
    # free_wires contains the wire index for the FIRST occurrence of each unique parameter
    free_wires = []
    for param in unique_params.keys():
        # Find first occurrence of this parameter
        for p, w, is_free, idx in param_info:
            if is_free and p == param:
                free_wires.append(w)
                break
    
    return u, free_angles, free_wires


__all__ = [
    "gate_transposition",
    "transposition",
    "apply_gate_to_tensor",
    "qiskit_circ_to_unitary",
]


# ========== Self-test ==========

if __name__ == "__main__":
    print("[circuit2unitary] self-test start")
    global_device.info()
    
    from qiskit import QuantumCircuit
    import numpy as np
    
    # Create a simple test circuit
    print("\n--- Creating test circuit ---")
    qc = QuantumCircuit(2)
    qc.rx(np.pi / 4, 0)
    qc.ry(np.pi / 3, 1)
    qc.cz(0, 1)
    qc.rz(np.pi / 6, 0)
    print(qc)
    
    # Convert to unitary function
    print("\n--- Converting to unitary function ---")
    u_func, angles, wires = qiskit_circ_to_unitary(qc, validate=True)
    print(f"Extracted {len(angles)} angles: {angles}")
    print(f"Qubit wires: {wires}")
    
    # Compute unitary
    print("\n--- Computing unitary ---")
    unitary = u_func(angles)
    print(f"Unitary shape: {unitary.shape}")
    print(f"Unitary dtype: {unitary.dtype}")
    
    # Check unitarity
    print("\n--- Checking unitarity ---")
    if _BACKEND == "torch":
        u_dag = xp.conj(unitary).T
    else:
        u_dag = xp.conj(unitary.T)
    
    identity_check = u_dag @ unitary
    identity_expected = _eye(4)
    
    diff = identity_check - identity_expected
    if _BACKEND == "torch":
        max_error = float(xp.max(xp.abs(diff)).item())
    else:
        max_error = float(xp.max(xp.abs(diff)))
    
    print(f"Max error |U†U - I|: {max_error:.2e}")
    print(f"Is unitary (atol=1e-5): {max_error < 1e-5}")
    
    # Test with different angles
    print("\n--- Testing with modified angles ---")
    new_angles = [a * 1.5 for a in angles]
    unitary_new = u_func(new_angles)
    print(f"New unitary shape: {unitary_new.shape}")
    
    # ========== Performance and Precision Comparison ==========
    print("\n" + "="*70)
    print("PERFORMANCE & PRECISION COMPARISON")
    print("="*70)
    
    # Test on multiple circuit sizes
    test_configs = [
        (2, 5, "Small: 2 qubits, 5 layers"),
        (3, 8, "Medium: 3 qubits, 8 layers"),
        (4, 10, "Large: 4 qubits, 10 layers"),
    ]
    
    for num_qubits, num_layers, description in test_configs:
        print(f"\n--- {description} ---")
        
        # Build test circuit
        test_qc = QuantumCircuit(num_qubits)
        test_angles = []
        for layer in range(num_layers):
            # Rotation layer
            for q in range(num_qubits):
                angle = np.random.uniform(0, 2*np.pi)
                test_angles.append(angle)
                test_qc.ry(angle, q)
            # Entangling layer
            for q in range(num_qubits - 1):
                test_qc.cz(q, q+1)
        
        num_gates = len(test_qc.data)
        dim = 2 ** num_qubits
        print(f"  Circuit: {num_gates} gates, dim={dim}x{dim}")
        
        # Method 1: qiskit_circ_to_unitary (differentiable)
        import time
        start1 = time.perf_counter()
        u_func_test, angles_extracted, wires_test = qiskit_circ_to_unitary(test_qc, validate=False)
        u1 = u_func_test(angles_extracted)
        time1 = time.perf_counter() - start1
        
        # Method 2: Qiskit Operator (non-differentiable)
        start2 = time.perf_counter()
        u2_np = Operator(test_qc.reverse_bits()).data
        from .matrix import _asarray
        u2 = _asarray(u2_np)
        time2 = time.perf_counter() - start2
        
        # Compute precision (HST distance)
        from .distance import cost_HST
        distance = float(cost_HST(u1, u2))
        
        # Results
        print(f"  Method 1 (differentiable): {time1*1000:7.3f} ms")
        print(f"  Method 2 (Qiskit):         {time2*1000:7.3f} ms")
        print(f"  Speedup ratio:             {time2/time1:7.2f}x {'(Method 1 faster)' if time1 < time2 else '(Method 2 faster)'}")
        print(f"  HST distance:              {distance:.2e}")
        print(f"  Match (< 1e-6):            {'✓ PASS' if distance < 1e-6 else '✗ FAIL'}")
        
        # Check unitarity of Method 1 result
        if _BACKEND == "torch":
            u1_dag = xp.conj(u1).T
        else:
            u1_dag = xp.conj(u1.T)
        
        identity_check = u1_dag @ u1
        identity_expected = _eye(dim)
        unitarity_error = float(xp.max(xp.abs(identity_check - identity_expected)))
        print(f"  Unitarity error:           {unitarity_error:.2e}")
    
    # Test with mixed parameters (symbolic + fixed)
    print(f"\n--- Test: Mixed parameters (symbolic + fixed) ---")
    from qiskit.circuit import Parameter
    
    qc_mixed = QuantumCircuit(3)
    theta = Parameter('θ')
    phi = Parameter('φ')
    
    qc_mixed.rx(theta, 0)           # Symbolic
    qc_mixed.ry(np.pi/4, 1)         # Fixed
    qc_mixed.rz(phi, 2)             # Symbolic
    qc_mixed.cz(0, 1)
    qc_mixed.ry(np.pi/3, 0)         # Fixed
    qc_mixed.rx(theta, 2)           # Reuse theta (symbolic)
    
    u_func_mixed, free_angles_mixed, free_wires = qiskit_circ_to_unitary(qc_mixed, validate=False)
    print(f"  Total rotation gates: 5")
    print(f"  Fixed gates: 2 (ry at π/4 and π/3)")
    print(f"  Symbolic gates: 3 (uses θ twice, φ once)")
    print(f"  Unique free parameters: {len(free_angles_mixed)} (expected: 2)")
    print(f"  Free wires: {free_wires}")
    
    # Evaluate with test values
    test_vals = [np.pi/6, np.pi/5]  # Values for theta, phi
    u_mixed = u_func_mixed(test_vals)
    
    # Compare with Qiskit
    qc_mixed_bound = qc_mixed.assign_parameters({theta: test_vals[0], phi: test_vals[1]})
    u_mixed_qiskit_np = Operator(qc_mixed_bound.reverse_bits()).data
    u_mixed_qiskit = _asarray(u_mixed_qiskit_np)
    
    distance_mixed = float(cost_HST(u_mixed, u_mixed_qiskit))
    print(f"  HST distance vs Qiskit: {distance_mixed:.2e}")
    print(f"  Match: {'✓ PASS' if distance_mixed < 1e-6 else '✗ FAIL'}")
    
    print("\n" + "="*70)
    print("[circuit2unitary] self-test done")
    print("="*70)
