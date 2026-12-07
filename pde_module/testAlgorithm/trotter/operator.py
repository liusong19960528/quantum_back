import numpy as np
import scipy.sparse as sp
from testAlgorithm.src.EXECUTE import EXECUTE
from testAlgorithm.src.QFT import QFT, IQFT
from testAlgorithm.src.transfer_sequence import GateSequence
from testAlgorithm.settings.basic import check_stop_callback, device, datetype, logCallback
from testAlgorithm.settings.info import *
from testAlgorithm.settings.parameterParser import initial_schro_fp
from testAlgorithm.circuit_optimization.main import optimize
from testAlgorithm.block.operator import state_preparation
import torch

# Import qiskit to draw the circuit
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit.circuit.library import QFT as QiskitQFT


def Wj(j, theta, lam, xgate=False, style=None):
    # Wj
    
    # for the advection equation, set xgate=True to apply extra X gates
    # return U_1^1, U_2^1

    name = f' $W_{j}$ '
    if style == 'qiskit':
        qc = QuantumCircuit(j, name=name)
    else:
        qc = GateSequence()

    if j > 1:
        qc.cx(j-1, range(j-1))
    if lam != 0:
        qc.p(lam, j-1)
    qc.h(j-1)
    if xgate:
        qc.x(range(j-1))

    # the multicontrolled rz gate 
    # it will be decomposed in qiskit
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

def second_order_derivative(theta, n, boundary_condition='dirichlet', style=None):
    # Hamiltonian simulation for D^\Dedlta
    if style == 'qiskit':
        qc = QuantumCircuit(n, global_phase=theta, name='D2')
    else:
        qc = GateSequence()
        qc.gp(theta, 0)

    # apply wj
    for j in range(1, n+1):
        check_stop_callback()
        qc.append(Wj(j, theta, 0, style=style), range(j))

    if boundary_condition == 'periodic':
        qc.append(Wj(n, theta, 0, xgate=True, style=style), range(n))

    return qc

def controlled_second_order_derivative(theta, n, boundary_condition='dirichlet', num_ctrl_qubits=1, ctrl_state='', style=None):
    # controlled Hamiltonian simulation for D^\Dedlta
    if style == 'qiskit':
        qc = QuantumCircuit(n+num_ctrl_qubits, name='cD2')
    else:
        qc = GateSequence()

    # controlled global phase is just a phase gate
    if (ctrl_state != '') and (ctrl_state[0] in ['0', 0]):
        qc.x(0)
    if num_ctrl_qubits == 1:
        qc.p(theta, 0)
    else:
        qc.mcp(theta, list(range(1, num_ctrl_qubits)), 0, ctrl_state[1:])
    if (ctrl_state != '') and (ctrl_state[0] in ['0', 0]):
        qc.x(0)

    # apply controlled wj
    for j in range(1, n+1):
        check_stop_callback()
        qc.append(Wj(j, theta, 0, style=style).control(num_ctrl_qubits, ctrl_state), range(j+num_ctrl_qubits))

    if boundary_condition == 'periodic':
        qc.append(Wj(n, theta, 0, xgate=True, style=style).control(num_ctrl_qubits, ctrl_state), range(n+num_ctrl_qubits))
    return qc

def first_order_derivative(theta, n, boundary_condition='dirichlet', style=None):
    # Hamiltonian simulation for D^\pm
    if style == 'qiskit':
        qc = QuantumCircuit(n, name='D1')
    else:
        qc = GateSequence()

    # apply wj
    for j in range(1, n+1):
        check_stop_callback()
        qc.append(Wj(j, theta, -np.pi/2, style=style), range(j))

    if boundary_condition == 'periodic':
        qc.append(Wj(n, theta, np.pi/2, xgate=True, style=style), range(n))

    return qc

