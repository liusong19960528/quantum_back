from testAlgorithm.classical.operator import *
from testAlgorithm.settings.basic import logCallback
from testAlgorithm.settings.solutionPlot import plot_save, plot_circuit, plot2d_save, new_plot2d_save
from testAlgorithm.settings.solutionAnimation import plot2d_animation
from testAlgorithm.newModule.equation import Equation
from testAlgorithm.newModule.differential_operators import CDiff
from testAlgorithm.settings.info import *
from scipy.sparse import block_diag
from scipy.integrate import cumulative_trapezoid
from scipy import sparse as sp
from scipy.integrate import quad
import numpy as np
import sympy

def heat(parameters, reference=False, solution=False, logger=True, split=False, name='Heat'):
    """
    求解热方程的函数
    参数:
    parameters: 字典的列表
    reference=True: 只返回矩阵运算exp(At)的解
    device=True: 只返回经典薛定谔化方法的解
    logger=False: 不调用logCallback()
    split=True: u 与 u1 分别画图

    """
    
    # 解析参数
    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析方程特有参数
    a = float(eq.parameters['a'])

    Nx = 2**nx
    dx = L / (Nx + 1)
    x = np.arange(dx, L, dx)
    if bd == 'periodic':
        dx = L / Nx
        x = np.arange(0, L, dx)
    elif bd == 'neumann':
        dx = L / (Nx-1)
        x = np.arange(0, L+dx, dx)
    
    if not reference:
        logCallback(0, START_CONSTRUCT_MATRIX)
    u0 = f0(x)
    # if isinstance(u0, (int, float)):
    #     u0 = u0 * np.ones(Nx)

    A0, b0 = second_order_derivative(N=Nx, dx=dx, boundary_condition=bd, g1=eq.bc.left_value, g2=eq.bc.right_value)
    if not reference:
        logCallback(0, COMPLETE)


    A = A0 * a
    b = b0 * a + source(x)
    dim, A, u0 = pre_processing(A, u0, b)
    u1 = matrix_exponential(A=A, u0=u0, T=T, implicit=False)
    u1 = u1[:dim]
    if reference: 
        # return u1 as reference solution
        if not solution:
            return u1
    
    if not reference:
        logCallback(0, START_CALCULATION)
    u = schro_classical(A=A, u0=u0, T=T, R=R, na=na, order=order, point=point, logger=logger)
    u = u[:dim]
    if not reference:
        logCallback(0, COMPLETE)
    if solution:
        return u

    u, x = eq.bc.append_boundary_1d(u, x)
    u1 = eq.bc.append_boundary_1d(u1)
    name = f'1D {name} classical nx={nx} na={na} T={T}'
    file_path, fig_path_black, fig_path_white = plot_save(name, x, [u], [u1], split=split)

    # Qiskit 构造线路
    qc = qiskit_circuit_classical(nx=nx)
    circuit_path = plot_circuit(name, qc, figFormat='svg')

    return file_path, fig_path_black, fig_path_white, circuit_path

def backHeat(parameters):
    parameters['equation']['par_fix']['a'] = '-' + parameters['equation']['par_fix']['a']
    name = 'Backward heat'
    return heat(parameters, split=True, name=name)

def heatVariableCoefficient(parameters, reference=False, split=False):
    """
        求解变系数热方程的函数
        参数:
        parameters: 字典的列表
        按顺序为：方程参数，边界条件，初始条件，数值方法，薛定谔方程参数

        返回:
        x: 空间网格
        u: 薛定谔化计算得到的解
        u1: 直接矩阵计算得到的解
        """

    # 解析参数
    check_stop_callback()

    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析方程特有参数

    check_stop_callback()
    Nx = 2 ** nx
    dx = L / (Nx + 1)
    x = np.arange(dx, L, dx)
    if 'dirichlet' in bd.lower():
        bd = 'dirichlet'
        dx = L / (Nx + 1)
        x = np.arange(dx, L, dx)
    if bd == 'periodic':
        dx = L / Nx
        x = np.arange(0, L, dx)
    if bd == 'neumann':
        dx = L / (Nx - 1)
        x = np.arange(0, L + dx, dx)

    u0 = f0(x)

    check_stop_callback()
    logCallback(0, START_CONSTRUCT_MATRIX)
    
    p2_matrix = generate_compact_p_2_normal(nx, 0, L)
    ax = 1 + np.cos(2 * np.pi * x / L)
    ax_matrix = np.diag(ax)
    A = ax_matrix @ p2_matrix

    u1 = matrix_exponential(A=A, u0=u0, T=T, implicit=False)
    if reference: 
        # return u1 as reference solution
        return u1
    
    if not reference:
        logCallback(0, START_CALCULATION)
    u = schro_classical(A=A, u0=u0, T=T, R=R, na=na, order=order, point=point)

    name = f'1D Heat with a(x) Block-encoding x={nx} na={na} T={T}'
    file_path, fig_path_black, fig_path_white = plot_save(name, x, [u], [u1], split=split)

    # Qiskit 构造线路
    qc = qiskit_circuit_classical(nx=nx)
    circuit_path = plot_circuit(name, qc, figFormat='svg')

    return file_path, fig_path_black, fig_path_white, circuit_path

def heat2d(parameters, reference=False, name='Heat'):
    """
    求解2D热方程的函数
    参数:
    parameters: 字典的列表
    按顺序为：方程参数，边界条件，初始条件，数值方法，薛定谔方程参数

    返回:
    x: 空间网格
    u: 薛定谔化计算得到的解
    u1: 直接矩阵计算得到的解
    """
    
    # 解析参数
    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析方程特有参数
    a1 = float(eq.parameters['a1'])
    a2 = float(eq.parameters['a2'])


    Nx = 2**nx
    dx = L / (Nx + 1)
    x = np.arange(dx, L, dx)
    y = np.arange(dx, L, dx)
    if bd == 'periodic':
        dx = L / Nx
        x = np.arange(0, L, dx)
        y = np.arange(0, L, dx)
    
    if not reference:
        logCallback(0, START_CONSTRUCT_MATRIX)
    u0 = f0(x[:,None], y[None,:]) 
    u0 = u0.flatten()

    A0, b0 = second_order_derivative(N=Nx, dx=dx, boundary_condition=bd)
    
    u0 = u0.flatten()
    A = a1 * sp.kron(A0, sp.eye(Nx)) + a2 * sp.kron(sp.eye(Nx), A0)
    b = a1 * np.kron(b0, np.ones(Nx)) + a2 * np.kron(np.ones(Nx), b0)
    dim, A, u0 = pre_processing(A, u0, b)
    u1 = matrix_exponential(A=A, u0=u0, T=T, implicit=False)
    u1 = u1[:dim].reshape((Nx, Nx))
    if reference: 
        # return u1 as reference solution
        return u1
    
    if not reference:
        logCallback(0, START_CALCULATION)
    u = schro_classical(A=A, u0=u0, T=T, R=R, na=na, order=order, point=point)
    u = u[:dim].reshape((Nx, Nx))
    if not reference:
        logCallback(0, COMPLETE)
    u, x, y = eq.bc.append_boundary_2d(u, x, y)
    u1 = eq.bc.append_boundary_2d(u1)
    name = f'2D {name} classical nx={nx} na={na} T={T}'
    # file_path, fig_path = plot2d_save(name, x, y, [u], [u1])
    file_path, fig_path_black, fig_path_white = new_plot2d_save(name, x, y, [u], [u1])

    # Qiskit 构造线路
    qc = qiskit_circuit_classical(nx=nx, dim=2)
    circuit_path = plot_circuit(name, qc, figFormat='svg')

    return file_path, fig_path_black, fig_path_white, circuit_path

def backHeat2d(parameters):
    parameters['equation']['par_fix']['a1'] = '-' + parameters['equation']['par_fix']['a1']
    parameters['equation']['par_fix']['a2'] = '-' + parameters['equation']['par_fix']['a2']
    name = 'Backward heat'
    return heat2d(parameters, name=name)


def advection(parameters, reference=False):
    """
    求解平流方程的函数
    参数:
    parameters: 字典的列表
    按顺序为：方程参数，边界条件，初始条件，数值方法，薛定谔方程参数

    返回:
    x: 空间网格
    u: 薛定谔化计算得到的解
    u1: 直接矩阵计算得到的解
    """
    
    # 解析参数
    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析方程特有参数
    a = float(eq.parameters['a'])


    Nx = 2**nx
    dx = L / (Nx + 1)
    x = np.arange(dx, L, dx)
    if bd == 'periodic':
        dx = L / Nx
        x = np.arange(0, L, dx)
    
    if not reference:
        logCallback(0, START_CONSTRUCT_MATRIX)
    u0 = f0(x)
    # A0, b0 = second_order_derivative(N=Nx, dx=dx, boundary_condition=bd, g1=g1, g2=g2)
    if scheme == 'upwind':
        if a >= 0:
            scheme = 'forward'
        else:
            scheme = 'backward'
    A0, b0 = first_order_derivative(N=Nx, dx=dx, boundary_condition=bd, scheme=scheme, g1=eq.bc.left_value, g2=eq.bc.right_value)

    A = A0 * a
    b = b0 * a
    dim, A, u0 = pre_processing(A, u0, b)
    u1 = matrix_exponential(A=A, u0=u0, T=T)
    u1 = u1[:dim]
    if reference: 
        # return u1 as reference solution
        return u1
    
    if not reference:
        logCallback(0, START_CALCULATION)
    u = schro_classical(A=A, u0=u0, T=T, R=R, na=na, order=order, point=point)
    u = u[:dim]
    if not reference:
        logCallback(0, COMPLETE)

    u, x = eq.bc.append_boundary_1d(u, x)
    u1 = eq.bc.append_boundary_1d(u1)
    name = f'1D Advection classical nx={nx} na={na} T={T}'
    file_path, fig_path_black, fig_path_white = plot_save(name, x, [u], [u1])

    # Qiskit 构造线路
    qc = qiskit_circuit_classical(nx=np.log2(A.shape[0]))
    circuit_path = plot_circuit(name, qc, figFormat='svg')

    return file_path, fig_path_black, fig_path_white, circuit_path

def blackScholes(parameters, reference=False):
    """
    求解Black Scholes方程的函数
    参数:
    parameters: 字典的列表
    按顺序为：方程参数，边界条件，初始条件，数值方法，薛定谔方程参数

    返回:
    x: 空间网格
    u: 薛定谔化计算得到的解
    u1: 直接矩阵计算得到的解
    """
    # 解析参数

    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析方程特有参数
    r = eq.parameters['r']
    sigma = eq.parameters['σ']
    K = eq.parameters['K']
    r, sigma, K = float(r), float(sigma), float(K)

    L1 = eq.parameters.get('L1', np.log(1e-4))
    L2 = eq.parameters.get('L2', np.log(10 * K))

    Nx = 2**nx
    dx = (L2 - L1) / (Nx + 1)
    x = np.arange(L1 + dx , L2, step=dx)
    if not reference:
        logCallback(0, START_CONSTRUCT_MATRIX)
    
    u0 = f0(x)
    scale_b = K * (0.5 * sigma**2 / (dx**2) + 0.25 * (-sigma**2 + 2 * r) / dx)
    u0 = np.concatenate((u0, np.ones(Nx) * scale_b))

    A1, b1 = first_order_derivative(N=Nx, dx=dx)
    A2, b2 = second_order_derivative(N=Nx, dx=dx)
    A = (r - 0.5 * sigma**2) * A1 + 0.5 * sigma**2 * A2
    A.resize(2 * Nx, 2 * Nx)
    A = A + sp.csc_matrix(([-1], ([Nx-1], [2*Nx-1])), shape=(2 * Nx, 2 * Nx))
    A = A - r * sp.eye(2 * Nx)

    dim, A, u0 = pre_processing(A, u0)
    dim = dim // 2
    
    u1 = matrix_exponential(A=A, u0=u0, T=T)
    u1 = u1[:dim] + np.exp(x)
    if reference: 
        # return u1 as reference solution
        return u1
    
    if not reference:
        logCallback(0, START_CALCULATION)
    u = schro_classical(A=A, u0=u0, T=T, R=R, na=na, order=order, point=point)
    u = u[:dim] + np.exp(x)
    if not reference:
        logCallback(0, COMPLETE)

    end = int((np.log(2*K)-L1) / dx)
    name = f'1D Black Scholes classical nx={nx} na={na} T={T}'
    file_path, fig_path_black, fig_path_white = plot_save(name, np.exp(x[:end]), [u[:end]], [u1[:end]], xlabel='S', ylabel=['Option Price'])

    # Qiskit 构造线路
    qc = qiskit_circuit_classical(nx=np.log2(A.shape[0]))
    circuit_path = plot_circuit(name, qc, figFormat='svg')

    return file_path, fig_path_black, fig_path_white, circuit_path

