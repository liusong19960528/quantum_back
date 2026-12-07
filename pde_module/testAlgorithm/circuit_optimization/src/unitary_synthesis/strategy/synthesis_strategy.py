"""Synthesis strategy interface and implementations.

This module defines the high-level synthesis strategies that coordinate
ansatz, optimizers, and other components to synthesize quantum circuits.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from qiskit import QuantumCircuit
import numpy as np

from ..ansatz.base_ansatz import BaseAnsatz


class SynthesisStrategy(ABC):
    """Abstract base class for synthesis strategies.
    
    A synthesis strategy coordinates the complete workflow:
    1. Ansatz selection/creation
    2. Optimizer selection/configuration
    3. Synthesis execution
    4. Result post-processing
    
    Attributes:
        config (Dict): Strategy configuration
    
    Example:
        >>> class MyStrategy(SynthesisStrategy):
        ...     def synthesize(self, target_circuit, **kwargs):
        ...         # Implement synthesis logic
        ...         pass
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize the synthesis strategy.
        
        Args:
            config: Strategy configuration dictionary
        """
        self.config = config if config else {}
    
    @abstractmethod
    def synthesize(self, 
                   target_circuit: QuantumCircuit,
                   **kwargs) -> Dict[str, Any]:
        """Execute the synthesis strategy.
        
        Args:
            target_circuit: Target quantum circuit to synthesize
            **kwargs: Additional strategy-specific arguments
        
        Returns:
            Dictionary with synthesis results:
            - 'synthesized_circuit': Synthesized QuantumCircuit
            - 'qasm': QASM format string
            - 'final_loss': Final optimization loss
            - 'metadata': Additional metadata
        
        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement the synthesize() method")
    
    def __repr__(self) -> str:
        """String representation of the strategy."""
        return f"{self.__class__.__name__}(config={self.config})"


class LayeredAnsatzStrategy(SynthesisStrategy):
    """Synthesis strategy using layered ansatz with gradient-based optimization.
    
    This is the most common synthesis strategy:
    1. Create a layered ansatz (ring/chain/connected topology)
    2. Use gradient-based optimizer (Adam/SGD/L-BFGS)
    3. Optimize to minimize distance to target unitary
    
    Args:
        ansatz_config: Configuration for ansatz creation
        optimizer_config: Configuration for optimizer
    
    Example:
        >>> strategy = LayeredAnsatzStrategy(
        ...     ansatz_config={'topology': 'ring', 'depth': 2},
        ...     optimizer_config={'method': 'adam', 'learning_rate': 0.01}
        ... )
        >>> result = strategy.synthesize(target_circuit)
    """
    
    def __init__(self, 
                 ansatz_config: Optional[Dict[str, Any]] = None,
                 optimizer_config: Optional[Dict[str, Any]] = None):
        """Initialize the layered ansatz strategy.
        
        Args:
            ansatz_config: Ansatz configuration
            optimizer_config: Optimizer configuration
        """
        super().__init__()
        
        self.ansatz_config = {
            'topology': 'ring',
            'depth': 2,
            'entangling_gate': 'cz',
            'rotation_gates': 'xyz',
            **(ansatz_config if ansatz_config else {})
        }
        
        self.optimizer_config = {
            'method': 'adam',
            'learning_rate': 0.01,
            'max_iterations': 1000,
            'target_loss': 1e-6,
            'verbose': True,
            **(optimizer_config if optimizer_config else {})
        }
    
    def synthesize(self, 
                   target_circuit: QuantumCircuit,
                   **kwargs) -> Dict[str, Any]:
        """Execute layered ansatz synthesis.
        
        Args:
            target_circuit: Target quantum circuit
            **kwargs: Additional arguments
        
        Returns:
            Synthesis results dictionary
        """
        from qiskit.quantum_info import Operator
        from ..ansatz import Ansatz, ring_layer, chain_layer, connected_layer
        from ...utils.distance import cost_HST
        from ...utils.matrix import _asarray
        
        # Get target unitary and convert to backend-specific array
        target_unitary = Operator(target_circuit.reverse_bits()).data
        target_unitary = _asarray(target_unitary)  # Convert to backend tensor
        num_qubits = target_circuit.num_qubits
        
        # Create ansatz
        topology = self.ansatz_config['topology']
        if topology == 'ring':
            layer = ring_layer(num_qubits)
        elif topology == 'chain':
            layer = chain_layer(num_qubits)
        elif topology == 'connected':
            layer = connected_layer(num_qubits)
        else:
            raise ValueError(f"Unknown topology: {topology}")
        
        placements = {
            'layers': [layer, self.ansatz_config['depth']],
            'free': []
        }
        
        ansatz = Ansatz(
            num_qubits=num_qubits,
            entangling_gate_name=self.ansatz_config['entangling_gate'],
            placements=placements,
            rotation_gates=self.ansatz_config['rotation_gates']
        )
        
        # Create model and trainer
        from ..models.layered_model import LayeredModel
        from ..core.trainer import TrainManager
        
        # Create layered model
        model = LayeredModel(num_qubits, {
            'depth': self.ansatz_config['depth'],
            'topology': self.ansatz_config['topology'],
            'gate_type': self.ansatz_config['entangling_gate'],
            'rotation_gates': self.ansatz_config['rotation_gates']
        })
        
        # Create trainer (expects model, target_unitary, config)
        trainer = TrainManager(model, target_unitary, self.optimizer_config)
        
        # Run optimization
        opt_result = trainer.train()
        
        # Generate output
        synthesized_circuit = model.to_circuit(opt_result['final_params'])
        
        # Convert params to numpy for QASM generation
        if hasattr(opt_result['final_params'], 'detach'):
            params_np = opt_result['final_params'].detach().cpu().numpy()
        elif hasattr(opt_result['final_params'], '__array__'):
            import numpy as np
            params_np = np.array(opt_result['final_params'])
        else:
            params_np = opt_result['final_params']
        
        qasm_output = model.ansatz.qasm(params_np)
        
        return {
            'synthesized_circuit': synthesized_circuit,
            'qasm': qasm_output,
            'final_loss': opt_result['final_loss'],
            'final_params': opt_result['final_params'],
            'loss_history': opt_result.get('loss_history', []),
            'iterations': opt_result.get('iterations', 0),
            'converged': opt_result.get('converged', False),
            'metadata': {
                'ansatz_type': 'layered',
                'topology': topology,
                'depth': self.ansatz_config['depth'],
                'num_parameters': ansatz.num_parameters,
                'optimizer': self.optimizer_config['method']
            }
        }


