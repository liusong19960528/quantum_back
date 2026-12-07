import numpy as np
import scipy.sparse as sp
from testAlgorithm.newModule.base import DifferentialOperator
from testAlgorithm.src.transfer_sequence import GateSequence
from testAlgorithm.newModule.library import *


# ============================================================
# ⚙️ Classical Operator
# ============================================================

class ClassicalOperator(DifferentialOperator):
    """经典算子：使用矩阵表示，支持线性代数运算"""
    def __init__(self, matrix=0):
        self.matrix = matrix

    def __add__(self, other):
        assert isinstance(other, ClassicalOperator)
        A = self.matrix + other.matrix
        return ClassicalOperator(A)

    def __sub__(self, other):
        assert isinstance(other, ClassicalOperator)
        return self + (-1) * other

    def __mul__(self, other):
        if isinstance(other, ClassicalOperator):
            A = self.matrix @ other.matrix
            return ClassicalOperator(A)
        elif isinstance(other, (np.ndarray, sp.csc_matrix)):
            A = self.matrix @ other
            return ClassicalOperator(A)
        elif np.isscalar(other):
            return ClassicalOperator(self.matrix * other)
        else:
            raise TypeError(f"Unsupported multiplication with {type(other)}")

    def __rmul__(self, other):
        if isinstance(other, ClassicalOperator):
            A = other.matrix @ self.matrix
            return ClassicalOperator(A)
        elif isinstance(other, (np.ndarray, sp.csc_matrix)):
            A = other @ self.matrix
            return ClassicalOperator(A)
        elif np.isscalar(other):
            return ClassicalOperator(self.matrix * other)
        else:
            raise TypeError(f"Unsupported multiplication with {type(other)}")

    def data(self):
        """返回算子矩阵"""
        A1 = (self.matrix + self.matrix.T) / 2
        A2 = (self.matrix - self.matrix.T) / 2j
        return A1, A2
    
    def get_matrix(self):
        """返回算子矩阵"""
        return self.matrix

    def __repr__(self):
        return f"<ClassicalOperator matrix shape={self.matrix.shape}>"

# ============================================================
# ⚛️ Trotter Operator
# ============================================================

class TrotterOperator(DifferentialOperator):
    """
    量子算子（Trotter分解）
    内部结构：QuantumCircuit + Hamiltonian 参数
    """
    def __init__(self, H1_list: list=[], H2_list: list=[], theta_list: list=[], target_list: list=[]):
        self.H1_list = H1_list
        self.H2_list = H2_list
        self.theta_list = theta_list
        self.target_list = target_list

    def __add__(self, other):
        """加法对应 Trotter 分解的合并（串联）"""
        assert isinstance(other, TrotterOperator)
        new_H1_list = self.H1_list + other.H1_list
        new_H2_list = self.H2_list + other.H2_list
        new_theta_list = self.theta_list + other.theta_list
        new_target_list = self.target_list + other.target_list
        return TrotterOperator(new_H1_list, new_H2_list, new_theta_list, new_target_list)
    
    def __sub__(self, other):
        """减法对应 Trotter 分解的合并（串联）"""
        assert isinstance(other, TrotterOperator)
        return self + other.dagger()
        
    def __mul__(self, other):
        """乘法：对应参数缩放（时间步长度）"""
        if np.isscalar(other):
            new_theta_list = [theta * other for theta in self.theta_list]
            return TrotterOperator(self.H1_list, self.H2_list, new_theta_list, self.target_list)
        else:
            raise TypeError("TrotterOperator multiplication only supports scalar scaling")

    def __rmul__(self, other):
        """乘法：对应参数缩放（时间步长度）"""
        if np.isscalar(other):
            new_theta_list = [theta * other for theta in self.theta_list]
            return TrotterOperator(self.H1_list, self.H2_list, new_theta_list, self.target_list)
        else:
            raise TypeError("TrotterOperator multiplication only supports scalar scaling")

    def dagger(self):
        """返回反线路（Hermitian conjugate）"""
        new_H1_list = self.H1_list[::-1]
        new_H2_list = self.H2_list[::-1]
        new_theta_list = [-theta for theta in self.theta_list[::-1]]
        return TrotterOperator(new_H1_list, new_H2_list, new_theta_list, self.target_list)
    
    def data(self):
        """返回量子线路"""
        def get_circuit(param, circuit_list, theta_list, target_list, style=None):
            if style == 'qiskit':
                from qiskit import QuantumCircuit
                n = max(max(target) for target in target_list) + 1
                gs = QuantumCircuit(n)
            else:
                gs = GateSequence()

            for circ, theta, target in zip(circuit_list, theta_list, target_list):
                if circ is None:
                    continue
                gs.append(circ(param * theta, style), target)
            return gs
        H1_circuit = lambda param, style=None: get_circuit(param, self.H1_list, self.theta_list, self.target_list, style)
        H2_circuit = lambda param, style=None: get_circuit(param, self.H2_list, self.theta_list, self.target_list, style)
        return H1_circuit, H2_circuit

    def __repr__(self):
        return f"<TrotterOperator number of differential operators={len(self.H1_list)} >"