def elasticWave(parameters, reference=False):
    """
    求解elastic wave方程的函数
    参数:
    parameters: 字典的列表
    按顺序为：方程参数，边界条件，初始条件，数值方法，薛定谔方程参数

    返回:
    x: 空间网格
    u: 薛定谔化计算得到的解
    u1: 直接矩阵计算得到的解
    """
    
    # 解析参数
    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析方程特有参数
    rho = eq.parameters['ρ']
    lamb = eq.parameters['λ']
    mu = eq.parameters['μ']
    rho, lamb, mu = float(rho), float(lamb), float(mu)
    f0 = eq.ic.funcs.get('σ0(x)')
    f1 = eq.ic.funcs.get('v0(x)')


    Nx = 2**nx
    dx = L / Nx
    x = np.arange(0, L, step=dx)
    if not reference:
        logCallback(0, START_CONSTRUCT_MATRIX)
    
    sigma0 = f0(x)
    v0 = f1(x)
    if isinstance(v0, (int, float)):
        v0 = np.ones_like(x) * v0
    u0 = np.concatenate((v0, sigma0))

    A1, b1 = first_order_derivative(N=Nx, dx=dx, boundary_condition=bd, scheme=scheme)
    zero_block = sp.csc_matrix((Nx, Nx))  # 零矩阵，与 A 同维度
    A = sp.bmat([[zero_block, A1/rho], [A1*(lamb + 2*mu), zero_block]], format='csc')

    b = None
    if source is not None:
        b = np.zeros(2 * Nx)
        b[:Nx] = source(x) / rho

    dim, A, u0 = pre_processing(A, u0, b=b)
    dim = dim // 2
    
    u1 = matrix_exponential(A=A, u0=u0, T=T)
    v1 = u1[:dim]
    sigma1 = u1[dim:dim*2]
    if reference: 
        # return v1, sigma1 as reference solution
        return v1, sigma1
    else:
        logCallback(0, START_CALCULATION)
    u = schro_classical(A=A, u0=u0, T=T, R=R, na=na, order=order, point=point)
    v = u[:dim]
    sigma = u[dim:dim*2]
    if not reference:
        logCallback(0, COMPLETE)

    # v_file_path, v_fig_path = plot_save(x, nx, na, T, v, v1, 'elasticWave v')
    # sigma_file_path, sigma_fig_path = plot_save(x, nx, na, T, sigma, sigma1, 'elasticWave $sigma$')
    name = f'1D Elastic wave classical nx={nx} na={na} T={T}'
    file_path, fig_path_black, fig_path_white = plot_save(name, x, [v, sigma], [v1, sigma1], ['v', '$\\sigma$'])

    # Qiskit 构造线路
    qc = qiskit_circuit_classical(nx=np.log2(A.shape[0]))
    circuit_path = plot_circuit(name, qc, figFormat='svg')

    return file_path, fig_path_black, fig_path_white, circuit_path


# def burgers(parameters, reference=False):
#     """
#     求解burgers方程的函数
#     参数:
#     parameterss: 字典的列表
#     按顺序为：方程参数，边界条件，初始条件，数值方法，薛定谔方程参数

#     返回:
#     x: 空间网格
#     u: 薛定谔化计算得到的解
#     u1: 直接矩阵计算得到的解
#     """
    
#     # 解析参数
#     eq = Equation(parameters)
#     bd = eq.bc.type
#     scheme = eq.scheme
#     ic = eq.ic.type

#     L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

#     # 解析方程特有参数
#     nu = float(eq.parameters['nu']) #粘性项系数
#     nl = int(eq.schrodinger.get('nl', 30))


#     Nx = 2**nx
#     dx = L / (Nx + 1)
#     x = np.arange(dx, L, dx)
#     l_vec = np.linspace(-1,1,nl)
#     if ic == 'Gaussian' or ic == 'discontinuous':
#         nl = 20
#         l_vec = np.linspace(0.0001, 1, nl)
#     dl = 1/(nl-1)
#     v=0
#     v2=0
#     v_norm=0
#     v2_norm=0



#     if bd == 'periodic':
#         dx = L / Nx
#         x = np.arange(0, L, dx)
    
#     if not reference:
#         logCallback(0, START_CONSTRUCT_MATRIX)
#     u0 = f0(x)

    
#     # A0, b0 = second_order_derivative(N=Nx, dx=dx, boundary_condition=bd, g1=g1, g2=g2)
    
    
#     if reference: 
#         for l in l_vec:
#             if scheme == 'upwind':
#                 if l > 0:
#                     scheme = 'forward'
#                 else:
#                     scheme = 'backward'
#             A0, b0 = first_order_derivative(N=Nx, dx=dx, boundary_condition=bd, scheme=scheme)
#             A1, b1 = second_order_derivative(N=Nx, dx=dx, boundary_condition=bd)

#             A = A0.T * l + A1 * nu
#             b = b0 * l + b1 * nu
#             dim, A, u0 = pre_processing(A, u0, b)
#             phi=l*np.ones(u0.size)-u0
#             w = 0.1
#             # the numerical simulation of Delta function,which \beta(x/w)=1/(2w)(1+cos(pi*x/w))
#             psi=np.where(abs(phi) > w,0,(1/w/2)*(1+np.cos(np.pi*phi/w)) )
            
#             u1_l = matrix_exponential(A=A, u0=psi, T=T)
#             u1_l = u1_l[:dim]
            
#             v2=v2+l*u1_l*dl
#             v2_norm = v2_norm+u1_l*dl
#             if scheme=='backward' or scheme=='forward':
#                 scheme = 'upwind'
#         u1=v2/v2_norm
#         # return u1 as reference solution
#         return u1
    
#     if not reference:
#         logCallback(0, START_CALCULATION)
#     for l in l_vec:
#         if scheme == 'upwind':
#             if l > 0:
#                 scheme = 'forward'       
#             else:
#                 scheme = 'backward'           
#         A0, b0 = first_order_derivative(N=Nx, dx=dx, boundary_condition=bd, scheme=scheme)
#         A1, b1 = second_order_derivative(N=Nx, dx=dx, boundary_condition=bd)

#         A = A0.T * l + A1 * nu
#         b = b0 * l + b1 * nu
#         dim, A, u0 = pre_processing(A, u0, b)
#         phi=l*np.ones(u0.size)-u0
#         w = 0.1
#         # the numerical simulation of Delta function,which \beta(x/w)=1/(2w)(1+cos(pi*x/w))
#         psi=np.where(abs(phi) > w,0,(1/w/2)*(1+np.cos(np.pi*phi/w)) )
 
#         u1_l = matrix_exponential(A=A, u0=psi, T=T)
#         u1_l = u1_l[:dim]
#         u_l = schro_classical(A=A, u0=psi, T=T, R=R, na=na, order=order, point=point)
#         u_l = u_l[:dim]
#         v=v+l*u_l*dl
#         v_norm =v_norm+u_l*dl
#         v2=v2+l*u1_l*dl
#         v2_norm = v2_norm+u1_l*dl
#         if scheme=='backward' or scheme=='forward':
#             scheme = 'upwind'
#     u=v/v_norm
#     u1=v2/v2_norm
   
#     if not reference:
#         logCallback(0, COMPLETE)

#     name = f'1D Burgers classical nx={nx} na={na} T={T}'
#     file_path, fig_path = plot_save(name, x, [u], [u1])

#     # Qiskit 构造线路
#     qc = qiskit_circuit_classical(nx=np.log2(A.shape[0]))
#     circuit_path = plot_circuit(name, qc, figFormat='svg')

#     return [file_path], [fig_path], circuit_path

def burgers(parameters, reference=False):
    """
    求解burgers方程的函数
    参数:
    parameterss: 字典的列表
    按顺序为：方程参数，边界条件，初始条件，数值方法，薛定谔方程参数

    返回:
    x: 空间网格
    u: 薛定谔化计算得到的解
    u1: 直接矩阵计算得到的解
    """
    
    # 解析参数
    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme
    ic = eq.ic.type

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析方程特有参数
    nu = float(eq.parameters['ν']) #粘性项系数
    nl = int(eq.schrodinger.get('nl', 30))


    Nx = 2**nx
    dx = L / (Nx + 1)
    x = np.arange(dx, L, dx)
    



    if bd == 'periodic':
        dx = L / Nx
        x = np.arange(0, L, dx)
    
    if not reference:
        logCallback(0, START_CONSTRUCT_MATRIX)
        
    u0 = f0(x)
    I = cumulative_trapezoid(u0, x, initial=0.0)  # shape (N,)
    # 构造 phi0 = exp( -I / (2*nu) )
    exponent = -I / (2.0 * nu)
    exponent = exponent - np.max(exponent)  # 使最大指数为 0，phi0 <= 1
    
    phi0 = np.exp(exponent)

    # 理论上 phi0 > 0，但数值上可能有极小值，确保正定
    phi0 = np.clip(phi0, 1e-300, np.inf)
    
    # A0, b0 = second_order_derivative(N=Nx, dx=dx, boundary_condition=bd, g1=g1, g2=g2)
    # bd = 'dirichlet'
    # g1 = phi0[0]
    # g2 = phi0[-1]
    A0, b0 = second_order_derivative(N=Nx, dx=dx, boundary_condition=bd, g1=eq.bc.left_value, g2=eq.bc.right_value)
    if not reference:
        logCallback(0, COMPLETE)


    A = A0 * nu
    b = b0 * nu 
    dim, A, u0 = pre_processing(A, phi0, b)
    phi1 = matrix_exponential(A=A, u0=u0, T=T, implicit=True)
    phi1 = phi1[:dim]
    phi_x_over_phi = np.empty_like(phi1)
    # 处理任意维度：只对最后一个维度（空间）求导
    # 使用 np.gradient 可以自动处理多维，但为了控制边界格式，我们手动实现
    if phi1.ndim == 1:
        N = len(x)
        # 内部点：中心差分
        phi_x_over_phi[1:-1] = (phi1[2:] - phi1[:-2]) / (2 * dx) / phi1[1:-1]
        # 边界：二阶单侧差分
        if N >= 3:
            phi_x_over_phi[0] = (-3*phi1[0] + 4*phi1[1] - phi1[2]) / (2 * dx) / phi1[0]
            phi_x_over_phi[-1] = (3*phi1[-1] - 4*phi1[-2] + phi1[-3]) / (2 * dx) / phi1[-1]
        else:
            # 退化情况（N<3），用一阶差分
            phi_x_over_phi[0] = (phi1[1] - phi1[0]) / dx / phi1[0]
            phi_x_over_phi[-1] = (phi1[-1] - phi1[-2]) / dx / phi1[-1]
    else:
        # 多时间层：沿最后一个轴操作
        N = x.size
        # 内部点
        phi_x_over_phi[..., 1:-1] = (phi1[..., 2:] - phi1[..., :-2]) / (2 * dx) / phi1[..., 1:-1]
        # 边界
        if N >= 3:
            phi_x_over_phi[..., 0] = (-3*phi1[..., 0] + 4*phi1[..., 1] - phi1[..., 2]) / (2 * dx) / phi[..., 0]
            phi_x_over_phi[..., -1] = (3*phi1[..., -1] - 4*phi1[..., -2] + phi1[..., -3]) / (2 * dx) / phi[..., -1]
        else:
            phi_x_over_phi[..., 0] = (phi1[..., 1] - phi1[..., 0]) / dx / phi1[..., 0]
            phi_x_over_phi[..., -1] = (phi1[..., -1] - phi1[..., -2]) / dx / phi1[..., -1]

    u1 = -2.0 * nu * phi_x_over_phi
    if reference: 
        # return u1 as reference solution
        
        return u1
    
    if not reference:
        logCallback(0, START_CALCULATION)
    phi = schro_classical(A=A, u0=u0, T=T, R=R, na=na, order=order, point=point)
    phi = phi[:dim]
    phi_x_over_phi = np.empty_like(phi)

    # 处理任意维度：只对最后一个维度（空间）求导
    # 使用 np.gradient 可以自动处理多维，但为了控制边界格式，我们手动实现
    if phi.ndim == 1:
        N = len(x)
        # 内部点：中心差分
        phi_x_over_phi[1:-1] = (phi[2:] - phi[:-2]) / (2 * dx) / phi[1:-1]
        # 边界：二阶单侧差分
        if N >= 3:
            phi_x_over_phi[0] = (-3*phi[0] + 4*phi[1] - phi[2]) / (2 * dx) / phi[0]
            phi_x_over_phi[-1] = (3*phi[-1] - 4*phi[-2] + phi[-3]) / (2 * dx) / phi[-1]
        else:
            # 退化情况（N<3），用一阶差分
            phi_x_over_phi[0] = (phi[1] - phi[0]) / dx / phi[0]
            phi_x_over_phi[-1] = (phi[-1] - phi[-2]) / dx / phi[-1]
    else:
        # 多时间层：沿最后一个轴操作
        N = x.size
        # 内部点
        phi_x_over_phi[..., 1:-1] = (phi[..., 2:] - phi[..., :-2]) / (2 * dx) / phi[..., 1:-1]
        # 边界
        if N >= 3:
            phi_x_over_phi[..., 0] = (-3*phi[..., 0] + 4*phi[..., 1] - phi[..., 2]) / (2 * dx) / phi[..., 0]
            phi_x_over_phi[..., -1] = (3*phi[..., -1] - 4*phi[..., -2] + phi[..., -3]) / (2 * dx) / phi[..., -1]
        else:
            phi_x_over_phi[..., 0] = (phi[..., 1] - phi[..., 0]) / dx / phi[..., 0]
            phi_x_over_phi[..., -1] = (phi[..., -1] - phi[..., -2]) / dx / phi[..., -1]

    u = -2.0 * nu * phi_x_over_phi

    if not reference:
        logCallback(0, COMPLETE)

    name = f'1D Burgers classical nx={nx} na={na} T={T}'
    file_path, fig_path_black, fig_path_white = plot_save(name, x, [u], [u1])

    # Qiskit 构造线路
    qc = qiskit_circuit_classical(nx=np.log2(A.shape[0]))
    circuit_path = plot_circuit(name, qc, figFormat='svg')

    return file_path, fig_path_black, fig_path_white, circuit_path

# def burgers2d(parameters, reference=False):
#     """
#     求解2Dburgers方程的函数
#     参数:
#     parameterss: 字典的列表
#     按顺序为：方程参数，边界条件，初始条件，数值方法，薛定谔方程参数

#     返回:
#     x: 空间网格
#     u: 薛定谔化计算得到的解
#     u1: 直接矩阵计算得到的解
#     """
    
#     # 解析参数
#     eq = Equation(parameters)
#     bd = eq.bc.type
#     scheme = eq.scheme
#     ic = eq.ic.type

#     L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

#     # 解析方程特有参数
#     nu = float(eq.parameters['nu']) #粘性项系数


#     Nx = 2**nx
#     dx = L / (Nx + 1)
#     x = np.arange(dx, L, dx)
#     y = np.arange(dx, L, dx)
#     if bd == 'periodic':
#         dx = L / Nx
#         x = np.arange(0, L, dx)
#         y = np.arange(0, L, dx)
    
#     if not reference:
#         logCallback(0, START_CONSTRUCT_MATRIX)
#     u0 = f0(x[:,None], y[None,:]) 
#     # u0 = u0.flatten()
#     # print(u0)
#     integral_x = cumulative_trapezoid(u0, x, initial=0.0, axis=1)
#     v0_at_x0 = u0[:, 0]  # shape (Ny,)
#     integral_y_at_x0 = cumulative_trapezoid(v0_at_x0, y, initial=0.0)  # shape (Ny,)
#     psi0 = -(integral_x + integral_y_at_x0[:, None])
#     exponent = -psi0 / (2.0 * nu)
#     exponent = exponent - np.max(exponent)

