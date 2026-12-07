import numpy as np
from scipy import sparse as sp
from scipy.sparse.linalg import spsolve

# Import qiskit to draw the circuit
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit.circuit.library import QFT as QiskitQFT
from qiskit.circuit.library import HamiltonianGate
from testAlgorithm.settings.parameterParser import initial_schro_fp
from testAlgorithm.settings.basic import check_stop_callback, logCallback
from testAlgorithm.settings.info import *

def first_order_derivative(N, dx, boundary_condition='dirichlet', g1=0, g2=0, scheme='forward'):

    """
    构建一阶导数的差分矩阵和右端项
    
    参数:
    N: 网格点数
    dx: 网格间距
    boundary_condition: 边界条件 ('Dirichlet', 'Periodic' 或 'Neumann')
    scheme: 差分格式 ('upwind', 'central')
    g1, g2: Dirichlet边界条件或 Neumann边界条件的值
    
    返回:
    A: 一阶导数的差分矩阵，默认 scheme='upwind' 时为向前差分
    b: 右侧向量
    """

    check_stop_callback()
    # forward差分格式
    A = - np.eye(N) + np.eye(N, k=1)
    b = np.zeros(N)
    if 'dirichlet' in boundary_condition:
        b[-1] = g2
    elif boundary_condition == 'periodic':
        A[-1, 0] = 1
    elif boundary_condition == 'neumann':
        A[-1, -2] = 1
        b[-1] = 2 * g2 * dx

    # backward差分格式
    if scheme == 'backward':
        A = -A.T
        if 'dirichlet' in boundary_condition:
            b[0] = -g1
            b[-1] = 0
        elif boundary_condition == 'neumann':
            A[0, 1] = -1
            A[-1, -2] = 0
            b[0] = 2 * g1 * dx

    # central差分格式
    if scheme == 'central':
        A = (A - A.T) / 2
        if 'dirichlet' in boundary_condition:
            b[0] = -g1
            b[-1] = g2
        elif boundary_condition == 'neumann':
            A[-2, -1] = 1 / 2
            A[0, 1] = 0
            b[0] = g1 * dx
            b[1] = g2 * dx

    A = sp.csc_matrix(A) / dx
    b = b / dx
    return A, b

def second_order_derivative(N, dx, boundary_condition='dirichlet', g1=0, g2=0):
    """
    构建二阶导数的差分矩阵和右端项
    
    参数:
    N: 网格点数
    dx: 网格间距
    boundary_condition: 边界条件 ('Dirichlet', 'Periodic' 或 'Neumann')
    
    返回:
    A: 二阶导数的差分矩阵
    """

    check_stop_callback()
    A = -2 * np.eye(N) + np.eye(N, k=1) + np.eye(N, k=-1)
    b = np.zeros(N)
    if 'dirichlet' in boundary_condition:
        b[0] = g1
        b[-1] = g2
    if boundary_condition == 'periodic':
        A[0, -1] = A[-1, 0] = 1
    elif boundary_condition == 'neumann':
        A[0, 1] = A[-1, -2] = 2
        b[0] = -2 * g1 * dx
        b[-1] = 2 * g2 * dx

    A = sp.csc_matrix(A) / (dx ** 2)
    b = b / (dx ** 2)
    return A, b

def pre_processing(A, u0, b = None, scale_b=1):
    """
    预处理函数：将输入的矩阵A和向量b进行预处理，确保它们的维度匹配并进行必要的扩展。
    
    参数:
    A: 输入矩阵
    b: 输入向量
    u0: 初始条件
    scale_b: 缩放因子
    
    返回:
    原维度 dim，处理后的矩阵 A 以及扩展后的初始条件 u0。
    """

    check_stop_callback()
    dim = u0.shape[0]

    if A.shape[0] != dim:
        raise ValueError(ERROR_DIMENSION_MISMATCH)
    if A.shape[0] != A.shape[1]:
        raise ValueError(ERROR_MATRIX_NOT_SQUARE)
    
    # If b is not zero, enlarge the system
    if (b is not None) and (not np.allclose(b, 0)):
        if A.shape[0] != b.shape[0]:
            raise ValueError(ERROR_DIMENSION_MISMATCH)

        u0 = np.concatenate((u0, b / scale_b))
        A = sp.hstack([A, sp.eye(dim) * scale_b])
        A.resize(2 * dim, 2 * dim)
        A = sp.csc_matrix(A)
    
    # Make sure the dimension is 2^n
    if np.log2(A.shape[0]) % 1 != 0:
        nx = int(np.log2(A.shape[0])) + 1
        A.resize(2**nx, 2**nx)
        u0 = np.concatenate((u0, np.zeros(2**nx - u0.shape[0])))

    return dim, A, u0

