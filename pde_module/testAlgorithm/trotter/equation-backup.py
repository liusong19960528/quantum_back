from testAlgorithm.trotter.operator import *
from testAlgorithm.settings.basic import check_stop_callback, logCallback, info_run_time
from testAlgorithm.settings.solutionPlot import plot_save, plot_circuit, plot2d_save
from testAlgorithm.settings.parameterParser import checkList
from testAlgorithm.settings.info import *
import testAlgorithm.classical.equation as classical
import time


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

    a = parameters['equation']['a']
    L = parameters['equation']['L']
    T = parameters['equation']['T']
    a, L, T = float(a), float(L), float(T)

    bd = parameters['boundaryCondition']['type']
    g1, g2 = 0, 0
    if "g1" in parameters['boundaryCondition']:
        g1 = parameters['boundaryCondition']['g1']
    if "g2" in parameters['boundaryCondition']:
        g2 = parameters['boundaryCondition']['g2']
    if bd in ['dirichlet', 'neumann']:
        g1, g2 = float(g1), float(g2)

    ic = parameters['initialCondition']['type']
    f0 = eval(parameters['initialCondition']['f0'])

    scheme = parameters['discreteFormat']['type']
    nx = parameters['discreteFormat']['nx']

    na, R, order, dt, point = 5, 4, 1, 0.05, 0
    if 'na' in parameters['solutionMethod']:
        na = parameters['solutionMethod']['na']
    if 'R' in parameters['solutionMethod']:
        R = parameters['solutionMethod']['R']
    if 'order' in parameters['solutionMethod']:
        order = parameters['solutionMethod']['order']
    if 'dt' in parameters['solutionMethod']:
        dt = parameters['solutionMethod']['dt']
    if 'p' in parameters['solutionMethod']:
        point = parameters['solutionMethod']['p']

    nx, na, R, order, dt, point = int(nx), int(na), float(R), int(order), float(dt), float(point)
    Nt = int(T / dt)

    check_stop_callback()
    Nx = 2**nx
    dx = L / (Nx + 1)
    x = np.arange(dx, L, dx)
    if bd == 'periodic':
        dx = L / Nx
        x = np.arange(0, L, dx)
    u0 = f0(x, L)
    
    check_stop_callback()
    logCallback(0, START_CONSTRUCT_CIRCUIT)
    gamma0 = -2 * dt / dx**2
    iH1 = second_order_derivative(- a * gamma0 / R, nx, boundary_condition=bd) # inverse H1
    cH1 = controlled_second_order_derivative(a * gamma0 / R, nx, boundary_condition=bd) # controlled H1
    H2 = None
    logCallback(0, COMPLETE)

    logCallback(0, START_CALCULATION)
    start_time = time.time()
    u, qc = schro(u0=u0, iH1=iH1, cH1=cH1, H2=H2, R=R, na=na, Nt=Nt, order=order, point=point)
    end_time = time.time()
    logCallback(0, COMPLETE)
    info_run_time(start_time, end_time)

    check_stop_callback()
    u1 = classical.heat(parameters=parameters, reference=True)

    name = f'1D Heat Lie-Trotter x={nx} na={na} T={T} dt={dt}'
    file_path, fig_path = plot_save(name, x, [u], [u1])

    # Qiskit 构造线路
    H1 = second_order_derivative(a * gamma0 / R, nx, boundary_condition=bd, style='qiskit')
    H2 = None
    qc = qiskit_circuit(nx=nx, na=na, H1=H1, H2=H2)

    circuit_path = plot_circuit(name, qc, H1, H2)

    return [file_path], [fig_path], circuit_path