def controlled_first_order_derivative(theta, n, boundary_condition='dirichlet', num_ctrl_qubits=1, ctrl_state='', style=None):
    # Hamiltonian simulation for D^\pm
    if style == 'qiskit':
        qc = QuantumCircuit(n+num_ctrl_qubits, name='cD1')
    else:
        qc = GateSequence()

    # apply wj
    for j in range(1, n+1):
        check_stop_callback()
        qc.append(Wj(j, theta, -np.pi/2, style=style).control(num_ctrl_qubits, ctrl_state), range(j+num_ctrl_qubits))

    if boundary_condition == 'periodic':
        qc.append(Wj(n, theta, np.pi/2, xgate=True, style=style).control(num_ctrl_qubits, ctrl_state), range(n+num_ctrl_qubits))

    return qc

def new_schro(u0, H1=None, H2=None, R=4, na=3, Nt=1, order=1, point=0, b=None, theta=None):
    # u0: initial condition
    # iH1_circ: circuit of H1
    # cH1_circ: controlled circuit of H1
    # H2_circ: circuit of H2
    # R: the area of p is -R*pi to R*pi
    # na: number of qubits for p, don't use the name "np" as it is a numpy module
    # Nt: number of time steps
    # order: the order of the initial function

    check_stop_callback()

    nx = int(np.log2(u0.shape[0]))
    if (b is not None) and (not np.allclose(b, 0)):
        u0 = np.concatenate((u0, b))
        H1, H2 = control_H_b(nx=nx, theta=theta, H1=H1, H2=H2)
        nx += 1
        if point < 1:
            point = 1

    rx = list(range(nx))
    qc = GateSequence()
    number_of_qubits = nx

    # If H1 is not None, apply Schrodingerization
    if H1 is not None:
        # warped phase transformation
        dp = 2 * R * np.pi / 2**na
        p = np.arange(- R * np.pi, R * np.pi, step=dp)
        fp = initial_schro_fp(p, order=order)
        u0 = u0 * fp[:,None]
        # norm = np.linalg.norm(u0) * np.linalg.norm(fp)
        # norm1 = np.linalg.norm(fp[2**(na-1):]) # norm of p>=0

        # add ancilla qubits for p
        ra = list(range(nx, nx + na))
        number_of_qubits += na

        # QFT
        qft = QFT(na)
        iqft = IQFT(na)
        qc.append(qft, ra[::-1])

        # after QFT, one gets \eta_0, \eta_1, ..., \eta_{Na/2-1}, -\eta_{Na/2}, ..., -\eta_1
        # rearrange eta to -\eta_{Na/2}, ..., -\eta_1, \eta_0, \eta_1, ..., \eta_{Na/2-1}
        qc.x(ra[-1])
    else:
        logCallback(0, INFO_NO_SCHROdingerization)

    # Hamiltonian simulation for Nt steps
    for i in range(Nt):
        # circuit for one step
        if H1 is not None:
            for j in range(na):
                check_stop_callback()
                # repeat controlled H1 for 2**j times
                qc.append(H1.control().repeat(2**j), [ra[j]] + rx[:])
            # repeat inverse H1 for 2**(na-1) times
            qc.append(H1.dagger().repeat(2**(na-1)), rx[:])
        if H2 is not None:
            qc.append(H2, rx[:])

    if H1 is not None:
        # rearrange eta
        qc.x(ra[-1])
        
        # IQFT
        qc.append(iqft, ra[::-1])

    # initialization
    up = torch.tensor(u0, dtype=datetype, device=device)
    up = up.flatten()

    # execute the circuit and get the output to cpu
    u = EXECUTE(qc.reverse(number_of_qubits).data(), up)
    u = u.real
    if device == 'cuda':
        u = u.detach().cpu().numpy()

    check_stop_callback()

    if H1 is not None:
        u = u.reshape(2**na, 2**nx)

        # project the solution to p=point and rescale it
        if point < 0:
            u = np.sum(u[2**(na-1):], axis=0)
        else:
            index = int(np.ceil(point / dp)) + 2**(na-1)
            u = u[index] / fp[index]
    
    if (b is not None) and (not np.allclose(b, 0)):
        u = u[:2**(nx-1)]
    return u, qc

