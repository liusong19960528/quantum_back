from testAlgorithm.block.operator import Heat_Equation_Hamiltonian, Ox_qiskit, Black_Scholes_Hamiltonian, general_1d_pde_hamiltonian, Heat_Equation_Hamiltonian_periodic_variable_coefficient
from testAlgorithm.src.QFT import QFT, IQFT
from testAlgorithm.settings.basic import check_stop_callback, logCallback, info_run_time
from testAlgorithm.settings.solutionPlot import plot_save, plot_block_circuit
from testAlgorithm.settings.info import *
import testAlgorithm.classical.equation as classical
import time
import numpy as np
import torch
from testAlgorithm.src.config_manager import  DeviceManager, DatetypeManager
from testAlgorithm.src.EXECUTE import EXECUTE
from testAlgorithm.block.QSP_Hamiltonian_Simulation import qsp_hamiltonian_simulation, qsp_hamiltonian_simulation_listbased
from testAlgorithm.settings.parameterParser import initial_schro_fp
from testAlgorithm.newModule.equation import Equation
from testAlgorithm.src.fundamental_digital_functions import generate_compact_p_2_normal
from scipy.linalg import expm
from scipy.stats import norm



def heat(parameters, split=False):
    """
    求解热方程的函数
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

    derivative = eq.simplify_derivative()

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析方程特有参数
    a = float(eq.parameters['a'])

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

    rhs = eq.bc.get_rhs(derivative, Nx, dx, scheme=scheme)
    b = source(x) + rhs
    if b is not None and not np.allclose(b, 0):
        raise ValueError(ERROR_BLOCK_SOURCE_SUPPORT)
    else:
        source_term = None
    u0 = f0(x)

    check_stop_callback()
    logCallback(0, START_CONSTRUCT_CIRCUIT)
    heat_hamiltonian, factor, number_of_ancilla, number_of_qubits = Heat_Equation_Hamiltonian(nx, na, 0, L, R, boundary = bd)

    # logCallback(0, START_QSP_PHASE_FACTOR_SOLVER)
    epsilon = 1e-16
    beta = 0.5
    heat_hamiltonian_simulation, factor2, number_of_ancilla2, number_of_qubits2, d = qsp_hamiltonian_simulation(
        heat_hamiltonian, nx + na, factor * a, number_of_ancilla, T, epsilon, beta, False)
    # logCallback(0, COMPLETE)
    heat_hamiltonian_simulation.prepend({'name': 'zoom_in', 'block_gate_sequence': QFT(na),
                                         'target': list(range(number_of_ancilla2, number_of_ancilla2 + na))})
    heat_hamiltonian_simulation.append(IQFT(na), list(range(number_of_ancilla2, number_of_ancilla2 + na)))

    logCallback(0, COMPLETE)
    
    logCallback(0, START_CALCULATION)
    start_time = time.time()
    device = DeviceManager().get_device()
    dtype = DatetypeManager().get_datetype()
    # create initial state
    dp = 2 * R * np.pi / 2 ** na
    p = np.arange(- R * np.pi, R * np.pi, step=dp)
    fp_state = initial_schro_fp(p, order=order)
    fp_norm = np.linalg.norm(fp_state)
    fp_state = fp_state / fp_norm

    u_state = f0(x)
    u_norm = np.linalg.norm(u_state)
    u_state = u_state / u_norm

    initial_state = np.kron(fp_state, u_state)

    ancilla_state = np.zeros(2 ** number_of_ancilla2)
    ancilla_state[0] = 1
    initial_state_full = np.kron(ancilla_state, initial_state)

    initial_state_GPU = torch.tensor(initial_state_full, dtype=dtype, device=device)

    output = EXECUTE(heat_hamiltonian_simulation.data(), initial_state_GPU)
    output = output.reshape(-1)

    # 胡俊鹏添加，此处 point 是 p 的值，并不是 index
    index = int(np.ceil(point / dp))
    k = 2 ** (na - 1) + index
    u = output[Nx * k : Nx * (k + 1)].cpu().numpy() * u_norm * factor2 / fp_state[k]
    u = u.real
    end_time = time.time()
    logCallback(0, COMPLETE)
    info_run_time(start_time, end_time)
    
    check_stop_callback()
    u1 = classical.heat(parameters=parameters, reference=True)
    #
    name = f'1D Heat Block-encoding x={nx} na={na} T={T}'
    file_path, fig_path_black, fig_path_white = plot_save(name, x, [u], [u1], split=split)
    #
    # Qiskit 构造线路
    Oeta = Ox_qiskit(nx)
    circuit_path = plot_block_circuit(name, Oeta, figFormat='svg')

    return file_path, fig_path_black, fig_path_white, circuit_path


def heatVariableCoefficient(parameters, split=False):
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
    logCallback(0, START_CONSTRUCT_CIRCUIT)
    heat_hamiltonian, factor, number_of_ancilla, number_of_qubits = Heat_Equation_Hamiltonian_periodic_variable_coefficient(nx, na, 0, L, R)

    # logCallback(0, START_QSP_PHASE_FACTOR_SOLVER)
    epsilon = 1e-16
    beta = 0.5
    heat_hamiltonian_simulation, factor2, number_of_ancilla2, number_of_qubits2, d = qsp_hamiltonian_simulation(
        heat_hamiltonian, nx + na, factor, number_of_ancilla, T, epsilon, beta, False)
    # logCallback(0, COMPLETE)
    heat_hamiltonian_simulation.prepend({'name': 'zoom_in', 'block_gate_sequence': QFT(na),
                                         'target': list(range(number_of_ancilla2, number_of_ancilla2 + na))})
    heat_hamiltonian_simulation.append(IQFT(na), list(range(number_of_ancilla2, number_of_ancilla2 + na)))

    logCallback(0, COMPLETE)

    logCallback(0, START_CALCULATION)
    start_time = time.time()
    device = DeviceManager().get_device()
    dtype = DatetypeManager().get_datetype()
    # create initial state
    dp = 2 * R * np.pi / 2 ** na
    p = np.arange(- R * np.pi, R * np.pi, step=dp)
    fp_state = initial_schro_fp(p, order=order)
    fp_norm = np.linalg.norm(fp_state)
    fp_state = fp_state / fp_norm

    u_state = f0(x)
    u_norm = np.linalg.norm(u_state)
    u_state = u_state / u_norm

    initial_state = np.kron(fp_state, u_state)

    ancilla_state = np.zeros(2 ** number_of_ancilla2)
    ancilla_state[0] = 1
    initial_state_full = np.kron(ancilla_state, initial_state)

    initial_state_GPU = torch.tensor(initial_state_full, dtype=dtype, device=device)

    output = EXECUTE(heat_hamiltonian_simulation.data(), initial_state_GPU)
    output = output.reshape(-1)

    # 胡俊鹏添加，此处 point 是 p 的值，并不是 index
    index = int(np.ceil(point / dp))
    k = 2 ** (na - 1) + index
    u = output[Nx * k: Nx * (k + 1)].cpu().numpy() * u_norm * factor2 / fp_state[k]
    u = u.real
    end_time = time.time()
    logCallback(0, COMPLETE)
    info_run_time(start_time, end_time)

    check_stop_callback()
    p2_matrix = generate_compact_p_2_normal(nx, 0, L)
    ax = 1 + np.cos(2 * np.pi * x / L)
    ax_matrix = np.diag(ax)
    u1 = expm(ax_matrix @ p2_matrix * T) @ u0
    #
    name = f'1D Heat Block-encoding x={nx} na={na} T={T}'
    file_path, fig_path_black, fig_path_white = plot_save(name, x, [u], [u1], split=split)
    #
    # Qiskit 构造线路
    Oeta = Ox_qiskit(nx)
    circuit_path = plot_block_circuit(name, Oeta, figFormat='svg')

    return file_path, fig_path_black, fig_path_white, circuit_path


def backHeat(parameters):
    """
        求解热方程的函数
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

    derivative = eq.simplify_derivative()

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析方程特有参数
    a = float(eq.parameters['a'])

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

    rhs = eq.bc.get_rhs(derivative, Nx, dx, scheme=scheme)
    b = source(x) + rhs
    if b is not None and not np.allclose(b, 0):
        raise ValueError(ERROR_BLOCK_SOURCE_SUPPORT)
    else:
        source_term = None
    u0 = f0(x)

    check_stop_callback()
    logCallback(0, START_CONSTRUCT_CIRCUIT)
    heat_hamiltonian, factor, number_of_ancilla, number_of_qubits = Heat_Equation_Hamiltonian(nx, na, 0, L, R,
                                                                                              boundary=bd)

    # logCallback(0, START_QSP_PHASE_FACTOR_SOLVER)
    epsilon = 1e-16
    beta = 0.5
    heat_hamiltonian_simulation, factor2, number_of_ancilla2, number_of_qubits2, d = qsp_hamiltonian_simulation(
        heat_hamiltonian, nx + na, factor * a, number_of_ancilla, T, epsilon, beta, True)
    # logCallback(0, COMPLETE)
    heat_hamiltonian_simulation.prepend({'name': 'zoom_in', 'block_gate_sequence': QFT(na),
                                         'target': list(range(number_of_ancilla2, number_of_ancilla2 + na))})
    heat_hamiltonian_simulation.append(IQFT(na), list(range(number_of_ancilla2, number_of_ancilla2 + na)))

    logCallback(0, COMPLETE)

    logCallback(0, START_CALCULATION)
    start_time = time.time()
    device = DeviceManager().get_device()
    dtype = DatetypeManager().get_datetype()
    # create initial state
    dp = 2 * R * np.pi / 2 ** na
    p = np.arange(- R * np.pi, R * np.pi, step=dp)
    fp_state = initial_schro_fp(p, order=order)
    fp_norm = np.linalg.norm(fp_state)
    fp_state = fp_state / fp_norm

    u_state = f0(x)
    u_norm = np.linalg.norm(u_state)
    u_state = u_state / u_norm

    initial_state = np.kron(fp_state, u_state)

    ancilla_state = np.zeros(2 ** number_of_ancilla2)
    ancilla_state[0] = 1
    initial_state_full = np.kron(ancilla_state, initial_state)

    initial_state_GPU = torch.tensor(initial_state_full, dtype=dtype, device=device)

    output = EXECUTE(heat_hamiltonian_simulation.data(), initial_state_GPU)
    output = output.reshape(-1)

    # 胡俊鹏添加，此处 point 是 p 的值，并不是 index
    index = int(np.ceil(point / dp))
    k = 2 ** (na - 1) + index
    u = output[Nx * k: Nx * (k + 1)].cpu().numpy() * u_norm * factor2 / fp_state[k]
    u = u.real
    end_time = time.time()
    logCallback(0, COMPLETE)
    info_run_time(start_time, end_time)

    check_stop_callback()
    parameters['equation']['par_fix']['a'] = '-' + parameters['equation']['par_fix']['a']
    u1 = classical.heat(parameters=parameters, reference=True)
    #
    name = f'1D Heat Block-encoding x={nx} na={na} T={T}'
    file_path, fig_path_black, fig_path_white = plot_save(name, x, [u], [u1], split=True)
    #
    # Qiskit 构造线路
    Oeta = Ox_qiskit(nx)
    circuit_path = plot_block_circuit(name, Oeta, figFormat='svg')
    return file_path, fig_path_black, fig_path_white, circuit_path

