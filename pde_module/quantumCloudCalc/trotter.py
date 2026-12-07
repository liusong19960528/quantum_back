from testAlgorithm.trotter.operator import *
from testAlgorithm.settings.basic import check_stop_callback, logCallback, info_run_time
from testAlgorithm.settings.solutionPlot import plot_save, plot_circuit, plot2d_save
from testAlgorithm.settings.info import *
from testAlgorithm.newModule.equation import Equation
import testAlgorithm.classical.equation as classical
import time
import sympy

def heat(parameters):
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

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析方程特有参数
    a = float(eq.parameters['a'])

    dt = eq.dt
    Nt = int(T / dt)

    u1 = classical.heat(parameters=parameters, reference=True, solution=True, logger=False)

    check_stop_callback()
    Nx = 2**nx
    dx = L / (Nx + 1)
    x = np.arange(dx, L, dx)
    if bd == 'periodic':
        dx = L / Nx
        x = np.arange(0, L, dx)
    u0 = f0(x, L)
    b = source(x) * T if T > 1 else source(x)
    theta = 1 / T if T > 1 else 1
    
    check_stop_callback()
    # logCallback(0, START_CONSTRUCT_CIRCUIT)
    gamma0 = -2 * dt / dx**2

    name = f'1D Heat Lie-Trotter x={nx} na={na} T={T} dt={dt}'
    # Qiskit 构造线路
    H1 = second_order_derivative(a * gamma0 / R, nx, boundary_condition=bd, style='qiskit')
    H2 = None
    if (b is not None) and (not np.allclose(b, 0)):
        H1, H2 = control_H_b(nx, theta=theta*dt, H1=H1, H2=H2, style='qiskit')
    oqc = optimize_schro(nx=nx, na=na, H1=H1, H2=H2, Nt=Nt, u0=u0, R=R)
    # oqc.decompose(reps=5).draw('mpl', filename=f'{name}_test_circuit.png')
    # raise ValueError("The circuit size is too large!")
    
    oqc.measure_all()

    return name, x, nx, na, R, u0, u1, oqc

def heat2d(parameters):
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
    check_stop_callback()
    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析方程特有参数
    a1 = float(eq.parameters['a1'])
    a2 = float(eq.parameters['a2'])

    dt = eq.dt
    Nt = int(T / dt)

    check_stop_callback()
    Nx = 2**nx
    dx = L / (Nx + 1)
    x = np.arange(dx, L, dx)
    y = np.arange(dx, L, dx)
    if bd == 'periodic':
        dx = L / Nx
        x = np.arange(0, L, dx)
        y = np.arange(0, L, dx)
    u0 = f0(x, y, L) 
    u0 = u0.flatten()
    
    check_stop_callback()
    logCallback(0, START_CONSTRUCT_CIRCUIT)
    gamma0 = -2 * dt / dx**2
    D2 = lambda a, style='': second_order_derivative(a * gamma0 / R, nx, boundary_condition=bd, style=style)
    
    H1 = GateSequence()
    H1.append(D2(a1), range(nx))
    H1.append(D2(a2), range(nx, 2*nx))
    
    H2 = None
    logCallback(0, COMPLETE)

    logCallback(0, START_CALCULATION)
    start_time = time.time()
    u, qc = new_schro(u0=u0, H1=H1, H2=H2, R=R, na=na, Nt=Nt, order=order, point=point)
    end_time = time.time()
    u = u.reshape((Nx, Nx))
    logCallback(0, COMPLETE)
    info_run_time(start_time, end_time)

    check_stop_callback()
    u1 = classical.heat2d(parameters=parameters, reference=True)
    
    name = f'2D Heat Lie-Trotter x={nx} na={na} T={T} dt={dt}'
    file_path, fig_path = plot2d_save(name, x, y, [u], [u1])

    # Qiskit 构造线路    
    rx = QuantumRegister(nx, name='x')
    ry = QuantumRegister(nx, name='y')
    H1 = QuantumCircuit(rx, ry, name='U1')
    H1.append(D2(a1, 'qiskit'), rx)
    H1.append(D2(a2, 'qiskit'), ry)
    H2 = None

    qc = qiskit_circuit(nx=nx, na=na, H1=H1, H2=H2, dim=2)

    circuit_path = plot_circuit(name, qc, H1, H2, figFormat='png')

    return [file_path], [fig_path], circuit_path

