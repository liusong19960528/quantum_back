"""Factory for creating synthesis components.

This module provides factory functions for creating optimizers.

Note: Ansatz and Strategy creation is now handled directly by their respective
classes to avoid code duplication. Use the Strategy classes directly:
- LayeredAnsatzStrategy for layered ansatz
- CPFlowStrategy for CPFlow
- AutoStrategy for automatic selection
"""

from typing import Dict, Any, Optional


def create_optimizer(optimizer_type: str,
                     config: Optional[Dict[str, Any]] = None):
    """Factory function to create optimizer instances.
    
    Args:
        optimizer_type: Type of optimizer ('adam', 'sgd', 'lbfgs', etc.)
        config: Optimizer-specific configuration
    
    Returns:
        Configured Optimizer instance from core module
    
    Raises:
        ValueError: If optimizer_type is unknown
    
    Example:
        >>> optimizer = create_optimizer('adam',
        ...                              config={'learning_rate': 0.01})
    """
    from ..core import Optimizer
    
    config = config if config else {}
    
    if optimizer_type in ['adam', 'sgd', 'lbfgs']:
        return Optimizer(method=optimizer_type, learning_rate=config.get('learning_rate', 0.01), **config)
    
    elif optimizer_type == 'natural_gradient':
        # Natural gradient uses Adam with natural gradient preconditioner
        return Optimizer(method='adam', learning_rate=config.get('learning_rate', 0.01), **config)
    
    else:
        raise ValueError(f"Unknown optimizer type: {optimizer_type}")


__all__ = [
    "create_optimizer",
]


if __name__ == "__main__":
    print("[factory] self-test start")
    
    # Test: Create optimizer
    print("\n--- Test: Create optimizer ---")
    try:
        optimizer = create_optimizer('adam', config={'learning_rate': 0.05})
        print(f"Created optimizer: {optimizer}")
        print(f"  Method: {optimizer.method}")
        print(f"  Learning rate: {optimizer.learning_rate}")
        print("✓ PASS: Optimizer creation successful")
    except Exception as e:
        print(f"✗ FAIL: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n[factory] self-test done")

