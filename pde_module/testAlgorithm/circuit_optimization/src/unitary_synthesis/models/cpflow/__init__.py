"""CPFlow synthesis model.

Continuous-Parameter Flow based quantum circuit synthesis.

CPFlow uses a multi-stage approach:
1. Optimize with CP gates (parameterized CZ) + penalty
2. Project CP gates to CZ/Identity
3. Re-optimize single-qubit gates with fixed CZ structure

This allows finding circuits with fewer gates through continuous relaxation.

References:
    - CPFlow paper: [Add reference]
"""

from .model import CPFlowModel
from .penalty import cp_penalty_linear, cp_penalty_L1
from .cp_utils import (
    project_cp_angle,
    count_cz,
    extract_free_angles
)

__all__ = [
    "CPFlowModel",
    "cp_penalty_linear",
    "cp_penalty_L1",
    "project_cp_angle",
    "count_cz",
    "extract_free_angles",
]