class CPFlowStrategy(SynthesisStrategy):
    """Synthesis strategy using CPFlow multi-stage optimization.
    
    This strategy implements the complete CPFlow workflow:
    1. Stage 1: Optimize with CP gates + penalty (relaxed)
    2. Stage 2: Project CP → CZ/Identity
    3. Stage 3: Re-optimize single-qubit gates (fixed CZ structure)
    
    CPFlow is particularly effective for:
    - Circuits where gate count reduction is important
    - Complex circuits with many two-qubit gates
    - Circuits with 3+ qubits
    
    Args:
        model_config: Configuration for CPFlowModel
        training_config: Configuration for training (optional, uses model recommendations)
    
    Example:
        >>> strategy = CPFlowStrategy(
        ...     model_config={'depth': 15, 'topology': 'ring'},
        ...     training_config={'num_restarts': 50}
        ... )
        >>> result = strategy.synthesize(target_circuit)
    """
    
    def __init__(self,
                 model_config: Optional[Dict[str, Any]] = None,
                 training_config: Optional[Dict[str, Any]] = None):
        """Initialize CPFlow strategy.
        
        Args:
            model_config: Model configuration
            training_config: Training configuration (overrides model recommendations)
        """
        super().__init__()
        self.model_config = model_config if model_config else {}
        self.training_config = training_config if training_config else {}
    
    def synthesize(self,
                   target_circuit: QuantumCircuit,
                   **kwargs) -> Dict[str, Any]:
        """Execute CPFlow synthesis.
        
        Args:
            target_circuit: Target quantum circuit
            **kwargs: Additional arguments
        
        Returns:
            Synthesis results dictionary
        """
        from qiskit.quantum_info import Operator
        from ..models.cpflow import CPFlowModel
        from ..core import TrainManager
        from ...utils.backend import global_device
        
        xp = global_device.lib
        
        # Get target unitary
        target_unitary = Operator(target_circuit.reverse_bits()).data
        num_qubits = target_circuit.num_qubits
        
        # Convert to backend-specific array
        from ...utils.matrix import _asarray
        target_unitary = _asarray(target_unitary)
        
        # Create CPFlow model
        self.model_config['num_qubits'] = num_qubits
        model = CPFlowModel(num_qubits, self.model_config)
        
        # Stage 1: CP optimization with penalty
        print("\n=== Stage 1: CP Optimization ===")
        stage1_config = model.get_recommended_training_config(stage=1, user_hints=self.training_config)
        
        trainer1 = TrainManager(model, stage1_config)
        stage1_result = trainer1.train(
            target_unitary=target_unitary,
            loss_fn=lambda params: model.loss(params, target_unitary)
        )
        
        best_params = stage1_result['best_params']
        stage1_loss = float(stage1_result['best_loss'])
        
        print(f"Stage 1 complete: loss = {stage1_loss:.2e}")
        
        # Stage 2: Projection
        print("\n=== Stage 2: CP Projection ===")
        free_params, proj_info = model.project_cp_gates(best_params)
        
        print(f"Projection complete:")
        print(f"  Params: {proj_info['num_params_before']} → {proj_info['num_params_after']}")
        print(f"  CZ gates: {proj_info['num_cz']}")
        
        # Stage 3: Re-optimization with fixed CZ
        print("\n=== Stage 3: Re-optimization ===")
        stage3_config = model.get_recommended_training_config(stage=3, user_hints=self.training_config)
        
        # Create a wrapper for the fixed-CZ loss
        def loss_fn_stage3(free_params):
            return model.loss_fixed_cz(free_params, target_unitary)
        
        # Use the same trainer but with new config
        trainer3 = TrainManager(model, stage3_config)
        stage3_result = trainer3.train(
            target_unitary=target_unitary,
            loss_fn=loss_fn_stage3,
            initial_params=free_params
        )
        
        final_free_params = stage3_result['best_params']
        final_loss = float(stage3_result['best_loss'])
        
        print(f"Stage 3 complete: loss = {final_loss:.2e}")
        
        # Reconstruct full parameters
        final_params = model.reconstruct_full_params(final_free_params)
        
        # Generate output circuit
        synthesized_circuit = model.to_circuit(final_params)
        qasm_output = model.ansatz.qasm(final_params if isinstance(final_params, np.ndarray) 
                                       else final_params.detach().cpu().numpy() if hasattr(final_params, 'detach')
                                       else np.array(final_params))
        
        return {
            'synthesized_circuit': synthesized_circuit,
            'qasm': qasm_output,
            'final_loss': final_loss,
            'final_params': final_params,
            'stage1_loss': stage1_loss,
            'num_cz_gates': proj_info['num_cz'],
            'projection_info': proj_info,
            'metadata': {
                'ansatz_type': 'cpflow',
                'topology': self.model_config.get('topology', 'ring'),
                'depth': self.model_config.get('depth', 20),
                'num_parameters': model.num_params,
                'num_free_parameters': proj_info['num_params_after'],
                'stage1_iterations': stage1_result.get('iterations', 0),
                'stage3_iterations': stage3_result.get('iterations', 0),
            }
        }