#     phi0 = np.exp(exponent)
#     phi0 = np.clip(phi0, 1e-15, None)  # 保证正定
#     phi0 = phi0.flatten()
#     # A0, b0 = second_order_derivative(N=Nx, dx=dx, boundary_condition=bd, g1=g1, g2=g2)
    
    
#     A0, b0 = second_order_derivative(N=Nx, dx=dx, boundary_condition=bd, g1=eq.bc.left_value, g2=eq.bc.right_value)
#     if not reference:
#         logCallback(0, COMPLETE)


#     A = nu * sp.kron(A0, sp.eye(Nx)) + nu * sp.kron(sp.eye(Nx), A0)
#     b = nu * np.kron(b0, np.ones(Nx)) + nu * np.kron(np.ones(Nx), b0)
#     dim, A, u0 = pre_processing(A, phi0, b)
#     phi1 = matrix_exponential(A=A, u0=u0, T=T, implicit=True)
#     phi1 = phi1[:dim].reshape((Nx, Nx))
#     phi_x_over_phi = np.empty_like(phi1)

#     # 处理任意维度：只对最后一个维度（空间）求导
#     # 使用 np.gradient 可以自动处理多维，但为了控制边界格式，我们手动实现
#     if phi1.ndim == 1:
#         N = len(x)
#         # 内部点：中心差分
#         phi_x_over_phi[1:-1] = (phi1[2:] - phi1[:-2]) / (2 * dx) / phi1[1:-1]
#         # 边界：二阶单侧差分
#         if N >= 3:
#             phi_x_over_phi[0] = (-3*phi1[0] + 4*phi1[1] - phi1[2]) / (2 * dx) / phi1[0]
#             phi_x_over_phi[-1] = (3*phi1[-1] - 4*phi1[-2] + phi1[-3]) / (2 * dx) / phi1[-1]
#         else:
#             # 退化情况（N<3），用一阶差分
#             phi_x_over_phi[0] = (phi1[1] - phi1[0]) / dx / phi1[0]
#             phi_x_over_phi[-1] = (phi1[-1] - phi1[-2]) / dx / phi1[-1]
#     else:
#         # 多时间层：沿最后一个轴操作
#         N = x.size
#         # 内部点
#         phi_x_over_phi[..., 1:-1] = (phi1[..., 2:] - phi1[..., :-2]) / (2 * dx) / phi1[..., 1:-1]
#         # 边界
#         if N >= 3:
#             phi_x_over_phi[..., 0] = (-3*phi1[..., 0] + 4*phi1[..., 1] - phi1[..., 2]) / (2 * dx) / phi1[..., 0]
#             phi_x_over_phi[..., -1] = (3*phi1[..., -1] - 4*phi1[..., -2] + phi1[..., -3]) / (2 * dx) / phi1[..., -1]
#         else:
#             phi_x_over_phi[..., 0] = (phi1[..., 1] - phi1[..., 0]) / dx / phi1[..., 0]
#             phi_x_over_phi[..., -1] = (phi1[..., -1] - phi1[..., -2]) / dx / phi1[..., -1]

#     u1 = -2.0 * nu * phi_x_over_phi
#     if reference: 
#         # return u1 as reference solution
        
#         return u1
    
#     if not reference:
#         logCallback(0, START_CALCULATION)
#     phi = schro_classical(A=A, u0=u0, T=T, R=R, na=na, order=order, point=point)
#     phi = phi[:dim].reshape((Nx,Nx))
#     phi_x_over_phi = np.empty_like(phi)

#     # 处理任意维度：只对最后一个维度（空间）求导
#     # 使用 np.gradient 可以自动处理多维，但为了控制边界格式，我们手动实现
#     if phi.ndim == 1:
#         N = len(x)
#         # 内部点：中心差分
#         phi_x_over_phi[1:-1] = (phi[2:] - phi[:-2]) / (2 * dx) / phi[1:-1]
#         # 边界：二阶单侧差分
#         if N >= 3:
#             phi_x_over_phi[0] = (-3*phi[0] + 4*phi[1] - phi[2]) / (2 * dx) / phi[0]
#             phi_x_over_phi[-1] = (3*phi[-1] - 4*phi[-2] + phi[-3]) / (2 * dx) / phi[-1]
#         else:
#             # 退化情况（N<3），用一阶差分
#             phi_x_over_phi[0] = (phi[1] - phi[0]) / dx / phi[0]
#             phi_x_over_phi[-1] = (phi[-1] - phi[-2]) / dx / phi[-1]
#     else:
#         # 多时间层：沿最后一个轴操作
#         N = x.size
#         # 内部点
#         phi_x_over_phi[..., 1:-1] = (phi[..., 2:] - phi[..., :-2]) / (2 * dx) / phi[..., 1:-1]
#         # 边界
#         if N >= 3:
#             phi_x_over_phi[..., 0] = (-3*phi[..., 0] + 4*phi[..., 1] - phi[..., 2]) / (2 * dx) / phi[..., 0]
#             phi_x_over_phi[..., -1] = (3*phi[..., -1] - 4*phi[..., -2] + phi[..., -3]) / (2 * dx) / phi[..., -1]
#         else:
#             phi_x_over_phi[..., 0] = (phi[..., 1] - phi[..., 0]) / dx / phi[..., 0]
#             phi_x_over_phi[..., -1] = (phi[..., -1] - phi[..., -2]) / dx / phi[..., -1]

#     u = -2.0 * nu * phi_x_over_phi

#     if not reference:
#         logCallback(0, COMPLETE)

#     name = f'2D Burgers classical nx={nx} na={na} T={T}'
#     file_path, fig_path = new_plot2d_save(name, x, y, [u], [u1])

#     # Qiskit 构造线路
#     qc = qiskit_circuit_classical(nx=nx, dim=2)
#     circuit_path = plot_circuit(name, qc, figFormat='svg')
    
#     if not isinstance(fig_path, list):
#         fig_path = [fig_path]
#     if not isinstance(file_path, list):
#         file_path = [file_path]

#     return file_path, fig_path, circuit_path

def burgers2d(parameters, reference=False):
    """
    求解2Dburgers方程的函数
    参数:
    parameterss: 字典的列表
    按顺序为：方程参数，边界条件，初始条件，数值方法，薛定谔方程参数

    返回:
    x: 空间网格
    u: 薛定谔化计算得到的解
    u1: 直接矩阵计算得到的解
    """
    
    # 解析参数
    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme
    ic = eq.ic.type

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析方程特有参数
    nu = float(eq.parameters['ν']) #粘性项系数


    Nx = 2**nx
    dx = L / (Nx + 1)
    x = np.arange(dx, L, dx)
    y = np.arange(dx, L, dx)
    if bd == 'periodic':
        dx = L / Nx
        x = np.arange(0, L, dx)
        y = np.arange(0, L, dx)
    
    nl = int(eq.schrodinger.get('nl', 15))
    l_vec = np.linspace(-1,1,nl)
    if ic == 'Gaussian' or ic == 'discontinuous':
        nl = 20
        l_vec = np.linspace(0.0001, 1, nl)
    dl = 1/(nl-1)
    v=0
    v2=0
    v_norm=0
    v2_norm=0

    if not reference:
        logCallback(0, START_CONSTRUCT_MATRIX)
    u0 = f0(x[:,None], y[None,:]) 
    u0 = u0.flatten()
    
    if reference: 
        for l in l_vec:
            if scheme == 'upwind':
                if l > 0:
                    scheme = 'forward'
                else:
                    scheme = 'backward'
            A0, b0 = first_order_derivative(N=Nx, dx=dx, boundary_condition=bd, scheme=scheme)
            A1, b1 = second_order_derivative(N=Nx, dx=dx, boundary_condition=bd)

            A = sp.kron(A0.T, sp.eye(Nx)) * l + sp.kron(A1, sp.eye(Nx)) * nu + sp.kron(sp.eye(Nx), A0.T) * l + sp.kron(sp.eye(Nx), A1) * nu
            b = sp.kron(b0, np.ones(Nx)) * l + sp.kron(b1, np.ones(Nx)) * nu + sp.kron( np.ones(Nx), b0) * l + sp.kron(np.ones(Nx), b1) * nu
            # dim, A, u0 = pre_processing(A, u0, b)
            dim = u0.shape[0]
            phi=l*np.ones(u0.size)-u0
            w = 0.1
            # the numerical simulation of Delta function,which \beta(x/w)=1/(2w)(1+cos(pi*x/w))
            psi=np.where(abs(phi) > w,0,(1/w/2)*(1+np.cos(np.pi*phi/w)) )
            
            u1_l = matrix_exponential(A=A, u0=psi, T=T)
            u1_l = u1_l[:dim]
            
            v2=v2+l*u1_l*dl
            v2_norm = v2_norm+u1_l*dl
            if scheme=='backward' or scheme=='forward':
                scheme = 'upwind'
        u1=v2/v2_norm
        u1= u1.reshape((Nx, Nx))
        # return u1 as reference solution
        return u1
    
    # A0, b0 = second_order_derivative(N=Nx, dx=dx, boundary_condition=bd, g1=eq.bc.left_value, g2=eq.bc.right_value)
    if not reference:
        logCallback(0, COMPLETE)


    nn=0
    if not reference:
        logCallback(0, START_CALCULATION)
    for l in l_vec:
        if scheme == 'upwind':
            if l > 0:
                scheme = 'forward'       
            else:
                scheme = 'backward'           
        A0, b0 = first_order_derivative(N=Nx, dx=dx, boundary_condition=bd, scheme=scheme)
        A1, b1 = second_order_derivative(N=Nx, dx=dx, boundary_condition=bd)

        A = sp.kron(A0.T, sp.eye(Nx)) * l + sp.kron(A1, sp.eye(Nx)) * nu + sp.kron(sp.eye(Nx), A0.T) * l + sp.kron(sp.eye(Nx), A1) * nu
        b = sp.kron(b0, np.ones(Nx)) * l + sp.kron(b1, np.ones(Nx)) * nu + sp.kron( np.ones(Nx), b0) * l + sp.kron(np.ones(Nx), b1) * nu
        
        # dim, A, u0 = pre_processing(A, u0, b)
        # print(u0.shape[0])
        dim = u0.shape[0]
        phi=l*np.ones(u0.size)-u0
        w = 0.1
        # the numerical simulation of Delta function,which \beta(x/w)=1/(2w)(1+cos(pi*x/w))
        psi=np.where(abs(phi) > w,0,(1/w/2)*(1+np.cos(np.pi*phi/w)) )
        u1_l = matrix_exponential(A=A, u0=psi, T=T)
        u1_l = u1_l[:dim]
        u_l = schro_classical(A=A, u0=psi, T=T, R=R, na=na, order=order, point=point)
        u_l = u_l[:dim]
        v=v+l*u_l*dl
        v_norm =v_norm+u_l*dl
        v2=v2+l*u1_l*dl
        v2_norm = v2_norm+u1_l*dl
        if scheme=='backward' or scheme=='forward':
            scheme = 'upwind'
        nn=nn+1
        print(nn)
    u=v/v_norm
    u1=v2/v2_norm
    u = u.reshape((Nx, Nx))
    u1 = u1.reshape((Nx, Nx))
    if not reference:
        logCallback(0, COMPLETE)
    u, x, y = eq.bc.append_boundary_2d(u, x, y)
    u1 = eq.bc.append_boundary_2d(u1)
    name = f'2D Burgers classical nx={nx} na={na} T={T}'
    file_path, fig_path_black, fig_path_white = new_plot2d_save(name, x, y, [u], [u1])

    # Qiskit 构造线路
    qc = qiskit_circuit_classical(nx=nx, dim=2)
    circuit_path = plot_circuit(name, qc, figFormat='svg')
    
    return file_path, fig_path_black, fig_path_white, circuit_path