def advection(parameters):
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
    check_stop_callback()
    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析方程特有参数
    a = float(eq.parameters['a'])

    dt = eq.dt
    Nt = int(T / dt)

    Nx = 2**nx
    dx = L / (Nx + 1)
    x = np.arange(dx, L, dx)
    if bd == 'periodic':
        dx = L / Nx
        x = np.arange(0, L, dx)
    u0 = f0(x, L)
    
    logCallback(0, START_CONSTRUCT_CIRCUIT)
    gamma1 = -dt / dx 
    if scheme == 'upwind':
        H1 = second_order_derivative(abs(a) * gamma1 / R, nx, boundary_condition=bd)
    elif scheme == 'central':
        H1 = None
    H2 = first_order_derivative(a * gamma1, nx, boundary_condition=bd) # H2
    logCallback(0, COMPLETE)

    logCallback(0, START_CALCULATION)
    start_time = time.time()
    u, qc = new_schro(u0=u0, H1=H1, H2=H2, R=R, na=na, Nt=Nt, order=order, point=point)
    end_time = time.time()
    logCallback(0, COMPLETE)
    info_run_time(start_time, end_time)
    
    u1 = classical.advection(parameters=parameters, reference=True)

    name = f'1D Advection Lie-Trotter x={nx} na={na} T={T} dt={dt}'
    file_path, fig_path = plot_save(name, x, [u], [u1])

    # Qiskit 构造线路
    if scheme == 'upwind':
        H1 = second_order_derivative(abs(a) * gamma1 / R, nx, boundary_condition=bd, style='qiskit')
    elif scheme == 'central':
        H1 = None
    H2 = first_order_derivative(a * gamma1, nx, boundary_condition=bd, style='qiskit') # H2
    qc = qiskit_circuit(nx=nx, na=na, H1=H1, H2=H2)

    circuit_path = plot_circuit(name, qc, H1, H2, figFormat='png')
    
    return [file_path], [fig_path], circuit_path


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
    check_stop_callback()

    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析方程特有参数
    r = eq.parameters['r']
    sigma = eq.parameters['sigma']
    K = eq.parameters['K']
    r, sigma, K= float(r), float(sigma), float(K)
    L1 = eq.parameters.get('L1', np.log(1e-4))
    L2 = eq.parameters.get('L2', np.log(10 * K))

    dt = eq.dt
    Nt = int(T / dt)

    Nx = 2**nx
    dx = (L2 - L1) / (Nx + 1)
    x = np.arange(L1 + dx , L2, step=dx)

    u0 = f0(x, K)
    scale_b = K * (0.5 * sigma**2 / (dx**2) + 0.25 * (-sigma**2 + 2 * r) / dx)
    u0 = np.concatenate((u0, np.ones(Nx) * scale_b))

    logCallback(0, START_CONSTRUCT_CIRCUIT)
    gamma1 = -dt / dx
    gamma2 = -2 * dt / dx**2

    H1 = GateSequence()
    H1.append(controlled_second_order_derivative(sigma**2 * gamma2/2/R, nx, ctrl_state='0'), [nx] + list(range(nx)))
    H1.mcrx(dt/R, range(nx), nx)
    H1.gp(-r * dt / R, 0)

    H2 = GateSequence()
    H2.append(controlled_first_order_derivative((r-sigma**2/2) * gamma1, nx, ctrl_state='0'), [nx] + list(range(nx)))
    H2.mcry(dt, range(nx), nx)
    logCallback(0, COMPLETE)

    logCallback(0, START_CALCULATION)
    start_time = time.time()
    u, qc = new_schro(u0=u0, H1=H1, H2=H2, R=R, na=na, Nt=Nt, order=order, point=point)
    end_time = time.time()
    u = u[:Nx] + np.exp(x)
    logCallback(0, COMPLETE)
    info_run_time(start_time, end_time)

    u1 = classical.blackScholes(parameters=parameters, reference=True)

    end = int((np.log(2*K)-L1) / dx)
    name = f'1D Black Scholes Lie-Trotter x={nx} na={na} T={T} dt={dt}'
    file_path, fig_path = plot_save(name, np.exp(x[:end]), [u[:end]], [u1[:end]])

    # Qiskit 构造线路
    H1 = QuantumCircuit(nx + 1, global_phase=-r * dt / R, name='U1')
    H1.append(controlled_second_order_derivative(sigma**2 * gamma2/2/R, nx, ctrl_state='0', style='qiskit'), [nx] + list(range(nx)))
    H1.mcrx(dt/R, range(nx), nx)

    H2 = QuantumCircuit(nx + 1, name='U2')
    H2.append(controlled_first_order_derivative((r-sigma**2/2) * gamma1, nx, ctrl_state='0', style='qiskit'), [nx] + list(range(nx)))
    H2.mcry(dt, range(nx), nx)

    qc = qiskit_circuit(nx=nx+1, na=na, H1=H1, H2=H2)

    circuit_path = plot_circuit(name, qc, H1, H2, figFormat='png')

    return [file_path], [fig_path], circuit_path