# # ============================================================
# # 🧩 Block Operator (LCU representation)
# # ============================================================

# class BlockOperator(BaseOperator):
#     """
#     Block Encoding 算子：由多个权重与子算子组成
#     使用 LCU (Linear Combination of Unitaries)
#     """
#     def __init__(self, circuit_list: list, coeffs: list):
#         """
#         circuit_list: GateSequence 子算子
#         coeffs: float 权重系数
#         """
#         self.circuit_list = circuit_list
#         self.coeffs = coeffs

#     def __add__(self, other):
#         """加法：线性组合合并"""
#         assert isinstance(other, BlockOperator)
#         return BlockOperator(self.circuit_list + other.circuit_list,
#                              self.coeffs + other.coeffs)

#     def __sub__(self, other):
#         """减法：权重取负"""
#         assert isinstance(other, BlockOperator)
#         neg_coeffs = [-c for c in other.coeffs]
#         return BlockOperator(self.circuit_list + other.circuit_list,
#                              self.coeffs + neg_coeffs)

#     def __mul__(self, other):
#         """乘法：对应 LCU 组合乘法"""
#         if np.isscalar(other):
#             new_coeffs = [c * other for c in self.coeffs]
#             return BlockOperator(self.circuit_list, new_coeffs)
#         elif isinstance(other, BlockOperator):
#             # 笛卡尔积组合
#             new_terms = []
#             new_coeffs = []
#             for c1, t1 in zip(self.coeffs, self.terms):
#                 for c2, t2 in zip(other.coeffs, other.terms):
#                     new_terms.append(self._compose_circuits(t1, t2))
#                     new_coeffs.append(c1 * c2)
#             return BlockOperator(new_terms, new_coeffs)
#         else:
#             raise TypeError("Unsupported type for BlockOperator multiplication")

#     def __truediv__(self, other):
#         if np.isscalar(other):
#             return BlockOperator(self.terms, [c / other for c in self.coeffs])
#         else:
#             raise TypeError("Division only supported for scalar")

#     def dagger(self):
#         """取厄米共轭"""
#         new_terms = [deepcopy(t).inverse() for t in self.terms]
#         new_coeffs = [np.conjugate(c) for c in self.coeffs]
#         return BlockOperator(new_terms, new_coeffs)

#     @staticmethod
#     def _compose_circuits(circ1, circ2):
#         new = QuantumCircuit(circ1.num_qubits)
#         new.compose(circ1, inplace=True)
#         new.compose(circ2, inplace=True)
#         return new

#     def __repr__(self):
#         return f"<BlockOperator terms={len(self.terms)}>"


