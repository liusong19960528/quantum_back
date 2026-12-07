"""Main entry point for unitary synthesis.

This module provides the unified interface for all synthesis algorithms.
It acts as a factory and dispatcher for different synthesis models.

Example:
    >>> from unitary_synthesis import synthesize
    >>> 
    >>> result = synthesize(
    ...     target_circuit=qc,
    ...     method='cpflow',
    ...     config={'depth': 20, 'learning_rate': 0.01}
    ... )
    >>> 
    >>> print(result.qasm())
"""

from typing import Dict, Any, Optional, Union
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator
import numpy as np

from .models.base_model import BaseSynthesisModel
from .core.trainer import TrainManager
from ..utils.backend import global_device


class SynthesisResult:
    """Result of synthesis process.
    
    Attributes:
        circuit: Synthesized QuantumCircuit
        loss_history: Training loss history
        final_loss: Final loss value
        metadata: Additional information
    """
    
    def __init__(self, 
                 circuit: QuantumCircuit,
                 loss_history: list,
                 final_loss: float,
                 metadata: Dict[str, Any]):
        self.circuit = circuit
        self.loss_history = loss_history
        self.final_loss = final_loss
        self.metadata = metadata
    
    def qasm(self, include_measurements: bool = False) -> str:
        """Get QASM representation (OpenQASM 2.0 format).
        
        Args:
            include_measurements: If True, add measurements on all qubits (default: False)
        
        Returns:
            QASM string
        """
        from qiskit import qasm2
        circuit = self.circuit
        if include_measurements:
            circuit = circuit.copy()
            circuit.measure_all()
        return qasm2.dumps(circuit)
    
    def save_qasm(self, filepath: str, include_measurements: bool = False) -> None:
        """Save circuit as QASM file.
        
        Args:
            filepath: Output file path
            include_measurements: If True, add measurements on all qubits (default: False)
        """
        with open(filepath, 'w') as f:
            f.write(self.qasm(include_measurements=include_measurements))
    
    def __repr__(self) -> str:
        return (f"SynthesisResult(final_loss={self.final_loss:.2e}, "
                f"num_gates={len(self.circuit.data)}, "
                f"method={self.metadata.get('method', 'unknown')})")