def elasticWave(parameters):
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
    check_stop_callback()
    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析方程特有参数
    rho = eq.parameters['rho']
    lamb = eq.parameters['lambda']
    mu = eq.parameters['mu']
    rho, lamb, mu = float(rho), float(lamb), float(mu)
    f1 = eq.ic.data.get('f1')

    dt = eq.dt
    Nt = int(T / dt)

    Nx = 2**nx
    dx = L / Nx
    x = np.arange(0, L, step=dx)
    kappa = np.sqrt((lamb + 2 * mu) / rho)
    gamma = np.sqrt((lamb + 2 * mu) * rho)

    sigma0 = f0(x, L)
    v0 = f1(x)
    if isinstance(v0, (int, float)):
        v0 = np.ones_like(x) * v0
    u0 = np.concatenate((v0, sigma0 / gamma))

    logCallback(0, START_CONSTRUCT_CIRCUIT)
    gamma1 = -dt / dx

    H1 = None

    H2 = GateSequence()
    H2.h(nx)
    H2.append(controlled_first_order_derivative(kappa * gamma1, nx, ctrl_state='0'), [nx] + list(range(nx)))
    H2.append(controlled_first_order_derivative(-kappa * gamma1, nx, ctrl_state='1'), [nx] + list(range(nx)))
    H2.h(nx)
    logCallback(0, COMPLETE)

    logCallback(0, START_CALCULATION)
    start_time = time.time()
    u, qc = new_schro(u0=u0, H1=H1, H2=H2, R=R, na=na, Nt=Nt, order=order, point=point)
    end_time = time.time()
    v = u[:Nx]
    sigma = u[Nx:Nx*2] * gamma
    logCallback(0, COMPLETE)
    info_run_time(start_time, end_time)

    v1, sigma1 = classical.elasticWave(parameters=parameters, reference=True)

    name = f'1D Elastic wave Lie-Trotter x={nx} na={na} T={T} dt={dt}'
    file_path, fig_path = plot_save(name, x, [v, sigma], [v1, sigma1], ['v', '$\\sigma$'])

    # Qiskit 构造线路
    H1 = None

    H2 = QuantumCircuit(nx+1)
    H2.h(nx)
    H2.append(controlled_first_order_derivative(kappa * gamma1 / R, nx, ctrl_state='0', style='qiskit'), [nx] + list(range(nx)))
    H2.append(controlled_first_order_derivative(-kappa * gamma1 / R, nx, ctrl_state='1', style='qiskit'), [nx] + list(range(nx)))
    H2.h(nx)

    qc = qiskit_circuit(nx=nx+1, na=na, H1=H1, H2=H2)

    circuit_path = plot_circuit(name, qc, H1, H2, figFormat='png')

    return [file_path], [fig_path], circuit_path