class CDiff(ClassicalOperator):
    def __init__(self, N, dx, order=1, scheme='central', boundary='dirichlet'):
        if scheme == 'central':
            A = self.__build_central__(N, dx, order, boundary)
        else:
            raise ValueError(f"Unsupported scheme: {scheme}")
        super().__init__(A)

    def __build_central__(self, N, dx, order=1, boundary='dirichlet'):
        if order == 0:
            A = np.eye(N)

        elif order == 1:
            A = - np.eye(N, k=-1) + np.eye(N, k=1)
            if 'dirichlet' in boundary.lower():
                pass
            elif boundary == 'periodic':
                A[0, -1] = -1
                A[-1, 0] = 1
            elif boundary == 'neumann':
                A[0, 1] = 0
                A[-1, -2] = 0
            else:
                raise ValueError(f"Unsupported boundary for first order central method: {boundary}!")
            A = A / 2 / dx
        
        elif order == 2:
            A = np.eye(N, k=-1) - 2 * np.eye(N, k=0) + np.eye(N, k=1)
            if 'dirichlet' in boundary.lower():
                pass
            elif boundary == 'periodic':
                A[0, -1] = 1
                A[-1, 0] = 1
            elif boundary == 'neumann':
                A[0, 1] = 2
                A[-1, -2] = 2
            else:
                raise ValueError(f"Unsupported boundary for second order central method: {boundary}!")

            A = A / (dx ** 2)

        elif order == 3:
            A = - np.eye(N, k=-2) + 2 * np.eye(N, k=-1) - 2 * np.eye(N, k=1) + np.eye(N, k=2)
            if 'dirichlet' in boundary.lower():
                pass
            elif boundary == 'periodic':
                A[0, -2] = A[1, -1] = -1
                A[0, -1] = 2
                A[-1, 1] = A[-2, 0] = 1
                A[-1, 0] = -2
            elif boundary == 'neumann':
                A [0, 1] = A[0, 2] = 0
                A[1, 1] = -1
                A[-1, -2] = A[-1, -3] = 0
                A[-2, -2] = 1
            else:
                raise ValueError(f"Unsupported boundary for third order central method: {boundary}!")

            A = A / (2 * dx ** 3)

        elif order == 4:
            A = np.eye(N, k=-2) - 4 * np.eye(N, k=-1) + 6 * np.eye(N, k=0) - 4 * np.eye(N, k=1) + np.eye(N, k=2)
            if 'dirichlet' in boundary.lower():
                pass
            elif boundary == 'periodic':
                A[0, -2] = A[1, -1] = 1
                A[0, -1] = -4
                A[-1, 1] = A[-2, 0] = 1
                A[-1, 0] = -4
            elif boundary == 'neumann':
                A [0, 1] = A[-1, -2] = -8
                A[1, 1] = 7
                A[0, 2] = A[-1, -3] = 2
                A[-2, -2] = 7
            else:
                raise ValueError(f"Unsupported boundary for fourth order central method: {boundary}!")
            
            A = A / dx ** 4

        else:
            raise ValueError(f"Central difference of order {order} not implemented!")

        return sp.csc_matrix(A)

