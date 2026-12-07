import os
import sys

# 确保包内的子模块（app、logicData 等）可被绝对导入
_pkg_dir = os.path.dirname(__file__)
if _pkg_dir not in sys.path:
    sys.path.insert(0, _pkg_dir)

# 导出 QuantumML（指向 main.py 模块）
from . import main as QuantumML

__all__ = ["QuantumML"]