def schro_classical(A, u0, na=5, R=4, T=1, order=1, point=1, logger=True):
    """
    Classical implementation of the Schrodingerization scheme.
    薛定谔化方法的经典实现：求解 ut = Au + b

    参数:
    A: the matrix A
    b: the vector b
    u0: initial condition
    na: number of qubits for p, don't use the name "np" as it is a numpy module
    R: the area of p is -R*pi to R*pi
    T: the final time

    Returns:
        The solution :math:`u(T)`.
    """
    
    if logger:
        check_stop_callback()
    # Construct the Hermitian and skew-Hermitian part of A
    A1 = (A + A.T.conjugate()) / 2
    A2 = -1j * (A - A.T.conjugate()) / 2
    if np.all(np.abs(A1.data) < 1e-10):
        A1 = None
        if logger:
            logCallback(0, INFO_NO_SCHROdingerization)
    if np.all(np.abs(A2.data) < 1e-10):
        A2 = None
    if (A1 is None) and (A2 is None):
        raise ValueError(ERROR_MATRIX_ZERO)

    # The dimensions in :math:`x` and :math:`p`
    Nx = A.shape[0]
    Na = 2**na

    if A1 is not None:
        # calculate \lambda_max(A1), u should be recovered at p > lambda_max * T
        point_new = point

        eigMax = sp.linalg.eigsh(A1, k=1, which='LA', return_eigenvectors=False)[0]
        if np.isclose(eigMax, 0):
            eigMax = 0
        pk = max(eigMax, 0)
        if point_new < pk * T:
            logCallback(0, INFO_SUGGESTED_RECOVER_POINT)
            logCallback(0, f"p = {pk * T}")

        point_index = int(np.ceil(point_new * Na / R / np.pi / 2)) + Na // 2

        # Warped phase transformation
        dp = 2 * R * np.pi / Na
        p = np.arange(- R * np.pi, R * np.pi, step=dp)
        fp = initial_schro_fp(p, order=order)
        u0 = u0 * fp[:,None]

        # The diagonal matrix of Fourier variable :math:`\eta`
        eta = np.arange(Na)
        eta[2**(na-1):] -= Na
        eta = eta / R
        diag_eta = sp.diags(eta)

        # QFT, note that np.fft.fft is not exactly QFT
        # there will be a sign change before D_\eta \otimes A1
        u0 = np.fft.fft(u0, axis=0)
        u0 = u0.flatten()

    # The total Hamiltonian
    if A1 is None:
        H = A2
    elif A2 is None:
        H = sp.csc_matrix(-sp.kron(diag_eta, A1))
    else:
        H = sp.csc_matrix(-sp.kron(diag_eta, A1) + sp.kron(sp.eye(Na), A2))

    # Run simulation
    u = sp.linalg.expm_multiply(1j * H * T, u0)
    if A1 is not None:
        u = u.reshape(Na, Nx)
        u = np.fft.ifft(u, axis=0)
    u = np.real(u)

    if A1 is not None:
        # project the solution to p=point and rescale it
        if point < 0:
            u = np.sum(u[point_index:], axis=0) / fp[point_index]
        else:
            u = u[point_index] / fp[point_index]

    return u

