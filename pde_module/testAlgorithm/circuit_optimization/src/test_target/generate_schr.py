import qiskit
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit.quantum_info import Statevector, Pauli, SparsePauliOp
import numpy as np
import scipy.sparse as sp
from tqdm import tqdm
import matplotlib.pyplot as plt
from qiskit.circuit.library import QFT
import os
import scipy.sparse as sp
def Wj(j, theta, lam, name='Wj', xgate=False):

    if not xgate:
        name = f' $W_{j}$ '
    qc=QuantumCircuit(j, name=name)

    if j > 1:
        qc.cx(j-1, range(j-1))
    if lam != 0:
        qc.p(lam, j-1)
    qc.h(j-1)
    if xgate:
        qc.x(range(j-1))
    if j > 1:
        qc.mcrz(theta, range(j-1), j-1)
    else:
        qc.rz(theta, j-1)
    
    if xgate:
        qc.x(range(j-1))
    qc.h(j-1)
    if lam != 0:
        qc.p(-lam, j-1)
    if j > 1:
        qc.cx(j-1, range(j-1))

    return qc

def V0(theta, n):
    # H1_circ for heat equation
    qc = QuantumCircuit(n, global_phase=theta, name='$V_0$')

    # apply wj
    for j in range(1, n+1):
        qc.append(Wj(j, theta, 0), range(j))
    return qc

def cV0(theta, n):
    # cH1_circ for heat equation
    qc = QuantumCircuit(n+1, name='$cV_0$')
    qc.p(theta, 0)

    # apply controlled wj
    for j in range(1, n+1):
        cWj = Wj(j, theta, 0).to_gate().control()
        qc.append(cWj, range(j+1))
    return qc

def schro_heat_qc_modular(
    u0, iH1, cH1, H2=None, R=4, na=3, Nt=1, obs=None,
    section='full'
):
    
    dp = 2 * R * np.pi / 2**na
    p = np.arange(- R * np.pi, R * np.pi, step=dp)
    fp = np.exp(-np.abs(p))
    norm = np.linalg.norm(u0) * np.linalg.norm(fp)
    norm1 = np.linalg.norm(fp[2**(na-1):]) # norm of p>=0

    nx = int(np.log2(u0.shape[0]))
    rx = QuantumRegister(nx, name='q')
    ra = QuantumRegister(na, name='o')
    qc = QuantumCircuit(rx, ra)

    # --- INIT ---
    if section in ['init', 'full']:
        qc.prepare_state(Statevector(u0 / np.linalg.norm(u0)), rx)
        qc.prepare_state(Statevector(fp / np.linalg.norm(fp)), ra)


    # --- QFT ---
    if section in ['qft', 'full']:
        qft = QFT(na, inverse=False, do_swaps=True)
        qc.append(qft, ra)
        qc.x(ra[-1])

    # --- EVOLUTION ---
    if section in ['evolution', 'full']:
        for i in tqdm(range(Nt)):
            for j in range(na):
                qc.append(cH1.repeat(2**j), [ra[j]] + rx[:])
            qc.append(iH1.repeat(2**(na-1)), rx[:])
            if H2 is not None:
                qc.append(H2, rx[:])
                

    # --- IQFT ---
    if section in ['iqft', 'full']:
        qc.x(ra[-1])
        iqft = QFT(na, inverse=True, do_swaps=True)
        qc.append(iqft, ra)
    
    # --- 计算最终态，仅当 full 模式下返回 u ---
    if section == 'full':
        final_state = Statevector(qc)
        u = np.real(final_state).reshape(2**na, 2**nx)
        u = u[2**(na-1)] * norm
        return u, qc
    else:
        return qc
    


def initialize_heat_simulation(nx=4, na=3, R=4, Nt=1, dt=0.005):
    L = 2**nx + 1
    Nx = 2**nx
    dx = L / (Nx + 1)
    x = np.arange(dx, L, step=dx)
    u0 = np.sin(np.pi * x / L)
    a = L / np.pi**2

    gamma0 = a / dx**2
    theta = -2 * gamma0 * dt

    # Assume V0 and cV0 are defined globally or imported
    iH1 = V0(-theta / R, nx)
    cH1 = cV0(theta / R, nx)

    return u0, iH1, cH1, Nt, na, R


def compute_exact_solution(nx=4, Nt=1, dt=0.005, a=None):
    L = 2**nx + 1
    Nx = 2**nx
    dx = L / (Nx + 1)
    x = np.arange(dx, L, step=dx)
    T = Nt * dt

    if a is None:
        a = L / np.pi**2

    num = a * np.pi**2 / L**2
    u_exact = np.sin(np.pi * x / L) * np.exp(-num * T)

    return x, u_exact

def generate_schr_qc(nx=4, na=3, R=4, Nt=1, dt=0.005, section='full'):
    """
    生成薛定谔化量子线路的某一部分（或完整电路）。

    返回：
        qc (QuantumCircuit): 生成的线路
    """
    u0, iH1, cH1, _, _, _ = initialize_heat_simulation(nx=nx, na=na, R=R, Nt=Nt, dt=dt)
    qc_result = schro_heat_qc_modular(
        u0=u0,
        iH1=iH1,
        cH1=cH1,
        Nt=Nt,
        na=na,
        R=R,
        section=section
    )
    return qc_result[1] if section == 'full' else qc_result

def generate_schr_full(nx=4, na=3, R=4, Nt=1, dt=0.005):
    """
    生成完整薛定谔化量子线路和对应的最终量子态 u，以及空间位置 x 和解析解 u_exact。

    返回：
        full_qc (QuantumCircuit): 完整量子线路
        u (np.ndarray): 模拟得到的量子态结果
        x (np.ndarray): 空间网格点
        u_exact (np.ndarray): 精确解
    """
    u0, iH1, cH1, _, _, _ = initialize_heat_simulation(nx=nx, na=na, R=R, Nt=Nt, dt=dt)
    u, full_qc = schro_heat_qc_modular(
        u0=u0,
        iH1=iH1,
        cH1=cH1,
        Nt=Nt,
        na=na,
        R=R,
        section='full'
    )
    x, u_exact = compute_exact_solution(nx=nx, Nt=Nt, dt=dt)
    return full_qc, u, x, u_exact