# def backHeat2d(parameters):
#     parameters['equation']['par_fix']['a1'] = '-' + parameters['equation']['par_fix']['a1']
#     parameters['equation']['par_fix']['a2'] = '-' + parameters['equation']['par_fix']['a2']
#     return heat2d(parameters)

def blackScholes(parameters):
    """
    求解black Scholes方程的函数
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

    S_max = eq.parameters.get('S_max', K + 20)
    Na = 2 ** na


    check_stop_callback()
    ns = nx
    Ns = 2 ** ns
    dx = S_max / Ns   # Stock price step size
    S = np.linspace(0, S_max, Ns + 1)[1:] # Discretized grid for stock prices and times

    check_stop_callback()
    logCallback(0, START_CONSTRUCT_CIRCUIT)
    black_scholes_hamiltonian, factor, number_of_ancilla, number_of_qubits = Black_Scholes_Hamiltonian(ns, na, R, r, sigma, S_max)

    # logCallback(0, START_QSP_PHASE_FACTOR_SOLVER)
    epsilon = 1e-10
    beta = 0.5
    black_scholes_hamiltonian_simulation, factor2, number_of_ancilla2, number_of_qubits2, d = qsp_hamiltonian_simulation_listbased(
        black_scholes_hamiltonian, ns + 1 + na, factor, number_of_ancilla, T, epsilon, beta, False)
    print("QSP degree d =", d, " #ancilla2 =", number_of_ancilla2, " #qubits2 =", number_of_qubits2)
    # logCallback(0, COMPLETE)

    ## Perform Fourier transform on the Schrödingerization variable p
    black_scholes_hamiltonian_simulation.insert(0, {'name': 'zoom_in', 'block_gate_sequence': QFT(na),
                                                    'target': list(
                                                        range(number_of_qubits2 - na, number_of_qubits2))})
    black_scholes_hamiltonian_simulation.append({'name': 'zoom_in', 'block_gate_sequence': IQFT(na),
                                                 'target': list(range(number_of_qubits2 - na, number_of_qubits2))})
    ## Swap the positions of the Schrödingerized variable p and the spatial variable x, ensuring x is placed last
    if na == (ns + 1):
        for i in range(na):
            black_scholes_hamiltonian_simulation.append(
                {'name': 'swap', 'target': [number_of_qubits2 - 1 - i, number_of_qubits2 - na - 1 - i]})
    elif na < (ns + 1):
        for i in range(na):
            black_scholes_hamiltonian_simulation.append(
                {'name': 'swap', 'target': [number_of_ancilla2 + i, number_of_ancilla2 + (ns + 1) + i]})
        for i in range(na):
            for j in range((ns + 1) - na):
                black_scholes_hamiltonian_simulation.append({'name': 'swap', 'target': [number_of_ancilla2 + (ns + 1) + i - j,
                                                                               number_of_ancilla2 + (ns + 1) + i - j - 1]})
    elif na > (ns + 1):
        for i in range((ns + 1)):
            black_scholes_hamiltonian_simulation.append(
                {'name': 'swap', 'target': [number_of_ancilla2 + i, number_of_ancilla2 + (ns + 1) + i]})
        for i in range(na - (ns + 1)):
            for j in range((ns + 1)):
                black_scholes_hamiltonian_simulation.append({'name': 'swap', 'target': [number_of_ancilla2 + 2 * (ns + 1) + i - j,
                                                                               number_of_ancilla2 + 2 * (ns + 1) + i - j - 1]})
    logCallback(0, COMPLETE)
    
    logCallback(0, START_CALCULATION)
    start_time = time.time()
    device = DeviceManager().get_device()
    dtype = DatetypeManager().get_datetype()

    # Create the initial state for the Schrödingerization variable p
    dp = 2 * R * np.pi / 2 ** na
    p = np.arange(- R * np.pi, R * np.pi, step=dp)
    fp_state = initial_schro_fp(p, order=order)
    fp_norm = np.linalg.norm(fp_state)
    fp_state = fp_state / fp_norm # Normalization

    ## Create the initial state for the spatial variable s
    # Create inhomogeneous term
    b = np.zeros(Ns)
    b[-1] = r * S[-1] + sigma ** 2 * S[-1] ** 2 / dx
    # Extended system initial state
    v = np.zeros(2 * Ns)
    v[:Ns] = np.maximum(S - K, 0)
    v[Ns:] = b

    v_norm = np.linalg.norm(v)
    u_state = v / v_norm  # Normalization

    initial_state = np.kron(u_state, fp_state)

    # Create ancilla qubits
    ancilla_state = np.zeros(2 ** number_of_ancilla2)
    ancilla_state[0] = 1

    # Create the initial state for the whole quantum circuit
    initial_state_full = np.kron(ancilla_state, initial_state)
    initial_state_GPU = torch.tensor(initial_state_full, dtype=dtype, device=device)

    output = EXECUTE(black_scholes_hamiltonian_simulation, initial_state_GPU)
    output = output.reshape(-1)

    # 胡俊鹏添加，此处 point 是 p 的值，并不是 index
    index = int(np.ceil(point / dp))
    k = 2 ** (na - 1) + index
    u = output[2 ** (ns + 1) * k : 2 ** (ns + 1) * k + 2 ** ns].cpu().numpy() * fp_norm * v_norm * factor2 / (fp_state[k] * fp_norm)
    u = u.real
    end_time = time.time()
    logCallback(0, COMPLETE)
    info_run_time(start_time, end_time)

    check_stop_callback()

    delta_t = T
    d1 = (np.log(S/K) + (r + sigma**2/2)* delta_t ) / (sigma*np.sqrt(delta_t))
    d2 = d1 - sigma * np.sqrt(delta_t)
    u1 = S * norm.cdf(d1) - K * np.exp(-r * delta_t) * norm.cdf(d2)

    #
    name = f'1D Black-Scholes Block-encoding x={nx} na={na} T={T}'
    file_path, fig_path_black, fig_path_white = plot_save(name, S, [u], [u1], xlabel='S', ylabel=['Option Price'])
    
    # Qiskit 构造线路
    Oeta = Ox_qiskit(nx)
    circuit_path = plot_block_circuit(name, Oeta)

    return file_path, fig_path_black, fig_path_white, circuit_path


# def blackScholes(parameters):
#     """
#     求解black Scholes方程的函数
#     参数:
#     parameters: 字典的列表
#     按顺序为：方程参数，边界条件，初始条件，数值方法，薛定谔方程参数
#
#     返回:
#     x: 空间网格
#     u: 薛定谔化计算得到的解
#     u1: 直接矩阵计算得到的解
#     """
#
#     # 解析参数
#     check_stop_callback()
#
#     eq = Equation(parameters)
#     bd = eq.bc.type
#     scheme = eq.scheme
#
#     L, T, source, ns, na, R, point, order, f0 = eq.get_common_coefficients()
#
#     # 解析方程特有参数
#     r = eq.parameters['r']
#     sigma = eq.parameters['sigma']
#     K = eq.parameters['K']
#     r, sigma, K = float(r), float(sigma), float(K)
#
#     S_max = eq.parameters.get('S_max', K + 20)
#
#     Na = 2 ** na
#
#
#     check_stop_callback()
#     Ns = 2 ** ns
#     dx = S_max / Ns   # Stock price step size
#     S = np.linspace(0, S_max, Ns + 1)[1:] # Discretized grid for stock prices and times
#
#     check_stop_callback()
#     logCallback(0, START_CONSTRUCT_CIRCUIT)
#     black_scholes_hamiltonian, factor, number_of_ancilla, number_of_qubits = Black_Scholes_Hamiltonian(ns, na, R, r, sigma, S_max)
#
#     logCallback(0, START_QSP_PHASE_FACTOR_SOLVER)
#     epsilon = 1e-16
#     beta = 0.5
#     black_scholes_hamiltonian_simulation, factor2, number_of_ancilla2, number_of_qubits2, d = qsp_hamiltonian_simulation(
#         black_scholes_hamiltonian, ns + 1 + na, factor, number_of_ancilla, T, epsilon, beta, True)
#     logCallback(0, COMPLETE)
#     ## Perform Fourier transform on the Schrödingerization variable p
#     black_scholes_hamiltonian_simulation.insert(0, {'name': 'zoom_in', 'block_gate_sequence': QFT(na),
#                                                     'target': list(
#                                                         range(number_of_qubits2 - na, number_of_qubits2))})
#     black_scholes_hamiltonian_simulation.append({'name': 'zoom_in', 'block_gate_sequence': IQFT(na),
#                                                  'target': list(range(number_of_qubits2 - na, number_of_qubits2))})
#     ## Swap the positions of the Schrödingerized variable p and the spatial variable x, ensuring x is placed last
#     if na == (ns + 1):
#         for i in range(na):
#             black_scholes_hamiltonian_simulation.append(
#                 {'name': 'swap', 'target': [number_of_qubits2 - 1 - i, number_of_qubits2 - na - 1 - i]})
#     elif na < (ns + 1):
#         for i in range(na):
#             black_scholes_hamiltonian_simulation.append(
#                 {'name': 'swap', 'target': [number_of_ancilla2 + i, number_of_ancilla2 + (ns + 1) + i]})
#         for i in range(na):
#             for j in range((ns + 1) - na):
#                 black_scholes_hamiltonian_simulation.append({'name': 'swap', 'target': [number_of_ancilla2 + (ns + 1) + i - j,
#                                                                                number_of_ancilla2 + (ns + 1) + i - j - 1]})
#     elif na > (ns + 1):
#         for i in range((ns + 1)):
#             black_scholes_hamiltonian_simulation.append(
#                 {'name': 'swap', 'target': [number_of_ancilla2 + i, number_of_ancilla2 + (ns + 1) + i]})
#         for i in range(na - (ns + 1)):
#             for j in range((ns + 1)):
#                 black_scholes_hamiltonian_simulation.append({'name': 'swap', 'target': [number_of_ancilla2 + 2 * (ns + 1) + i - j,
#                                                                                number_of_ancilla2 + 2 * (ns + 1) + i - j - 1]})
#     logCallback(0, COMPLETE)
#
#     logCallback(0, START_CALCULATION)
#     start_time = time.time()
#     device = DeviceManager().get_device()
#     dtype = DatetypeManager().get_datetype()
#
#     # Create the initial state for the Schrödingerization variable p
#     dp = 2 * R * np.pi / Na
#     p_state = np.arange(- R * np.pi, R * np.pi, step=dp)
#     p_state = np.exp(-np.abs(p_state))
#     p_norm = np.linalg.norm(p_state)
#     p_state = p_state / p_norm  # Normalization
#
#     ## Create the initial state for the spatial variable s
#     # Create inhomogeneous term
#     b = np.zeros(Ns)
#     b[-1] = r * S[-1] + sigma ** 2 * S[-1] ** 2 / dx
#     # Extended system initial state
#     v = np.zeros(2 * Ns)
#     v[:Ns] = np.maximum(S - K, 0)
#     v[Ns:] = b
#
#     v_norm = np.linalg.norm(v)
#     u_state = v / v_norm  # Normalization
#
#     initial_state = np.kron(u_state, p_state)
#
#     # Create ancilla qubits
#     ancilla_state = np.zeros(2 ** number_of_ancilla2)
#     ancilla_state[0] = 1
#
#     # Create the initial state for the whole quantum circuit
#     initial_state_full = np.kron(ancilla_state, initial_state)
#     initial_state_GPU = torch.tensor(initial_state_full, dtype=dtype, device=device)
#
#     output = EXECUTE(black_scholes_hamiltonian_simulation, initial_state_GPU)
#     output = output.reshape(-1)
#
#     k = Na // 2 + 2  # The Schrödingerization mode for solution recovery
#     u = output[2 ** (ns + 1) * k : 2 ** (ns + 1) * k + 2 ** ns].cpu().numpy() * p_norm * v_norm * factor2 / (p_state[k] * p_norm)
#     u = u.real
#     end_time = time.time()
#     logCallback(0, COMPLETE)
#     info_run_time(start_time, end_time)
#
#     check_stop_callback()
#
#
#
#     u1 = classical.blackScholes(parameters=parameters, reference=True)
#
#     name = f'1D Black Scholes Block-encoding x={ns} na={na} T={T}'
#     file_path, fig_path_black, fig_path_white = plot_save(name, S, [u], [u1])
#
#     # Qiskit 构造线路
#     Oeta = Ox_qiskit(nx)
#     circuit_path = plot_block_circuit(name, Oeta)
#
#     return file_path, fig_path_black, fig_path_white, circuit_path