def schro_classical_fulltime(A, u0, na=5, R=4, T=1, order=2, point=1, logger=True, dt=0.02):
    if logger:
        check_stop_callback()
    # Construct the Hermitian and skew-Hermitian part of A
    A1 = (A + A.T.conjugate()) / 2
    A2 = -1j * (A - A.T.conjugate()) / 2
    if np.all(np.abs(A1.data) < 1e-10):
        A1 = None
        if logger:
            logCallback(0, INFO_NO_SCHROdingerization)
    if np.all(np.abs(A2.data) < 1e-10):
        A2 = None
    if (A1 is None) and (A2 is None):
        raise ValueError(ERROR_MATRIX_ZERO)

    # The dimensions in :math:`x` and :math:`p`
    Nx = A.shape[0]
    Na = 2**na
    Nt = int(T / dt)

    # Warped phase transformation
    dp = 2 * R * np.pi / Na
    p = np.arange(- R * np.pi, R * np.pi, step=dp)
    fp = initial_schro_fp(p, order=order)
    u0 = u0 * fp[:,None]
    u_eta = np.fft.fft(u0, axis=0)
    u_eta = u_eta.flatten()

    # The diagonal matrix of Fourier variable :math:`\eta`
    eta = np.arange(Na)
    eta[2**(na-1):] -= Na
    eta = eta / R
    diag_eta = sp.diags(eta)

    point_new = point
    eigMax = sp.linalg.eigsh(A1, k=1, which='LA', return_eigenvectors=False)[0]
    if np.isclose(eigMax, 0):
        eigMax = 0
    pk = max(eigMax, 0)
    if point_new < pk * T:
        logCallback(0, INFO_SUGGESTED_RECOVER_POINT)
        logCallback(0, f"p = {pk * T}")
    point_index = int(np.ceil(point_new * Na / R / np.pi / 2)) + Na // 2

    H = sp.csc_matrix(-sp.kron(diag_eta, A1) + sp.kron(sp.eye(Na), A2))
    LHS = sp.eye(H.shape[0]) - 1j * H * dt / 2
    RHS = sp.eye(H.shape[0]) + 1j * H * dt / 2

    def fn_recover(u_eta):
        u = u_eta.reshape(Na, Nx)
        u = np.fft.ifft(u, axis=0)
        u = np.real(u)
        u = u[point_index] / fp[point_index]
        return u

    ans = [fn_recover(u_eta)]
    # Run simulation
    for nt in range(Nt):
        u_eta = sp.linalg.spsolve(LHS, RHS @ u_eta)
        ans.append(fn_recover(u_eta))
    
    return np.array(ans)



def schro_classical_b(A, b, T=1, R=4, na=8, order=2, point=1, scale=1e-3):
    d = b.shape[0]
    Nx = d + 1
    Na = 2**na

    u0 = np.zeros(d + 1)
    u0[d] = 1 / scale
    b = b[:,None] * scale
    A = sp.hstack([A, b])
    A.resize(Nx, Nx)
    A = sp.csc_matrix(A)

    # warped phase transformation
    R = R * np.pi
    p = np.linspace(-R, R-2*R/Na, Na)
    fp = initial_schro_fp(p, order=order)
    u_p = u0[:, None] * fp
    u_eta = np.fft.fft(u_p, axis=1)
    u_eta = u_eta.flatten()

    # Hamiltonian
    A1 = (A + A.T.conjugate()) / 2
    A2 = (A - A.T.conjugate()) / 2j
    eta = np.arange(Na)
    eta[2**(na-1):] -= Na
    eta = eta * np.pi / R
    diag_eta = sp.diags(eta)
    H = sp.csc_matrix(sp.kron(A1, diag_eta) - sp.kron(A2, sp.eye(Na)))

    # recover u_p
    u_eta = sp.linalg.expm_multiply(-1j * H * T, u_eta)
    u_eta = u_eta.reshape(Nx, Na)
    u_p = np.fft.ifft(u_eta, axis=1)
    u_p = np.real(u_p)

    point_new = point

    eigMax = sp.linalg.eigsh(A1, k=1, which='LA', return_eigenvectors=False)[0]
    if np.isclose(eigMax, 0):
        eigMax = 0
    pk = max(eigMax, 0)
    if point_new < pk * T:
        logCallback(0, INFO_SUGGESTED_RECOVER_POINT)
        logCallback(0, f"p = {pk * T}")

    ind = int(np.ceil((point_new + R) * Na / 2 / R))
    u = u_p[:, ind] * np.exp(p[ind])

    # exact solution of e^{At} * u0
    exact_u = sp.linalg.expm_multiply(A * T, u0)

    return u[:d], exact_u[:d]

