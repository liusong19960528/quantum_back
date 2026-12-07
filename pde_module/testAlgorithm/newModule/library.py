from qiskit import QuantumCircuit
from testAlgorithm.src.transfer_sequence import GateSequence
import numpy as np
from scipy.special import erf

def Wj(j, theta, lam, style=None):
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

    if j > 1:
        qc.mcrz(-2 * theta, range(j-1), j-1)
    else:
        qc.rz(-2 * theta, j-1)
    
    qc.h(j-1)
    if lam != 0:
        qc.p(-lam, j-1)
    if j > 1:
        qc.cx(j-1, range(j-1))

    return qc

def B0j(n, j, lam, style=None):
    if j == 0:
        raise ValueError('B0j is not defined for j=0, please use single_diagonal_element instead!')

    if style == 'qiskit':
        qc = QuantumCircuit(n)
    else:
        qc = GateSequence()

    qc.x(range(n-1))
    qc.h(n-1)
    if lam != 0:
        qc.p(-lam, n-1)

    # from 1000... to j
    binary_j = bin(j)[2:]
    for i, bit in enumerate(reversed(binary_j)):
        if bit == '1':
            if i != n-1:
                qc.cx(n-1, i)
    if len(binary_j) < n:
        qc.cx(len(binary_j)-1, n-1)
    
    return qc

def Bnj(n, j, lam, style=None):
    if j == n-1:
        raise ValueError('Bnj is not defined for j=n-1, please use single_diagonal_element instead!')
    
    if style == 'qiskit':
        qc = QuantumCircuit(n)
    else:
        qc = GateSequence()

    qc.h(n-1)
    if lam != 0:
        qc.p(-lam, n-1)

    # from 1111... to j
    binary_j = bin(j)[2:].zfill(n)
    ind = None
    for i, bit in enumerate(reversed(binary_j)):
        if bit == '0':
            ind = i
            if i != n-1:
                qc.cx(n-1, i)
    if binary_j[0] == '0':
        qc.x(n-1)
    else:
        qc.cx(ind, n-1, ctrl_state='1')
    
    return qc

def single_diagonal_element(n, j, theta, style=None):
    if style == 'qiskit':
        qc = QuantumCircuit(n)
    else:
        qc = GateSequence()

    if j < 0:
        j += 2**n
    
    binary_j = bin(j)[2:].zfill(n)
    binary_j = binary_j[::-1]

    if binary_j[0] == '0':
        qc.x(0)
    qc.mcp(theta, range(1, n), 0, binary_j[1:])
    if binary_j[0] == '0':
        qc.x(0)

    return qc

def single_element(n, j, theta, lam, row=0, style=None):
    if style == 'qiskit':
        qc = QuantumCircuit(n)
    else:
        qc = GateSequence()

    if j < 0:
        j += 2**n
    
    if row == 0:
        B = B0j(n, j, lam, style=style)
    elif row in [n-1, -1]:
        B = Bnj(n, j, lam, style=style)
    else:
        raise ValueError(f'row must be 0 or {n-1}')
    
    qc.append(B.inverse(), range(n))
    if n > 1:
        qc.mcrz(-2 * theta, range(n-1), n-1)
    else:
        qc.rz(-2 * theta, n-1)
    qc.append(B, range(n))

    if style == 'qiskit':
        qc = qc.decompose()

    return qc

def zero_diagonal(n, theta, style=None):
    if style == 'qiskit':
        qc = QuantumCircuit(n, global_phase=theta)
    else:
        qc = GateSequence()
        qc.gp(theta, 0)
    return qc

def first_diagonal(n, theta, lam, style=None):
    '''
        theta = 0:
        [0  1  0
         1  0  1
         0  1  0]
        theta = -pi/2:
        [0  1  0
         -1 0  1
         0  -1 0]
    '''

    if style == 'qiskit':
        qc = QuantumCircuit(n)
    else:
        qc = GateSequence()

    # apply wj
    for j in range(1, n+1):
        qc.append(Wj(j, theta, lam, style=style), range(j))

    if style == 'qiskit':
        qc = qc.decompose()

    return qc

def second_diagonal(n, theta, lam, style=None):
    '''
        theta = 0:
        [0  0  1
         0  0  0
         1  0  0]
        theta = -pi/2:
        [0  0  1
         0  0  0
         -1 0  0]
    '''

    if style == 'qiskit':
        qc = QuantumCircuit(n)
    else:
        qc = GateSequence()

    # apply wj
    for j in range(1, n):
        qc.append(Wj(j, theta, lam, style=style), range(1, j+1))

    if style == 'qiskit':
        qc = qc.decompose()

    return qc