class TDiff(TrotterOperator):
    def __init__(self, n, dx, order=1, scheme='central', boundary='dirichlet', target=None):
        if target is None:
            target = range(n)
        if scheme == 'central':
            H1_list, H2_list, theta = self.__build_central__(n, dx, order, boundary)
        else:
            raise ValueError(f"Unsupported scheme: {scheme}")
        
        theta_list = [theta for _ in range(len(H1_list))]
        target_list = [target for _ in range(len(H1_list))]
        super().__init__(H1_list, H2_list, theta_list, target_list)

    def __build_central__(self, n, dx, order=1, boundary='dirichlet'):
        H1_list = []
        H2_list = []
        
        if order == 0:
            theta = 1
            H1 = fnMatrix(n, 0)
            H2 = None
            H1_list.append(H1)
            H2_list.append(H2)

        elif order == 1:
            theta = 1 / dx / 2
            H1 = None
            H2 = fnMatrix(n, 1)
            H1_list.append(H1)
            H2_list.append(H2)
            
            if 'dirichlet' in boundary.lower():
                pass
            elif boundary == 'periodic':
                H1_list.append(None)
                H2_list.append(fnElement(n, -1, sign='-', row=0, scale=-1))
            elif boundary == 'neumann':
                H1_list.append(fnElement(n, 1, sign='+', row=0, scale=-1/2))
                H2_list.append(fnElement(n, 1, sign='-', row=0, scale=-1/2))
                H1_list.append(fnElement(n, -2, sign='+', row=-1, scale=1/2))
                H2_list.append(fnElement(n, -2, sign='-', row=-1, scale=1/2))
            else:
                raise ValueError(f"Unsupported boundary for first order central method: {boundary}!")

        elif order == 2:
            theta = 1 / dx ** 2
            H1 = fnMatrix(n, 2)
            H2 = None
            H1_list.append(H1)
            H2_list.append(H2)
            
            if 'dirichlet' in boundary.lower():
                pass
            elif boundary == 'periodic':
                H1_list.append(fnElement(n, -1, sign='+', row=0, scale=1))
                H2_list.append(None)
            elif boundary == 'neumann':
                H1_list.append(fnElement(n, 1, sign='+', row=0, scale=1/2))
                H2_list.append(fnElement(n, 1, sign='-', row=0, scale=1/2))
                H1_list.append(fnElement(n, -2, sign='+', row=-1, scale=1/2))
                H2_list.append(fnElement(n, -2, sign='-', row=-1, scale=1/2))
            else:
                raise ValueError(f"Unsupported boundary for second order central method: {boundary}!")
            
        elif order == 3:
            theta = 1 / 2 / dx ** 3
            H1 = None
            H2 = fnMatrix(n, 3)
            H1_list.append(H1)
            H2_list.append(H2)

            if 'dirichlet' in boundary.lower():
                pass
            elif boundary == 'periodic':
                H1_list.append(None)
                H2_list.append(fnElement(n, -1, sign='-', row=0, scale=2))
                H2_list.append(fnElement(n, -2, sign='-', row=0, scale=-1))
                H2_list.append(fnElement(n, 1, sign='-', row=-1, scale=1))
            elif boundary == 'neumann':
                H1_list.append(fnElement(n, 1, sign='+', row=0, scale=1))
                H2_list.append(fnElement(n, 1, sign='-', row=0, scale=1))
                H1_list.append(fnElement(n, 2, sign='+', row=0, scale=-1/2))
                H2_list.append(fnElement(n, 2, sign='-', row=0, scale=-1/2))
                H1_list.append(fnElement(n, 1, row=None, scale=-1))
                
                H1_list.append(fnElement(n, -2, sign='+', row=-1, scale=-1))
                H2_list.append(fnElement(n, -2, sign='-', row=-1, scale=-1))
                H1_list.append(fnElement(n, -3, sign='+', row=-1, scale=1/2))
                H2_list.append(fnElement(n, -3, sign='-', row=-1, scale=1/2))
                H1_list.append(fnElement(n, -2, row=None, scale=1))
            else:
                raise ValueError(f"Unsupported boundary for third order central method: {boundary}!")
            
        elif order == 4:
            theta = 1 / dx ** 4
            H1 = fnMatrix(n, 4)
            H2 = None
            H1_list.append(H1)
            H2_list.append(H2)

            if 'dirichlet' in boundary.lower():
                pass
            elif boundary == 'periodic':
                H2_list.append(None)
                H1_list.append(fnElement(n, -1, sign='+', row=0, scale=-4))
                H1_list.append(fnElement(n, -2, sign='+', row=0, scale=1))
                H1_list.append(fnElement(n,  1, sign='+', row=-1, scale=1))
            elif boundary == 'neumann':
                H1_list.append(fnElement(n, 1, sign='+', row=0, scale=-2))
                H2_list.append(fnElement(n, 1, sign='-', row=0, scale=-2))
                H1_list.append(fnElement(n, 2, sign='+', row=0, scale=1/2))
                H2_list.append(fnElement(n, 2, sign='-', row=0, scale=1/2))
                H1_list.append(fnElement(n, 1, row=None, scale=1))
                
                H1_list.append(fnElement(n, -2, sign='+', row=-1, scale=-2))
                H2_list.append(fnElement(n, -2, sign='-', row=-1, scale=-2))
                H1_list.append(fnElement(n, -3, sign='+', row=-1, scale=1/2))
                H2_list.append(fnElement(n, -3, sign='-', row=-1, scale=1/2))
                H1_list.append(fnElement(n, -2, row=None, scale=1))
            else:
                raise ValueError(f"Unsupported boundary for fourth order central method: {boundary}!")
            
        else:
            raise ValueError(f"Central difference of order {order} not implemented!")
        return H1_list, H2_list, theta
