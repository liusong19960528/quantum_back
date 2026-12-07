from abc import abstractmethod, ABC
import numpy as np
from copy import deepcopy
from testAlgorithm.settings.info import *
from testAlgorithm.settings.basic import logCallback

# ============================================================
# 🧱 Base Operator Interface
# ============================================================

class DifferentialOperator(ABC):
    """抽象基类：所有算子的统一接口"""

    @abstractmethod
    def __add__(self, other):
        pass

    @abstractmethod
    def __sub__(self, other):
        pass

    @abstractmethod
    def __mul__(self, other):
        pass


class BoundaryCondition:
    def __init__(self, params=None):
        """
        
        参数:
            params: 边界参数字典（含'type'及对应值）
        """
        self.type = 'dirichlet'  # 支持 'dirichlet', 'periodic', 'neumann'
        
        # Dirichlet边界：已知边界函数值
        self.left_value = 0    # u(0)
        self.right_value = 0   # u(右边界)

        self.data = {}
        self.funcs = {}
        if params:
            self.type = params['type']
            self.data = deepcopy(params['par_fix'])
            self.funcs = deepcopy(params['par_func'])

            # 提取边界参数
            if self.type == 'dirichlet':
                self.left_value = float(self.data.get('ul', 0))
                self.right_value = float(self.data.get('ur', 0))
            elif self.type == 'neumann':
                self.left_value = float(self.data.get('ul', 0))
                self.right_value = float(self.data.get('ur', 0))

    def append_boundary_1d(self, u, x=None):
        """
        为边界条件添加边界值
        
        参数:
            u: 待填充边界值的数组（长度为N）
            N: 网格点数量（固定为N个）
            dx: 步长（直接输入）
        """
        if self.type == 'dirichlet':
            v = np.zeros(u.shape[0] + 2)
            v[1:-1] = u
            v[0] = self.left_value
            v[-1] = self.right_value

            if x is not None:
                y = np.zeros(x.shape[0] + 2)
                y[1:-1] = x
                y[0] = 2 * y[1] - y[2]
                y[-1] = 2 * y[-2] - y[-3]
        elif self.type == 'periodic':
            v = np.zeros(u.shape[0] + 1)
            v[:-1] = u
            v[-1] = u[0]

            if x is not None:
                y = np.zeros(x.shape[0] + 1)
                y[:-1] = x
                y[-1] = 2 * y[-2] - y[-3]
        elif self.type == 'neumann':
            v = u
            y = x
        
        if x is not None:
            return v, y
        return v
    
    def append_boundary_2d(self, u, x=None, y=None):
        """
        为2D边界条件添加边界值
        
        参数:
            u: 待填充边界值的2D数组 (shape: (Nx, Ny))
            x: 可选的另一个2D数组，用于同时处理 (shape: (Nx, Ny))
        """
        if self.type == 'dirichlet':
            # 对于Dirichlet边界条件，需要在所有四个边界上添加值
            v = np.zeros((u.shape[0] + 2, u.shape[1] + 2))
            v[1:-1, 1:-1] = u
            
            # 设置四个边界的值
            # 左右边界 (左右列)
            # v[:, 0] = self.left_value    # 左边界
            # v[:, -1] = self.right_value  # 右边界
            v[:, 0] = 0    # 左边界
            v[:, -1] = 0  # 右边界
            # 上下边界 (上下行) 
            # v[0, :] = self.bottom_value  # 下边界 
            # v[-1, :] = self.top_value    # 上边界
            v[0, :] = 0  
            v[-1, :] = 0
            
            if x is not None and y is not None:
            # 扩展x和y向量
                extended_x = np.zeros(x.shape[0] + 2)
                extended_x[1:-1] = x
                extended_x[0] = 2 * extended_x[1] - extended_x[2]    # 外推
                extended_x[-1] = 2 * extended_x[-2] - extended_x[-3]
                
                extended_y = np.zeros(y.shape[0] + 2)
                extended_y[1:-1] = y
                extended_y[0] = 2 * extended_y[1] - extended_y[2]    # 外推
                extended_y[-1] = 2 * extended_y[-2] - extended_y[-3]
                
                return v, extended_x, extended_y
        elif self.type == 'periodic':
            # 周期边界条件 - 假设在两个方向都是周期的
            v = np.zeros((u.shape[0] + 1, u.shape[1] + 1))
            v[:-1, :-1] = u
            # 右边界 = 左边界
            v[:, -1] = v[:, 0]
            # 上边界 = 下边界  
            v[-1, :] = v[0, :]
            if x is not None and y is not None:
                extended_x = np.zeros(x.shape[0] + 1)
                extended_x[:-1] = x
                extended_x[-1] = 2 * extended_x[-2] - extended_x[-3]  # 外推
                
                extended_y = np.zeros(y.shape[0] + 1)
                extended_y[:-1] = y
                extended_y[-1] = 2 * extended_y[-2] - extended_y[-3]  # 外推
        
        if x is not None and y is not None:
            return v, extended_x, extended_y
        return v
    
    def rhs(self, N, dx, scheme='central', order=1):
        """
        计算不同边界条件下的右端项（使用一般中心差分）
        
        参数:
            N: 网格点数量（固定为N个）
            dx: 步长（直接输入）
            scheme: 差分格式（仅支持'central'）
            order: 导数阶数（1, 2, 3, 4）
        
        返回:
            numpy数组，长度为N，对应各网格点的右端项贡献
        """
        if order not in range(5):
            raise ValueError(f"仅支持1-4阶导数，输入阶数: {order}")
        
        rhs_arr = np.zeros(N)
        
        if scheme != 'central':
            raise ValueError(f"仅支持中心差分，输入格式: {scheme}")
        
        # 按边界类型计算右端项
        if self.type == 'dirichlet':
            rhs_arr = self._central_dirichlet(N, dx, order)
        elif self.type == 'periodic':
            rhs_arr = self._central_periodic(N, dx, order)
        elif self.type == 'neumann':
            rhs_arr = self._central_neumann(N, dx, order)
        
        return rhs_arr
    
    def _central_dirichlet(self, N, dx, order):
        """狄利克雷边界（已知u(0), u((N+1)dx)）的右端项"""
        rhs = np.zeros(N)
        u0 = self.left_value       # 左边界u(0)
        u_right = self.right_value  # 右边界u((N+1)dx)
        
        if order == 0:
            pass
        
        elif order == 1:
            # 1阶导数：[u(i+1) - u(i-1)]/(2dx)
            # 网格点i对应x=(i+1)dx，i=0时u(i-1)=u(0)=u0；i=N-1时u(i+1)=u((N+1)dx)=u_right
            rhs[0] = -u0 / (2 * dx)        # i=0：左边界附近
            rhs[-1] = u_right / (2 * dx)  # i=N-1：右边界附近
        
        elif order == 2:
            # 2阶导数：[u(i+1) - 2u(i) + u(i-1)]/(dx²)
            rhs[0] = u0 / (dx **2)        # i=0：u(i-1)=u0
            rhs[-1] = u_right / (dx** 2)  # i=N-1：u(i+1)=u_right
        
        elif order == 3:
            # 3阶导数：[u(i+2)-2u(i+1)+2u(i-1)-u(i-2)]/(2dx³)
            # 左边界附近：i=0（u(i-1)=u0, u(i-2)=u0）；i=1（u(i-2)=u0）
            # 右边界附近：i=N-2（u(i+2)=u_right）；i=N-1（u(i+1)=u_right, u(i+2)=u_right）
            if N >= 2:  # 确保i=1和i=N-2有效
                rhs[0] = u0 / (2 * dx **3)  # i=0
                rhs[1] = -u0 / (2 * dx** 3)         # i=1
                rhs[-2] = u_right / (2 * dx **3)    # i=N-2
                rhs[-1] = -u_right / (2 * dx** 3)  # i=N-1
        
        elif order == 4:
            # 4阶导数：[u(i+2)-4u(i+1)+6u(i)-4u(i-1)+u(i-2)]/(dx⁴)
            if N >= 2:
                rhs[0] = (-4 * u0 + u0) / (dx **4)  # i=0：u(i-1)=u0, u(i-2)=u0
                rhs[1] = u0 / (dx** 4)              # i=1：u(i-2)=u0
                rhs[-2] = u_right / (dx **4)         # i=N-2：u(i+2)=u_right
                rhs[-1] = (-4 * u_right + u_right) / (dx** 4)  # i=N-1：u(i+1)=u_right, u(i+2)=u_right
        
        return rhs
    
    def _central_periodic(self, N, dx, order):
        """周期边界（u(0)=u(N·dx)）的右端项"""
        rhs = np.zeros(N)
        # 周期边界下，越界点用对侧网格点替代（如u(-1)=u(N-1)，u(N)=u(0)）
        # 替代点为待求变量，无已知值，故右端项无贡献
        return rhs
    
    def _central_neumann(self, N, dx, order):
        """诺伊曼边界（已知u’(0), u’((N-1)dx)）的右端项"""
        rhs = np.zeros(N)
        du0 = self.left_value       # 左边界u’(0)
        du_right = self.right_value  # 右边界u’((N-1)dx)
        
        if order == 0:
            pass
        
        elif order == 1:
            # 1阶导数：[u(i+1)-u(i-1)]/(2dx)
            # 左边界点i=0：u(-1) = u(1) - 2dx·du0 → 分离出du0的贡献
            # 右边界点i=N-1：u(N) = u(N-2) + 2dx·du_right → 分离出du_right的贡献
            rhs[0] = du0  # 左边界点
            if N >= 2:  # 右边界点需i+1=N有效（N≥3时N-2≥0）
                rhs[-1] = du_right
        
        elif order == 2:
            # 2阶导数：[u(i+1)-2u(i)+u(i-1)]/(dx²)
            # 左边界点i=0：u(-1)=u(1)-2dx·du0 → 贡献项：(-2dx·du0)/dx² = -2du0/dx
            # 右边界点i=N-1：u(N)=u(N-2)+2dx·du_right → 贡献项：(2dx·du_right)/dx² = 2du_right/dx
            rhs[0] = -2 * du0 / dx
            if N >= 2:
                rhs[-1] = 2 * du_right / dx
        
        elif order == 3:
            # 3阶导数：[u(i+2)-2u(i+1)+2u(i-1)-u(i-2)]/(2dx³)
            # 左/右边界点代入虚拟点后，导数项贡献抵消，右端项无额外值
            if N >= 3:
                rhs[1] = du0 / dx**2
                rhs[-2] = du_right / dx**2
        
        elif order == 4:
            # 4阶导数：[u(i+2)-4u(i+1)+6u(i)-4u(i-1)+u(i-2)]/(dx⁴)
            # 左边界点i=0：u(-1)=u(1)-2dx·du0，u(-2)=u(2)-4dx·du0 → 贡献4du0/dx³
            # 右边界点i=N-1（N≥4）：u(N)=u(N-2)+2dx·du_right，u(N+1)=u(N-3)+4dx·du_right → 贡献-4du_right/dx³
            if N >= 4:
                rhs[0] = 4 * du0 / (dx **3)
                rhs[1] = -2 * du0 / (dx** 3)
                rhs[-2] = 2 * du_right / (dx **3)
                rhs[-1] = -4 * du_right / (dx** 3)
        
        return rhs
    
    def get_rhs(self, deriv_info, N, dx, scheme='central'):
        total_rhs = np.zeros(N)
        for key, coeff in deriv_info.items():
            order = int(key)
            total_rhs += float(coeff) * self.rhs(N, dx, scheme=scheme, order=order)
        return total_rhs
    



