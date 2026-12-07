"""Circuit analyzer for extracting features and properties.

This module analyzes quantum circuits to extract features that can guide
synthesis strategy selection and configuration.
"""

from typing import Dict, Any, Optional, List, Tuple
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator
import numpy as np


class CircuitAnalyzer:
    """Analyzes quantum circuits to extract features for synthesis guidance.
    
    This class provides various analysis methods to understand circuit properties:
    - Basic statistics (depth, gate count, qubit count)
    - Gate composition (types and frequencies)
    - Entanglement structure (connectivity, layers)
    - Complexity metrics (estimated synthesis difficulty)
    
    Example:
        >>> circuit = QuantumCircuit(3)
        >>> # ... build circuit ...
        >>> analyzer = CircuitAnalyzer(circuit)
        >>> features = analyzer.analyze()
        >>> print(f"Circuit depth: {features['depth']}")
        >>> print(f"Two-qubit gates: {features['two_qubit_gate_count']}")
    """
    
    def __init__(self, circuit: Optional[QuantumCircuit] = None,
                 target_unitary: Optional[np.ndarray] = None):
        """Initialize circuit analyzer.
        
        Args:
            circuit: Qiskit QuantumCircuit to analyze (optional)
            target_unitary: Target unitary matrix (optional, used if circuit not provided)
        
        Note:
            Either circuit or target_unitary should be provided.
        """
        self.circuit = circuit
        self.target_unitary = target_unitary
        
        if circuit is None and target_unitary is None:
            raise ValueError("Either circuit or target_unitary must be provided")
        
        # If only circuit is provided, compute unitary
        if circuit is not None and target_unitary is None:
            self.target_unitary = Operator(circuit.reverse_bits()).data
        
        # If only unitary is provided, infer num_qubits
        if circuit is None and target_unitary is not None:
            n = target_unitary.shape[0]
            self.num_qubits = int(np.log2(n))
        else:
            self.num_qubits = circuit.num_qubits
    
    def analyze(self) -> Dict[str, Any]:
        """Perform comprehensive circuit analysis.
        
        Returns:
            Dictionary containing all extracted features:
            - num_qubits: Number of qubits
            - depth: Circuit depth (if circuit provided)
            - gate_count: Total number of gates
            - two_qubit_gate_count: Number of two-qubit gates
            - gate_types: Dict of gate types and their counts
            - connectivity: List of qubit pairs with entangling gates
            - estimated_complexity: Estimated synthesis difficulty (0-1)
            - recommended_depth: Suggested ansatz depth
            - has_structure: Whether circuit has regular structure
        """
        features = {
            'num_qubits': self.num_qubits,
        }
        
        # Analyze circuit structure if available
        if self.circuit is not None:
            features.update(self._analyze_circuit_structure())
        
        # Analyze unitary properties
        features.update(self._analyze_unitary_properties())
        
        # Estimate complexity and recommendations
        features.update(self._estimate_complexity(features))
        
        return features
    
    def _analyze_circuit_structure(self) -> Dict[str, Any]:
        """Analyze circuit structure (gates, depth, connectivity).
        
        Returns:
            Dict with circuit structure features
        """
        features = {}
        
        # Basic statistics
        features['depth'] = self.circuit.depth()
        features['gate_count'] = len(self.circuit.data)
        
        # Gate type analysis
        gate_types = {}
        two_qubit_gates = []
        connectivity = set()
        
        for inst in self.circuit.data:
            gate_name = inst.operation.name
            gate_types[gate_name] = gate_types.get(gate_name, 0) + 1
            
            # Track two-qubit gates
            if len(inst.qubits) == 2:
                two_qubit_gates.append(gate_name)
                q0, q1 = inst.qubits[0]._index, inst.qubits[1]._index
                connectivity.add(tuple(sorted([q0, q1])))
        
        features['gate_types'] = gate_types
        features['two_qubit_gate_count'] = len(two_qubit_gates)
        features['connectivity'] = sorted(list(connectivity))
        features['connectivity_degree'] = len(connectivity)
        
        # Check for regular structure (layered pattern)
        features['has_structure'] = self._detect_layered_structure()
        
        return features
    
    def _detect_layered_structure(self) -> bool:
        """Detect if circuit has a regular layered structure.
        
        Returns:
            True if circuit appears to have layered structure
        """
        if self.circuit is None or self.circuit.depth() < 2:
            return False
        
        # Simple heuristic: check if two-qubit gates appear in regular patterns
        two_qubit_depths = []
        for i, inst in enumerate(self.circuit.data):
            if len(inst.qubits) == 2:
                # Approximate depth by position in circuit
                two_qubit_depths.append(i)
        
        if len(two_qubit_depths) < 2:
            return False
        
        # Check if spacing is relatively uniform
        spacings = np.diff(two_qubit_depths)
        if len(spacings) > 0:
            mean_spacing = np.mean(spacings)
            std_spacing = np.std(spacings)
            # Regular structure has low variance in spacing
            return std_spacing < 0.5 * mean_spacing
        
        return False
    
    def _analyze_unitary_properties(self) -> Dict[str, Any]:
        """Analyze unitary matrix properties.
        
        Returns:
            Dict with unitary properties
        """
        features = {}
        
        if self.target_unitary is None:
            return features
        
        # Check if unitary is close to identity
        identity = np.eye(self.target_unitary.shape[0])
        identity_distance = np.linalg.norm(self.target_unitary - identity, 'fro')
        features['is_near_identity'] = identity_distance < 0.1
        
        # Check if unitary is diagonal
        off_diagonal = self.target_unitary - np.diag(np.diag(self.target_unitary))
        off_diagonal_norm = np.linalg.norm(off_diagonal, 'fro')
        features['is_diagonal'] = off_diagonal_norm < 1e-6
        
        # Estimate entanglement (using von Neumann entropy of reduced density matrix)
        # This is a simplified version - full calculation is expensive
        features['estimated_entanglement'] = self._estimate_entanglement()
        
        return features
    
    def _estimate_entanglement(self) -> float:
        """Estimate entanglement level in the unitary.
        
        Returns:
            Entanglement score (0-1, higher means more entangled)
        """
        if self.target_unitary is None or self.num_qubits < 2:
            return 0.0
        
        # Simple heuristic: measure how far the unitary is from being a tensor product
        # For a separable unitary, U = U1 ⊗ U2 ⊗ ... ⊗ Un
        # We check the Frobenius norm of the difference from the closest separable unitary
        
        # For efficiency, use a simple proxy: check diagonal dominance
        # Highly entangled unitaries tend to have more uniform magnitude distribution
        diag = np.abs(np.diag(self.target_unitary))
        off_diag = np.abs(self.target_unitary - np.diag(np.diag(self.target_unitary)))
        
        diag_sum = np.sum(diag)
        off_diag_sum = np.sum(off_diag)
        
        if diag_sum + off_diag_sum == 0:
            return 0.0
        
        # Entanglement score: ratio of off-diagonal to total
        entanglement = off_diag_sum / (diag_sum + off_diag_sum)
        
        return float(np.clip(entanglement, 0, 1))
    
    def _estimate_complexity(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """Estimate synthesis complexity and provide recommendations.
        
        Args:
            features: Previously extracted features
        
        Returns:
            Dict with complexity estimates and recommendations
        """
        complexity_features = {}
        
        # Estimate complexity (0-1 scale)
        complexity = 0.0
        
        # Factor 1: Number of qubits (exponential difficulty)
        qubit_complexity = min(self.num_qubits / 10.0, 1.0)
        complexity += 0.3 * qubit_complexity
        
        # Factor 2: Circuit depth (if available)
        if 'depth' in features:
            depth_complexity = min(features['depth'] / 50.0, 1.0)
            complexity += 0.2 * depth_complexity
        
        # Factor 3: Two-qubit gate count
        if 'two_qubit_gate_count' in features:
            gate_complexity = min(features['two_qubit_gate_count'] / 100.0, 1.0)
            complexity += 0.2 * gate_complexity
        
        # Factor 4: Connectivity degree
        if 'connectivity_degree' in features:
            max_connectivity = self.num_qubits * (self.num_qubits - 1) // 2
            conn_complexity = features['connectivity_degree'] / max_connectivity if max_connectivity > 0 else 0
            complexity += 0.15 * conn_complexity
        
        # Factor 5: Entanglement level
        if 'estimated_entanglement' in features:
            complexity += 0.15 * features['estimated_entanglement']
        
        complexity_features['estimated_complexity'] = float(np.clip(complexity, 0, 1))
        
        # Recommend ansatz depth based on complexity
        if 'depth' in features:
            # If circuit structure is known, use it as a guide
            recommended_depth = max(features['depth'], 2)
        else:
            # Otherwise, estimate based on qubit count and complexity
            base_depth = 2 * self.num_qubits
            recommended_depth = int(base_depth * (1 + complexity))
        
        complexity_features['recommended_depth'] = recommended_depth
        
        # Recommend whether to use CPFlow or simple layered
        # CPFlow is better for complex circuits where gate reduction is important
        use_cpflow = (
            self.num_qubits >= 3 and
            complexity > 0.5 and
            features.get('two_qubit_gate_count', 0) > 10
        )
        complexity_features['recommend_cpflow'] = use_cpflow
        
        return complexity_features
    
    def get_synthesis_hints(self) -> Dict[str, Any]:
        """Get synthesis hints for strategy selection.
        
        This is a convenience method that returns a subset of features
        most relevant for synthesis strategy selection.
        
        Returns:
            Dict with synthesis hints:
            - num_qubits: Number of qubits
            - recommended_depth: Suggested ansatz depth
            - recommend_cpflow: Whether to use CPFlow
            - estimated_complexity: Complexity score (0-1)
            - has_structure: Whether circuit has regular structure
        """
        features = self.analyze()
        
        hints = {
            'num_qubits': features['num_qubits'],
            'recommended_depth': features['recommended_depth'],
            'recommend_cpflow': features['recommend_cpflow'],
            'estimated_complexity': features['estimated_complexity'],
            'has_structure': features.get('has_structure', False),
        }
        
        return hints


__all__ = [
    "CircuitAnalyzer",
]


if __name__ == "__main__":
    print("[circuit_analyzer] self-test start")
    
    # Test 1: Analyze a simple circuit
    print("\n--- Test 1: Simple circuit ---")
    circuit1 = QuantumCircuit(2)
    circuit1.h(0)
    circuit1.cx(0, 1)
    
    analyzer1 = CircuitAnalyzer(circuit1)
    features1 = analyzer1.analyze()
    
    print(f"Num qubits: {features1['num_qubits']}")
    print(f"Depth: {features1['depth']}")
    print(f"Gate count: {features1['gate_count']}")
    print(f"Two-qubit gates: {features1['two_qubit_gate_count']}")
    print(f"Connectivity: {features1['connectivity']}")
    print(f"Complexity: {features1['estimated_complexity']:.3f}")
    print(f"Recommended depth: {features1['recommended_depth']}")
    print(f"Recommend CPFlow: {features1['recommend_cpflow']}")
    
    # Test 2: Analyze a layered circuit
    print("\n--- Test 2: Layered circuit ---")
    circuit2 = QuantumCircuit(3)
    for _ in range(3):
        for i in range(3):
            circuit2.rx(0.1, i)
        circuit2.cz(0, 1)
        circuit2.cz(1, 2)
        circuit2.cz(2, 0)
    
    analyzer2 = CircuitAnalyzer(circuit2)
    features2 = analyzer2.analyze()
    
    print(f"Num qubits: {features2['num_qubits']}")
    print(f"Depth: {features2['depth']}")
    print(f"Gate count: {features2['gate_count']}")
    print(f"Two-qubit gates: {features2['two_qubit_gate_count']}")
    print(f"Has structure: {features2['has_structure']}")
    print(f"Complexity: {features2['estimated_complexity']:.3f}")
    print(f"Recommend CPFlow: {features2['recommend_cpflow']}")
    
    # Test 3: Analyze from unitary only
    print("\n--- Test 3: Unitary-only analysis ---")
    unitary3 = Operator(circuit2.reverse_bits()).data
    analyzer3 = CircuitAnalyzer(target_unitary=unitary3)
    features3 = analyzer3.analyze()
    
    print(f"Num qubits: {features3['num_qubits']}")
    print(f"Estimated entanglement: {features3['estimated_entanglement']:.3f}")
    print(f"Complexity: {features3['estimated_complexity']:.3f}")
    print(f"Recommended depth: {features3['recommended_depth']}")
    
    # Test 4: Get synthesis hints
    print("\n--- Test 4: Synthesis hints ---")
    hints = analyzer2.get_synthesis_hints()
    print("Synthesis hints:")
    for key, value in hints.items():
        print(f"  {key}: {value}")
    
    print("\n✅ [circuit_analyzer] self-test done")