def synthesize(target_circuit: QuantumCircuit,
               method: str = 'auto',
               config: Optional[Dict[str, Any]] = None,
               **kwargs) -> SynthesisResult:
    """Main synthesis function - unified interface for all methods.
    
    This is the primary entry point for quantum circuit synthesis.
    It automatically selects and configures the appropriate synthesis
    algorithm based on the method parameter.
    
    Args:
        target_circuit: Target quantum circuit to synthesize
        method: Synthesis method to use (default: 'auto')
            - 'auto': Automatic model selection (recommended)
            - 'layered': Standard layered ansatz with gradient descent
            - 'cpflow': Continuous-parameter flow based synthesis
            - 'qasm_based': QASM-based parameterization
        config: Method-specific configuration dictionary
            For 'auto': user hints for model selection
            For 'layered': ansatz and optimizer configuration
            For 'cpflow': model and training configuration
        **kwargs: Additional arguments passed to the synthesis model
    
    Returns:
        SynthesisResult object containing the synthesized circuit and metadata
    
    Example:
        >>> # Automatic synthesis (recommended)
        >>> result = synthesize(target_circuit, method='auto')
        >>> 
        >>> # Automatic with hints
        >>> result = synthesize(target_circuit, method='auto',
        ...                     config={'prefer_gate_reduction': True, 'depth': 15})
        >>> 
        >>> # Manual layered synthesis
        >>> result = synthesize(target_circuit, method='layered',
        ...                     config={'depth': 2, 'topology': 'ring'})
        >>> 
        >>> # CPFlow synthesis
        >>> result = synthesize(target_circuit, method='cpflow',
        ...                     config={'depth': 20})
        >>> 
        >>> # Save result
        >>> result.save_qasm('output.qasm')
    """
    # Load default config
    config = config if config else {}
    
    # For 'auto' method, use the strategy layer
    if method == 'auto':
        from .strategy import AutoStrategy
        
        strategy = AutoStrategy(user_hints=config)
        result = strategy.synthesize(target_circuit, **kwargs)
        
        # Convert to SynthesisResult
        return SynthesisResult(
            circuit=result['synthesized_circuit'],
            loss_history=result.get('loss_history', []),
            final_loss=result['final_loss'],
            metadata={
                'method': 'auto',
                'selected_model': result['metadata'].get('auto_selected_model', 'unknown'),
                **result['metadata']
            }
        )
    
    # For manual methods, use the strategy layer for better handling
    # This ensures consistent behavior and proper multi-stage support (e.g., CPFlow)
    
    if method == 'cpflow':
        # CPFlow requires multi-stage training, use strategy
        from .strategy import CPFlowStrategy
        
        strategy = CPFlowStrategy(
            model_config=config,
            training_config=config
        )
        result = strategy.synthesize(target_circuit, **kwargs)
        
        # Convert to SynthesisResult
        return SynthesisResult(
            circuit=result['synthesized_circuit'],
            loss_history=result.get('loss_history', []),
            final_loss=result['final_loss'],
            metadata={
                'method': 'cpflow',
                **result['metadata']
            }
        )
    
    elif method == 'layered':
        # Layered synthesis can use strategy or direct model
        from .strategy import LayeredAnsatzStrategy
        
        ansatz_config = {
            'topology': config.get('topology', 'ring'),
            'depth': config.get('depth', 2),
            'entangling_gate': config.get('gate_type', 'cz'),
            'rotation_gates': config.get('rotation_gates', 'xyz'),
        }
        
        optimizer_config = {
            'method': config.get('method', 'adam'),
            'learning_rate': config.get('learning_rate', 0.01),
            'max_iterations': config.get('max_iterations', 1000),
            'target_loss': config.get('target_loss', 1e-6),
            'verbose': config.get('verbose', True),
            **kwargs
        }
        
        strategy = LayeredAnsatzStrategy(ansatz_config, optimizer_config)
        result = strategy.synthesize(target_circuit, **kwargs)
        
        # Convert to SynthesisResult
        return SynthesisResult(
            circuit=result['synthesized_circuit'],
            loss_history=result.get('loss_history', []),
            final_loss=result['final_loss'],
            metadata={
                'method': 'layered',
                **result['metadata']
            }
        )
    
    elif method == 'qasm_based':
        # QASM-based synthesis
        from .strategy import QASMBasedStrategy
        
        qasm_file = config.get('qasm_file')
        if not qasm_file:
            raise ValueError("qasm_file must be specified for qasm_based method")
        
        strategy = QASMBasedStrategy(qasm_file, config)
        result = strategy.synthesize(target_circuit, **kwargs)
        
        # Convert to SynthesisResult
        return SynthesisResult(
            circuit=result['synthesized_circuit'],
            loss_history=result.get('loss_history', []),
            final_loss=result['final_loss'],
            metadata={
                'method': 'qasm_based',
                **result['metadata']
            }
        )
    
    else:
        raise ValueError(f"Unknown synthesis method: {method}. "
                        f"Choose from: 'auto', 'layered', 'cpflow', 'qasm_based'")


__all__ = [
    "synthesize",
    "SynthesisResult",
]


if __name__ == "__main__":
    print("[synthesizer] self-test start")
    
    # Create a simple test circuit
    from qiskit import QuantumCircuit
    
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)
    
    print(f"\nTarget circuit:")
    print(qc)
    
    # Test layered synthesis
    print(f"\n--- Test: Layered synthesis ---")
    try:
        result = synthesize(
            target_circuit=qc,
            method='layered',
            config={
                'depth': 1,
                'topology': 'ring',
                'max_iterations': 50,
                'verbose': True
            }
        )
        
        print(f"\nResult: {result}")
        print(f"Final loss: {result.final_loss:.2e}")
        print(f"Synthesized circuit gates: {len(result.circuit.data)}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n[synthesizer] self-test done")