class InitialCondition:
    def __init__(self, params=None):
        self.type = 'sin'
        self.data = {}
        self.funcs = {}
        if params:
            self.type = params['type']
            self.data = deepcopy(params['par_fix'])
            self.funcs = deepcopy(params['par_func'])
        self._set_f0()

    def _set_f0(self):
        if self.type == 'sin':
            self.funcs['f(x)'] = "sin(2 * pi * x / L)"
        elif self.type == 'backsin':
            self.funcs['f(x)'] = "exp(-pi**2/L**2) * sin(pi*x/L)"
        elif self.type == 'discontinuous':
            self.funcs['f(x)'] = "(1 + sign(x - L / 2 + 1e-12)) / 2"
        elif self.type == 'bsEuropean':
            self.funcs['f(x)'] = "max(-K, -exp(x))"
        elif self.type == 'elastic':
            self.funcs['f(x)'] = "0"
            self.funcs['g(x)'] = "exp(-(x-L/2)**2)"
        elif self.type == 'Gaussian':
            self.funcs['f(x)'] = "exp(-(x-L/2)**2)"
        elif self.type == 'GaussianD':
            self.funcs['f(x)'] = "-2*(x-L/2)*exp(-(x-L/2)**2)"    
        elif self.type == 'elastic2d':
            self.funcs['f(x, y)'] = "0"
            self.funcs['g(x, y)'] = "exp(-(x-L/2)**2 -(y-L/2)**2)"
        elif self.type == 'heat2d':
            self.funcs['f(x,y)'] = "sin(pi*x/L) * sin(pi*y/L)"
        elif self.type == 'CAP':
            self.funcs['f(r)'] = "(1 + cos(pi * r) + 1j * (cos(2 * pi * r) - 1))"
        elif self.type == 'zero':
            self.funcs['f(x)'] = "0"
        elif self.type == 'sin2d':
            self.funcs['f(x,y)'] = "sin(2*pi*x/L) * sin(2*pi*y/L)"
        elif self.type == 'custom':
            pass