def heat2d(parameters, reference=False):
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
    a1 = parameters['equation']['a1']
    a2 = parameters['equation']['a2']
    L = parameters['equation']['L']
    T = parameters['equation']['T']
    a1, a2, L, T = float(a1), float(a2), float(L), float(T)

    bd = parameters['boundaryCondition']['type']
    g1, g2 = 0, 0
    if "g1" in parameters['boundaryCondition']:
        g1 = parameters['boundaryCondition']['g1']
    if "g2" in parameters['boundaryCondition']:
        g2 = parameters['boundaryCondition']['g2']
    if bd in ['dirichlet', 'neumann']:
        g1, g2 = float(g1), float(g2)

    ic = parameters['initialCondition']['type']
    f0 = eval(parameters['initialCondition']['f0'])

    scheme = parameters['discreteFormat']['type']
    nx = parameters['discreteFormat']['nx']

    na, R, order, dt, point = 5, 4, 1, 0.05, 0
    if 'na' in parameters['solutionMethod']:
        na = parameters['solutionMethod']['na']
    if 'R' in parameters['solutionMethod']:
        R = parameters['solutionMethod']['R']
    if 'order' in parameters['solutionMethod']:
        order = parameters['solutionMethod']['order']
    if 'dt' in parameters['solutionMethod']:
        dt = parameters['solutionMethod']['dt']
    if 'p' in parameters['solutionMethod']:
        point = parameters['solutionMethod']['p']

    nx, na, R, order, dt, point = int(nx), int(na), float(R), int(order), float(dt), float(point)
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
    cD2 = lambda a, style='': controlled_second_order_derivative(a * gamma0 / R, nx, boundary_condition=bd, style=style)
    logCallback(0, COMPLETE)
    
    iH1 = GateSequence()
    iH1.append(D2(-a1), range(nx))
    iH1.append(D2(-a2), range(nx, 2*nx))

    cH1 = GateSequence()
    cH1.append(cD2(a1), range(nx+1))
    cH1.append(cD2(a2), [0] + list(range(nx+1, 2*nx+1)))
    
    H2 = None

    logCallback(0, START_CALCULATION)
    start_time = time.time()
    u, qc = schro(u0=u0, iH1=iH1, cH1=cH1, H2=H2, R=R, na=na, Nt=Nt, order=order, point=point)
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

    circuit_path = plot_circuit(name, qc, H1, H2)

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
    a = parameters['equation']['a']
    L = parameters['equation']['L']
    T = parameters['equation']['T']
    a, L, T = float(a), float(L), float(T)

    bd = parameters['boundaryCondition']['type']
    g1, g2 = 0, 0
    if "g1" in parameters['boundaryCondition']:
        g1 = parameters['boundaryCondition']['g1']
    if "g2" in parameters['boundaryCondition']:
        g2 = parameters['boundaryCondition']['g2']
    if bd in ['dirichlet', 'neumann']:
        g1, g2 = float(g1), float(g2)

    ic = parameters['initialCondition']['type']
    f0 = eval(parameters['initialCondition']['f0'])

    scheme = parameters['discreteFormat']['type']
    nx = parameters['discreteFormat']['nx']

    na, R, order, dt, point = 5, 4, 1, 0.05, 0
    if 'na' in parameters['solutionMethod']:
        na = parameters['solutionMethod']['na']
    if 'R' in parameters['solutionMethod']:
        R = parameters['solutionMethod']['R']
    if 'order' in parameters['solutionMethod']:
        order = parameters['solutionMethod']['order']
    if 'dt' in parameters['solutionMethod']:
        dt = parameters['solutionMethod']['dt']
    if 'p' in parameters['solutionMethod']:
        point = parameters['solutionMethod']['p']

    nx, na, R, order, dt, point = int(nx), int(na), float(R), int(order), float(dt), float(point)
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
        iH1 = second_order_derivative(-abs(a) * gamma1 / R, nx, boundary_condition=bd) # inverse H1
        cH1 = controlled_second_order_derivative(abs(a) * gamma1 / R, nx, boundary_condition=bd) # controlled H1
    elif scheme == 'central':
        iH1 = None
        cH1 = None
    H2 = first_order_derivative(a * gamma1, nx, boundary_condition=bd) # H2

    logCallback(0, START_CALCULATION)
    start_time = time.time()
    u, qc = schro(u0=u0, iH1=iH1, cH1=cH1, H2=H2, R=R, na=na, Nt=Nt, order=order, point=point)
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

    circuit_path = plot_circuit(name, qc, H1, H2)
    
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
    r = parameters['equation']['r']
    sigma = parameters['equation']['sigma']
    K = parameters['equation']['K']
    T = parameters['equation']['T']
    r, sigma, K, T = float(r), float(sigma), float(K), float(T)

    L1, L2 = np.log(1e-4), np.log(10 * K)
    if 'L1' in parameters['equation']:
        L1 = parameters['equation']['L1']
    if 'L2' in parameters['equation']:
        L2 = parameters['equation']['L2']
    if type(L1) == str:
        L1, L2 = eval(L1), eval(L2)

    bd = parameters['boundaryCondition']['type']

    ic = parameters['initialCondition']['type']
    f0 = eval(parameters['initialCondition']['f0'])

    scheme = parameters['discreteFormat']['type']
    nx = parameters['discreteFormat']['nx']

    na, R, order, dt, point = 5, 4, 1, 0.05, 1
    if 'na' in parameters['solutionMethod']:
        na = parameters['solutionMethod']['na']
    if 'R' in parameters['solutionMethod']:
        R = parameters['solutionMethod']['R']
    if 'order' in parameters['solutionMethod']:
        order = parameters['solutionMethod']['order']
    if 'dt' in parameters['solutionMethod']:
        dt = parameters['solutionMethod']['dt']
    if 'p' in parameters['solutionMethod']:
        point = parameters['solutionMethod']['p']

    nx, na, R, order, dt, point = int(nx), int(na), float(R), int(order), float(dt), float(point)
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

    iH1 = GateSequence()
    iH1.mcrx(-dt/R, range(nx), nx)
    iH1.gp(r * dt / R, 0)
    iH1.append(controlled_second_order_derivative(-sigma**2 * gamma2/2/R, nx, ctrl_state='0'), [nx] + list(range(nx)))

    cH1 = GateSequence()
    cH1.append(controlled_second_order_derivative(sigma**2 * gamma2/2/R, nx, num_ctrl_qubits=2, ctrl_state='10'), [0,nx+1] + list(range(1, nx+1)))
    cH1.p(-r * dt / R, 0)
    cH1.mcrx(dt/R, range(nx+1), nx+1)

    H2 = GateSequence()
    H2.append(controlled_first_order_derivative((r-sigma**2/2) * gamma1, nx, ctrl_state='0'), [nx] + list(range(nx)))
    H2.mcry(dt, range(nx), nx)

    logCallback(0, START_CALCULATION)
    start_time = time.time()
    u, qc = schro(u0=u0, iH1=iH1, cH1=cH1, H2=H2, R=R, na=na, Nt=Nt, order=order, point=point)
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

    circuit_path = plot_circuit(name, qc, H1, H2)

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
    rho = parameters['equation']['rho']
    lamb = parameters['equation']['lambda']
    mu = parameters['equation']['mu']
    L = parameters['equation']['L']
    T = parameters['equation']['T']
    rho, lamb, mu, L, T = float(rho), float(lamb), float(mu), float(L), float(T)
    source = None

    bd = parameters['boundaryCondition']['type']

    ic = parameters['initialCondition']['type']
    f0 = eval(parameters['initialCondition']['f0'])
    f1 = eval(parameters['initialCondition']['f1'])

    scheme = parameters['discreteFormat']['type']
    nx = parameters['discreteFormat']['nx']

    na, R, order, dt, point = 5, 4, 1, 0.05, 0
    if 'na' in parameters['solutionMethod']:
        na = parameters['solutionMethod']['na']
    if 'R' in parameters['solutionMethod']:
        R = parameters['solutionMethod']['R']
    if 'order' in parameters['solutionMethod']:
        order = parameters['solutionMethod']['order']
    if 'p' in parameters['solutionMethod']:
        point = parameters['solutionMethod']['p']

    nx, na, R, order, point = int(nx), int(na), float(R), int(order), float(point)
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

    # iH1 = GateSequence()
    # iH1.h(nx)
    # iH1.append(controlled_first_order_derivative(-kappa * gamma1 / R, nx, ctrl_state='0'), [nx] + list(range(nx)))
    # iH1.append(controlled_first_order_derivative(kappa * gamma1 / R, nx, ctrl_state='1'), [nx] + list(range(nx)))
    # iH1.h(nx)

    # cH1 = GateSequence()
    # cH1.ch(0, nx+1)
    # cH1.append(controlled_first_order_derivative(-kappa * gamma1 / R, nx, ctrl_state='10'), [0, nx+1] + list(range(1, nx+1)))
    # cH1.append(controlled_first_order_derivative(kappa * gamma1 / R, nx, ctrl_state='11'), [0, nx+1] + list(range(1, nx+1)))
    # cH1.ch(0, nx+1)

    iH1 = None
    cH1 = None

    H2 = GateSequence()
    H2.h(nx)
    H2.append(controlled_first_order_derivative(kappa * gamma1, nx, ctrl_state='0'), [nx] + list(range(nx)))
    H2.append(controlled_first_order_derivative(-kappa * gamma1, nx, ctrl_state='1'), [nx] + list(range(nx)))
    H2.h(nx)

    logCallback(0, START_CALCULATION)
    start_time = time.time()
    u, qc = schro(u0=u0, iH1=iH1, cH1=cH1, H2=H2, R=R, na=na, Nt=Nt, order=order, point=point)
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

    circuit_path = plot_circuit(name, qc, H1, H2)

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
    nu = parameters['equation']['nu']
    L = parameters['equation']['L']
    T = parameters['equation']['T']
    nu, L, T = float(nu), float(L), float(T)

    bd = parameters['boundaryCondition']['type']
    g1, g2 = 0, 0
    if "g1" in parameters['boundaryCondition']:
        g1 = parameters['boundaryCondition']['g1']
    if "g2" in parameters['boundaryCondition']:
        g2 = parameters['boundaryCondition']['g2']
    if bd in ['dirichlet', 'neumann','periodic']:
        g1, g2 = float(g1), float(g2)

    ic = parameters['initialCondition']['type']
    f0 = eval(parameters['initialCondition']['f0'])

    scheme = parameters['discreteFormat']['type']
    nx = parameters['discreteFormat']['nx']

    na, R, order, dt, point, nl = 5, 4, 1, 0.05, 0, 30
    if 'na' in parameters['solutionMethod']:
        na = parameters['solutionMethod']['na']
    if 'R' in parameters['solutionMethod']:
        R = parameters['solutionMethod']['R']
    if 'order' in parameters['solutionMethod']:
        order = parameters['solutionMethod']['order']
    if 'dt' in parameters['solutionMethod']:
        dt = parameters['solutionMethod']['dt']
    if 'p' in parameters['solutionMethod']:
        point = parameters['solutionMethod']['p']
    if 'nl' in parameters['solutionMethod']:
        point = parameters['solutionMethod']['nl']

    nx, na, R, order, dt, point, nl = int(nx), int(na), float(R), int(order), float(dt), float(point), int(nl)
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
        iH1 = second_order_derivative((abs(l) * gamma1 - nu * gamma0 ) / R, nx, boundary_condition=bd)
        cH1 = controlled_second_order_derivative((-abs(l) * gamma1 + nu * gamma0) / R, nx, boundary_condition=bd) # controlled H1
        H2 = first_order_derivative(-l * gamma1, nx, boundary_condition=bd) # H2

        u_l, qc = schro(u0=psi, iH1=iH1, cH1=cH1, H2=H2, R=R, na=na, Nt=Nt, order=order, point=point)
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
    H1 = second_order_derivative(abs(l) * gamma1 / R, nx, boundary_condition=bd, style='qiskit')
    H2 = first_order_derivative(l * gamma1, nx, boundary_condition=bd, style='qiskit') # H2
    qc = qiskit_circuit(nx=nx, na=na, H1=H1, H2=H2)

    circuit_path = plot_circuit(name, qc, H1, H2)
    
    return [file_path], [fig_path], circuit_path