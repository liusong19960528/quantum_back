"""Quantum gate wrapper class and predefined gate instances.

This module provides:
- Gate class: wraps matrix functions with metadata (name, num_qubits, qiskit_gate)
- Gate.from_name() factory method
- Predefined gate instances: rx_gate, ry_gate, rz_gate, cx_gate, cz_gate, cp_gate
"""

from dataclasses import dataclass
from typing import Callable, Dict, Tuple, Type

from qiskit.circuit.library import RXGate, RYGate, RZGate, CPhaseGate, CZGate, CXGate

from . import matrix


# ========== Gate class ==========

@dataclass(frozen=True)
class Gate:
    """Quantum gate with metadata and matrix function.
    
    Attributes:
        name: Gate name (e.g., 'rx', 'cx')
        num_qubits: Number of qubits the gate acts on
        qiskit_gate: Corresponding Qiskit gate class
        matrix_fn: Function that returns the gate matrix (may take an angle parameter)
    """
    name: str
    num_qubits: int
    qiskit_gate: Type
    matrix_fn: Callable
    
    def matrix(self, angle=None):
        """Return the gate matrix.
        
        Args:
            angle: Rotation angle (for parametric gates like RX, RY, RZ, CP)
        
        Returns:
            Gate matrix as a 2D array
        """
        if angle is None:
            return self.matrix_fn()
        return self.matrix_fn(angle)
    
    def tensor(self, angle=None):
        """Return the gate matrix reshaped as a rank-2N tensor.
        
        Args:
            angle: Rotation angle (for parametric gates)
        
        Returns:
            Gate matrix reshaped to [2, 2, ..., 2] with 2*num_qubits dimensions
        """
        mat = self.matrix(angle)
        return mat.reshape([2] * (2 * self.num_qubits))
    
    # Backward-compatibility with previous API name
    def jax_tensor(self, angle=None):
        """Alias for tensor() for backward compatibility."""
        return self.tensor(angle)
    
    @classmethod
    def from_name(cls, name: str) -> "Gate":
        """Create a Gate instance from a gate name.
        
        Args:
            name: Gate name (e.g., 'rx', 'ry', 'rz', 'cx', 'cz', 'cp')
        
        Returns:
            Gate instance
        
        Raises:
            TypeError: If gate name is not implemented
        """
        if name not in GATE_REGISTRY:
            raise TypeError(f"Gate '{name}' not implemented. Available gates: {list(GATE_REGISTRY.keys())}")
        spec = GATE_REGISTRY[name]
        return cls(name, *spec)


# ========== Gate registry ==========

GATE_REGISTRY: Dict[str, Tuple[int, Type, Callable]] = {
    # Single-qubit rotation gates
    "rx": (1, RXGate, matrix.RX),
    "ry": (1, RYGate, matrix.RY),
    "rz": (1, RZGate, matrix.RZ),
    
    # Two-qubit gates
    "cx": (2, CXGate, lambda: matrix.CX),
    "cz": (2, CZGate, lambda: matrix.CZ),
    "cp": (2, CPhaseGate, matrix.CP),
}


# ========== Predefined gate instances ==========

rx_gate = Gate.from_name("rx")
ry_gate = Gate.from_name("ry")
rz_gate = Gate.from_name("rz")

cx_gate = Gate.from_name("cx")
cz_gate = Gate.from_name("cz")
cp_gate = Gate.from_name("cp")


__all__ = [
    "Gate",
    "GATE_REGISTRY",
    "rx_gate", "ry_gate", "rz_gate",
    "cx_gate", "cz_gate", "cp_gate",
]


# ========== Self-test ==========