def traffic(parameters, reference=False):
    """
    求解traffic flow的函数
    参数:
    parameterss: 字典的列表
    按顺序为：方程参数，边界条件，初始条件，数值方法，薛定谔方程参数

    返回:
    x: 空间网格
    u: 薛定谔化计算得到的解
    u1: 直接矩阵计算得到的解
    """
    
    # 解析参数
    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme
    ic = eq.ic.type

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析方程特有参数
    nl = int(eq.schrodinger.get('nl', 30))
    u = sympy.symbols('u')
    flow = sympy.sympify(eq.funcStr['g(u)'])
    flowx = sympy.diff(flow, u)
    fx = sympy.lambdify(u, flowx, 'numpy')

    Nx = 2**nx
    dx = L / (Nx + 1)
    x = np.arange(dx, L, dx)
    l_vec = np.linspace(-1,1,nl)

    
    dl = 1/(nl-1)
    v=0
    v2=0
    v_norm=0
    v2_norm=0



    if bd == 'periodic':
        dx = L / Nx
        x = np.arange(0, L, dx)
    elif bd == 'dirichlet':
        g1=eq.bc.left_value
        g2=eq.bc.right_value
    
    if not reference:
        logCallback(0, START_CONSTRUCT_MATRIX)
    u0 = f0(x)
    
    # A0, b0 = second_order_derivative(N=Nx, dx=dx, boundary_condition=bd, g1=g1, g2=g2)
    
    
    if reference: 
        mark_bd=0
        for l in l_vec:
            fxl = fx(l)
            if scheme == 'upwind':
                if fxl > 0:
                    scheme = 'forward'
                else:
                    scheme = 'backward'
            
            phi=l*np.ones(u0.size)-u0
            if bd == 'dirichlet':
                phi[0]=l-g1
                phi[-1]=l-g2
                mark_bd = 1
            w = 0.1
            # the numerical simulation of Delta function,which \beta(x/w)=1/(2w)(1+cos(pi*x/w))
            psi=np.where(abs(phi) > w,0,(1/w/2)*(1+np.cos(np.pi*phi/w)) )
            if  psi[0]!=psi[-1]:
                bd = 'dirichlet'
                A0, b0 = first_order_derivative(N=Nx, dx=dx, boundary_condition=bd, scheme=scheme, g1 = psi[0], g2 = psi[-1])
            else:
                bd = 'periodic'
                A0, b0 = first_order_derivative(N=Nx, dx=dx, boundary_condition=bd, scheme=scheme)
            A = A0.T * fxl 
            b = b0 * fxl 
            dim, A, psi = pre_processing(A, u0=psi, b=b)
            
            u1_l = matrix_exponential(A=A, u0=psi, T=T)
            u1_l = u1_l[:dim]
            
            v2=v2+l*u1_l*dl
            v2_norm = v2_norm+u1_l*dl
            if scheme=='backward' or scheme=='forward':
                scheme = 'upwind'
                
            if mark_bd ==1 :
                bd = 'dirichlet'
        u1=v2/v2_norm
        # return u1 as reference solution
        return u1
    
    if not reference:
        logCallback(0, START_CALCULATION)

    mark_bd=0
    for l in l_vec:
        fxl = fx(l)
        if scheme == 'upwind':
            if fxl > 0:
                scheme = 'forward'       
            else:
                scheme = 'backward'           
        # A0, b0 = first_order_derivative(N=Nx, dx=dx, boundary_condition=bd, scheme=scheme)
        # A = A0.T * fxl 
        # b = b0 * fxl 
        # dim, A, u0 = pre_processing(A, u0, b)
        # phi=l*np.ones(u0.size)-u0
        # w = 0.1
        # # the numerical simulation of Delta function,which \beta(x/w)=1/(2w)(1+cos(pi*x/w))
        # psi=np.where(abs(phi) > w,0,(1/w/2)*(1+np.cos(np.pi*phi/w)) )

        phi=l*np.ones(u0.size)-u0
        if bd == 'dirichlet':
            phi[0]=l-g1
            phi[-1]=l-g2
            mark_bd = 1
        w = 0.1
        # the numerical simulation of Delta function,which \beta(x/w)=1/(2w)(1+cos(pi*x/w))
        psi=np.where(abs(phi) > w,0,(1/w/2)*(1+np.cos(np.pi*phi/w)) )
        if  psi[0]!=psi[-1]:
            bd = 'dirichlet'
            A0, b0 = first_order_derivative(N=Nx, dx=dx, boundary_condition=bd, scheme=scheme, g1 = psi[0], g2 = psi[-1])
        else:
            bd = 'periodic'
            A0, b0 = first_order_derivative(N=Nx, dx=dx, boundary_condition=bd, scheme=scheme)
        A = A0.T * fxl 
        b = b0 * fxl 
        dim, A, psi = pre_processing(A, u0=psi, b=b)
        
        u1_l = matrix_exponential(A=A, u0=psi, T=T)
        u1_l = u1_l[:dim]
        u_l = schro_classical(A=A, u0=psi, T=T, R=R, na=na, order=order, point=point)
        u_l = u_l[:dim]
        v=v+l*u_l*dl
        v_norm =v_norm+u_l*dl
        v2=v2+l*u1_l*dl
        v2_norm = v2_norm+u1_l*dl
        if scheme=='backward' or scheme=='forward':
            scheme = 'upwind'
        if mark_bd ==1 :
            bd = 'dirichlet'
    u=v/v_norm
    u1=v2/v2_norm
   
    if not reference:
        logCallback(0, COMPLETE)

    name = f'1D Traffic Flow classical nx={nx} na={na} T={T}'
    file_path, fig_path_black, fig_path_white = plot_save(name, x, [u], [u1])

    # Qiskit 构造线路
    qc = qiskit_circuit_classical(nx=np.log2(A.shape[0]))
    circuit_path = plot_circuit(name, qc, figFormat='svg')

    return file_path, fig_path_black, fig_path_white, circuit_path



def hamiltonjacobi(parameters, reference=False):
    """
    求解Hamilton Jacobi方程的函数
    参数:
    parameterss: 字典的列表
    按顺序为：方程参数，边界条件，初始条件，数值方法，薛定谔方程参数

    返回:
    x: 空间网格
    u: 薛定谔化计算得到的解
    u1: 直接矩阵计算得到的解
    """
    
    # 解析参数
    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme
    ic = eq.ic.type

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析方程特有参数
    nl = int(eq.schrodinger.get('nl', 4))
    u = sympy.symbols('u')
    x = sympy.symbols('x')
    hj = sympy.sympify(eq.funcStr['H(u,x)'])
    hj_p = sympy.diff(hj, u)
    hj_x = sympy.diff(hj, x)
    hjp = sympy.lambdify(u, hj_p, 'numpy')
    hjx = sympy.lambdify(x, hj_x, 'numpy')


    Nx = 2**nx
    Nl = 2**nl
    dx = L / (Nx + 1)
    x = np.arange(dx, L, dx)
    l_vec = np.linspace(-1,1,Nl)

    if ic == 'Gaussian' or 'discontinuous':
        nl = 4
        Nl = 2**nl
        l_vec = np.linspace(0.0001, 1, Nl)
    dl = 1/(Nl-1)
    v=0
    v2=0
    v_norm=0
    v2_norm=0



    if bd == 'periodic':
        dx = L / Nx
        x = np.arange(0, L, dx)
    
    if not reference:
        logCallback(0, START_CONSTRUCT_MATRIX)
    u0 = f0(x)

    Ax = np.empty((0,0))
    Ap = np.empty((0,0))
    bx = np.array([])
    bp = np.array([])
    # new ic
    psi0 = []

    # A0, b0 = second_order_derivative(N=Nx, dx=dx, boundary_condition=bd, g1=g1, g2=g2)
    
    

    if reference: 
        for l in l_vec:
            hjpl = hjp(l)
            if scheme == 'upwind':
                if hjpl > 0:
                    scheme = 'forward'       
                else:
                    scheme = 'backward'           
            A0, b0 = first_order_derivative(N=Nx, dx=dx, boundary_condition=bd, scheme=scheme)
            A = A0.T * hjpl 
            b = b0 * hjpl 
            Ax = block_diag((Ax, A))
            bx = np.concatenate((bx, b))
            if scheme=='backward' or scheme=='forward':
                scheme = 'upwind'
            ## 处理初值
            phi=l*np.ones(u0.size)-u0
            w = 0.1
            # the numerical simulation of Delta function,which \beta(x/w)=1/(2w)(1+cos(pi*x/w))
            psi=np.where(abs(phi) > w,0,(1/w/2)*(1+np.cos(np.pi*phi/w)) )
            psi0.extend(psi)

        psi = np.array(psi0)
        
        hjxx = sp.diags(hjx(x))
        ## 暂时使用中心差分对p方向进行离散        
        A0, b0 = first_order_derivative(N=Nl, dx=dl, boundary_condition=bd, scheme=scheme)
        Ap = sp.kron(hjxx, A0)
        bp = np.kron(np.ones(Nx),b0)

        A = Ax-Ap
        b = bx-bp
        dim, A, u0 = pre_processing(A=A, u0=psi, b=b)
        

        u1 = matrix_exponential(A=A, u0=u0, T=T)
        u1 = u1[:dim]
        u1_res = u1.reshape(Nl, Nx)
        v2=np.dot(l_vec, u1_res)
        v2_norm = u1_res.sum(axis = 0)
        u1=v2/v2_norm
        # return u1 as reference solution
        return u1
    
   


    if not reference:
        logCallback(0, START_CALCULATION)
    for l in l_vec:
        hjpl = hjp(l)
        if scheme == 'upwind':
            if hjpl > 0:
                scheme = 'forward'       
            else:
                scheme = 'backward'           
        A0, b0 = first_order_derivative(N=Nx, dx=dx, boundary_condition=bd, scheme=scheme)
        A = A0.T * hjpl 
        b = b0 * hjpl 
        Ax = block_diag((Ax, A))
        bx = np.concatenate((bx, b))
        if scheme=='backward' or scheme=='forward':
            scheme = 'upwind'
        ## 处理初值
        phi=l*np.ones(u0.size)-u0
        w = 0.1
        # the numerical simulation of Delta function,which \beta(x/w)=1/(2w)(1+cos(pi*x/w))
        psi=np.where(abs(phi) > w,0,(1/w/2)*(1+np.cos(np.pi*phi/w)) )
        psi0.extend(psi)

    psi = np.array(psi0)
    
    hjxx = sp.diags(hjx(x))
    ## 暂时使用中心差分对p方向进行离散        
    A0, b0 = first_order_derivative(N=Nl, dx=dl, boundary_condition=bd, scheme=scheme)
    Ap = sp.kron(hjxx, A0)
    bp = np.kron(np.ones(Nx),b0)

    A = Ax-Ap
    b = bx-bp
    dim, A, psi0 = pre_processing(A=A, u0=psi, b=b)
    

    u1 = matrix_exponential(A=A, u0=psi0, T=T)
    u1 = u1[:dim]
    u = schro_classical(A=A, u0=psi0, T=T, R=R, na=na, order=order, point=point)
    u = u[:dim]
    u_res = u.reshape(Nl, Nx)
    u1_res = u1.reshape(Nl, Nx)
    v = np.dot(l_vec, u_res)
    v_norm = u_res.sum(axis = 0)
    v2=np.dot(l_vec, u1_res)
    v2_norm = u1_res.sum(axis = 0)
    
    u=v/v_norm
    u1=v2/v2_norm



    if not reference:
        logCallback(0, COMPLETE)

    name = f'1D Hamilton Jacobi classical nx={nx} na={na} T={T}'
    file_path, fig_path_black, fig_path_white = plot_save(name, x, [u], [u1])

    # Qiskit 构造线路
    qc = qiskit_circuit_classical(nx=np.log2(A.shape[0]))
    circuit_path = plot_circuit(name, qc, figFormat='svg')

    return file_path, fig_path_black, fig_path_white, circuit_path


# =======================
# 求解人工边界的薛定谔方程
# =======================
def SchrABC(parameters, reference=False):
    # 解析参数
    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme
    ic = eq.ic.type

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()
    """Main function to run the complete simulation"""
    # Parameters
    rcut = float(eq.bc.data.get('b', 2.2))
    amplitude = float(eq.bc.data.get('a', 10))

    Nx = 2**nx  # 2**6
    dx = 2 * L / Nx
    x = np.linspace(-L + dx/2, L - dx/2, Nx)
    y = np.linspace(-L + dx/2, L - dx/2, Nx)
    X, Y = np.meshgrid(x, y, indexing='ij')
    r = np.sqrt(X**2 + Y**2)

    if not reference:
        logCallback(0, START_CONSTRUCT_MATRIX)
    psi0 = np.zeros((Nx, Nx), dtype=complex)
    V = np.zeros((Nx, Nx))
    sigma = np.zeros((Nx, Nx))
    
    # Create masks for vectorized operations
    r_mask = r <= 1
    x_mask = np.abs(X) > rcut
    y_mask = np.abs(Y) > rcut
    
    # Set values using masks
    V[r_mask] = np.sin(2 * np.pi * r[r_mask])
    # psi0[r_mask] = (1 + np.cos(np.pi * r[r_mask]) + 
    #                1j * (np.cos(2 * np.pi * r[r_mask]) - 1))

    psi0[r_mask] = f0(r[r_mask])
    
    # Absorption potential
    sigma[x_mask] += amplitude * (np.abs(X[x_mask]) - rcut)**2
    sigma[y_mask] += amplitude * (np.abs(Y[y_mask]) - rcut)**2
    V  = V.flatten()
    sigma = sigma.flatten()
    psi0 = psi0.flatten()

    # Mx = Nx * Nx
    main_diag = -2 * np.ones(Nx)
    off_diag = np.ones(Nx-1)
    D = sp.diags([off_diag, main_diag, off_diag], [-1, 0, 1], 
              shape=(Nx, Nx), format='csr')
    I = sp.eye(Nx, format='csr')
    # Laplacian in 2D
    Z_mat = sp.kron(D, I) + sp.kron(I, D)
    
    # Hamiltonians
    H0 = Z_mat / (2 * dx**2) - sp.diags(V, 0, format='csr')
    H1 = sp.diags(sigma, 0, format='csr')

    A = H0 * 1j - H1
    u0 = psi0
    if not reference:
        logCallback(0, COMPLETE)

    dim, A, u0 = pre_processing(A, u0)
    u1 = matrix_exponential(A=A, u0=u0, T=T)
    u1 = u1[:dim].reshape(Nx, Nx)
    if reference: 
        # return u1 as reference solution
        return u1
    
    if not reference:
        logCallback(0, START_CALCULATION)
    u = schro_classical(A=A, u0=u0, T=T, R=R, na=na, order=order, point=point)
    u = u[:dim].reshape(Nx, Nx)
    if not reference:
        logCallback(0, COMPLETE)
    
    name = f'2D Schrödinger with artificial boundary, classical nx={nx} na={na} T={T}'
    file_path, fig_path_black, fig_path_white = new_plot2d_save(name, x, y, [u], [u1], znum=1.5)

    # Qiskit 构造线路
    qc = qiskit_circuit_classical(nx=nx)
    circuit_path = plot_circuit(name, qc, figFormat='svg')

    return file_path, fig_path_black, fig_path_white, circuit_path



