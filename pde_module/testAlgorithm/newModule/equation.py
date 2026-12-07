import numpy as np
import re
from copy import deepcopy
import sympy
from testAlgorithm.newModule.base import BoundaryCondition, InitialCondition
from testAlgorithm.settings.info import *

class Equation:
    """
    通用方程对象，根据 parameters 自动构造
    """

    def __init__(self, parameters):
        self.default_varaible = {'x': 1, 'y': 1, 'z': 1, 'L': 1, 'u':1}
        self.type = parameters["equation"]["type"]
        self.parameters = deepcopy(parameters['equation']['par_fix'])
        self.funcs = deepcopy(parameters['equation']['par_func'])
        self.funcStr = deepcopy(parameters['equation']['par_func'])

        self.L = float(self.parameters.get('L', 1))
        self.T = float(self.parameters.get('T', 1))
        self.source = lambda x: np.zeros_like(x)

        for fn in self.funcs:
            self.funcs[fn] = self.simplify_function(self.funcs[fn], fn)
        if 'f(x)' in self.funcs:
            self.source = self.funcs['f(x)']

        self.preprocessing = parameters['hamiltonian']['type']
        self.derivative = deepcopy(parameters['hamiltonian']['derivative'])
        self.ordered_derivative = {}
        # self.simplify_derivative()

        # 构建子组件
        self.bc = BoundaryCondition(parameters["boundaryCondition"])
        self.ic = InitialCondition(parameters["initialCondition"])
        self.f0 = None

        for fn in self.ic.funcs:
            self.ic.funcs[fn] = self.simplify_function(self.ic.funcs[fn], fn)
        if len(self.ic.funcs) == 1:
            for key, value in self.ic.funcs.items():
                self.f0 = value

        self.discreteFormat = deepcopy(parameters["discreteFormat"])
        self.scheme = parameters["discreteFormat"]['type']
        self.nx = int(parameters['discreteFormat']['par_fix'].get('nx', 4))

        # 之后定义solutionMethod类并组装
        # self.sm = SolutionMethod(parameters["solutionMethod"])
        self.schrodinger = deepcopy(parameters['solutionMethod'])
        self.solution = parameters['solutionMethod']['type']
        self.na = int(parameters['solutionMethod']['par_fix'].get('na', 6))
        self.dt = float(parameters['solutionMethod']['par_fix'].get('dt', 0))
        self.point = float(parameters['solutionMethod']['par_fix'].get('p', 1))
        self.R = float(parameters['solutionMethod']['par_fix'].get('R', 4))
        self.porder = float(parameters['solutionMethod']['par_fix'].get('order', 2))

    def simplify_derivative(self):
        ordered_derivative = {}
        for key in self.derivative:
            if key == '0':
                # 源项
                if self.derivative[key] in self.funcs:
                    self.source = self.funcs[self.derivative[key]]
                else:
                    expression = self.simplify_expression(self.derivative[key])
                    if not expression.is_number:
                        raise ValueError(ERROR_PARSE_DERIVATIVE_SOURCE)
                    self.source = lambda x, y=None, z=None: float(expression) * np.ones_like(x)
                continue
            
            if key == '1':
                # 常数项，0阶导
                order = '0'
            else:
                if not all(c == 'x' for c in key):
                    raise ValueError(ERROR_PARSE_DERIVATIVE_INDEX)
                order = str(len(key))
                if int(order) > 4:
                    raise ValueError(ERROR_DERIVATIVE_ORDER)
            
            try:
                ordered_derivative[order] = self.simplify_expression(self.derivative[key])
            except ValueError:
                raise ValueError(ERROR_PARSE_DERIVATIVE)
            if not ordered_derivative[order].is_number:
                raise ValueError(ERROR_CONSTANT_DERIVATIVE)
        return ordered_derivative
            
    def simplify_function(self, expression, name):
        if callable(expression):
            return expression
        
        var_str = name.split('(')[1].split(')')[0]
        variables = [sympy.Symbol(var.strip()) for var in var_str.split(',')]
    
        try:
            expression = self.simplify_expression(expression)
            if expression.is_number:
                return lambda x, y=None, z=None: float(expression) * np.ones_like(x)
            else:
                return sympy.lambdify(variables, expression, 'numpy')
        except Exception as e:
            raise ValueError(ERROR_PARSE_FUNCTION)


    def simplify_expression(self, expression):
        substitutions = {sympy.Symbol(name): float(value) for name, value in self.parameters.items()}
        value = sympy.simplify(expression).subs(substitutions)
        return value

    def get_common_coefficients(self):
        return self.L, self.T, self.source, self.nx, self.na, self.R, self.point, self.porder, self.f0

    # def _build_equation(self, eq_params):
    #     """根据类型动态选择具体方程类"""
    #     etype = eq_params["type"]
    #     if etype in ["heat", "diffusion"]:
    #         return EquationHeat(eq_params)
    #     elif etype in ["burgers"]:
    #         return EquationBurgers(eq_params)
    #     elif etype in ["schrodinger", "Schrodinger"]:
    #         return EquationSchrodinger(eq_params)
    #     else:
    #         raise ValueError(f"❌ 未支持的方程类型: {etype}")

    # def solve(self):
    #     """核心求解接口"""
    #     # 根据离散与求解方法进行时间推进
    #     x = self.df.grid()
    #     u0 = self.ic.f0(x, self.df.L)
    #     return self.sm.solve(self.equation, self.bc, u0, self.df)




# class EquationHeat(EquationBase):
#     def __init__(self, params):
#         super().__init__(params)
#         self.a = float(params.get("a", 1.0))
#         self.L = float(params.get("L", 1.0))

#     def rhs(self, u, dx):
#         # 二阶中心差分离散 Laplacian
#         return self.a * (np.roll(u, -1) - 2 * u + np.roll(u, 1)) / dx**2


# class EquationBurgers(EquationBase):
#     def __init__(self, params):
#         super().__init__(params)
#         self.nu = float(params.get("nu", 0.01))

#     def rhs(self, u, dx):
#         dudx = (np.roll(u, -1) - np.roll(u, 1)) / (2 * dx)
#         d2udx2 = (np.roll(u, -1) - 2 * u + np.roll(u, 1)) / dx**2
#         return -u * dudx + self.nu * d2udx2



