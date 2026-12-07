"""Strategy and configuration layer for quantum circuit synthesis.

This module provides high-level synthesis strategies, factory functions,
and configuration management for coordinating ansatz and optimizers.

Main Components:
- SynthesisStrategy: Abstract base for synthesis strategies
- AutoStrategy: Intelligent automatic model selection (recommended)
- CPFlowStrategy: Multi-stage CPFlow synthesis
- LayeredAnsatzStrategy: Standard layered ansatz synthesis
- CircuitAnalyzer: Circuit feature extraction
- ModelSelector: Model selection logic
- Factory functions: create_ansatz, create_optimizer, create_strategy

Example Usage:
    >>> from unitary_synthesis.strategy import AutoStrategy
    >>> 
    >>> # Fully automatic synthesis
    >>> strategy = AutoStrategy()
    >>> result = strategy.synthesize(target_circuit)
    >>> 
    >>> # With user hints
    >>> hints = {'prefer_gate_reduction': True, 'depth': 15}
    >>> strategy = AutoStrategy(user_hints=hints)
    >>> result = strategy.synthesize(target_circuit)
"""

from .synthesis_strategy import (
    SynthesisStrategy,
    LayeredAnsatzStrategy,
    CPFlowStrategy,
    AutoStrategy,
    QASMBasedStrategy,
)

from .circuit_analyzer import CircuitAnalyzer
from .model_selector import ModelSelector

from .factory import (
    create_optimizer,
)

__all__ = [
    # Base classes
    "SynthesisStrategy",
    
    # Strategies
    "AutoStrategy",
    "CPFlowStrategy",
    "LayeredAnsatzStrategy",
    "QASMBasedStrategy",
    
    # Analysis and selection
    "CircuitAnalyzer",
    "ModelSelector",
    
    # Factory functions
    "create_optimizer",
]