def burgers(parameters):
    """
    求解Burgers方程的函数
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
    ic = eq.ic.type

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析方程特有参数
    nu = float(eq.parameters['nu']) #粘性项系数
    nl = int(eq.schrodinger.get('nl', 30))

    dt = eq.dt
    Nt = int(T / dt)

    Nx = 2**nx
    dx = L / (Nx + 1)
    x = np.arange(dx, L, dx)
    l_vec = np.linspace(-1,1,nl)
    if ic == 'Gaussian':
        nl = 10
        l_vec = np.linspace(0, 1, nl)
    dl = 1/(nl-1)
    v=0
    v_norm=0
    
    if bd == 'periodic':
        dx = L / Nx
        x = np.arange(0, L, dx)
    u0 = f0(x, L)
   
        
    # logCallback(0, trans('构建H1, H2线路'))
    gamma0 = -2 * dt / dx**2
    gamma1 = -dt / dx 
    logCallback(0, START_CALCULATION)
    start_time = time.time()
    for l in l_vec:
        phi=l*np.ones(u0.size)-u0
        w = 0.1
        # the numerical simulation of Delta function,which \beta(x/w)=1/(2w)(1+cos(pi*x/w))
        psi=np.where(abs(phi) > w,0,(1/w/2)*(1+np.cos(np.pi*phi/w)) )
        H1 = second_order_derivative((-abs(l) * gamma1 + nu * gamma0 ) / R, nx, boundary_condition=bd)
        H2 = first_order_derivative(-l * gamma1, nx, boundary_condition=bd) # H2

        u_l, qc = new_schro(u0=psi, H1=H1, H2=H2, R=R, na=na, Nt=Nt, order=order, point=point)
        v=v+l*u_l*dl
        v_norm =v_norm+u_l*dl
    end_time = time.time()
    logCallback(0, COMPLETE)
    u=v/v_norm
    info_run_time(start_time, end_time)

    u1 = classical.burgers(parameters=parameters, reference=True)

    name = f'1D Burgers Lie-Trotter x={nx} na={na} T={T} dt={dt}'
    file_path, fig_path = plot_save(name, x, [u], [u1])


    l=0
    # Qiskit 构造线路
    H1 = second_order_derivative((-abs(l) * gamma1 + nu * gamma0 ) / R, nx, boundary_condition=bd, style='qiskit')
    H2 = first_order_derivative(l * gamma1, nx, boundary_condition=bd, style='qiskit') # H2
    qc = qiskit_circuit(nx=nx, na=na, H1=H1, H2=H2)

    circuit_path = plot_circuit(name, qc, H1, H2, figFormat='png')
    
    return [file_path], [fig_path], circuit_path

def traffic(parameters):
    """
    求解traffic方程的函数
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
    ic = eq.ic.type

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析方程特有参数
    nl = int(eq.schrodinger.get('nl', 30))
    u = sympy.symbols('u')
    flow = sympy.sympify(eq.parameters['f(u)'])
    flowx = sympy.diff(flow, u)
    fx = sympy.lambdify(u, flowx, 'numpy')

    dt = eq.dt
    Nt = int(T / dt)

    Nx = 2**nx
    dx = L / (Nx + 1)
    x = np.arange(dx, L, dx)
    l_vec = np.linspace(-1,1,nl)
    if ic == 'Gaussian':
        nl = 10
        l_vec = np.linspace(0, 1, nl)
    dl = 1/(nl-1)
    v=0
    v_norm=0
    
    if bd == 'periodic':
        dx = L / Nx
        x = np.arange(0, L, dx)
    u0 = f0(x, L)
   
        
    # logCallback(0, trans('构建H1, H2线路'))
    gamma1 = -dt / dx 
    logCallback(0, START_CALCULATION)
    start_time = time.time()
    for l in l_vec:
        fxl = fx(l)
        phi=l*np.ones(u0.size)-u0
        w = 0.1
        # the numerical simulation of Delta function,which \beta(x/w)=1/(2w)(1+cos(pi*x/w))
        psi=np.where(abs(phi) > w,0,(1/w/2)*(1+np.cos(np.pi*phi/w)) )
        H1 = second_order_derivative((-abs(fxl) * gamma1 ) / R, nx, boundary_condition=bd)
        H2 = first_order_derivative(-fxl * gamma1, nx, boundary_condition=bd) # H2

        u_l, qc = new_schro(u0=psi, H1=H1, H2=H2, R=R, na=na, Nt=Nt, order=order, point=point)
        v=v+l*u_l*dl
        v_norm =v_norm+u_l*dl
    end_time = time.time()
    logCallback(0, COMPLETE)
    u=v/v_norm
    info_run_time(start_time, end_time)

    u1 = classical.traffic(parameters=parameters, reference=True)

    name = f'1D Traffic Flow Lie-Trotter x={nx} na={na} T={T} dt={dt}'
    file_path, fig_path = plot_save(name, x, [u], [u1])


    l=0
    # Qiskit 构造线路
    H1 = second_order_derivative((-abs(l) * gamma1) / R, nx, boundary_condition=bd, style='qiskit')
    H2 = first_order_derivative(l * gamma1, nx, boundary_condition=bd, style='qiskit') # H2
    qc = qiskit_circuit(nx=nx, na=na, H1=H1, H2=H2)

    circuit_path = plot_circuit(name, qc, H1, H2, figFormat='png')
    
    return [file_path], [fig_path], circuit_path







