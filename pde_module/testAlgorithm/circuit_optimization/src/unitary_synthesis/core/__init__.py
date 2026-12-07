"""Core training and scheduling modules.

This module provides algorithm-agnostic training infrastructure:
- TrainManager: Multi-start parallel training and main training loop
- Optimizer: Universal continuous optimizer wrapper (Adam/LBFGS/Flow)
- Logger: Logging and monitoring
- Saver: Experiment data saving and checkpoint management
- Preconditioners: Gradient preconditioning (Hessian, Natural Gradient, etc.)
- AutoDiff: Automatic differentiation backend abstraction (TODO)
- Utils: Common utilities (timer, scheduler, metrics) (TODO)
"""

from .trainer import TrainManager
from .optimizer import Optimizer
from .logger import Logger
from .saver import Saver
from .preconditioners import (
    identity_preconditioner,
    hessian_preconditioner,
    sparse_hessian_preconditioner,
    natural_gradient_preconditioner,
)

# TODO: Import when implemented
# from .autodiff import AutoDiff

__all__ = [
    "TrainManager",
    "Optimizer",
    "Logger",
    "Saver",
    "identity_preconditioner",
    "hessian_preconditioner",
    "sparse_hessian_preconditioner",
    "natural_gradient_preconditioner",
    # "AutoDiff",
]