def schro_classical_dependent_b(A, uu0, b, T=1, R=4, na=8, order=2, point=1, scale=1e-3):
    d = b.shape[0]
    Nx = d + 1
    Na = 2**na

    u0 = np.zeros(d + 1)
    u0[:d] = uu0[:d]
    u0[d] = 1 / scale
    # b is time-dependent, dim: Nx * Nt
    b = b * scale
    Nt = b.shape[1]
    dt = T / Nt

    # warped phase transformation
    R = R * np.pi
    p = np.linspace(-R, R-2*R/Na, Na)
    fp = initial_schro_fp(p, order=order)
    u_p = u0[:, None] * fp
    u_eta = np.fft.fft(u_p, axis=1)
    u_eta = u_eta.flatten()
    eta = np.arange(Na)
    eta[2**(na-1):] -= Na
    eta = eta * np.pi / R
    diag_eta = sp.diags(eta)

    for nt in range(Nt):
        A_nt = sp.hstack([A, b[:, nt:nt+1]])
        A_nt.resize(Nx, Nx)
        A_nt = sp.csc_matrix(A_nt)

        # Hamiltonian
        A_nt1 = (A_nt + A_nt.T.conjugate()) / 2
        A_nt2 = (A_nt - A_nt.T.conjugate()) / 2j
        H = sp.csc_matrix(sp.kron(A_nt1, diag_eta) - sp.kron(A_nt2, sp.eye(Na)))

        LHS = sp.eye(H.shape[0]) + 1j * H * dt / 2
        RHS = sp.eye(H.shape[0]) - 1j * H * dt / 2
        u_eta = sp.linalg.spsolve(LHS, RHS @ u_eta)
        # u_eta = sp.linalg.expm_multiply(-1j * H * T, u_eta)

    # recover u_p
    # u_eta = sp.linalg.expm_multiply(-1j * H * T, u_eta)
    u_eta = u_eta.reshape(Nx, Na)
    u_p = np.fft.ifft(u_eta, axis=1)
    u_p = np.real(u_p)

    point_new = point
    ind = int(np.ceil((point_new + R) * Na / 2 / R))
    u = u_p[:, ind] * np.exp(p[ind])

    return u[:d]

def matrix_exponential(A, u0, T=1, implicit=False, dt=None):
    # u0: initial condition
    # A: the matrix A
    # T: the final time

    # Run simulation
    if not implicit:
        u = sp.linalg.expm_multiply(A * T, u0)
    else:
        N = u0.shape[0]
        u = u0.copy()
        if dt is None:
            dt = 1 / A.max() / 2
        for i in range(int(T/dt)):
            u = spsolve(sp.eye(N) - A * dt, u) 

    return np.real(u)

def matrix_exponential_fulltime(A, u0, T=1, dt=None):
    # u0: initial condition
    # A: the matrix A
    # T: the final time

    # Run simulation
    N = u0.shape[0]
    ans = []

    u = u0.copy()
    ans.append(u)
    if dt is None:
        dt = 1 / A.max() / 2
    for i in range(int(T/dt)):
        u = spsolve(sp.eye(N) - A * dt, u) 
        ans.append(u)

    return np.real(np.array(ans))

def generate_compact_p_2_normal(n, a, b):
    # The size of the matrix is 2^n x 2^n
    size = 2 ** n
    # Create a zero matrix of the specified size with a complex data type
    matrix = np.zeros((size, size), dtype=np.complex128)
    # Set the off-diagonal elements
    np.fill_diagonal(matrix[1:], 1)
    np.fill_diagonal(matrix[:, 1:], 1)
    # Set the diagonal elements
    np.fill_diagonal(matrix, -2)
    # Set the corner elements to complete the specified structure
    matrix[0, -1] = 1
    matrix[-1, 0] = 1

    delta_z = (b - a) / 2 ** n  # grid size
    matrix = matrix / delta_z**2
    return matrix

def qiskit_circuit_classical(nx, na=5, dim=1):
    # construct quantum circuit
    if not isinstance(nx, int):
        nx = int(nx)
        
    ra = QuantumRegister(na, name='p')
    rx = QuantumRegister(nx, name='x')
    if dim == 1:
        qc = QuantumCircuit(rx, ra)
    elif dim == 2:
        ry = QuantumRegister(nx, name='y')
        qc = QuantumCircuit(rx, ry, ra, name='2D Circuit')

    # QFT
    qft = QiskitQFT(na, inverse=False, do_swaps=True)
    iqft = QiskitQFT(na, inverse=True, do_swaps=True)
    qc.append(qft, ra)

    H_circ = HamiltonianGate(np.eye(2**(nx+na)), time=-1)

    # Run simulation
    qc.append(H_circ, rx[:] + ra[:])
    if dim == 2:
        qc.append(H_circ, ry[:] + ra[:])

    # Inverse quantum Fourier transformation
    qc.append(iqft, ra)

    rc = ClassicalRegister(na, name='c')
    qc.add_register(rc)
    qc.measure(ra, rc)

    return qc