def qiskit_circuit(nx, na=5, H1=None, H2=None, dim=1, device=False, Nt=1, u0=None, R=4):
    # construct quantum circuit
    if not isinstance(nx, int):
        nx = int(nx)
    if H1 is not None:
        if not device:
            H1 = QuantumCircuit(nx, name='U1')
        else:
            H1 = H1.decompose()
    if H2 is not None:
        if not device:
            H2 = QuantumCircuit(nx, name='U2')
        else:
            H2 = H2.decompose()
        
    rx = QuantumRegister(nx, name='x')
    qc = QuantumCircuit(rx)
    if dim == 2:
        ry = QuantumRegister(nx, name='y')
        qc.add_register(ry)

    if device:
        qc.append(state_preparation(u0 / np.linalg.norm(u0), style='qiskit'), rx)

    if H1 is not None:
        ra = QuantumRegister(na, name='p')
        qc.add_register(ra)
        if device:
            dp = 2 * R * np.pi / 2 ** na  # 动量空间分辨率
            p = np.arange(- R * np.pi, R * np.pi, step=dp)  # 动量轴
            fp = initial_schro_fp(p)
            qc.append(state_preparation(fp / np.linalg.norm(fp), style='qiskit'), ra)
            return qc

        # QFT
        qft = QiskitQFT(na, inverse=False, do_swaps=True)
        iqft = QiskitQFT(na, inverse=True, do_swaps=True)
        qc.append(qft, ra)
        qc.x(ra[-1])

    check_stop_callback()
    for i in range(Nt):
        if H1 is not None:
            for j in range(na):
                qc.append(H1.control().repeat(2**j), [ra[j]] + rx[:])
                if dim == 2:
                    qc.append(H1.control().repeat(2**j), [ra[j]] + ry[:])

            qc.append(H1.inverse().repeat(2**(na-1)), rx)
            if dim == 2:
                qc.append(H1.inverse().repeat(2**(na-1)), ry)

        if H2 is not None:
            qc.append(H2, rx)
            if dim == 2:
                qc.append(H2, ry)

    if H1 is not None:
        # rearrange eta
        qc.x(ra[-1])
        qc.append(iqft, ra)

    if device:
        if qc.size() > 1000:
            raise ValueError('The circuit size is too large!')

    if not device:
        rc = ClassicalRegister(na, name='c')
        qc.add_register(rc)
        if H1 is not None:
            qc.measure(ra, rc)

    return qc

def control_H_b(nx, theta, H1=None, H2=None, R=4, style=None):
    if style == 'qiskit':
        new_H1 = QuantumCircuit(nx+1, name='U1')
        new_H2 = QuantumCircuit(nx+1, name='U2')
        if H1 is not None:
            H1 = H1.decompose()
        if H2 is not None:
            H2 = H2.decompose()
    else:
        new_H1 = GateSequence()
        new_H2 = GateSequence()
    
    if H1 is not None:
        new_H1.append(H1.control(ctrl_state='0'), [nx] + list(range(nx)))
    new_H1.rx(-theta/R, nx)

    if H2 is not None:
        new_H2.append(H2.control(ctrl_state='0'), [nx] + list(range(nx)))
    new_H2.ry(-theta, nx)

    return new_H1, new_H2


def optimize_schro(nx, na=5, H1=None, H2=None, Nt=1, qasm_output=False, u0=None, R=4):
    if H1 is not None:
        # logCallback(0, "\nOptimizing H1...")
        result = optimize(H1, depth=5, max_iterations=100, verbose=True, qasm_output=False)
        H1 = result.circuit
        # logCallback(0, f"\n✓ Success!")

    if H2 is not None:
        # logCallback(0, "\nOptimizing H2...")
        result = optimize(H2, depth=5, max_iterations=100, verbose=True, qasm_output=False)
        H2 = result.circuit
        # logCallback(0, f"\n✓ Success!")

    qc = qiskit_circuit(nx=nx, na=na, H1=H1, H2=H2, device=True, Nt=Nt, u0=u0, R=R)
    # return qc

    # logCallback(0, "\nOptimizing the Schro circuit...")
    oqc = optimize(qc, depth=5, max_iterations=100, verbose=True, qasm_output=False)
    # logCallback(0, f"✓ Optimized circuit size: {oqc.size()}")
    
    if qasm_output:
        return oqc.qasm(include_measurements=True)
    return oqc.circuit