def general(parameters):
    """
    求解热方程的函数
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

    derivative = eq.simplify_derivative()

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析0到2阶导数参数
    coefficients = [0, 0, 0]
    for key, value in derivative.items():
        if int(key) > 2:
            raise ValueError(ERROR_DERIVATIVE_ORDER)
        coefficients[int(key)] = float(value)

    check_stop_callback()
    Nx = 2 ** nx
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
    rhs = eq.bc.get_rhs(derivative, Nx, dx, scheme=scheme)
    b = source(x) + rhs
    if b is not None and not np.allclose(b, 0):
        raise ValueError(ERROR_BLOCK_SOURCE_SUPPORT)
    else:
        source_term = None

    u0 = f0(x)

    check_stop_callback()
    logCallback(0, START_CONSTRUCT_CIRCUIT)
    pde_hamiltonian, factor, number_of_ancilla, number_of_qubits = general_1d_pde_hamiltonian(nx, na, 0, L, R, coefficients, boundary = bd, style = None, source_term = source_term)

    # logCallback(0, START_QSP_PHASE_FACTOR_SOLVER)
    epsilon = 1e-16
    beta = 0.5
    pde_hamiltonian_simulation, factor2, number_of_ancilla2, number_of_qubits2, d = qsp_hamiltonian_simulation(
        pde_hamiltonian, number_of_qubits - number_of_ancilla, factor, number_of_ancilla, T, epsilon, beta, False)
    # logCallback(0, COMPLETE)
    pde_hamiltonian_simulation.prepend({'name': 'zoom_in', 'block_gate_sequence': QFT(na),
                                        'target': list(range(number_of_ancilla2, number_of_ancilla2 + na))})
    pde_hamiltonian_simulation.append(IQFT(na), list(range(number_of_ancilla2, number_of_ancilla2 + na)))
    # heat_hamiltonian_simulation.insert(0, {'name': 'zoom_in', 'block_gate_sequence': QFT(na),
    #                                     'target': list(range(number_of_qubits2 - na, number_of_qubits2))})
    # heat_hamiltonian_simulation.append({'name': 'zoom_in', 'block_gate_sequence': IQFT(na),
    #                                     'target': list(range(number_of_qubits2 - na, number_of_qubits2))})

    logCallback(0, COMPLETE)
    
    logCallback(0, START_CALCULATION)
    start_time = time.time()
    device = DeviceManager().get_device()
    dtype = DatetypeManager().get_datetype()
    # create initial state
    dp = 2 * R * np.pi / 2 ** na
    p = np.arange(- R * np.pi, R * np.pi, step=dp)
    fp_state = initial_schro_fp(p, order=order)
    fp_norm = np.linalg.norm(fp_state)
    fp_state = fp_state / fp_norm

    u_state = f0(x)
    u_norm = np.linalg.norm(u_state)
    u_state = u_state / u_norm

    initial_state = np.kron(fp_state, u_state)

    ancilla_state = np.zeros(2 ** number_of_ancilla2)
    ancilla_state[0] = 1
    initial_state_full = np.kron(ancilla_state, initial_state)

    initial_state_GPU = torch.tensor(initial_state_full, dtype=dtype, device=device)

    output = EXECUTE(pde_hamiltonian_simulation.data(), initial_state_GPU)
    output = output.reshape(-1)

    # 胡俊鹏添加，此处 point 是 p 的值，并不是 index
    index = int(np.ceil(point / dp))
    k = 2 ** (na - 1) + index
    u = output[Nx * k : Nx * (k + 1)].cpu().numpy() * u_norm * factor2 / fp_state[k]
    u = u.real
    end_time = time.time()
    logCallback(0, COMPLETE)
    info_run_time(start_time, end_time)
    
    check_stop_callback()
    u1 = classical.general(parameters=parameters, reference=True)
    #
    name = f'1D {eq.type} Block-encoding x={nx} na={na} T={T}'
    file_path, fig_path_black, fig_path_white = plot_save(name, x, [u], [u1])
    
    # Qiskit 构造线路
    Oeta = Ox_qiskit(nx)
    circuit_path = plot_block_circuit(name, Oeta)

    return file_path, fig_path_black, fig_path_white, circuit_path

