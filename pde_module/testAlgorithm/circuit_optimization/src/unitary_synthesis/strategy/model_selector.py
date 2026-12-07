"""Model selector for choosing the best synthesis model.

This module selects the appropriate synthesis model (CPFlow, Layered, etc.)
based on circuit features and user hints.
"""

from typing import Dict, Any, Optional, Type
from .circuit_analyzer import CircuitAnalyzer


class ModelSelector:
    """Selects the best synthesis model based on circuit features.
    
    This class implements intelligent model selection logic:
    - Analyzes circuit features
    - Considers user hints and preferences
    - Selects the most appropriate model
    - Generates model-specific configuration
    
    Example:
        >>> from qiskit import QuantumCircuit
        >>> circuit = QuantumCircuit(3)
        >>> # ... build circuit ...
        >>> 
        >>> selector = ModelSelector()
        >>> model_type, model_config = selector.select_model(circuit=circuit)
        >>> print(f"Selected model: {model_type}")
    """
    
    def __init__(self):
        """Initialize model selector."""
        pass
    
    def select_model(self,
                    circuit: Optional[Any] = None,
                    target_unitary: Optional[Any] = None,
                    user_hints: Optional[Dict[str, Any]] = None) -> tuple[str, Dict[str, Any]]:
        """Select the best synthesis model.
        
        Args:
            circuit: Qiskit QuantumCircuit (optional)
            target_unitary: Target unitary matrix (optional)
            user_hints: User-provided hints (optional)
                - model: Force specific model ('cpflow', 'layered')
                - depth: Override recommended depth
                - topology: Override topology selection
                - prefer_gate_reduction: Prefer models that reduce gate count
        
        Returns:
            Tuple of (model_type, model_config):
            - model_type: 'cpflow' or 'layered'
            - model_config: Configuration dict for the selected model
        
        Example:
            >>> # Auto-select based on circuit
            >>> model_type, config = selector.select_model(circuit=circuit)
            >>> 
            >>> # Force CPFlow with custom depth
            >>> hints = {'model': 'cpflow', 'depth': 15}
            >>> model_type, config = selector.select_model(circuit=circuit, user_hints=hints)
        """
        user_hints = user_hints or {}
        
        # If user explicitly specifies model, use it
        if 'model' in user_hints:
            model_type = user_hints['model']
            return model_type, self._generate_model_config(model_type, user_hints)
        
        # Analyze circuit to extract features
        if circuit is not None or target_unitary is not None:
            analyzer = CircuitAnalyzer(circuit=circuit, target_unitary=target_unitary)
            features = analyzer.analyze()
        else:
            # No circuit or unitary provided, use default
            features = {'num_qubits': user_hints.get('num_qubits', 3)}
        
        # Decision logic
        model_type = self._decide_model(features, user_hints)
        
        # Generate configuration for selected model
        model_config = self._generate_model_config(model_type, user_hints, features)
        
        return model_type, model_config
    
    def _decide_model(self, features: Dict[str, Any], user_hints: Dict[str, Any]) -> str:
        """Decide which model to use based on features and hints.
        
        Args:
            features: Extracted circuit features
            user_hints: User-provided hints
        
        Returns:
            Model type: 'cpflow' or 'layered'
        """
        # Check user preference
        if user_hints.get('prefer_gate_reduction', False):
            return 'cpflow'
        
        # Check analyzer recommendation
        if features.get('recommend_cpflow', False):
            return 'cpflow'
        
        # Decision based on complexity and qubit count
        num_qubits = features.get('num_qubits', 3)
        complexity = features.get('estimated_complexity', 0.5)
        two_qubit_gates = features.get('two_qubit_gate_count', 0)
        
        # Use CPFlow if:
        # 1. Circuit is complex (high complexity score)
        # 2. Has many two-qubit gates (gate reduction beneficial)
        # 3. Has enough qubits (CPFlow overhead justified)
        use_cpflow = (
            (complexity > 0.6) or
            (two_qubit_gates > 15) or
            (num_qubits >= 4 and complexity > 0.4)
        )
        
        return 'cpflow' if use_cpflow else 'layered'
    
    def _generate_model_config(self,
                              model_type: str,
                              user_hints: Dict[str, Any],
                              features: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Generate configuration for the selected model.
        
        Args:
            model_type: 'cpflow' or 'layered'
            user_hints: User-provided hints
            features: Extracted circuit features (optional)
        
        Returns:
            Model configuration dict
        """
        features = features or {}
        config = {}
        
        # Common configuration
        num_qubits = features.get('num_qubits', user_hints.get('num_qubits', 3))
        config['num_qubits'] = num_qubits
        
        # Depth selection
        if 'depth' in user_hints:
            depth = user_hints['depth']
        elif 'recommended_depth' in features:
            depth = features['recommended_depth']
        else:
            # Default depth based on qubit count
            depth = max(2 * num_qubits, 10)
        config['depth'] = depth
        
        # Topology selection
        if 'topology' in user_hints:
            topology = user_hints['topology']
        elif features.get('has_structure', False):
            # If circuit has regular structure, try to match it
            connectivity = features.get('connectivity', [])
            topology = self._infer_topology(num_qubits, connectivity)
        else:
            # Default: ring for small circuits, all for larger ones
            topology = 'ring' if num_qubits <= 4 else 'all'
        config['topology'] = topology
        
        # Rotation gates
        config['rotation_gates'] = user_hints.get('rotation_gates', 'xyz')
        
        # Model-specific configuration
        if model_type == 'cpflow':
            config['ansatz_type'] = 'layered'
            config['penalty_strength'] = user_hints.get('penalty_strength', 0.00055)
            config['projection_threshold'] = user_hints.get('projection_threshold', 0.2)
            config['entry_threshold'] = user_hints.get('entry_threshold', 1e-3)
        elif model_type == 'layered':
            config['gate_type'] = user_hints.get('gate_type', 'cz')
        
        return config
    
    def _infer_topology(self, num_qubits: int, connectivity: list) -> str:
        """Infer topology from connectivity pattern.
        
        Args:
            num_qubits: Number of qubits
            connectivity: List of connected qubit pairs
        
        Returns:
            Topology type: 'linear', 'ring', or 'all'
        """
        if not connectivity:
            return 'ring'
        
        # Check for linear topology (chain)
        is_linear = all(
            abs(q1 - q0) == 1
            for q0, q1 in connectivity
        )
        if is_linear:
            return 'linear'
        
        # Check for ring topology
        # Ring has linear connections plus one wrap-around
        linear_connections = [(i, i+1) for i in range(num_qubits-1)]
        ring_connections = linear_connections + [(0, num_qubits-1)]
        
        connectivity_set = set(connectivity)
        ring_set = set(ring_connections)
        
        if connectivity_set.issubset(ring_set):
            return 'ring'
        
        # Otherwise, use all-to-all
        return 'all'
    
    def get_training_config(self,
                           model_type: str,
                           stage: Optional[int] = None,
                           user_hints: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Get training configuration for the selected model.
        
        This method retrieves model-specific training configurations.
        
        Args:
            model_type: 'cpflow' or 'layered'
            stage: Training stage (for CPFlow: 1, 2, or 3)
            user_hints: User-provided hints to override defaults
        
        Returns:
            Training configuration dict
        
        Example:
            >>> # Get training config for CPFlow stage 1
            >>> config = selector.get_training_config('cpflow', stage=1)
            >>> 
            >>> # Override learning rate
            >>> hints = {'learning_rate': 0.05}
            >>> config = selector.get_training_config('cpflow', stage=1, user_hints=hints)
        """
        user_hints = user_hints or {}
        
        if model_type == 'cpflow':
            from ..models.cpflow import CPFlowModel
            stage = stage or 1
            return CPFlowModel.get_recommended_training_config(stage, user_hints)
        elif model_type == 'layered':
            from ..models.layered_model import LayeredModel
            return LayeredModel.get_recommended_training_config(user_hints)
        else:
            raise ValueError(f"Unknown model type: {model_type}")


__all__ = [
    "ModelSelector",
]


if __name__ == "__main__":
    print("[model_selector] self-test start")
    
    from qiskit import QuantumCircuit
    
    # Test 1: Auto-select for simple circuit
    print("\n--- Test 1: Simple circuit (auto-select) ---")
    circuit1 = QuantumCircuit(2)
    circuit1.h(0)
    circuit1.cx(0, 1)
    
    selector = ModelSelector()
    model_type1, config1 = selector.select_model(circuit=circuit1)
    
    print(f"Selected model: {model_type1}")
    print(f"Configuration:")
    for key, value in config1.items():
        print(f"  {key}: {value}")
    
    # Test 2: Auto-select for complex circuit
    print("\n--- Test 2: Complex circuit (auto-select) ---")
    circuit2 = QuantumCircuit(4)
    for _ in range(5):
        for i in range(4):
            circuit2.rx(0.1, i)
        circuit2.cz(0, 1)
        circuit2.cz(1, 2)
        circuit2.cz(2, 3)
        circuit2.cz(3, 0)
    
    model_type2, config2 = selector.select_model(circuit=circuit2)
    
    print(f"Selected model: {model_type2}")
    print(f"Configuration:")
    for key, value in config2.items():
        print(f"  {key}: {value}")
    
    # Test 3: Force CPFlow with custom hints
    print("\n--- Test 3: Force CPFlow with hints ---")
    hints3 = {
        'model': 'cpflow',
        'depth': 15,
        'topology': 'ring',
        'penalty_strength': 0.001
    }
    
    model_type3, config3 = selector.select_model(circuit=circuit1, user_hints=hints3)
    
    print(f"Selected model: {model_type3}")
    print(f"Configuration:")
    for key, value in config3.items():
        print(f"  {key}: {value}")
    
    # Test 4: Get training configuration
    print("\n--- Test 4: Training configuration ---")
    
    # CPFlow stage 1
    train_config1 = selector.get_training_config('cpflow', stage=1)
    print(f"CPFlow Stage 1 training config:")
    print(f"  method: {train_config1['method']}")
    print(f"  learning_rate: {train_config1['learning_rate']}")
    print(f"  max_iterations: {train_config1['max_iterations']}")
    print(f"  num_restarts: {train_config1['num_restarts']}")
    
    # Layered model
    train_config2 = selector.get_training_config('layered')
    print(f"\nLayered model training config:")
    print(f"  method: {train_config2['method']}")
    print(f"  learning_rate: {train_config2['learning_rate']}")
    print(f"  max_iterations: {train_config2['max_iterations']}")
    
    # Test 5: Topology inference
    print("\n--- Test 5: Topology inference ---")
    
    # Linear topology
    linear_conn = [(0, 1), (1, 2), (2, 3)]
    topo1 = selector._infer_topology(4, linear_conn)
    print(f"Linear connections {linear_conn} → {topo1}")
    
    # Ring topology
    ring_conn = [(0, 1), (1, 2), (2, 3), (3, 0)]
    topo2 = selector._infer_topology(4, ring_conn)
    print(f"Ring connections {ring_conn} → {topo2}")
    
    # All-to-all
    all_conn = [(0, 1), (0, 2), (1, 3), (2, 3)]
    topo3 = selector._infer_topology(4, all_conn)
    print(f"All-to-all connections {all_conn} → {topo3}")
    
    print("\n✅ [model_selector] self-test done")