# =======================
# 求解一般方程的函数
# =======================


def general(parameters):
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

    from testAlgorithm.newModule.differential_operators import TDiff, TrotterOperator
    
    # 解析参数
    check_stop_callback()
    eq = Equation(parameters)
    bd = eq.bc.type
    scheme = eq.scheme

    eq.simplify_derivative()
    derivative = eq.derivative

    L, T, source, nx, na, R, point, order, f0 = eq.get_common_coefficients()

    # 解析方程特有参数
    a = float(eq.parameters['a'])

    dt = eq.dt
    Nt = int(T / dt)

    check_stop_callback()
    Nx = 2**nx
    dx = L / (Nx + 1)
    x = np.arange(dx, L, dx)
    if bd == 'periodic':
        dx = L / Nx
        x = np.arange(0, L, dx)
    u0 = f0(x, L)
    b = source(x) * T if T > 1 else source(x)
    theta = 1 / T if T > 1 else 1

    # 组合矩阵
    A = TrotterOperator()
    for key, value in derivative.items():
        D_value = float(value)
        D_order = len(key)
        if D_value != 0:
            A += TDiff(nx, dx, order=D_order, boundary=bd, scheme=scheme) * D_value
    H1, H2 = A.data()
    H1 = H1(dt / R)
    H2 = H2(dt)
    
    check_stop_callback()
    logCallback(0, START_CONSTRUCT_CIRCUIT)
    gamma0 = -2 * dt / dx**2
    H10 = second_order_derivative(a * gamma0 / R, nx, boundary_condition=bd)
    H20 = None
    logCallback(0, COMPLETE)

    logCallback(0, START_CALCULATION)
    start_time = time.time()
    u, qc = new_schro(u0=u0, H1=H10, H2=H20, R=R, na=na, Nt=Nt, order=order, point=point, b=b, theta=theta * dt)
    end_time = time.time()
    logCallback(0, COMPLETE)
    info_run_time(start_time, end_time)

    check_stop_callback()
    u1 = classical.general(parameters=parameters, reference=True)

    name = f'1D Heat Lie-Trotter x={nx} na={na} T={T} dt={dt}'
    file_path, fig_path = plot_save(name, x, [u], [u1])

    # Qiskit 构造线路
    H1 = second_order_derivative(a * gamma0 / R, nx, boundary_condition=bd, style='qiskit')
    H2 = None
    if (b is not None) and (not np.allclose(b, 0)):
        H1, H2 = control_H_b(nx, theta=theta*dt, H1=H1, H2=H2, style='qiskit')
    qc = qiskit_circuit(nx=nx, na=na, H1=H1, H2=H2)

    circuit_path = plot_circuit(name, qc, H1, H2, figFormat='png')

    return [file_path], [fig_path], circuit_path