def _test_gates_with_backend(backend_name):
    """Test gates with a specific backend."""
    print(f"\n{'='*60}")
    print(f"Testing with backend: {backend_name}")
    print('='*60)
    
    # Import backend module to create a test instance
    from .backend import DeviceManager
    
    try:
        test_device = DeviceManager(backend=backend_name, use_gpu=True)
        test_device.info()
    except Exception as e:
        print(f"[Backend] {backend_name} initialization failed: {e}")
        return False
    
    # Re-import matrix module to use the new backend
    # Note: This is a limitation - in real usage, backend should be set before first import
    import importlib
    from . import matrix as matrix_module
    importlib.reload(matrix_module)
    
    # Test Gate.from_name()
    print("\n--- Gate.from_name() ---")
    for gate_name in ["rx", "ry", "rz", "cx", "cz", "cp"]:
        g = Gate.from_name(gate_name)
        print(f"{gate_name}: {g.name}, {g.num_qubits} qubit(s), qiskit={g.qiskit_gate.__name__}")
    
    # Test predefined gate instances
    print("\n--- Predefined gate instances ---")
    angle = 1.234
    
    print(f"rx_gate.matrix({angle}) shape:", tuple(rx_gate.matrix(angle).shape))
    print(f"ry_gate.matrix({angle}) shape:", tuple(ry_gate.matrix(angle).shape))
    print(f"rz_gate.matrix({angle}) shape:", tuple(rz_gate.matrix(angle).shape))
    
    print(f"cx_gate.matrix() shape:", tuple(cx_gate.matrix().shape))
    print(f"cz_gate.matrix() shape:", tuple(cz_gate.matrix().shape))
    print(f"cp_gate.matrix({angle}) shape:", tuple(cp_gate.matrix(angle).shape))
    
    # Test tensor() method
    print("\n--- tensor() method ---")
    print(f"rx_gate.tensor({angle}) shape:", tuple(rx_gate.tensor(angle).shape))
    print(f"cx_gate.tensor() shape:", tuple(cx_gate.tensor().shape))
    
    # Test backward-compatibility
    print("\n--- Backward-compatibility (jax_tensor) ---")
    print(f"rx_gate.jax_tensor({angle}) shape:", tuple(rx_gate.jax_tensor(angle).shape))
    
    return True


if __name__ == "__main__":
    print("[gates] self-test start")
    
    # Show current backend
    from .backend import global_device
    print("\n--- Current global backend ---")
    global_device.info()
    
    # Test Gate.from_name()
    print("\n--- Gate.from_name() ---")
    for gate_name in ["rx", "ry", "rz", "cx", "cz", "cp"]:
        g = Gate.from_name(gate_name)
        print(f"{gate_name}: {g.name}, {g.num_qubits} qubit(s), qiskit={g.qiskit_gate.__name__}")
    
    # Test invalid gate name
    print("\n--- Invalid gate name ---")
    try:
        Gate.from_name("invalid_gate")
    except TypeError as e:
        print(f"Expected error: {e}")
    
    # Test predefined gate instances with current backend
    print("\n--- Predefined gate instances ---")
    angle = 1.234
    
    print(f"rx_gate.matrix({angle}) shape:", tuple(rx_gate.matrix(angle).shape))
    print(f"ry_gate.matrix({angle}) shape:", tuple(ry_gate.matrix(angle).shape))
    print(f"rz_gate.matrix({angle}) shape:", tuple(rz_gate.matrix(angle).shape))
    
    print(f"cx_gate.matrix() shape:", tuple(cx_gate.matrix().shape))
    print(f"cz_gate.matrix() shape:", tuple(cz_gate.matrix().shape))
    print(f"cp_gate.matrix({angle}) shape:", tuple(cp_gate.matrix(angle).shape))
    
    # Test tensor() method
    print("\n--- tensor() method ---")
    print(f"rx_gate.tensor({angle}) shape:", tuple(rx_gate.tensor(angle).shape))
    print(f"cx_gate.tensor() shape:", tuple(cx_gate.tensor().shape))
    
    # Test backward-compatibility
    print("\n--- Backward-compatibility (jax_tensor) ---")
    print(f"rx_gate.jax_tensor({angle}) shape:", tuple(rx_gate.jax_tensor(angle).shape))
    
    # Test with all available backends
    print("\n\n" + "="*60)
    print("Testing compatibility with all backends")
    print("="*60)
    print("\nNote: Backend must be set BEFORE importing matrix/gates modules.")
    print("For full multi-backend testing, run:")
    print("  BACKEND=jax python -m src.utils.gates")
    print("  BACKEND=torch python -m src.utils.gates")
    print("  BACKEND=numpy python -m src.utils.gates")
    
    print("\n[gates] self-test done")