class AutoStrategy(SynthesisStrategy):
    """Automatic synthesis strategy with intelligent model selection.
    
    This strategy automatically:
    1. Analyzes the target circuit
    2. Selects the best model (CPFlow or Layered)
    3. Configures model and training parameters
    4. Executes synthesis
    
    This is the recommended strategy for most use cases.
    
    Args:
        user_hints: Optional user hints to guide selection
            - model: Force specific model ('cpflow', 'layered')
            - depth: Override recommended depth
            - topology: Override topology selection
            - prefer_gate_reduction: Prefer models that reduce gate count
            - learning_rate: Override learning rate
            - max_iterations: Override max iterations
            - num_restarts: Override number of restarts
    
    Example:
        >>> # Fully automatic
        >>> strategy = AutoStrategy()
        >>> result = strategy.synthesize(target_circuit)
        >>> 
        >>> # With hints
        >>> hints = {'prefer_gate_reduction': True, 'depth': 15}
        >>> strategy = AutoStrategy(user_hints=hints)
        >>> result = strategy.synthesize(target_circuit)
    """
    
    def __init__(self, user_hints: Optional[Dict[str, Any]] = None):
        """Initialize auto strategy.
        
        Args:
            user_hints: User-provided hints for model selection and configuration
        """
        super().__init__()
        self.user_hints = user_hints if user_hints else {}
    
    def synthesize(self,
                   target_circuit: QuantumCircuit,
                   **kwargs) -> Dict[str, Any]:
        """Execute automatic synthesis with intelligent model selection.
        
        Args:
            target_circuit: Target quantum circuit
            **kwargs: Additional arguments
        
        Returns:
            Synthesis results dictionary
        """
        from .model_selector import ModelSelector
        
        # Select model and configuration
        selector = ModelSelector()
        model_type, model_config = selector.select_model(
            circuit=target_circuit,
            user_hints=self.user_hints
        )
        
        print(f"\n[AutoStrategy] Selected model: {model_type}")
        print(f"[AutoStrategy] Model config: {model_config}")
        
        # Execute synthesis using the selected model's strategy
        if model_type == 'cpflow':
            strategy = CPFlowStrategy(
                model_config=model_config,
                training_config=self.user_hints
            )
        elif model_type == 'layered':
            # Convert model_config to ansatz_config format
            ansatz_config = {
                'topology': model_config.get('topology', 'ring'),
                'depth': model_config.get('depth', 2),
                'entangling_gate': model_config.get('gate_type', 'cz'),
                'rotation_gates': model_config.get('rotation_gates', 'xyz'),
            }
            strategy = LayeredAnsatzStrategy(
                ansatz_config=ansatz_config,
                optimizer_config=self.user_hints
            )
        else:
            raise ValueError(f"Unknown model type: {model_type}")
        
        # Run synthesis
        result = strategy.synthesize(target_circuit, **kwargs)
        
        # Add model selection info to metadata
        result['metadata']['auto_selected_model'] = model_type
        result['metadata']['model_config'] = model_config
        
        return result