def zero_order_derivative(n, theta, style=None):
    '''
        Zero order derivative operator.
    '''

    if style == 'qiskit':
        qc = QuantumCircuit(n, name='TD0')
    else:
        qc = GateSequence()

    qc.append(zero_diagonal(n, theta, style=style), range(n))

    if style == 'qiskit':
        qc = qc.decompose()

    return qc
    

def first_order_derivative(n, theta, style=None):
    '''
        First order derivative operator for central difference.
    '''
    # Hamiltonian simulation for D^\pm
    if style == 'qiskit':
        qc = QuantumCircuit(n, name='TD1')
    else:
        qc = GateSequence()

    qc.append(first_diagonal(n, theta, -np.pi/2, style=style), range(n))

    if style == 'qiskit':
        qc = qc.decompose()

    return qc


def second_order_derivative(n, theta, style=None):
    '''
        Second order derivative operator for central difference.
    '''
    # Hamiltonian simulation for D^\Delta
    if style == 'qiskit':
        qc = QuantumCircuit(n, name='TD2')
    else:
        qc = GateSequence()

    qc.append(first_diagonal(n, theta, 0, style=style), range(n))
    qc.append(zero_diagonal(n, -2 * theta, style=style), range(n))

    if style == 'qiskit':
        qc = qc.decompose()

    return qc

def third_order_derivative(n, theta, style=None):
    '''
        Third order derivative operator for central difference.
    '''
    # Hamiltonian simulation for D^3
    if style == 'qiskit':
        qc = QuantumCircuit(n, name='TD3')
    else:
        qc = GateSequence()

    qc.append(second_diagonal(n, theta, -np.pi/2, style=style), range(n))
    qc.append(first_diagonal(n, -2 * theta, -np.pi/2, style=style), range(n))

    if style == 'qiskit':
        qc = qc.decompose()

    return qc

def fourth_order_derivative(n, theta, style=None):
    '''
        Fourth order derivative operator for central difference.
    '''
    # Hamiltonian simulation for D^4
    if style == 'qiskit':
        qc = QuantumCircuit(n, name='TD4')
    else:
        qc = GateSequence()

    qc.append(second_diagonal(n, theta, 0, style=style), range(n))
    qc.append(first_diagonal(n, -4 * theta, 0, style=style), range(n))
    qc.append(zero_diagonal(n, 6 * theta, style=style), range(n))

    if style == 'qiskit':
        qc = qc.decompose()

    return qc

# def initial_schro_fp(p, order=1):
#     """
#     The initial function for the Schrodingerization scheme.
#     薛定谔化方法的初始函数
#     """

#     fp = np.exp(-np.abs(p))
#     if order == 2:
#         indices = np.where((p>-1) & (p<0))[0]
#         fp[indices] = (3/np.e-3) * p[indices]**3 + (4/np.e-5) * p[indices]**2 - p[indices] + 1
#     return fp

def initial_schro_fp(p, order=1):
    phi = (erf(order * p) + 1) / 2
    return phi * np.exp(-p)


def fnMatrix(n, order):
    if order == 0:
        return lambda theta, style: zero_order_derivative(n, theta, style=style)
    elif order == 1:
        return lambda theta, style: first_order_derivative(n, theta, style=style)
    elif order == 2:
        return lambda theta, style: second_order_derivative(n, theta, style=style)
    elif order == 3:
        return lambda theta, style: third_order_derivative(n, theta, style=style)
    elif order == 4:
        return lambda theta, style: fourth_order_derivative(n, theta, style=style)
    else:
        raise ValueError(f"Unsupported order for derivative: {order}!")
    
def fnElement(n, j, sign='+', row=0, scale=1):
    '''
        lam = 0: coefficients 1 & 1 ||
        lam = -np.pi/2: coefficients 1 & -1 ||
        lam = np.pi/2: coefficients -1 & 1 ||
        lam = np.pi: coefficients -1 & -1 ||
    '''
    if row is None:
        return lambda theta, style: single_diagonal_element(n, j, theta * scale, style=style)

    if sign == '+':
        lam = 0
    elif sign == '-':
        lam = -np.pi/2
    else:
        raise ValueError(f"Unsupported sign for fnElement: {sign}!")

    return lambda theta, style: single_element(n, j, theta * scale, lam, row=row, style=style)