def Helmholtz(parameters, reference=False, device=False, logger=True):
    """
    求解 Helmholtz 方程的函数
    参数:
    parameters: 字典的列表
    按顺序为：方程参数，边界条件，初始条件，数值方法，薛定谔方程参数

    返回:
    x: 空间网格
    u: 薛定谔化计算得到的解
    u1: 直接矩阵计算得到的解
    """
    
    # 解析参数
    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    k = float(eq.parameters['k'])
    Decay_rate = 'default'
    pre = 'yes'
    source = lambda x: -np.sin(k * x)
        
    Nx = 2**nx
    dx = L / (Nx - 1)
        
    kap=k*dx

    if kap >= 1:
        print("Warning: The space step is too large, which may cause the method to fail.")
        
    x = np.linspace(0, L, Nx)

    # 组装矩阵
    logCallback(0, START_CONSTRUCT_MATRIX)
    A0 = np.zeros((Nx, Nx), dtype=complex)    
    for i in range(1, Nx-1):
        A0[i, i-1] = -1
        A0[i, i] = 2 - 2 * (1 - np.cos(k * dx))
        A0[i, i+1] = -1

    A0[0, 0] = 1
    A0[Nx-1, Nx-1] = -(1 - 1j * k * dx)
    A0[Nx-1, Nx-2] = 1

    b0 = dx**2 * source(x)
    b0[0] = 0
    b0[-1] = 0

    if Decay_rate == 'default':
        m = (k*dx)**2/8
    
    if pre == 'yes':
        Pinv = np.zeros((Nx, Nx), dtype=complex)
        for i in range(1, Nx-1):
            Pinv[i, i-1] = -1
            Pinv[i, i] = 2 + 1j * 2 * (1 - np.cos(k * dx))
            Pinv[i, i+1] = -1

        Pinv[0, 0] = 1
        Pinv[Nx-1, Nx-1] = -(1 - 1j * k * dx)
        Pinv[Nx-1, Nx-2] = 1

        P=np.linalg.inv(Pinv)

        A0=P @ A0
        b0=P @ b0

        if Decay_rate == 'default':
            m = 1/k
    
    gam = 2 * m
    b = np.concatenate((np.zeros(Nx), -b0))
    A = np.block([[np.zeros((Nx, Nx)), -A0.conj().T], 
    [A0, -gam * np.eye(Nx)]])

    u0 = np.zeros_like(b)
    dim, A, u0 = pre_processing(A, u0, b, scale_b=1 / T)
    u1 = matrix_exponential(A=A, u0=u0, T=T)
    u1 = u1[:dim//2]
    if reference: 
        # return u1 as reference solution
        if not device:
            return u1
    
    if not reference:
        logCallback(0, START_CALCULATION)
    u = schro_classical(A=A, u0=u0, T=T, R=R, na=na, order=order, point=point, logger=logger)
    u = u[:dim//2]
    if not reference:
        logCallback(0, COMPLETE)
    if device:
        return u

    name = f'1D Helmholtz classical nx={nx} na={na} T={T}'
    file_path, fig_path_black, fig_path_white = plot_save(name, x, [u], [u1])

    # Qiskit 构造线路
    qc = qiskit_circuit_classical(nx=nx)
    circuit_path = plot_circuit(name, qc, figFormat='svg')

    return file_path, fig_path_black, fig_path_white, circuit_path


def multiTransport(parameters, reference=False, device=False, logger=True):
    '''
        输入 parameters (界面输入)，当前可以不管
        输出 矩阵 A, 向量 b，原问题需要求解 ut = A * u + b
        或输出解 u, u1，其中 u 为经典薛定谔化解，u1 为参考解
    '''
    # Local functions
    def QFTmtx(nq):
        N = 2 ** nq
        # 创建DFT矩阵
        dft_matrix = np.fft.fft(np.eye(N))
        iF = sp.csr_matrix(1 / np.sqrt(N) * np.conj(dft_matrix))
        return iF

    def iQFTmtx(nq):
        N = 2 ** nq
        # 创建DFT矩阵
        dft_matrix = np.fft.fft(np.eye(N))
        iF = sp.csr_matrix(1/np.sqrt(N)*dft_matrix)
        return iF


    # 解析参数
    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    logCallback(0, INFO_RECOVER_FIXED)

    # Parameters
    Nx = 2**nx
    x = np.linspace(0, L, Nx + 2).conj().T  # Transpose to get column vector
    dx = x[1] - x[0]
    dt = dx**2
    Nt = int(np.floor(T/dt))
    dt_a = 0.5

    Q = float(eq.parameters['Q'])
    eps1 = float(eq.parameters['ε'])
    sigma_S = float(eq.parameters['σS'])
    sigma_A = float(eq.parameters['σA'])
    ssigma = sigma_S + eps1**2 * sigma_A

    if eps1 > dx:
        raise ValueError(INFO_EPSILON_SMALL)

    # Gauss quadrature set
    Nv = 4
    gauss_points = np.array([0.183434642495649804939476139852, 0.525532409916328985817739005708, 
                            0.796666477413626739591553584604, 0.960289856497536231683560658813])
    gauss_weights = np.array([0.36268378337836198296515045, 0.31370664587788728733770525, 
                            0.22238103445337447054435515, 0.10122853629037625915253185])

    # Initial data
    f0 = np.zeros((Nx, 1))  # Initialize f0
    F_L = 0.5 * np.ones((Nv, 1))
    F_R = np.zeros((Nv, 1))
    r0 = (1/4) * (f0 + f0)
    j0 = (1/(2*eps1)) * (f0 - f0)
    j0 = (1/(Nx**2))*j0;
    R0 = np.kron(np.ones((Nv, 1)), r0)
    J0 = np.kron(np.ones((Nv, 1)), j0)

    # Precompute repeated values
    eps1_vk = eps1 * gauss_points
    eps1_vk_dx = eps1_vk + ssigma * dx
    Delta_x = np.zeros((Nx * Nv, Nx * Nv))  # 先用zeros创建，后面会填充
    L1 = np.zeros((Nx * Nv, Nx * Nv))
    # L2 = sparse(diag(-2*ones(Nx,1)) + diag(ones(Nx-1,1), 1) + diag(ones(Nx-1,1), -1)
    L2 = np.diag(-2 * np.ones(Nx)) + np.diag(np.ones(Nx-1), 1) + np.diag(np.ones(Nx-1), -1)
    # M1 = sparse(diag(zeros(Nx,1)) + diag(ones(Nx-1,1), 1) + diag(-ones(Nx-1,1), -1)
    M1 = np.diag(np.zeros(Nx)) + np.diag(np.ones(Nx-1), 1) + np.diag(-np.ones(Nx-1), -1)
    M2 = np.zeros((Nx * Nv, Nx * Nv))
    B_v = np.zeros((Nx * Nv, 1))
    f_v = np.zeros((Nx * Nv, 1))
    g_v = np.zeros((Nx * Nv, 1))

    for i in range(Nv):
        vk = gauss_points[i]
        idx = slice(i * Nx, (i + 1) * Nx)  # Python索引从0开始

        # Delta_x
        Delta_xk = np.diag(-np.ones(Nx-1), -1) + np.diag(np.ones(Nx-1), 1)
        Delta_xk[0, 0] = (-eps1_vk[i]) / eps1_vk_dx[i]
        Delta_xk[Nx-1, Nx-1] = eps1_vk[i] / eps1_vk_dx[i]
        Delta_x[idx, idx] = (1/(2*dx)) * Delta_xk
        
        # L1
        L1_k = np.diag(-2 * np.ones(Nx)) + np.diag(np.ones(Nx-1), 1) + np.diag(np.ones(Nx-1), -1)
        L1_k[0, 0] = -2 + (eps1_vk[i] - vk) / eps1_vk_dx[i]
        L1_k[Nx-1, Nx-1] = L1_k[0, 0]
        L1[idx, idx] = L1_k
        
        # M2
        M2_k = np.diag(np.zeros(Nx)) + np.diag(np.ones(Nx-1), 1) + np.diag(-np.ones(Nx-1), -1)
        M2_k[0, 0] = (vk - eps1_vk[i]) / eps1_vk_dx[i]
        M2_k[Nx-1, Nx-1] = -M2_k[0, 0]
        M2[idx, idx] = M2_k

        # B_v
        B_v_temp = np.zeros((Nx, 1))
        B_v_temp[0] = -(ssigma/(2*eps1_vk_dx[i])) * F_L[i]
        B_v_temp[Nx-1] = ssigma/(2*eps1_vk_dx[i]) * F_R[i]
        B_v[idx] = B_v_temp
        
        # f_v
        f_v_temp = np.zeros((Nx, 1))
        f_v_temp[0] = ((ssigma*dx*vk + vk**2)/eps1_vk_dx[i]) * F_L[i]
        f_v_temp[Nx-1] = ((ssigma*dx*vk + vk**2)/eps1_vk_dx[i]) * F_R[i]
        f_v[idx] = f_v_temp
        
        # g_v
        g_v_temp = np.zeros((Nx, 1))
        g_v_temp[0] = ((ssigma*dx*vk + vk**2)/eps1_vk_dx[i]) * F_L[i]
        g_v_temp[Nx-1] = -((ssigma*dx*vk + vk**2)/eps1_vk_dx[i]) * F_R[i]
        g_v[idx] = g_v_temp

    # 转换为稀疏矩阵（如果需要）
    Delta_x = sp.csr_matrix(Delta_x)
    L1 = sp.csr_matrix(L1)
    L2 = sp.csr_matrix(L2)
    M1 = sp.csr_matrix(M1)
    M2 = sp.csr_matrix(M2)

    # Evolution step
    lamb = dt / dx
    V = np.diag(gauss_points)
    ones_Nv_col = np.ones((Nv, 1))          # (4, 1)
    gauss_weights_row = gauss_weights.reshape(1, -1)  # (1, 4)
    W = np.kron(ones_Nv_col, gauss_weights_row)       # (4, 4)
    beta1 = np.exp(-(sigma_S * dt) / eps1**2)
    beta2 = (1 - np.exp(-(sigma_S * dt) / eps1**2) - (sigma_S * dt / eps1**2) * np.exp(-(sigma_S * dt) / eps1**2))
    beta3 = ((dt / eps1**2) * np.exp(-(sigma_S * dt) / eps1**2)) * (1 - eps1**2)

    # Create identity matrices
    I_Nx = sp.eye(Nx)
    I_NxNv = sp.eye(Nx * Nv)


    # A1 matrix
    A1 = (beta1 * ((1 - dt * sigma_A) * I_NxNv + (lamb / 2) * sp.kron(V, I_Nx) @ L1) 
        + (1 - beta1) * ((1 - dt * sigma_A) * I_NxNv + (lamb / 2) * sp.kron(V, I_Nx) @ L1) @ sp.kron(W, I_Nx) 
        + (lamb / 2) * beta2 * sp.kron(V, M1) @ sp.kron((1 / ssigma) * V, I_Nx) @ Delta_x @ sp.kron(W, I_Nx) 
        + (lamb / 2) * beta3 * sp.kron(V, M1) @ sp.kron(V, I_Nx) @ Delta_x)
    # B1 matrix
    B1 = -(lamb / 2) * beta1 * sp.kron(V, M1)
    # A2 matrix
    A2 = (-beta3 * ((1 - dt * sigma_A) * I_NxNv + (lamb / 2) * sp.kron(V, L2)) @ sp.kron(V, I_Nx) @ Delta_x
        - beta2 * ((1 - dt * sigma_A) * I_NxNv + (lamb / 2) * sp.kron(V, L2)) @ sp.kron((1 / ssigma) * V, I_Nx) @ Delta_x @ sp.kron(W, I_Nx)
        - (lamb / 2) * np.exp(-(sigma_S * dt) / eps1**2) * sp.kron(V, I_Nx) @ M2
        - (lamb / 2) * (1 - beta1) * sp.kron(V, I_Nx) @ M2 @ sp.kron(W, I_Nx))
    # B2 matrix
    B2 = beta1 * ((1 - dt * sigma_A) * I_NxNv + (lamb / 2) * sp.kron(V, L2))
    # b_r vector
    b_r = ((lamb / 2) * beta2 * sp.kron(V, M1) @ sp.kron((1 / ssigma) * V @ W, I_Nx) @ B_v
        + (lamb / 2) * beta3 * sp.kron(V, M1) @ sp.kron(V, I_Nx) @ B_v
        + (lamb / 2) * f_v + dt * Q)
    # b_j vector
    b_j = (-beta2 * ((1 - dt * sigma_A) * I_NxNv + (lamb / 2) * sp.kron(V, L2)) @ sp.kron((1 / ssigma) * V, I_Nx) @ B_v
        - beta3 * ((1 - dt * sigma_A) * I_NxNv + (lamb / 2) * sp.kron(V, L2)) @ sp.kron(V, I_Nx) @ B_v
        + (lamb / 2) * g_v)

    # preprocessing
    Lambda_ = np.diag(gauss_weights**0.5)
    Lambda_inv = np.diag(gauss_weights**(-0.5))  # Lambda_^(-1)

    hR0 = sp.kron(Lambda_, I_Nx) @ R0
    hJ0 = (1/(Nx**2)) * J0
    hA1 = sp.kron(Lambda_, I_Nx) @ A1 @ sp.kron(Lambda_inv, I_Nx)
    hB1 = sp.kron(Lambda_, I_Nx) @ ((Nx**2)*B1)
    hA2 = (1/(Nx**2)) * A2 @ sp.kron(Lambda_inv, I_Nx)
    hb_r = sp.kron(Lambda_, I_Nx) @ b_r
    hb_j = (1/(Nx**2)) * b_j

    # Iterative - 构建C矩阵
    # 获取向量的尺寸用于构建零矩阵
    hb_j_size = hb_j.shape[0]
    hb_r_size = hb_r.shape[0]

    # 构建C矩阵的各部分
    C_top = sp.hstack([B2, hA2, hb_j/Nx**0.5, sp.csr_matrix((hb_j_size, 1))])
    C_middle = sp.hstack([hB1, hA1, sp.csr_matrix((hb_r_size, 1)), hb_r/Nx**0.5])
    C_bottom1 = sp.hstack([sp.csr_matrix((1, hb_j_size)), sp.csr_matrix((1, hb_j_size)), 
                            sp.csr_matrix([[1]]), sp.csr_matrix((1, 1))])
    C_bottom2 = sp.hstack([sp.csr_matrix((1, hb_r_size)), sp.csr_matrix((1, hb_r_size)), 
                            sp.csr_matrix((1, 1)), sp.csr_matrix([[1]])])

    # 垂直堆叠构建完整的C矩阵
    C = sp.vstack([C_top, C_middle, C_bottom1, C_bottom2])
    # dy/dt = (C-I)y
    hy0 = np.vstack([hJ0, hR0, np.array([[Nx**0.5]]), np.array([[Nx**0.5]])])
    hy = hy0.copy()

    for k in range(int(np.floor(Nt / dt_a))):
        # hy = C * hy
        # 使用隐式欧拉方法: hy = (I - dt_a * (C - I)) \ hy
        I_matrix = np.eye(C.shape[0])
        matrix_to_invert = I_matrix - dt_a * (C - I_matrix)
        hy = np.linalg.solve(matrix_to_invert, hy)

    # 提取结果
    hur = hy[Nv * Nx : Nv * Nx + Nv * Nx]  # hy(Nv*Nx+1:Nv*Nx+Nv*Nx)
    ur = sp.kron(Lambda_inv, np.eye(Nx)) @ hur
    rr = ur.reshape(Nx, Nv, order='F')  # MATLAB按列优先reshape
    rho = rr @ gauss_weights.reshape(-1, 1)  # rho = rr * gauss_weights'

    huj = hy[:Nv*Nx]  # hy(1:Nv*Nx)
    uj = (Nx**2) * huj
    drho_dx = uj[:Nx]  # uj(1:Nx)

    # 解析解
    tmp1 = np.zeros((1, Nv))
    tmp2 = np.zeros((1, Nv))
    for i in range(Nv):
        vk = gauss_points[i]
        tmp1[0, i] = (eps1_vk[i] / eps1_vk_dx[i]) * rr[0, i] + ((ssigma * dx) / eps1_vk_dx[i]) * F_L[i, 0]
        tmp2[0, i] = (eps1_vk[i] / eps1_vk_dx[i]) * rr[Nx-1, i] + ((ssigma * dx) / eps1_vk_dx[i]) * F_R[i, 0]

    # 构建完整的rho
    rho_full = np.vstack([
        tmp1 @ gauss_weights.reshape(-1, 1),
        rho,
        tmp2 @ gauss_weights.reshape(-1, 1)
    ])

    # 边界处理
    tmp3 = -(gauss_points[0] / eps1_vk_dx[0]) * rr[0, 0] + (gauss_points[0] / eps1_vk_dx[0]) * F_L[0, 0]
    tmp4 = (gauss_points[0] / eps1_vk_dx[0]) * rr[Nx-1, 0] - (gauss_points[0] / eps1_vk_dx[0]) * F_R[0, 0]

    drho_dx_full = np.vstack([
        np.array([[tmp3]]),
        drho_dx,
        np.array([[tmp4]])
    ])
    # D-Sch
    # Parameters
    Np = 2**na
    L = -Nx
    R = 5*Nx
    p = np.linspace(L, R, Np + 1).conj().T  # 列向量
    dp = p[1] - p[0]

    # QFT matrix - 修正这里
    nqp = int(np.log2(Np))  # 转换为整数
    mup = 2 * np.pi * np.arange(-Np//2, Np//2) / (R - L)
    mup = mup.reshape(-1, 1)  # 列向量

    # 创建Sp矩阵
    Sp = np.ones(Np)
    Sp[1::2] = -1  # 从索引1开始，每隔2个设为-1 (MATLAB的2:2:end)
    Sp = np.diag(Sp)

    Fp = Sp @ QFTmtx(nqp)
    iFp = iQFTmtx(nqp) @ Sp
    alpha = 1
    ep = p.copy()
    ep[ep < 0] = alpha * ep[ep < 0]

    hUY = hy0
    C_sch = np.zeros((Np, 1))
    for j in range(Np):
        C_sch[j, 0] = np.exp(-abs(ep[j]))

    c0 = np.kron(C_sch, hUY)
    C0 = c0.reshape(len(hy0),Np, order='F')  # reshape并转置
    C0=C0.conj().T;
    Ix = sp.eye(len(hy0), len(hy0))
    C0 = iFp @ C0 @ Ix.conj().T
    C0 = C0.conj().T
    hc0 = C0.flatten(order='F')  # 按列优先展平

    H = C - np.eye(C.shape[0])
    # Compute Hermitian and anti-Hermitian parts
    H1 = (H + H.conj().T)/2  # Hermitian part
    H2 = (H - H.conj().T)/(2*1j)  # Anti-Hermitian part

    # Compute eigenvalues (largest and smallest real parts)
    # 注意：eigs函数参数与MATLAB不同
    try:
        e_largest = sp.linalg.eigs(H1, k=6, which='LR')[0]  # Largest Real
        e_smallest = sp.linalg.eigs(H1, k=6, which='SR')[0]  # Smallest Real
    except:
        # 如果稀疏矩阵特征值计算失败，使用稠密矩阵
        H1_dense = H1.toarray() if sp.issparse(H1) else H1
        e_largest = np.linalg.eigvals(H1_dense)
        e_smallest = e_largest  # 简化处理

    # Construct HD using sparse matrices
    Dmup = sp.diags(mup.flatten(), 0, shape=(Np, Np))  # Diagonal matrix of eta
    HD = sp.kron(Dmup, H1) - sp.kron(sp.eye(Np), H2)  # Sparse Kronecker product

    hc = hc0.copy()
    for kk in range(int(np.floor(Nt/dt_a))):
        I_HD = sp.eye(HD.shape[0], HD.shape[1]) + 1j * dt_a * HD
        hc = sp.linalg.spsolve(I_HD, hc)

    # Grid values
    C_matrix = hc.reshape(len(hy0), Np, order='F')
    C_matrix = C_matrix.conj().T  # reshape并转置
    W = (Fp @ C_matrix) @ Ix.conj().T
    W = np.real(np.array(W))
    W = W.conj().T
    # df = pd.DataFrame(W)
    # df.to_excel('W_npy.xlsx', index=False)

    # Numerical solutions recovered by two formulas 
    dp1 = 0.1
    ppp = np.arange(-1, R-1 + dp1, dp1)  # -1:dp1:R-1

    # Preallocate error arrays
    Rhoerr1 = np.zeros(len(ppp))
    RhoUerr1 = np.zeros(len(ppp))
    Rhoerr2 = np.zeros(len(ppp))
    RhoUerr2 = np.zeros(len(ppp))

    # Loop over ppp
    for idx in range(len(ppp)):
        pp = ppp[idx]

        # Method 1: Use p close to 0 from the right
        jR = np.where(p > pp)[0]
        if len(jR) > 0:
            jR = jR[0]
            if jR > W.shape[1]:
                raise ValueError(INFO_RECOVER_FAILED)
            WN = W[:, jR]
            v = np.exp(-abs(p[jR]))
            uN = np.real(WN / v)
            U1 = uN
            
            Ur = U1[Nv*Nx : Nv*Nx + Nv*Nx]  # U1(Nv*Nx+1:Nv*Nx+Nv*Nx)
            Ur = sp.kron(Lambda_inv, np.eye(Nx)) @ Ur
            Uj = U1[:Nv*Nx]  # U1(1:Nv*Nx)
            Uj = (Nx**2) * Uj
            
            Urr1 = Ur[:Nx]  # Ur(1:Nx)
            Ujj1 = Uj[:Nx]  # Uj(1:Nx)
            
            # 注意：rho和drho_dx需要是之前计算的结果
            # 假设rho_full和drho_dx_full已经计算，去掉边界点
            rho_inner = rho_full[1:-1]  # rho(2:end-1)
            drho_dx_inner = drho_dx_full[1:-1]  # drho_dx(2:end-1)
            
            Rhoerr1[idx] = np.linalg.norm(Urr1 - rho_inner)
            RhoUerr1[idx] = np.linalg.norm(Ujj1 - drho_dx_inner)

    # Method 1: use some p close to 0 from the right
    pp = ppp[np.argmin(Rhoerr1)]
    print(f"Optimal pp: {pp}")

    jR = np.where(p > pp)[0]
    if len(jR) > 0:
        jR = jR[0]
        if jR >= W.shape[1]:
            raise ValueError("nx is large!")
        WN = W[:, jR]
        v = np.exp(-abs(p[jR]))
        uN = np.real(WN / v)
        U1 = uN
        Ur = U1[Nv*Nx : Nv*Nx + Nv*Nx]
        Ur = sp.kron(Lambda_inv, np.eye(Nx)) @ Ur
        Uj = U1[:Nv*Nx]
        Uj = (Nx**2) * Uj

        rr = Ur.reshape(Nx, Nv, order='F')  # reshape(Ur, Nx, Nv)
        Urr1 = rr @ gauss_weights.reshape(-1, 1)  # rr * gauss_weights'
        Ujj1 = Uj[:Nx]  # Uj(1:Nx)

        tmp1 = np.zeros((1, Nv))
        tmp2 = np.zeros((1, Nv))
        for i in range(Nv):
            vk = gauss_points[i]
            tmp1[0, i] = (eps1_vk[i] / eps1_vk_dx[i]) * rr[0, i] + ((ssigma * dx) / eps1_vk_dx[i]) * F_L[i, 0]
            tmp2[0, i] = (eps1_vk[i] / eps1_vk_dx[i]) * rr[Nx-1, i] + ((ssigma * dx) / eps1_vk_dx[i]) * F_R[i, 0]
        
        Urr1_full = np.vstack([
            tmp1 @ gauss_weights.reshape(-1, 1),
            Urr1,
            tmp2 @ gauss_weights.reshape(-1, 1)
        ])
        
        tmp3 = -(gauss_points[0] / eps1_vk_dx[0]) * rr[0, 0] + (gauss_points[0] / eps1_vk_dx[0]) * F_L[0, 0]
        tmp4 = (gauss_points[0] / eps1_vk_dx[0]) * rr[Nx-1, 0] - (gauss_points[0] / eps1_vk_dx[0]) * F_R[0, 0]
        Ujj1_full_tmp = np.insert(Ujj1,0,tmp3)
        Ujj1_full = np.insert(Ujj1_full_tmp,len(Ujj1)+1,tmp4)

    rho_full = rho_full.flatten()
    drho_dx_full = drho_dx_full.flatten()
    Urr1_full = Urr1_full.flatten()
    Ujj1_full = Ujj1_full.flatten()

    name = f'1D Multiscale transport classical nx={nx} na={na} T={T}'
    file_path, fig_path_black, fig_path_white = plot_save(name, x, [Urr1_full, Ujj1_full], [rho_full, drho_dx_full], ['$\\rho$', '$\\partial_x \\rho$'])

    # Qiskit 构造线路
    qc = qiskit_circuit_classical(nx=nx)
    circuit_path = plot_circuit(name, qc, figFormat='svg')

    return file_path, fig_path_black, fig_path_white, circuit_path


def multiElliptic(parameters, reference=False, device=False, logger=True):
    # define Interval
    # 解析参数
    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme
    ic = eq.ic.type

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    Nx = 2**nx - 1
    dx = L / 2**nx
    x = np.arange(dx, L, step=dx)
    # 解析方程特有参数
    epsilon = float(eq.parameters.get('ε', 2**-6))

    # define A_epsilon
    def A_epsilon(x): 
        return 1 / (2 + np.cos(2 * np.pi * x / epsilon / L))

    # in this case A(x,y) = A(y)
    def A_y(y):
        return 1 / (2 + np.cos(2 * np.pi * y / L))

    # forcing term
    def f(x):
        return np.ones_like(x)


    def sparse_csc(data, row, col, dim):
        if isinstance(data, (int, float)):
            data = data * np.ones_like(row)
        return sp.csc_matrix((data, (row, col)), shape=[dim, dim])

    def triangle_csc(a, b, c, N=None):
        if isinstance(a, (int, float)):
            if N is None:
                raise ValueError('Please specify the dimension!')
            a = a * np.ones(N)
            b = b * np.ones(N-1)
            c = c * np.ones(N-1)
        N = a.shape[0]
        return sparse_csc(a, range(N), range(N), N) + sparse_csc(b, range(N-1), range(1, N), N) + sparse_csc(c, range(1, N), range(N-1), N)

    # add boundary 0 to extend the solution
    def ext0(u):
        if len(u.shape) > 1:
            v = np.zeros((u.shape[0]+2, u.shape[1]+2))
            v[1:-1, 1:-1] = u[:, :]
        else:
            v = np.zeros(u.shape[0]+2)
            v[1:-1] = u[:]
        return v

    # obtain u_0(x) from u0
    def get_u0(u0, x, L=L):
        # u0(x)
        N = u0.shape[0]
        h = L / (N-1)

        xind = np.int64(x // h)
        ans = u0[xind] + (x - xind * h) * (u0[xind+1] - u0[xind]) / h
        return ans

    # obtain u_1(x) from u1
    def get_u1(u1, x, L=L):
        # u1(x, x/epsilon)

        N = u1.shape[0]
        h = L / (N-1)
        y = (x / epsilon) % L
        xind = np.int64(x // h)
        yind = np.int64(y // h)

        t1 = u1[xind, yind] + (x - xind * h) * (u1[xind+1, yind] - u1[xind, yind]) / h
        t2 = u1[xind, yind+1] + (x - xind * h) * (u1[xind+1, yind+1] - u1[xind, yind+1]) / h
        ans = t1 + (y - yind * h) * (t2 - t1) / h
        return ans

    # finite element approximation on equi-distant grid
    def fem(k, A=A_epsilon, f=f, L=L):
        # finte element grid
        N = 1 + 2**k # number of grid points
        h = L / (N-1) # mesh size
        x = np.arange(0, L+h, step=h)
        Amean = np.zeros(N-1)
        # stiffness matrix
        for j in range(N-1):
            Amean[j] = quad(A, x[j],x[j+1])[0] / h

        rhs = h * f(x[1:-1])
        S = triangle_csc(Amean[:-1] + Amean[1:], - Amean[1:-1], -Amean[1:-1])
        S = S / h
        return S, rhs

        # uk = solve(S, rhs)
        # uk = ext0(uk)
        # return x, uk

    # homogenized model
    def multiFEM(k, A=A_y, L=L):
        N = 1 + 2**k
        h = L / (N-1)
        x = np.arange(0, L+h, step=h)
        Amean = np.zeros(N-1)
        for j in range(N-1):
            Amean[j] = quad(A, x[j],x[j+1])[0] / h

        # stiffness matrix
        # left top block 
        A0 = triangle_csc(Amean[:-1] + Amean[1:], - Amean[1:-1], -Amean[1:-1])
        A0 = A0 / h
        M = triangle_csc(4, 1, 1, N-2) / 6
        left_top = sp.kron(M, A0)

        # left bottom block
        B0 = sparse_csc(1, range(1, N-2), range(N-3), N-2) - sparse_csc(1, range(N-3), range(1, N-2), N-2)
        B0 = B0 / 2 / np.sqrt(h)
        left_bottom = sp.kron(B0, Amean[:-1] - Amean[1:])

        # right bottom block
        K = triangle_csc(2, -1, -1, N-2) * np.sum(Amean)

        left = sp.vstack([left_top, left_bottom])
        right = sp.vstack([left_bottom.T, K])
        S = sp.hstack([left, right])
        S = sp.csc_matrix(S)
        
        rhs = np.zeros(S.shape[0])
        rhs[-N+2:] = h
        return S, rhs

        # uk = solve(S, rhs)
        # u1 = uk[:-N+2].reshape((N-2, N-2)) / np.sqrt(h)
        # u0 = uk[-N+2:]

        # return u1, u0
    
    
    hamiltonian_type = eq.preprocessing
    if hamiltonian_type == 'homogenization':
        S, rhs = multiFEM(nx, L=L)
        u, u_exact = schro_classical_b(-S, rhs, na=na, R=R, T=10, order=order, point=point)
        u1, u0 = u[:-Nx].reshape(Nx, Nx) * 2**(nx/2), u[-Nx:]
        u0 = ext0(u0)
        u1 = ext0(u1)

        sample_points = 2**(nx+2)
        x = np.linspace(0, 1-1/sample_points, sample_points)
        u0 = get_u0(u0, x)
        u1 = get_u1(u1, x)
        u1_exact, u0_exact = u_exact[:-Nx].reshape(Nx, Nx) * 2**(nx/2), u_exact[-Nx:]
        u0_exact = ext0(u0_exact)
        u0_exact = get_u0(u0_exact, x)
        u1_exact = ext0(u1_exact)
        u1_exact = get_u1(u1_exact, x)
        u_list = [u0, u1]
        u1_list = [u0_exact, u1_exact]
        label = ['$u_0$', '$u_1$']
    else:
        S, rhs = fem(nx, L=L)
        dim, A, u0 = pre_processing(-S, np.zeros_like(rhs), rhs, scale_b=1e-2)
        u = schro_classical(A, u0, na=na, R=R, T=10, order=order, point=point)
        u_exact = matrix_exponential(A, u0, T=10)
        u = u[:dim]
        u_exact = u_exact[:dim]
        u_list = [u]
        u1_list = [u_exact]
        label = ['$u$']

    name = f'1D Multiscale elliptic classical nx={nx} na={na} T={T}'
    file_path, fig_path_black, fig_path_white = plot_save(name, x, u_list, u1_list, label)

    # Qiskit 构造线路
    qc = qiskit_circuit_classical(nx=nx)
    circuit_path = plot_circuit(name, qc, figFormat='svg')

    return file_path, fig_path_black, fig_path_white, circuit_path


def elasticWave2d(parameters):
    # 解析参数
    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # # 解析方程特有参数
    # a1 = float(eq.parameters['a1'])
    # a2 = float(eq.parameters['a2'])
    f0 = eq.ic.funcs.get('σ0(x, y)')
    f1 = eq.ic.funcs.get('v0(x, y)')
    dt = float(eq.discreteFormat['par_fix'].get('dt', 0))

    # 空间网格参数
    Nx = 2**nx  # x方向网格数量
    x0, xM = 0.0, L  # x轴范围
    x = np.linspace(x0, xM, Nx + 1)  # x坐标（包含端点）
    dx = x[1] - x[0]  # x方向步长

    Ny = 2**nx  # y方向网格数量
    y0, yM = 0.0, L  # y轴范围
    y = np.linspace(y0, yM, Ny + 1)  # y坐标（包含端点）
    dy = y[1] - y[0]  # y方向步长

    # 生成计算网格
    # 生成二维网格（使用单元格中心）
    x_grid, y_grid = np.meshgrid(x[:-1], y[:-1], indexing='xy')  # 形状为 (Ny, Nx)

    # # 定义变系数函数
    # def rho(x, y):
    #     """密度函数"""
    #     return 1.0 + 0.5 * np.sin(x) * np.cos(y)

    # def lambda_(x, y):
    #     """拉梅常数λ"""
    #     return 0.5 + 0.2 * np.sin(x) * np.cos(y)

    # def mu(x, y):
    #     """拉梅常数μ"""
    #     return 0.5 + 0.15 * np.sin(x) * np.cos(y)

    # # 初始应力分布（高斯函数）
    # def gauss(x, y):
    #     return np.exp(-(x - 5.0)**2 - (y - 5.0)** 2)

    rho = eq.funcs.get('ρ(x,y)')
    lambda_ = eq.funcs.get('λ(x,y)')
    mu = eq.funcs.get('μ(x,y)')

    # 构建差分矩阵（周期边界条件）
    logCallback(0, START_CONSTRUCT_MATRIX)
    def build_periodic_diff_matrix(n):
        """构建周期边界条件的一阶差分矩阵"""

        D = - np.eye(n, k=0) + np.eye(n, k=1)
        D[-1, 0] = 1.0  # 周期边界条件（最后一行第一列设为1）
        return sp.csc_matrix(D)

    # 构建x和y方向的差分矩阵
    Dx = build_periodic_diff_matrix(Nx)
    Dy = build_periodic_diff_matrix(Ny)

    # 构建二维差分算子
    I_Nx = sp.eye(Nx)  # x方向单位矩阵
    I_Ny = sp.eye(Ny)  # y方向单位矩阵

    # 二维差分算子（Kronecker乘积）
    D1 = (sp.kron(Dx, I_Ny)) / dx  # x方向差分 (Nx*Ny × Nx*Ny)
    D2 = (sp.kron(I_Nx, Dy)) / dy  # y方向差分 (Nx*Ny × Nx*Ny)

    # 零矩阵（用于块矩阵构建）
    O = sp.csc_matrix((Nx*Ny, Nx*Ny))

    # 构建系数矩阵（对角矩阵）
    n_dof = Nx * Ny  # 每个物理量的自由度

    # 密度相关矩阵（R1, R2）
    x_centers = x[:-1] + dx/2  # x方向单元格中心
    y_centers = y[:-1] + dy/2  # y方向单元格中心

    x_r1, y_r1 = np.meshgrid(x_centers, y[:-1], indexing='xy')
    r1_vals = rho(x_r1, y_r1).flatten()
    R1 = sp.diags(1.0 / r1_vals, format='csc')  # 1/rho(x+dx/2, y)

    x_r2, y_r2 = np.meshgrid(x[:-1], y_centers, indexing='xy')
    r2_vals = rho(x_r2, y_r2).flatten()
    R2 = sp.diags(1.0 / r2_vals, format='csc')  # 1/rho(x, y+dy/2)

    # 拉梅常数相关矩阵（C11, C12等）
    l1_vals = lambda_(x_grid, y_grid).flatten()
    m1_vals = mu(x_grid, y_grid).flatten()
    x_r3, y_r3 = np.meshgrid(x_centers, y_centers, indexing='xy')
    m2_vals = mu(x_r3, y_r3).flatten()

    C11 = sp.diags(l1_vals + 2 * m1_vals, format='csc')
    C22 = C11.copy()
    C12 = sp.diags(l1_vals, format='csc')
    C21 = C12.copy()
    C31 = sp.diags(m2_vals, format='csc')
    C32 = C31.copy()

    # 构建系统矩阵A（5x5块矩阵）
    A_blocks = [[O for _ in range(5)] for _ in range(5)]

    # 填充块矩阵（对应速度-应力方程的一阶系统）
    A_blocks[0][2] = R1 @ D1    # 速度v1与应力s11、s12的关系
    A_blocks[0][4] = R1 @ D2
    A_blocks[1][3] = R2 @ D2    # 速度v2与应力s22、s12的关系
    A_blocks[1][4] = R2 @ D1
    A_blocks[2][0] = -C11 @ D1.T  # 应力s11与速度v1、v2的关系
    A_blocks[2][1] = -C12 @ D2.T
    A_blocks[3][0] = -C21 @ D1.T  # 应力s22与速度v1、v2的关系
    A_blocks[3][1] = -C22 @ D2.T
    A_blocks[4][0] = -C31 @ D2.T  # 应力s12与速度v1、v2的关系
    A_blocks[4][1] = -C32 @ D1.T

    # 转换为大型稀疏矩阵
    A1 = sp.bmat(A_blocks, format='csc')

    logCallback(0, COMPLETE)

    # 初始条件设置
    u0 = np.zeros(5 * n_dof)  # 总自由度：5个物理量（v1, v2, s11, s22, s12）

    # 初始应力s11设置为高斯分布（第三个物理量）
    # s11_initial = gauss(x_grid, y_grid).flatten()
    v1_initial = f1(x_grid, y_grid).flatten()
    s11_initial = f0(x_grid, y_grid).flatten()
    u0[:n_dof] = v1_initial
    u0[2 * n_dof : 3 * n_dof] = s11_initial  # 对应s11的位置

    if dt > 0:
        Nt = int(T / dt)
        # 经典矩阵运算
        logCallback(0, START_CALCULATION_FULLTIME)
        u_current = matrix_exponential_fulltime(A1, u0, T, dt=dt)


        # 结果提取与可视化
        # 从解向量中提取各物理量（注意MATLAB列优先顺序）
        v1 = u_current[:, :n_dof].reshape(Nt+1, Ny, Nx, order='F')
        v2 = u_current[:, n_dof : 2*n_dof].reshape(Nt+1, Ny, Nx, order='F')
        s11 = u_current[:, 2*n_dof : 3*n_dof].reshape(Nt+1, Ny, Nx, order='F')
        s22 = u_current[:, 3*n_dof : 4*n_dof].reshape(Nt+1, Ny, Nx, order='F')
        s12 = u_current[:, 4*n_dof : 5*n_dof].reshape(Nt+1, Ny, Nx, order='F')

        data_to_plot = [v1, v2, s11, s22, s12]

        # 经典薛定谔化
        u = schro_classical_fulltime(A=A1, u0=u0, T=T, R=R, na=na, order=order, point=point, dt=dt)

        v1_schro = u[:, :n_dof].reshape(Nt+1, Ny, Nx, order='F')
        v2_schro = u[:, n_dof : 2*n_dof].reshape(Nt+1, Ny, Nx, order='F')
        s11_schro = u[:, 2*n_dof : 3*n_dof].reshape(Nt+1, Ny, Nx, order='F')
        s22_schro = u[:, 3*n_dof : 4*n_dof].reshape(Nt+1, Ny, Nx, order='F')
        s12_schro = u[:, 4*n_dof : 5*n_dof].reshape(Nt+1, Ny, Nx, order='F')
        logCallback(0, COMPLETE)

        name = f'2D Elastic Wave classical nx={nx} na={na} T={T}'
        file_path, fig_path_black, fig_path_white = plot2d_animation(name, x[:-1], y[:-1], [v1_schro, v2_schro, s11_schro, s22_schro, s12_schro], [v1, v2, s11, s22, s12], ['v_1', 'v_2', r'\sigma_{11}', r'\sigma_{22}', r'\sigma_{12}'])
    else:
        # 经典矩阵运算
        u_current = matrix_exponential(A1, u0, T)

        # 结果提取与可视化
        # 从解向量中提取各物理量（注意MATLAB列优先顺序）
        v1 = u_current[:n_dof].reshape(Ny, Nx, order='F')
        v2 = u_current[n_dof : 2*n_dof].reshape(Ny, Nx, order='F')
        s11 = u_current[2*n_dof : 3*n_dof].reshape(Ny, Nx, order='F')
        s22 = u_current[3*n_dof : 4*n_dof].reshape(Ny, Nx, order='F')
        s12 = u_current[4*n_dof : 5*n_dof].reshape(Ny, Nx, order='F')

        # 经典薛定谔化
        logCallback(0, START_CALCULATION)
        u = schro_classical(A=A1, u0=u0, T=T, R=R, na=na, order=order, point=point)

        v1_schro = u[:n_dof].reshape(Ny, Nx, order='F')
        v2_schro = u[n_dof : 2*n_dof].reshape(Ny, Nx, order='F')
        s11_schro = u[2*n_dof : 3*n_dof].reshape(Ny, Nx, order='F')
        s22_schro = u[3*n_dof : 4*n_dof].reshape(Ny, Nx, order='F')
        s12_schro = u[4*n_dof : 5*n_dof].reshape(Ny, Nx, order='F')
        logCallback(0, COMPLETE)

        name = f'2D Elastic Wave classical nx={nx} na={na} T={T}'
        # file_path, fig_path = plot2d_save(name, x, y, [u], [u1])
        file_path, fig_path_black, fig_path_white = new_plot2d_save(name, x[:-1], y[:-1], [v1_schro, v2_schro, s11_schro, s22_schro, s12_schro], [v1, v2, s11, s22, s12], ['v_1', 'v_2', r'\sigma_{11}', r'\sigma_{22}', r'\sigma_{12}'])

    # Qiskit 构造线路
    qc = qiskit_circuit_classical(nx=nx, dim=2)
    circuit_path = plot_circuit(name, qc, figFormat='svg')

    return file_path, fig_path_black, fig_path_white, circuit_path


def maxwell(parameters):
    """
    1D Maxwell方程求解器
    
    方程:
        dE/dt + v * dB/dx = -J(t,x)
        dB/dt + v * dE/dx = 0
        
    使用Crank-Nicolson时间离散格式
    
    参数:
        boundaryType: 'impedance' 或 'PEC'
        L: 域长度
        Nx: 网格数
        v: 波速
        dt: 时间步长
        tEnd: 结束时间
    """
    
    # 解析参数
    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # # 解析方程特有参数
    # a1 = float(eq.parameters['a1'])
    # a2 = float(eq.parameters['a2'])
    v = float(eq.parameters.get('v', 1.0))
    E0fun = eq.ic.funcs.get('E0(x)')
    B0fun = eq.ic.funcs.get('B0(x)')

    # 空间网格参数
    Nx = 2**nx  # x方向网格数量
    xM = L / 3  # x轴范围
    tEnd = T
    dt = min(L / 2 * Nx / v, 0.005)

    # 解析解定义
    E_exact = lambda t, x: np.cos(2*np.pi*x/xM)/(2*np.pi/xM) - 1/(2*np.pi/xM)
    B_exact = lambda t, x: t * np.sin(2*np.pi*x/xM)
    J_exact = lambda t, x: -(2*np.pi/xM) * t * np.cos(2*np.pi*x/xM)
    
    # # 初始条件
    # E0fun = lambda x: E_exact(0, x)
    # B0fun = lambda x: B_exact(0, x)
    Jfun = J_exact
    
    # 根据边界条件类型设置网格和系统
    if bd == 'impedance':
        Mx = Nx - 1
        dx = L / Mx
        xE = np.arange(0, Mx+1) * dx           # E节点位置
        xB = (np.arange(1, Mx+2) - 0.5) * dx   # B半节点位置
        alpha = v / dx
        
        # 构建系统矩阵
        # ==========================================================
        # Impedance boundary conditions
        # ==========================================================
        Ne = Mx + 1   # number of E nodes
        Nb = Mx + 1   # number of B half-nodes (include auxiliary)
        
        # Initialize sparse blocks
        E_block = sp.lil_matrix((Ne, Ne))
        EB_block = sp.lil_matrix((Ne, Nb))
        BE_block = sp.lil_matrix((Nb, Ne))
        B_block = sp.lil_matrix((Nb, Nb))  # all zeros
        
        # E equations - internal nodes
        i = np.arange(1, Mx)
        EB_block[i, i] = -alpha      # -v/dx * B_{i+1/2}
        EB_block[i, i-1] = alpha     # +v/dx * B_{i-1/2}
        
        # Left boundary: dE0/dt = -(v/dx)*(2*B_{1/2} + 2*E0/v)
        E_block[0, 0] = -2.0 / dx
        EB_block[0, 0] = -2.0 * alpha
        
        # Right boundary: dE_Mx/dt = -(v/dx)*(-2*B_{Mx-1/2} + 2*E_Mx/v)
        E_block[Ne-1, Ne-1] = -2.0 / dx
        EB_block[Ne-1, Mx-1] = 2.0 * alpha  # B_{Mx-1/2}
        
        # B equations
        j = np.arange(Mx)
        BE_block[j, j] = alpha       # +v/dx * E_{j}
        BE_block[j, j+1] = -alpha    # -v/dx * E_{j+1}
        # Last B_{Mx+1/2} remains zero row
        
        # Assemble full system matrix
        A = sp.vstack([
            sp.hstack([E_block, EB_block]),
            sp.hstack([BE_block, B_block])
        ])
        
        # 初始条件向量
        E0 = E0fun(xE)
        B0 = B0fun(xB)
        u = np.concatenate([E0, B0])
        u[-1] = 0.0  # 强制边界最后一个辅助变量为0
        
    else:
        Mx = Nx
        dx = L / Mx
        xE = np.arange(0, Mx) * dx               # E节点位置
        xB = (np.arange(1, Mx+1) - 0.5) * dx   # B半节点位置
        alpha = v / dx
        
        # 构建系统矩阵
        D_B = sp.lil_matrix((Mx, Mx))
        
        # Internal stencil
        for i in range(1, Mx):
            D_B[i, i-1] = -1.0
            D_B[i, i] = 1.0
        
        Dx = -alpha * D_B
        
        # Define blocks
        E_block = sp.lil_matrix((Mx, Mx))
        B_block = sp.lil_matrix((Mx, Mx))
        EB_block = Dx
        BE_block = -Dx.T
        
        # Assemble full system matrix
        A = sp.vstack([
            sp.hstack([E_block, EB_block]),
            sp.hstack([BE_block, B_block])
        ])
        
        # 初始条件向量
        E0 = E0fun(xE)
        B0 = B0fun(xB)
        u = np.concatenate([E0, B0])
        u[0] = 0.0  # 强制E_0 = 0 (PEC边界条件)

    
    # Crank-Nicolson系数矩阵
    n = len(u)
    I = sp.eye(n)
    LHS = I - 0.5 * dt * A
    RHS = I + 0.5 * dt * A
    
    # 预分解LHS矩阵
    lu = sp.linalg.splu(LHS.tocsc())
    
    # 时间推进
    t = 0.0
    Nt = int(np.ceil(tEnd / dt))
    bE = np.zeros((len(xE)+Nx, Nt))
    for n in range(Nt):
        bE[:len(xE), n] = -Jfun(t, xE)
        if bd != 'impedance':
            bE[0, n] = 0.0
        t += dt
    u_schro = schro_classical_dependent_b(A, u, bE, T=T, R=R, na=na, order=order, point=point, scale=1e-3)

    t = 0.0
    for n in range(Nt):
        t_old = t
        t_new = min(t + dt, tEnd)
        dt_actual = t_new - t_old
        
        # 构建右端项
        if bd != 'impedance':
            bE_n = -Jfun(t_old, xE)
            bE_n[0] = 0.0
            bE_new = -Jfun(t_new, xE)
            bE_new[0] = 0.0
            b_n = np.concatenate([bE_n, np.zeros(Nx)])
            b_new = np.concatenate([bE_new, np.zeros(Nx)])
        else:  # impedance
            bE_n = -Jfun(t_old, xE)
            bE_new = -Jfun(t_new, xE)
            b_n = np.concatenate([bE_n, np.zeros(Nx)])
            b_new = np.concatenate([bE_new, np.zeros(Nx)])
        
        # Crank-Nicolson右端项
        rhs = RHS @ u + 0.5 * dt_actual * (b_n + b_new)
        
        # 解线性系统
        u = lu.solve(rhs)
        
        t = t_new

    # 提取最终解
    E_num = u[:len(xE)]
    B_num = u[len(xE):]

    E_shcor = u_schro[:len(xE)]
    B_shcor = u_schro[len(xE):]

    # v_file_path, v_fig_path = plot_save(x, nx, na, T, v, v1, 'elasticWave v')
    # sigma_file_path, sigma_fig_path = plot_save(x, nx, na, T, sigma, sigma1, 'elasticWave $sigma$')
    name = f'1D Reduced Maxwell classical nx={nx} na={na} T={T}'
    file_path, fig_path_black, fig_path_white = plot_save(name, xE, [E_num, B_num], [E_shcor, B_shcor], ['E', 'B'])

    # Qiskit 构造线路
    qc = qiskit_circuit_classical(nx=np.log2(A.shape[0]))
    circuit_path = plot_circuit(name, qc, figFormat='svg')

    return file_path, fig_path_black, fig_path_white, circuit_path

def OUprocess(parameters):
    '''
        输入 parameters (界面输入)，当前可以不管
        输出 矩阵 A, 向量 b，原问题需要求解 ut = A * u + b
        或输出解 u, u1，其中 u 为经典薛定谔化解，u1 为参考解
    '''
    # 从界面输入解析参数
    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析方程特有参数
    a = float(eq.parameters['a'])
    r = float(eq.parameters['r'])
    dt = float(eq.discreteFormat['par_fix'].get('dt', 0.001))

    x0 = float(eq.ic.data.get('x0', 1.0))
    
    # =================================================================
    # 提供以下代码部分
    # 返回 "y_int" 为薛定谔化计算结果，"y_expli" 为真实结果
    # -- 1. Initialization of Parameters --
    NT = int(T / dt)     # 时间划分大小
    N = 2**(na-1)       # p变量划分大小
    L = -R * np.pi     # p变量的求解范围 [L,R]
    R = R * np.pi
    M = 2 * N
    dp = (R - L) / M # p 变量的步长

    eps = 1.0      #rescale parameter   
    p_start = point  #恢复区域左端点
    t = np.linspace(0, T, NT + 1)
    x1 = 1/(np.sqrt(dt)*eps) #rescaled initial value


    # -- 2. Vector and Matrix Setup --
    p = np.arange(L, R, dp)

    exp_p = np.zeros(M)
    exp_p[:N] = np.exp(-np.abs(p[:N]))
    exp_p[N:] = np.exp(-np.abs(p[N:]))

    v0 = np.ones(2 * M)
    # Vectorized initialization of v0
    v0[0::2] = exp_p * x0  # Odd-indexed elements in MATLAB
    v0[1::2] = exp_p * x1  # Even-indexed elements in MATLAB

    # mu vector
    k_mu = np.arange(M)
    mu = 2 * np.pi * (k_mu - N) / (R - L)
    Du = sp.diags(mu)
    # -- 3. Generate Stable Random Variables --
    
    xi_BM = np.random.randn(NT) # generate standard Gaussian random number
    xi_scale = eps * r * xi_BM #rescaled random variable
    xi = r*xi_BM/np.sqrt(dt)


    # -- 4. FFT Scheme Setup --
    # Transformation matrix S is diagonal, represented by vector A
    A = np.ones(2 * M)
    A[2::4] = -1
    A[3::4] = -1

    # Apply transformation and FFT to initial condition
    c0 = A * v0
    c0[0::2] = np.fft.fft(c0[0::2])
    c0[1::2] = np.fft.fft(c0[1::2])
    c0 = c0 / M


    # -- 5. Solve the System of ODEs --
    c = np.zeros((2 * M, NT + 1), dtype=np.complex128)
    c[:, 0] = c0  # Set the initial condition at the first column (index 0)
    h = dt        # Time step size

    # Create a sparse identity matrix of size M x M
    Id = sp.identity(M, format='csr')
    Id_2M = sp.identity(2 * M, format='csr')

    # --- Time-stepping loop using the custom Runge-Kutta method ---
    for i in range(NT):
        # Construct the Hamiltonian matrix H_k for the current time step i
        # Note: 1j is Python's syntax for the imaginary unit.
        H_1k = sp.csr_matrix([[a, xi_scale[i] / 2.0], 
                            [xi_scale[i] / 2.0, 0]])
        
        H_2k = sp.csr_matrix([[0, -1j * xi_scale[i] / 2.0], 
                            [1j * xi_scale[i] / 2.0, 0]])
        
        # Calculate H_k using the sparse Kronecker product
        H_k = -1j * (sp.kron(Du, H_1k) - sp.kron(Id, H_2k))

        # Define the Crank-Nicolson operators
        LHS_op = Id_2M - (h / 2) * H_k
        RHS_vec = (Id_2M + (h / 2) * H_k) @ c[:, i]

        # Solve the sparse linear system for the next time step
        c[:, i + 1] = spsolve(LHS_op, RHS_vec)

        # -- 6. Recovery of v and X_t --
    v = np.zeros_like(c, dtype=np.complex128)

    # Perform IFFT across the 'mu' dimension (axis=0) for all time steps
    v_odd_rows = M * np.fft.ifft(c[0::2, :], axis=0)
    v_even_rows = M * np.fft.ifft(c[1::2, :], axis=0)
    v[0::2, :] = v_odd_rows
    v[1::2, :] = v_even_rows

    # Apply the inverse transformation S (element-wise multiplication by A)
    v = A[:, np.newaxis] * v

    v_wave = v[0::2, :]  # The wave v(t,p)

    # Recover the SDE path X_t using the integration method
    np_val = np.floor(p_start / dp)
    n_start = N + int(np_val)  # Python start index
    n_end = M                  # Python slice goes up to M-1
    pp = np.sum(np.real(v_wave[n_start:n_end, :]), axis=0)
    zz = np.sum(np.exp(-p[n_start:n_end])) * dp
    y_int = (pp * dp) / zz  
    y_int = np.real(y_int)

    # -- 7. Generate Comparison Paths --
    # Euler-Maruyama method for the SDE
    y_em = np.zeros(NT + 1)
    y_em[0] = x0
    for k in range(NT):
        y_em[k+1] = (1 + a * dt) * y_em[k] + xi[k] * dt

    # Explicit solution (assuming piecewise constant noise)
    y_expli = np.zeros(NT + 1)
    y_expli[0] = x0
    for k in range(NT):
        y_expli[k+1] = np.exp(a * dt) * y_expli[k] + (np.exp(a * dt) - 1) / a * xi[k]
    y_expli = np.real(y_expli)

    name = f'1D OU process classical dt={dt} na={na} T={T}'
    file_path, fig_path_black, fig_path_white = plot_save(name, t, [y_int], [y_expli], ylabel=['$X_t$'], xlabel='$t$')

    # Qiskit 构造线路
    qc = qiskit_circuit_classical(nx=nx)
    circuit_path = plot_circuit(name, qc, figFormat='svg')

    return file_path, fig_path_black, fig_path_white, circuit_path


# =======================
# 求解一般方程的函数
# =======================

def general(parameters, reference=False):
    """
    求解一般方程的函数
    参数:
    parameters: 字典的列表
    按顺序为：方程参数，边界条件，初始条件，数值方法，薛定谔方程参数

    返回:
    x: 空间网格
    u: 薛定谔化计算得到的解
    u1: 直接矩阵计算得到的解
    """

    from testAlgorithm.newModule.differential_operators import CDiff, ClassicalOperator


    # 解析参数
    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme

    derivative = eq.simplify_derivative()

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()


    Nx = 2**nx
    dx = L / (Nx + 1)
    x = np.arange(dx, L, dx)
    if bd == 'periodic':
        dx = L / Nx
        x = np.arange(0, L, dx)

    rhs = eq.bc.get_rhs(derivative, Nx, dx, scheme=scheme)
    b = source(x) + rhs
    theta = 1
    if T > 1:
        theta = 1 / T

    # 组合矩阵
    A = ClassicalOperator()
    for key, value in derivative.items():
        D_value = float(value)
        D_order = int(key)
        if D_value != 0:
            A += CDiff(Nx, dx, order=D_order, boundary=bd, scheme=scheme) * D_value
    A = A.get_matrix()

    if not reference:
        logCallback(0, START_CONSTRUCT_MATRIX)
    u0 = f0(x)

    if not reference:
        logCallback(0, COMPLETE)

    dim, A, u0 = pre_processing(A, u0, b=b, scale_b=theta)
    u1 = matrix_exponential(A=A, u0=u0, T=T)
    u1 = u1[:dim]
    if reference: 
        # return u1 as reference solution
        return u1
    
    if not reference:
        logCallback(0, START_CALCULATION)
    u = schro_classical(A=A, u0=u0, T=T, R=R, na=na, order=order, point=point)
    u = u[:dim]
    if not reference:
        logCallback(0, COMPLETE)

    name = f'1D {eq.type} classical nx={nx} na={na} T={T}'
    file_path, fig_path_black, fig_path_white = plot_save(name, x, [u], [u1])

    # Qiskit 构造线路
    qc = qiskit_circuit_classical(nx=nx)
    circuit_path = plot_circuit(name, qc, figFormat='svg')

    return file_path, fig_path_black, fig_path_white, circuit_path