class QASMBasedStrategy(SynthesisStrategy):
    """Synthesis strategy using QASM-based ansatz.
    
    This strategy:
    1. Parses an existing QASM circuit
    2. Parameterizes it (single-qubit gates or CZ→CP)
    3. Optimizes parameters to match target
    
    Useful for refining existing circuits or transfer learning.
    """
    
    def __init__(self, 
                 qasm_file: str,
                 optimizer_config: Optional[Dict[str, Any]] = None):
        """Initialize QASM-based strategy.
        
        Args:
            qasm_file: Path to QASM file
            optimizer_config: Optimizer configuration
        """
        super().__init__()
        self.qasm_file = qasm_file
        self.optimizer_config = optimizer_config if optimizer_config else {}
    
    def synthesize(self, 
                   target_circuit: QuantumCircuit,
                   **kwargs) -> Dict[str, Any]:
        """Execute QASM-based synthesis."""
        # TODO: Implement QASM-based synthesis
        raise NotImplementedError("QASM-based strategy not yet implemented")


__all__ = [
    "SynthesisStrategy",
    "LayeredAnsatzStrategy",
    "CPFlowStrategy",
    "AutoStrategy",
    "QASMBasedStrategy",
]


if __name__ == "__main__":
    print("[synthesis_strategy] self-test start")
    
    # Test LayeredAnsatzStrategy
    print("\n--- Test: LayeredAnsatzStrategy ---")
    from qiskit import QuantumCircuit
    import numpy as np
    
    # Create a simple target circuit
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)
    
    # Create strategy
    strategy = LayeredAnsatzStrategy(
        ansatz_config={'topology': 'ring', 'depth': 1},
        optimizer_config={'method': 'adam', 'learning_rate': 0.1, 
                         'max_iterations': 50, 'verbose': True}
    )
    
    print(f"Strategy: {strategy}")
    print(f"Ansatz config: {strategy.ansatz_config}")
    print(f"Optimizer config: {strategy.optimizer_config}")
    
    # Run synthesis
    print("\nRunning synthesis...")
    result = strategy.synthesize(qc)
    
    print(f"\nSynthesis result:")
    print(f"  Final loss: {result['final_loss']:.2e}")
    print(f"  Iterations: {result['iterations']}")
    print(f"  Converged: {result['converged']}")
    print(f"  Num parameters: {result['metadata']['num_parameters']}")
    
    print("\n[synthesis_strategy] self-test done")

