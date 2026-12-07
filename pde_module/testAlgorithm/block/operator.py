from testAlgorithm.src.fundamental_gates_functions import dagger
from testAlgorithm.src.fundamental_digital_functions import binary_form_of_integer
from testAlgorithm.src.transfer_sequence import GateSequence
from testAlgorithm.settings.info import *
from testAlgorithm.block.QSP_matrix_function_block_encoding import QSP_block_encoding, QSP_block_encoding_listbased
from qiskit import QuantumCircuit, QuantumRegister
from qiskit.circuit.library import ZGate, XGate, HGate
import numpy as np
from scipy.special import jn


def Heat_Equation_Hamiltonian(nx, na, left_x, right_x, R, boundary ='periodic', style = None):
    Na = 2 ** na

    p2, p2_factor,p2_ancilla, p2_qubit_number = second_order_derivative(nx, left_x, right_x, points = 'three points', scheme = 'central', boundary = boundary, style = style)

    o_eta_total_number_of_qubits, o_eta_ancilla, o_eta = Ox_general(na, -Na/2/R, (Na/2-1)/R, style = style)
    if style == 'qiskit':
        o_eta.compose(XGate(), qubits=[o_eta_ancilla], front=True, inplace=True)
        o_eta.x(o_eta_ancilla)
    else:
        o_eta.prepend({'name': 'x', 'target': [o_eta_ancilla]})
        o_eta.x(o_eta_ancilla)

    if boundary == 'periodic' or boundary == 'dirichlet':
        if style == 'qiskit':
            H = QuantumCircuit(p2_ancilla + o_eta_ancilla + nx + na, name='1D_Heat_Periodic_Hamiltonian')
            H.append(p2.to_gate(), list(range(p2_ancilla)) + list(
                range(p2_ancilla + o_eta_ancilla + na, p2_ancilla + o_eta_ancilla + na + nx)))
            H.append(o_eta.to_gate(), list(range(p2_ancilla, p2_ancilla + o_eta_ancilla)) + list(
                range(p2_ancilla + o_eta_ancilla,
                      p2_ancilla + o_eta_ancilla + na)))
        else:
            H = GateSequence()
            H.append(p2, list(range(p2_ancilla)) + list(
                range(p2_ancilla + o_eta_ancilla + na, p2_ancilla + o_eta_ancilla + na + nx)))
            H.append(o_eta, list(range(p2_ancilla, p2_ancilla + o_eta_ancilla + na)))
        H_factor = p2_factor * Na / 2 / R
        H_ancilla = p2_ancilla + o_eta_ancilla
        H_qubit_number = p2_ancilla + o_eta_ancilla + nx + na
    elif boundary == 'neumann':
        s1 = GateSequence()
        s1_factor = p2_factor
        s1_ancilla = p2_ancilla + 1
        s1_qubit_number = s1_ancilla + nx
        s1.h(0)
        s1.append(p2, list(range(1, s1_qubit_number)), control=[0], control_sequence='0')
        s1.append(p2.dagger(), list(range(1, s1_qubit_number)), control=[0], control_sequence='1')
        s1.h(0)

        s2 = GateSequence()
        s2_factor = p2_factor
        s2_ancilla = p2_ancilla + 1
        s2_qubit_number = s1_ancilla + nx
        s2.h(0)
        s2.s(0)
        s2.x(0)
        s2.z(0)
        s2.s(0)
        s2.x(0)
        s2.append(p2, list(range(1, s1_qubit_number)), control=[0], control_sequence='0')
        s2.append(p2.dagger(), list(range(1, s1_qubit_number)), control=[0], control_sequence='1')
        s2.h(0)

        H = GateSequence()
        H_factor = p2_factor * (Na / (2 * R) + 1)
        H_ancilla = 1 + o_eta_ancilla + s1_ancilla
        H_qubit_number = H_ancilla + na + nx
        theta = 2 * np.arccos(np.sqrt(Na / (2 * R) / (Na / (2 * R) + 1)))
        H.ry(theta, 0)
        H.append(o_eta, list(range(1, 1 + o_eta_ancilla)) + list(
            range(H_ancilla, H_ancilla + na)), control=[0], control_sequence='0')
        H.append(s1, list(range(1 + o_eta_ancilla, H_ancilla)) + list(
            range(H_ancilla + na, H_qubit_number)), control=[0], control_sequence='0')
        H.append(s2, list(range(1 + o_eta_ancilla, H_ancilla)) + list(
            range(H_ancilla + na, H_qubit_number)), control=[0], control_sequence='1')
        H.ry(-theta, 0)

    return H, H_factor, H_ancilla, H_qubit_number

def Heat_Equation_Hamiltonian_periodic_variable_coefficient(nx, na, left_x, right_x, R, style = None):
    Na = 2 ** na
    delta_x = (right_x - left_x) / 2 ** nx
    s_1 = shift_operator(nx, 1, style=style)
    s_minus = shift_operator(nx, -1, style=style)
    auxiliary_for_p2_qubits, auxiliary_for_p2, auxiliary_for_p2_constant = lcu_auxiliary([-1, 2, -1], False,
                                                                                         style=style)
    _, auxiliary_for_p2_transpose, _ = lcu_auxiliary([-1, 2, -1], True, style=style)

    p2, p2_factor, p2_ancilla, p2_qubit_number = second_order_derivative(nx, left_x, right_x, points = 'three points', scheme = 'central', boundary = 'periodic', style = style)
    o_x_total_number_of_qubits, o_x_ancilla, o_x = Ox_general(nx, left_x, right_x - delta_x, style=style)

    beta = 0.4
    epsilon = 1e-16
    # Consider the imaginary part beta * sin(t * x), whose L_infinity norm over [-1, 1] is strictly bounded by beta.
    t = 2 * np.pi / (right_x - left_x) * max(abs(left_x), abs(right_x - delta_x))  # cos(2pi x/ L)
    parity = 0

    # Compute the Chebyshev coefficients up to d = 1.4 * |t| + log(1 / epsilon)
    # Such that the approximation error is bounded by epsilon_0
    d = int(np.ceil(1.4 * t + np.log(1 / epsilon)))

    coef = np.zeros(d + 1)
    coef[0] = jn(0, t) * beta
    for i in range(1, d + 1):
        if i % 2 == 0:
            coef[i] = jn(i, t) * 2 * (-1) ** (i / 2) * beta
    coef[0] += beta  # 1 + cos(2pi x / L)

    opts = {
        'maxiter': 200,
        'criteria': 1e-13,
        'useReal': True,
        'targetPre': True,
        'method': 'FPI'
    }
    poly_x = QSP_block_encoding(True, coef, parity, opts, o_x, nx, o_x_ancilla, style=style)
    o_x_total_number_of_qubits += 1
    o_x_ancilla += 1

    H1 = GateSequence()
    H1_factor = p2_factor * 1/beta
    H1_ancilla = 1 + p2_ancilla + o_x_ancilla
    H1_qubit_number = H1_ancilla + nx
    H1.h(0)
    H1.append(p2, list(range(1, 1 + p2_ancilla)) + list(range(H1_ancilla, H1_qubit_number)), control=[0], control_sequence='0')
    H1.append(poly_x, list(range(1 + p2_ancilla, H1_qubit_number)), control=[0], control_sequence='0')
    H1.append(poly_x, list(range(1 + p2_ancilla, H1_qubit_number)), control=[0], control_sequence='1')
    H1.append(p2, list(range(1, 1 + p2_ancilla)) + list(range(H1_ancilla, H1_qubit_number)), control=[0],
              control_sequence='1')
    H1.h(0)

    H2 = GateSequence()
    H2_factor = p2_factor * 1 / beta
    H2_ancilla = 1 + p2_ancilla + o_x_ancilla
    H2_qubit_number = H2_ancilla + nx
    H2.h(0)
    H2.s(0)
    H2.x(0)
    H2.z(0)
    H2.s(0)
    H2.x(0)
    H2.append(p2, list(range(1, 1 + p2_ancilla)) + list(range(H1_ancilla, H2_qubit_number)), control=[0],
              control_sequence='0')
    H2.append(poly_x, list(range(1 + p2_ancilla, H2_qubit_number)), control=[0], control_sequence='0')
    H2.append(poly_x, list(range(1 + p2_ancilla, H2_qubit_number)), control=[0], control_sequence='1')
    H2.append(p2, list(range(1, 1 + p2_ancilla)) + list(range(H1_ancilla, H2_qubit_number)), control=[0],
              control_sequence='1')
    H2.h(0)

    o_eta_total_number_of_qubits, o_eta_ancilla, o_eta = Ox_general(na, -Na / 2 / R, (Na / 2 - 1) / R, style=style)
    o_eta.prepend({'name': 'x', 'target': [o_eta_ancilla]})
    o_eta.x(o_eta_ancilla)

    H = GateSequence()
    H_factor = (1 + Na / 2 / R) * H1_factor

    H_ancilla = 1 + o_eta_ancilla + H1_ancilla
    H_qubit_number = H_ancilla + na + nx
    theta = 2 * np.arccos(np.sqrt(Na / 2 / R/(1 + Na / 2 / R)))
    H.ry(theta, 0)
    H.append(o_eta, list(range(1, 1+o_eta_ancilla)) + list(range(H_ancilla, H_ancilla + na)), control=[0], control_sequence='0')
    H.append(H1, list(range(1 + o_eta_ancilla, H_ancilla)) + list(range(H_ancilla + na, H_qubit_number)), control=[0],
             control_sequence='0')
    H.append(H2, list(range(1 + o_eta_ancilla, H_ancilla)) + list(range(H_ancilla + na, H_qubit_number)), control=[0],
             control_sequence='1')
    H.ry(-theta, 0)


    return H, H_factor, H_ancilla, H_qubit_number

def Black_Scholes_Hamiltonian(ns, na, R, r, sigma, S_max):

    N_s = 2 ** ns
    dS = S_max / N_s

    # Discretized grid for stock prices and times
    S = np.linspace(0, S_max, N_s + 1)[1:]

    # # Initial condition (European call option payoff)
    # V = np.maximum(S - K, 0)

    def shift_operator(n, j):
        gate_sequence = []
        for i in range(n - 1):
            gate_sequence.append(
                {'name': 'x', 'target': [i], 'control': list(range(i + 1, n)), 'control_sequence': [1] * (n - 1 - i)})
        gate_sequence.append({'name': 'x', 'target': [n - 1]})
        if j == -1:
            return dagger(gate_sequence)
        return gate_sequence

    s_1 = shift_operator(ns, 1)
    s_minus = shift_operator(ns, -1)

    s_1_modified = [{'name': 'zoom_in', 'block_gate_sequence': s_1, 'target': list(range(1, ns + 1))}]
    s_1_modified += [{'name': 'H', 'target': [0]}]
    s_1_modified += [{'name': 'X', 'target': [ns], 'control_sequence': [0] * ns, 'control': list(range(ns))}]
    s_1_modified += [{'name': 'Z', 'target': [ns], 'control_sequence': [0] * ns, 'control': list(range(ns))}]
    s_1_modified += [{'name': 'X', 'target': [ns], 'control_sequence': [0] * ns, 'control': list(range(ns))}]
    s_1_modified += [
        {'name': 'Z', 'target': [ns], 'control_sequence': [0] + [1] * (ns - 1), 'control': list(range(ns))}]
    s_1_modified += [{'name': 'H', 'target': [0]}]

    s_minus_modified = [{'name': 'zoom_in', 'block_gate_sequence': s_minus, 'target': list(range(1, ns + 1))}]
    s_minus_modified += [{'name': 'H', 'target': [0]}]
    s_minus_modified += [
        {'name': 'Z', 'target': [ns], 'control_sequence': [0] + [1] * (ns - 1), 'control': list(range(ns))}]
    s_minus_modified += [{'name': 'H', 'target': [0]}]

    p = [{'name': 'H', 'target': [0]}]
    p += [{'name': 'Z', 'target': [0]}]
    p += [{'name': 'zoom_in', 'block_gate_sequence': s_1_modified, 'target': list(range(1, ns + 2)),
           'control_sequence': [1], 'control': [0]}]
    p += [{'name': 'zoom_in', 'block_gate_sequence': s_minus_modified, 'target': list(range(1, ns + 2)),
           'control_sequence': [0], 'control': [0]}]
    p += [{'name': 'H', 'target': [0]}]

    p_ancilla = 2
    p_factor = 1 / dS
    p_qubit_number = ns + 2

    _, position_operator_ancilla, position_operator = Ox_general(ns, dS, S_max)
    position_operator = position_operator.data()

    auxiliary_for_s_1_modified2_qubits, auxiliary_for_s_1_modified2, auxiliary_for_s_1_modified2_constant = lcu_auxiliary(
        [1, 2, -1], False)
    auxiliary_for_s_1_modified2 = auxiliary_for_s_1_modified2.data()
    _, auxiliary_for_s_1_modified2_transpose, _ = lcu_auxiliary([1, 2, -1], True)
    auxiliary_for_s_1_modified2_transpose = auxiliary_for_s_1_modified2_transpose.data()

    s_1_modified2 = [{'name': 'zoom_in', 'block_gate_sequence': s_1, 'target': list(range(2, ns + 2))}]
    s_1_modified2 += [{'name': 'zoom_in', 'block_gate_sequence': auxiliary_for_s_1_modified2, 'target': [0, 1]}]
    s_1_modified2 += [
        {'name': 'X', 'target': [ns + 1], 'control_sequence': [0] * (ns + 1), 'control': list(range(ns + 1))}]
    s_1_modified2 += [
        {'name': 'Z', 'target': [ns + 1], 'control_sequence': [0] * (ns + 1), 'control': list(range(ns + 1))}]
    s_1_modified2 += [
        {'name': 'X', 'target': [ns + 1], 'control_sequence': [0] * (ns + 1), 'control': list(range(ns + 1))}]
    s_1_modified2 += [{'name': 'Z', 'target': [ns + 1], 'control_sequence': [1] + [0] + [1] * (ns - 1),
                       'control': list(range(ns + 1))}]
    s_1_modified2 += [
        {'name': 'zoom_in', 'block_gate_sequence': auxiliary_for_s_1_modified2_transpose, 'target': [0, 1]}]

    auxiliary_for_p2_qubits, auxiliary_for_p2, auxiliary_for_p2_modified2_constant = lcu_auxiliary([2, -2, 1], False)
    auxiliary_for_p2 = auxiliary_for_p2.data()
    _, auxiliary_for_p2_transpose, _ = lcu_auxiliary([2, -2, 1], True)
    auxiliary_for_p2_transpose = auxiliary_for_p2_transpose.data()

    p2 = [{'name': 'zoom_in', 'block_gate_sequence': auxiliary_for_p2, 'target': [0, 1]}]
    p2 += [{'name': 'zoom_in', 'block_gate_sequence': s_1_modified2, 'target': list(range(2, ns + 4)),
            'control_sequence': [0, 0], 'control': [0, 1]}]
    p2 += [{'name': 'zoom_in', 'block_gate_sequence': s_minus_modified, 'target': list(range(3, ns + 4)),
            'control_sequence': [1, 0], 'control': [0, 1]}]
    p2 += [{'name': 'zoom_in', 'block_gate_sequence': auxiliary_for_p2_transpose, 'target': [0, 1]}]

    p2_ancilla = 4
    p2_factor = 5 / dS ** 2
    p2_qubit_number = ns + 4


    s_times_p = [{'name': 'zoom_in', 'block_gate_sequence': p, 'target': list(range(p_ancilla)) + list(
        range(p_ancilla + position_operator_ancilla, p_ancilla + position_operator_ancilla + ns))}]
    s_times_p += [{'name': 'zoom_in', 'block_gate_sequence': position_operator,
                   'target': list(range(p_ancilla, p_ancilla + position_operator_ancilla + ns))}]
    s_times_p_ancilla = p_ancilla + position_operator_ancilla
    s_times_p_factor = S_max / dS

    coef_poly = [0, 0, 0.99]  # 0.99 x^2
    parity = 0
    opts = {
        'maxiter': 200,
        'criteria': 1e-13,
        'useReal': True,
        'targetPre': True,
        'method': 'Newton'  # Fixed Point Iteration method
    }
    position_operator_square = QSP_block_encoding_listbased(False, coef_poly, parity, opts, position_operator, ns,
                                                  position_operator_ancilla)
    position_operator_square_ancilla = position_operator_ancilla + 1
    position_operator_square_factor = S_max ** 2 / 0.99

    s_square_times_p2 = [{'name': 'zoom_in', 'block_gate_sequence': p2, 'target': list(range(p2_ancilla)) + list(
        range(p2_ancilla + position_operator_square_ancilla, p2_ancilla + position_operator_square_ancilla + ns))}]
    s_square_times_p2 += [{'name': 'zoom_in', 'block_gate_sequence': position_operator_square,
                           'target': list(range(p2_ancilla, p2_ancilla + position_operator_square_ancilla + ns))}]
    s_square_times_p2_ancilla = p2_ancilla + position_operator_square_ancilla
    s_square_times_p2_factor = S_max ** 2 / 0.99 * 5 / dS ** 2

    theta1 = 2 * np.arccos(np.sqrt((sigma ** 2 / 2 * s_square_times_p2_factor) / (
            sigma ** 2 / 2 * s_square_times_p2_factor + r * s_times_p_factor)))
    A_auxiliary = [{'name': 'ry', 'parameter': theta1, 'target': [0]}]
    A_auxiliary += [{'name': 'zoom_in', 'block_gate_sequence': s_square_times_p2,
                     'target': list(range(1, 1 + s_square_times_p2_ancilla + ns)), 'control_sequence': [0],
                     'control': [0]}]
    A_auxiliary += [{'name': 'zoom_in', 'block_gate_sequence': s_times_p,
                     'target': list(range(4, 1 + s_square_times_p2_ancilla + ns)), 'control_sequence': [1],
                     'control': [0]}]
    A_auxiliary += [{'name': 'ry', 'parameter': -theta1, 'target': [0]}]
    A_auxiliary_ancilla = 1 + s_square_times_p2_ancilla
    A_auxiliary_factor = sigma ** 2 / 2 * s_square_times_p2_factor + r * s_times_p_factor

    theta2 = 2 * np.arccos(np.sqrt(A_auxiliary_factor / (A_auxiliary_factor + r)))
    A = [{'name': 'ry', 'parameter': theta2, 'target': [0]}]
    A += [
        {'name': 'zoom_in', 'block_gate_sequence': A_auxiliary, 'target': list(range(1, 1 + A_auxiliary_ancilla + ns)),
         'control_sequence': [0], 'control': [0]}]
    A += [{'name': 'ry', 'parameter': theta2, 'target': [0]}]
    A_ancilla = 1 + A_auxiliary_ancilla
    A_factor = A_auxiliary_factor + r

    def control_ua_phi(ua, number_of_ancilla_ua, number_of_register_ua, factor_ua, phi):
        control_ua_block_encoding = []
        control_ua_block_encoding.append({'name': 'zoom_in', 'block_gate_sequence': ua,
                                          'target': list(range(number_of_ancilla_ua)) + list(
                                              range(number_of_ancilla_ua + 1,
                                                    number_of_ancilla_ua + 1 + number_of_register_ua)),
                                          'control': [number_of_ancilla_ua], 'control_sequence': [0]})
        control_ua_block_encoding.append(
            {'name': 'global_phase', 'parameter': phi, 'target': [0], 'control': [number_of_ancilla_ua],
             'control_sequence': [1]})
        control_ua_factor = factor_ua
        control_ua_ancilla = number_of_ancilla_ua
        control_ua_qubit_number = number_of_ancilla_ua + number_of_register_ua + 1
        return control_ua_block_encoding, control_ua_factor, control_ua_ancilla, control_ua_qubit_number

    control_ua_block_encoding_0, control_ua_factor, control_ua_ancilla, control_ua_qubit_number = control_ua_phi(A,
                                                                                                                 A_ancilla,
                                                                                                                 ns,
                                                                                                                 A_factor,
                                                                                                                 0)
    control_ua_dagger_block_encoding_pi, _, _, _ = control_ua_phi(dagger(A), A_ancilla, ns, A_factor, np.pi)

    A_plus_A_dagger_over_2 = []
    A_plus_A_dagger_over_2.append({'name': 'h', 'target': [0]})
    A_plus_A_dagger_over_2.append({'name': 'zoom_in', 'block_gate_sequence': control_ua_block_encoding_0,
                                   'target': list(range(1, 1 + control_ua_qubit_number)), 'control': [0],
                                   'control_sequence': [0]})
    A_plus_A_dagger_over_2.append({'name': 'zoom_in', 'block_gate_sequence': control_ua_dagger_block_encoding_pi,
                                   'target': list(range(1, 1 + control_ua_qubit_number)), 'control': [0],
                                   'control_sequence': [1]})
    A_plus_A_dagger_over_2.append({'name': 'h', 'target': [0]})

    A_plus_A_dagger_over_2_factor = control_ua_factor
    A_plus_A_dagger_over_2_ancilla = control_ua_ancilla + 1
    A_plus_A_dagger_over_2_qubit_number = control_ua_qubit_number + 1

    # S1
    S1_factor = A_plus_A_dagger_over_2_factor + 1 / 2
    S1_ancilla = A_plus_A_dagger_over_2_ancilla + 1
    S1_qubit_number = A_plus_A_dagger_over_2_qubit_number + 1
    theta = 2 * np.arccos(np.sqrt(A_plus_A_dagger_over_2_factor) / np.sqrt(S1_factor))
    S1 = [{'name': 'ry', 'parameter': theta, 'target': [0]}]
    S1 += [{'name': 'zoom_in', 'block_gate_sequence': A_plus_A_dagger_over_2, 'target': list(range(1, S1_qubit_number)),
            'control': [0], 'control_sequence': [0]}]
    S1 += [{'name': 'x', 'target': [2 + A_ancilla], 'control': [0], 'control_sequence': [1]}]
    S1 += [{'name': 'ry', 'parameter': -theta, 'target': [0]}]

    control_ua_dagger_block_encoding_0, _, _, _ = control_ua_phi(dagger(A), A_ancilla, ns, A_factor, 0)
    A_minus_A_dagger_over_2j = []
    A_minus_A_dagger_over_2j.append({'name': 'h', 'target': [0]})
    A_minus_A_dagger_over_2j.append({'name': 'z', 'target': [0]})
    A_minus_A_dagger_over_2j.append({'name': 'global_phase', 'parameter': - np.pi / 2, 'target': [0]})
    A_minus_A_dagger_over_2j.append({'name': 'zoom_in', 'block_gate_sequence': control_ua_block_encoding_0,
                                     'target': list(range(1, 1 + control_ua_qubit_number)), 'control': [0],
                                     'control_sequence': [0]})
    A_minus_A_dagger_over_2j.append({'name': 'zoom_in', 'block_gate_sequence': control_ua_dagger_block_encoding_0,
                                     'target': list(range(1, 1 + control_ua_qubit_number)), 'control': [0],
                                     'control_sequence': [1]})
    A_minus_A_dagger_over_2j.append({'name': 'h', 'target': [0]})

    S2 = [{'name': 'ry', 'parameter': theta, 'target': [0]}]
    S2 += [
        {'name': 'zoom_in', 'block_gate_sequence': A_minus_A_dagger_over_2j, 'target': list(range(1, S1_qubit_number)),
         'control': [0], 'control_sequence': [0]}]
    S2 += [{'name': 'y', 'target': [2 + A_ancilla], 'control': [0], 'control_sequence': [1]}]
    S2 += [{'name': 'ry', 'parameter': -theta, 'target': [0]}]

    # Add eta dimension
    Na = 2 ** na

    o_eta_total_number_of_qubits, o_eta_ancilla, o_eta = Ox_general(na, -Na / 2 / R, (Na / 2 - 1) / R)
    o_eta = o_eta.data()
    o_eta.append({'name': 'x', 'target': [o_eta_ancilla]})
    o_eta.insert(0, {'name': 'x', 'target': [o_eta_ancilla]})

    H_factor = S1_factor * (1 + Na / 2 / R)
    H_ancilla = 1 + S1_ancilla + o_eta_ancilla
    H_qubit_number = 1 + S1_qubit_number + o_eta_total_number_of_qubits
    theta = 2 * np.arccos(np.sqrt(S1_factor * Na / 2 / R) / np.sqrt(H_factor))
    H = [{'name': 'ry', 'parameter': theta, 'target': [0]}]
    H += [{'name': 'zoom_in', 'block_gate_sequence': S1, 'target': list(range(1, 1 + S1_ancilla)) + list(
        range(1 + S1_ancilla + o_eta_ancilla, 1 + S1_qubit_number + o_eta_ancilla)), 'control': [0],
           'control_sequence': [0]}]
    H += [{'name': 'zoom_in', 'block_gate_sequence': o_eta,
           'target': list(range(1 + S1_ancilla, 1 + S1_ancilla + o_eta_ancilla)) + list(
               range(1 + S1_qubit_number + o_eta_ancilla, 1 + S1_qubit_number + o_eta_ancilla + na)), 'control': [0],
           'control_sequence': [0]}]
    H += [{'name': 'zoom_in', 'block_gate_sequence': S2, 'target': list(range(1, 1 + S1_ancilla)) + list(
        range(1 + S1_ancilla + o_eta_ancilla, 1 + S1_qubit_number + o_eta_ancilla)), 'control': [0],
           'control_sequence': [1]}]
    H += [{'name': 'ry', 'parameter': -theta, 'target': [0]}]
    print(H_factor)
    print(H_qubit_number)

    return H, H_factor, H_ancilla, H_qubit_number


def general_1d_pde_hamiltonian(nx, na, x_left, x_right, R, coefficients, boundary = 'periodic', style = None, source_term = None):
    """
    In this function we only apply central difference scheme
    param:
    coefficients: The coefficient for each term in the differential operator, it should be in ascending order: a_0 u + a_1 ∂u/∂x + a_2 ∂^2u/∂x^2
    """
    Nx = 2 ** nx
    Na = 2 ** na

    a0 = coefficients[0]
    a1 = coefficients[1]
    a2 = coefficients[2]

    if boundary.strip().lower() == 'periodic':
        delta_x = (x_right - x_left) / Nx
    if boundary.strip().lower() == 'dirichlet':
        delta_x = (x_right - x_left) / (Nx + 1)
    if boundary.strip().lower() == 'neumann':
        delta_x = (x_right - x_left) / (Nx - 1)

    p1, p1_factor, p1_ancilla, p1_qubit_number = first_order_derivative(nx, x_left, x_right, points = 'two points', scheme = 'central', boundary = boundary, style = style)
    p2, p2_factor, p2_ancilla, p2_qubit_number = second_order_derivative(nx, x_left, x_right, points = 'three points', scheme = 'central', boundary = boundary, a = 1, b = 1, alpha = 0, beta = 0, style = style)

    o_eta_total_number_of_qubits, o_eta_ancilla, o_eta = Ox_general(na, -Na / 2 / R, (Na / 2 - 1) / R, style=style)
    if style == 'qiskit':
        o_eta.compose(XGate(), qubits=[o_eta_ancilla], front=True, inplace=True)
        o_eta.x(o_eta_ancilla)
    else:
        o_eta.prepend({'name': 'x', 'target': [o_eta_ancilla]})
        o_eta.x(o_eta_ancilla)

    # if boundary.strip().lower() == 'periodic' or boundary.strip().lower() == 'dirichlet':
    #     if a0 * a2 != 0:
    #         theta = 2 * np.arccos(np.sqrt(abs(a0) / (abs(a0) + abs(a2 * p2_factor))))
    #         s1 = GateSequence()
    #         s1.ry(theta, 0)
    #         if a0 < 0:
    #             s1.x(0)
    #             s1.z(0)
    #             s1.x(0)
    #         if a2 < 0:
    #             s1.z(0)
    #         s1.append(p2, range(1, p2_qubit_number + 1), control=[0], control_sequence='1')
    #         s1.ry(-theta, 0)
    #         s1_factor = abs(a0) + abs(a2 * p2_factor)
    #         s1_ancilla = p2_ancilla + 1
    #         s1_qubit_number = p2_qubit_number + 1
    #         if a1 == 0:
    #             hamiltonian_factor = s1_factor * Na / (2 * R)
    #             hamiltonian_ancilla = o_eta_ancilla + s1_ancilla
    #             hamiltonian_qubit_number = hamiltonian_ancilla + na + nx
    #             hamiltonian = GateSequence()
    #             hamiltonian.append(o_eta, list(range(o_eta_ancilla)) + list(range(hamiltonian_ancilla, hamiltonian_ancilla + na)))
    #             hamiltonian.append(s1, list(range(o_eta_ancilla, hamiltonian_ancilla)) + list(range(hamiltonian_ancilla + na, hamiltonian_qubit_number)))
    #         else:
    #             hamiltonian_factor = abs(s1_factor * Na / (2 * R)) + abs(a1 * p1_factor)
    #             hamiltonian_ancilla = 1 + o_eta_ancilla + s1_ancilla
    #             hamiltonian_qubit_number = hamiltonian_ancilla + na + nx
    #             hamiltonian = GateSequence()
    #             theta = 2 * np.arccos(np.sqrt(abs(s1_factor * Na/(2*R)) / (abs(s1_factor * Na/(2*R)) + abs(a1 * p1_factor))))
    #             hamiltonian.ry(theta, 0)
    #             hamiltonian.append(o_eta, list(range(1, 1 + o_eta_ancilla)) + list(range(hamiltonian_ancilla, hamiltonian_ancilla + na)), control=[0], control_sequence='0')
    #             hamiltonian.append(s1, list(range(1 + o_eta_ancilla, hamiltonian_ancilla)) + list(range(hamiltonian_ancilla + na, hamiltonian_qubit_number)), control=[0], control_sequence='0')
    #             hamiltonian.append(p1, list(range(1, p1_ancilla + 1)) + list(range(hamiltonian_ancilla + na, hamiltonian_qubit_number)), control=[0],
    #                                control_sequence='1')
    #             if a1 > 0:
    #                 hamiltonian.z(0)
    #             hamiltonian.s(0)
    #             hamiltonian.ry(-theta, 0)
    #     elif a0 != 0 and a2 == 0:
    #         hamiltonian_factor = abs(a0 * Na / (2 * R)) + abs(a1 * p1_factor)
    #         hamiltonian_ancilla = 1 + max(o_eta_ancilla, p1_ancilla)
    #         hamiltonian_qubit_number = hamiltonian_ancilla + na + nx
    #         hamiltonian = GateSequence()
    #         theta = 2 * np.arccos(np.sqrt(abs(a0 * Na / (2 * R)) / hamiltonian_factor))
    #         hamiltonian.ry(theta, 0)
    #         hamiltonian.append(o_eta, list(range(1, 1 + o_eta_ancilla)) + list(
    #             range(hamiltonian_ancilla, hamiltonian_ancilla + na)), control=[0], control_sequence='0')
    #         hamiltonian.append(p1, list(range(1, 1 + p1_ancilla)) + list(
    #             range(hamiltonian_ancilla + na, hamiltonian_qubit_number)), control=[0],
    #                            control_sequence='1')
    #         if a0 < 0:
    #             hamiltonian.x(0)
    #             hamiltonian.z(0)
    #             hamiltonian.x(0)
    #         if a1 > 0:
    #             hamiltonian.z(0)
    #         hamiltonian.s(0)
    #         hamiltonian.ry(-theta, 0)
    #     elif a0 == 0 and a2 != 0:
    #         hamiltonian_factor = abs(a2 * p2_factor * Na / (2 * R)) + abs(a1 * p1_factor)
    #         hamiltonian_ancilla = 1 + max(o_eta_ancilla + p2_ancilla, p1_ancilla)
    #         hamiltonian_qubit_number = hamiltonian_ancilla + na + nx
    #         hamiltonian = GateSequence()
    #         theta = 2 * np.arccos(np.sqrt(abs(a2 * p2_factor * Na / (2 * R)) / hamiltonian_factor))
    #         hamiltonian.ry(theta, 0)
    #         hamiltonian.append(o_eta, list(range(1, 1 + o_eta_ancilla)) + list(
    #             range(hamiltonian_ancilla, hamiltonian_ancilla + na)), control=[0], control_sequence='0')
    #         hamiltonian.append(p2, list(range(1 + o_eta_ancilla, 1 + o_eta_ancilla + p2_ancilla)) + list(
    #             range(hamiltonian_ancilla + na, hamiltonian_qubit_number)), control=[0], control_sequence='0')
    #         hamiltonian.append(p1, list(range(1, 1 + p1_ancilla)) + list(
    #             range(hamiltonian_ancilla + na, hamiltonian_qubit_number)), control=[0],
    #                            control_sequence='1')
    #         if a2 < 0:
    #             hamiltonian.x(0)
    #             hamiltonian.z(0)
    #             hamiltonian.x(0)
    #         if a1 > 0:
    #             hamiltonian.z(0)
    #         hamiltonian.s(0)
    #         hamiltonian.ry(-theta, 0)
    #     elif a0 == 0 and a2 == 0: #In this case, we don't need to apply Schrodingersation
    #         hamiltonian_factor = abs(a1) * p1_factor
    #         hamiltonian_ancilla = p1_ancilla
    #         hamiltonian_qubit_number = p1_qubit_number
    #         hamiltonian = p1
    #         if a1 > 0:
    #             hamiltonian.z(0)
    #         hamiltonian.s(0)
    #         hamiltonian.x(0)
    #         if a1 > 0:
    #             hamiltonian.z(0)
    #         hamiltonian.s(0)
    #         hamiltonian.x(0)
    #
    # if boundary.strip().lower() == 'neumann':
    s = GateSequence()
    auxiliary_for_s_qubits, auxiliary_for_s, auxiliary_for_s_constant = lcu_auxiliary([coefficients[0], coefficients[1]*p1_factor, coefficients[2]*p2_factor],False, style=style)
    _, auxiliary_for_s_transpose, _ = lcu_auxiliary([coefficients[0], coefficients[1]*p1_factor, coefficients[2]*p2_factor],True, style=style)
    s_factor = auxiliary_for_s_constant
    s_ancilla = auxiliary_for_s_qubits + max(p1_ancilla, p2_ancilla)
    s_qubit_number = s_ancilla + nx
    s.append(auxiliary_for_s, list(range(auxiliary_for_s_qubits)))
    s.append(p1, list(range(auxiliary_for_s_qubits, auxiliary_for_s_qubits + p1_ancilla)) + list(
        range(s_ancilla, s_qubit_number)), control = list(range(auxiliary_for_s_qubits)), control_sequence='01')
    s.append(p2, list(range(auxiliary_for_s_qubits, auxiliary_for_s_qubits + p2_ancilla)) + list(
        range(s_ancilla, s_qubit_number)), control=list(range(auxiliary_for_s_qubits)), control_sequence='10')
    s.append(auxiliary_for_s_transpose, list(range(auxiliary_for_s_qubits)))

    s1 = GateSequence()
    s1_factor = s_factor
    s1_ancilla = s_ancilla + 1
    s1_qubit_number = s1_ancilla + nx
    s1.h(0)
    s1.append(s, list(range(1, s1_qubit_number)), control = [0], control_sequence='0')
    s1.append(s.dagger(), list(range(1, s1_qubit_number)), control=[0], control_sequence='1')
    s1.h(0)

    s2 = GateSequence()
    s2_factor = s_factor
    s2_ancilla = s_ancilla + 1
    s2_qubit_number = s1_ancilla + nx
    s2.h(0)
    s2.s(0)
    s2.x(0)
    s2.z(0)
    s2.s(0)
    s2.x(0)
    s2.append(s, list(range(1, s1_qubit_number)), control=[0], control_sequence='0')
    s2.append(s.dagger(), list(range(1, s1_qubit_number)), control=[0], control_sequence='1')
    s2.h(0)

    if source_term is None:
        hamiltonian = GateSequence()
        hamiltonian_factor = s_factor * (Na / (2 * R) + 1)
        hamiltonian_ancilla = 1 + o_eta_ancilla + s1_ancilla
        hamiltonian_qubit_number = hamiltonian_ancilla + na + nx
        theta = 2 * np.arccos(np.sqrt(Na / (2 * R) / (Na / (2 * R) + 1)))
        hamiltonian.ry(theta, 0)
        hamiltonian.append(o_eta, list(range(1, 1 + o_eta_ancilla)) + list(
            range(hamiltonian_ancilla, hamiltonian_ancilla + na)), control=[0], control_sequence='0')
        hamiltonian.append(s1, list(range(1 + o_eta_ancilla, hamiltonian_ancilla)) + list(
            range(hamiltonian_ancilla + na, hamiltonian_qubit_number)), control=[0], control_sequence='0')
        hamiltonian.append(s2, list(range(1 + o_eta_ancilla, hamiltonian_ancilla)) + list(
            range(hamiltonian_ancilla + na, hamiltonian_qubit_number)), control=[0], control_sequence='1')
        hamiltonian.ry(-theta, 0)
    else:
        # This is not supported yet!!!!!! source_term must be None!
        auxiliary_for_h12_qubits, auxiliary_for_h12, auxiliary_for_h12_constant = lcu_auxiliary(
            [1/2 * s1_factor, 1/2 * s1_factor, 1/2], False, style=style)
        _, auxiliary_for_h12_transpose, _ = lcu_auxiliary(
            [1/2 * s1_factor, 1/2 * s1_factor, 1/2], True, style=style)
        h1 = GateSequence()
        h1_factor = auxiliary_for_h12_constant
        h1_ancilla = auxiliary_for_h12_qubits + s1_ancilla
        h1_qubit_number = h1_ancilla + nx + 1
        h1.append(auxiliary_for_h12, list(range(auxiliary_for_h12_qubits)))
        h1.cz([0, 1], [h1_ancilla], '00')
        h1.append(s1, list(range(auxiliary_for_h12_qubits, h1_ancilla)) + list(
            range(h1_ancilla + 1, h1_qubit_number)), control=[0], control_sequence='0')
        h1.cx([0, 1], [h1_ancilla], '10')
        h1.append(auxiliary_for_h12_transpose, list(range(auxiliary_for_h12_qubits)))

        h2 = GateSequence()
        h2_factor = auxiliary_for_h12_constant
        h2_ancilla = auxiliary_for_h12_qubits + s2_ancilla
        h2_qubit_number = h2_ancilla + nx + 1
        h2.append(auxiliary_for_h12, list(range(auxiliary_for_h12_qubits)))
        h2.cz([0, 1], [h2_ancilla], '00')
        h2.append(s2, list(range(auxiliary_for_h12_qubits, h2_ancilla)) + list(
            range(h2_ancilla + 1, h2_qubit_number)), control=[0], control_sequence='0')
        h2.cs([0, 1], [h2_ancilla], '10')
        h2.cz([0, 1], [h2_ancilla], '10')
        h2.cx([0, 1], [h2_ancilla], '10')
        h2.cs([0, 1], [h2_ancilla], '10')
        h2.append(auxiliary_for_h12_transpose, list(range(auxiliary_for_h12_qubits)))

        hamiltonian = GateSequence()
        hamiltonian_factor = auxiliary_for_h12_constant * (Na / (2 * R) + 1)
        hamiltonian_ancilla = 1 + o_eta_ancilla + h1_ancilla
        hamiltonian_qubit_number = hamiltonian_ancilla + na + (nx + 1)
        theta = 2 * np.arccos(np.sqrt(Na / (2 * R) / (Na / (2 * R) + 1)))
        hamiltonian.ry(theta, 0)
        hamiltonian.append(o_eta, list(range(1, 1 + o_eta_ancilla)) + list(
            range(hamiltonian_ancilla, hamiltonian_ancilla + na)), control=[0], control_sequence='0')
        hamiltonian.append(h1, list(range(1 + o_eta_ancilla, hamiltonian_ancilla)) + list(
            range(hamiltonian_ancilla + na, hamiltonian_qubit_number)), control=[0], control_sequence='0')
        hamiltonian.append(h2, list(range(1 + o_eta_ancilla, hamiltonian_ancilla)) + list(
            range(hamiltonian_ancilla + na, hamiltonian_qubit_number)), control=[0], control_sequence='1')
        hamiltonian.ry(-theta, 0)

    return hamiltonian, hamiltonian_factor, hamiltonian_ancilla, hamiltonian_qubit_number





def first_order_derivative(n, left, right, points = 'two points', scheme = 'central', boundary = 'periodic', style = None):
    if points.strip().lower() not in {'two points'}:
        raise ValueError(ERROR_CUSTOM_EQUATION_BLOCK_POINTS)
    if scheme.strip().lower() not in {'central', 'forward euler', 'backward euler'}:
        raise ValueError(ERROR_CUSTOM_EQUATION_BLOCK_SCHEME)
    if boundary.strip().lower() not in {'periodic', 'dirichlet', 'neumann', 'robin'}:
        raise ValueError(ERROR_CUSTOM_EQUATION_BLOCK_BOUNDARY)
    N = 2 ** n
    s_1 = shift_operator(n, 1, style=style)
    s_minus = shift_operator(n, -1, style=style)
    if boundary.strip().lower() == 'periodic':
        delta = (right - left) / N
        if style == 'qiskit':
            p1 = QuantumCircuit(1 + n, name='p1')
        else:
            p1 = GateSequence()
        p1.h(0)
        p1.s(0)
        p1.x(0)
        if style == 'qiskit':
            if scheme.strip().lower() == 'central' or scheme.strip().lower() == 'backward euler':
                p1.append(s_1.to_gate(label='s_1').control(1, '0'),
                          qargs=range(n + 1))
            if scheme.strip().lower() == 'central' or scheme.strip().lower() == 'forward euler':
                p1.append(s_minus.to_gate(label='s_-1').control(1, '1'),
                          qargs=range(n + 1))
        else:
            if scheme.strip().lower() == 'central' or scheme.strip().lower() == 'backward euler':
                p1.append(s_1, range(1, n + 1), control=[0], control_sequence='0')
            if scheme.strip().lower() == 'central' or scheme.strip().lower() == 'forward euler':
                p1.append(s_minus, range(1, n + 1), control=[0], control_sequence='1')
        p1.x(0)
        p1.s(0)
        p1.h(0)

        if scheme.strip().lower() == 'central':
            p1_factor = 1 / delta
        elif scheme.strip().lower() == 'backward euler' or 'forward euler':
            p1_factor = 2 / delta
        p1_ancilla = 1
        p1_qubit_number = n + 1
    elif boundary.strip().lower() == 'dirichlet':
        delta = (right - left) / (N + 1)
        if style == 'qiskit':
            p1 = QuantumCircuit(n + 2, name='p1')
        else:
            p1 = GateSequence()
        p1.h(0)
        p1.h(1)
        p1.z(0)
        if style == 'qiskit':
            if scheme.strip().lower() == 'central' or scheme.strip().lower() == 'forward euler':
                p1.append(XGate().control(n + 1, ctrl_state='0' * (n + 1)), list(range(n + 2)))
                p1.append(ZGate().control(n + 1, ctrl_state='0' * (n + 1)), list(range(n + 2)))
                p1.append(XGate().control(n + 1, ctrl_state='0' * (n + 1)), list(range(n + 2)))
                p1.append(s_minus.to_gate(label='s_-1').control(1, '0'), [0] + list(range(2, n + 2)))
            if scheme.strip().lower() == 'central' or scheme.strip().lower() == 'backward euler':
                p1.append(ZGate().control(n + 1, ctrl_state='10' + '1' * (n - 1)), list(range(n + 2)))
                p1.append(s_1.to_gate(label='s_1').control(1, '1'), [0] + list(range(2, n + 2)))
        else:
            if scheme.strip().lower() == 'central' or scheme.strip().lower() == 'forward euler':
                p1.mcx(list(range(n + 1)), n + 1, '00' + '0' * (n - 1))
                p1.mcz(list(range(n + 1)), n + 1, '00' + '0' * (n - 1))
                p1.mcx(list(range(n + 1)), n + 1, '00' + '0' * (n - 1))
                p1.append(s_minus, range(2, n + 2), control=[0], control_sequence='0')
            if scheme.strip().lower() == 'central' or scheme.strip().lower() == 'backward euler':
                p1.mcz(list(range(n + 1)), n + 1, '10' + '1' * (n - 1))
                p1.append(s_1, range(2, n + 2), control=[0], control_sequence='1')
        p1.h(0)
        p1.h(1)
        if scheme.strip().lower() == 'central':
            p1_factor = 1 / delta
        elif scheme.strip().lower() == 'backward euler' or 'forward euler':
            p1_factor = 2 / delta
        p1_ancilla = 2
        p1_qubit_number = 2 + n
    elif boundary.strip().lower() == 'neumann':
        delta = (right - left) / (N - 1)
        if style == 'qiskit':
            p1 = QuantumCircuit(n + 2, name='p1')
        else:
            p1 = GateSequence()
        p1.h(0)
        p1.h(1)
        p1.z(0)

        if style == 'qiskit':
            p1.append(XGate().control(n + 1, ctrl_state='0' * (n + 1)), list(range(n + 2)))
            p1.append(ZGate().control(n + 1, ctrl_state='0' * (n + 1)), list(range(n + 2)))
            p1.append(XGate().control(n + 1, ctrl_state='0' * (n + 1)), list(range(n + 2)))
            if scheme.strip().lower() == 'central' or scheme.strip().lower() == 'forward euler':
                p1.append(ZGate().control(n + 1, ctrl_state='01' + '0' * (n - 1)), list(range(n + 2)))
                p1.append(s_minus.to_gate(label='s_-1').control(1, '0'), [0] + list(range(2, n + 2)))
            if scheme.strip().lower() == 'backward euler':
                p1.append(ZGate().control(n + 1, ctrl_state='01' + '1' * (n - 1)), list(range(n + 2)))

            p1.append(ZGate().control(n + 1, ctrl_state='10' + '1' * (n - 1)), list(range(n + 2)))
            if scheme.strip().lower() == 'central' or scheme.strip().lower() == 'backward euler':
                p1.append(XGate().control(n + 1, ctrl_state='11' + '1' * (n - 1)), list(range(n + 2)))
                p1.append(ZGate().control(n + 1, ctrl_state='11' + '1' * (n - 1)), list(range(n + 2)))
                p1.append(XGate().control(n + 1, ctrl_state='11' + '1' * (n - 1)), list(range(n + 2)))
                p1.append(s_1.to_gate(label='s_1').control(1, '1'), [0] + list(range(2, n + 2)))
            if scheme.strip().lower() == 'forward euler':
                p1.append(XGate().control(n + 1, ctrl_state='11' + '0' * (n - 1)), list(range(n + 2)))
                p1.append(ZGate().control(n + 1, ctrl_state='11' + '0' * (n - 1)), list(range(n + 2)))
                p1.append(XGate().control(n + 1, ctrl_state='11' + '0' * (n - 1)), list(range(n + 2)))
        else:
            p1.mcx(list(range(n + 1)), n + 1, '00' + '0' * (n - 1))
            p1.mcz(list(range(n + 1)), n + 1, '00' + '0' * (n - 1))
            p1.mcx(list(range(n + 1)), n + 1, '00' + '0' * (n - 1))

            if scheme.strip().lower() == 'central' or scheme.strip().lower() == 'forward euler':
                p1.mcz(list(range(n + 1)), n + 1, '01' + '0' * (n - 1))
                p1.append(s_minus, range(2, n + 2), control=[0], control_sequence='0')
            if scheme.strip().lower() == 'backward euler':
                p1.mcz(list(range(n + 1)), n + 1, '01' + '1' * (n - 1))

            p1.mcz(list(range(n + 1)), n + 1, '10' + '1' * (n - 1))
            if scheme.strip().lower() == 'central' or scheme.strip().lower() == 'backward euler':
                p1.mcx(list(range(n + 1)), n + 1, '11' + '1' * (n - 1))
                p1.mcz(list(range(n + 1)), n + 1, '11' + '1' * (n - 1))
                p1.mcx(list(range(n + 1)), n + 1, '11' + '1' * (n - 1))
                p1.append(s_1, range(2, n + 2), control=[0], control_sequence='1')
            if scheme.strip().lower() == 'forward euler':
                p1.mcx(list(range(n + 1)), n + 1, '11' + '0' * (n - 1))
                p1.mcz(list(range(n + 1)), n + 1, '11' + '0' * (n - 1))
                p1.mcx(list(range(n + 1)), n + 1, '11' + '0' * (n - 1))
        p1.h(0)
        p1.h(1)

        if scheme.strip().lower() == 'central':
            p1_factor = 1 / delta
        elif scheme.strip().lower() == 'backward euler' or 'forward euler':
            p1_factor = 2 / delta
        p1_ancilla = 2
        p1_qubit_number = 2 + n


    return p1, p1_factor, p1_ancilla, p1_qubit_number




def second_order_derivative(n, left, right, points = 'three points', scheme = 'central', boundary = 'periodic', a = 1, b = 1, alpha = 1, beta = 1, style = None):
    """
    In this function, Robin boundary condition is
    u(left) + a*u'(left) = α; u(right) + b*u'(right) = β
    Neumann boundary condition is
    u'(left) = α; u'(right) = β
    """
    if points.strip().lower() not in {'three points'}:
        raise ValueError(ERROR_CUSTOM_EQUATION_BLOCK_POINTS)
    if scheme.strip().lower() not in {'central'}:
        raise ValueError(ERROR_CUSTOM_EQUATION_BLOCK_SCHEME)
    if boundary.strip().lower() not in {'periodic', 'dirichlet', 'neumann', 'robin'}:
        raise ValueError(ERROR_CUSTOM_EQUATION_BLOCK_BOUNDARY)

    N = 2 ** n
    s_1 = shift_operator(n, 1, style=style)
    s_minus = shift_operator(n, -1, style=style)
    if boundary.strip().lower() == 'periodic':
        delta = (right - left) / N
        if style == 'qiskit':
            p2 = QuantumCircuit(n + 2, name='p2')
        else:
            p2 = GateSequence()
        p2.h(0)
        p2.h(1)
        p2.z(0)
        if style == 'qiskit':
            p2.append(s_1.to_gate(label='s_1').control(2, '00'),
                      qargs=range(n + 2))
            p2.append(s_minus.to_gate(label='s_-1').control(2, '01'),
                      qargs=range(n + 2))
        else:
            p2.append(s_1, range(2, n + 2), control=[0, 1], control_sequence='00')
            p2.append(s_minus, range(2, n + 2), control=[0, 1], control_sequence='01')
        p2.h(0)
        p2.h(1)

        p2_factor = 4 / delta ** 2
        p2_ancilla = 2
        p2_qubit_number = n + 2
    elif boundary.strip().lower() == 'dirichlet':
        delta = (right - left) / (N + 1)
        if style == 'qiskit':
            p2 = QuantumCircuit(n + 3, name='p2')
        else:
            p2 = GateSequence()
        p2.h(0)
        p2.h(1)
        p2.h(2)
        p2.z(0)
        if style == 'qiskit':
                p2.append(XGate().control(n + 2, ctrl_state='0' * (n + 2)), list(range(n + 3)))
                p2.append(ZGate().control(n + 2, ctrl_state='0' * (n + 2)), list(range(n + 3)))
                p2.append(XGate().control(n + 2, ctrl_state='0' * (n + 2)), list(range(n + 3)))
                p2.append(s_minus.to_gate(label='s_-1').control(2, '00'), [0, 1] + list(range(3, n + 3)))

                p2.append(ZGate().control(n + 2, ctrl_state='010' + '1' * (n - 1)), list(range(n + 3)))
                p2.append(s_1.to_gate(label='s_1').control(2, '01'), [0, 1] + list(range(3, n + 3)))
        else:
                p2.mcx(list(range(n + 2)), n + 2, '000' + '0' * (n - 1))
                p2.mcz(list(range(n + 2)), n + 2, '000' + '0' * (n - 1))
                p2.mcx(list(range(n + 2)), n + 2, '000' + '0' * (n - 1))
                p2.append(s_minus, range(3, n + 3), control=[0, 1], control_sequence='00')

                p2.mcz(list(range(n + 2)), n + 2, '010' + '1' * (n - 1))
                p2.append(s_1, range(3, n + 3), control=[0, 1], control_sequence='01')
        p2.h(0)
        p2.h(1)
        p2.h(2)

        p2_factor = 4 / delta ** 2
        p2_ancilla = 3
        p2_qubit_number = n + p2_ancilla
    elif boundary.strip().lower() == 'neumann':
        delta = (right - left) / (N - 1)
        auxiliary_for_p2_qubits, auxiliary_for_p2, auxiliary_for_p2_modified2_constant = lcu_auxiliary(
            [1 / 2, -1 / 2, 1, 1 / 2, -1 / 2, 1, -2],
            False, style=style)
        _, auxiliary_for_p2_transpose, _ = lcu_auxiliary([1 / 2, -1 / 2, 1, 1 / 2, -1 / 2, 1, -2],
                                                         True, style=style)
        if style == 'qiskit':
            p2 = QuantumCircuit(n + 3, name='p2')

            auxiliary_for_p2.name = 'auxiliary_for_p2'; auxiliary_for_p2_transpose.name = 'auxiliary_for_p2_transpose'
            p2.append(auxiliary_for_p2, range(3))
            p2.append(XGate().control(n + 2, ctrl_state='000' + '0' * (n - 1)),
                      list(range(n + 3)))
            p2.append(ZGate().control(n + 2, ctrl_state='000' + '0' * (n - 1)),
                      list(range(n + 3)))
            p2.append(XGate().control(n + 2, ctrl_state='000' + '0' * (n - 1)),
                      list(range(n + 3)))
            p2.append(ZGate().control(n + 2, ctrl_state='001' + '0' * (n - 1)),
                      list(range(n + 3)))
            p2.append(s_minus.to_gate(label='s_-1').control(2, '00'), [0, 1] + list(range(3, n + 3)))
            p2.append(s_minus.to_gate(label='s_-1').control(3, '010'), [0, 1, 2] + list(range(3, n + 3)))

            p2.append(ZGate().control(n + 2, ctrl_state='011' + '1' * (n - 1)),
                      list(range(n + 3)))
            p2.append(XGate().control(n + 2, ctrl_state='100' + '1' * (n - 1)),
                      list(range(n + 3)))
            p2.append(ZGate().control(n + 2, ctrl_state='100' + '1' * (n - 1)),
                      list(range(n + 3)))
            p2.append(XGate().control(n + 2, ctrl_state='100' + '1' * (n - 1)),
                      list(range(n + 3)))
            p2.append(s_1.to_gate(label='s_1').control(3, '011'), [0, 1, 2] + list(range(3, n + 3)))
            p2.append(s_1.to_gate(label='s_1').control(2, '10'), [0, 1] + list(range(3, n + 3)))

            p2.append(auxiliary_for_p2_transpose, range(3))


        else:
            p2 = GateSequence()

            p2.append(auxiliary_for_p2, range(3))
            p2.mcx(list(range(n + 2)), n + 2, '000' + '0' * (n - 1))
            p2.mcz(list(range(n + 2)), n + 2, '000' + '0' * (n - 1))
            p2.mcx(list(range(n + 2)), n + 2, '000' + '0' * (n - 1))
            p2.mcz(list(range(n + 2)), n + 2, '001' + '0' * (n - 1))
            p2.append(s_minus, range(3, n + 3), control=[0, 1], control_sequence='00')
            p2.append(s_minus, range(3, n + 3), control=[0, 1, 2], control_sequence='010')

            p2.mcz(list(range(n + 2)), n + 2, '011' + '1' * (n - 1))
            p2.mcx(list(range(n + 2)), n + 2, '100' + '1' * (n - 1))
            p2.mcz(list(range(n + 2)), n + 2, '100' + '1' * (n - 1))
            p2.mcx(list(range(n + 2)), n + 2, '100' + '1' * (n - 1))
            p2.append(s_1, range(3, n + 3), control=[0, 1, 2], control_sequence='011')
            p2.append(s_1, range(3, n + 3), control=[0, 1], control_sequence='10')

            p2.append(auxiliary_for_p2_transpose, range(3))

        p2_factor = auxiliary_for_p2_modified2_constant / delta ** 2
        p2_ancilla = 3
        p2_qubit_number = n + 3


    elif boundary.strip().lower() == 'robin':
        delta = (right - left) / (N - 1)
        auxiliary_for_p2_qubits, auxiliary_for_p2, auxiliary_for_p2_modified2_constant = lcu_auxiliary(
            [1 / 2, -1 / 2, 1, 1 / 2, -1 / 2, 1, delta / b, -delta / a, -2 - delta / b + delta / a],
            False, style=style)
        _, auxiliary_for_p2_transpose, _ = lcu_auxiliary(
            [1 / 2, -1 / 2, 1, 1 / 2, -1 / 2, 1, delta / b, -delta / a, -2 - delta / b + delta / a],
            True, style=style)
        if style == 'qiskit':
            p2 = QuantumCircuit(n + 4, name='p2')
            auxiliary_for_p2.name = 'auxiliary_for_p2'; auxiliary_for_p2_transpose.name = 'auxiliary_for_p2_transpose'
            p2.append(auxiliary_for_p2, range(4))

            p2.append(XGate().control(n + 3, ctrl_state='0000' + '0' * (n - 1)),
                      list(range(n + 4)))
            p2.append(ZGate().control(n + 3, ctrl_state='0000' + '0' * (n - 1)),
                      list(range(n + 4)))
            p2.append(XGate().control(n + 3, ctrl_state='0000' + '0' * (n - 1)),
                      list(range(n + 4)))
            p2.append(ZGate().control(n + 3, ctrl_state='0001' + '0' * (n - 1)),
                      list(range(n + 4)))
            p2.append(s_minus.to_gate(label='s_-1').control(3, '000'), [0, 1, 2] + list(range(4, n + 4)))
            p2.append(s_minus.to_gate(label='s_-1').control(4, '0010'), [0, 1, 2, 3] + list(range(4, n + 4)))

            p2.append(ZGate().control(n + 3, ctrl_state='0011' + '1' * (n - 1)),
                      list(range(n + 4)))
            p2.append(XGate().control(n + 3, ctrl_state='0100' + '1' * (n - 1)),
                      list(range(n + 4)))
            p2.append(ZGate().control(n + 3, ctrl_state='0100' + '1' * (n - 1)),
                      list(range(n + 4)))
            p2.append(XGate().control(n + 3, ctrl_state='0100' + '1' * (n - 1)),
                      list(range(n + 4)))
            p2.append(s_1.to_gate(label='s_1').control(4, '0011'), [0, 1, 2, 3] + list(range(4, n + 4)))
            p2.append(s_1.to_gate(label='s_1').control(3, '010'), [0, 1, 2] + list(range(4, n + 4)))

            p2.append(ZGate().control(n + 3, ctrl_state='0110' + '1' * (n - 1)),
                      list(range(n + 4)))
            p2.append(XGate().control(n + 3, ctrl_state='0111' + '0' * (n - 1)),
                      list(range(n + 4)))
            p2.append(ZGate().control(n + 3, ctrl_state='0111' + '0' * (n - 1)),
                      list(range(n + 4)))
            p2.append(XGate().control(n + 3, ctrl_state='0111' + '0' * (n - 1)),
                      list(range(n + 4)))

            p2.append(auxiliary_for_p2_transpose, range(4))

            # auxiliary_for_p2_qubits, auxiliary_for_p2, auxiliary_for_p2_modified2_constant = lcu_auxiliary(
            #     [4, -2 - delta / b + delta / a, delta / b, -delta / a],
            #     False, style=style)
            # _, auxiliary_for_p2_transpose, _ = lcu_auxiliary([4, -2 - delta / b + delta / a, delta / b, -delta / a],
            #                                                  True, style=style)
            # auxiliary_for_p2.name = 'auxiliary_for_p2'; auxiliary_for_p2_transpose.name = 'auxiliary_for_p2_transpose'
            # p2.append(auxiliary_for_p2, range(2))
            #
            # p2.append(HGate().control(2, ctrl_state='00'), [0, 1] + [2])
            # p2.append(HGate().control(2, ctrl_state='00'), [0, 1] + [3])
            # p2.append(HGate().control(2, ctrl_state='00'), [0, 1] + [4])
            # p2.append(ZGate().control(3, ctrl_state='000'), [0, 1, 3] + [4])
            #
            # p2.append(XGate().control(n + 4, ctrl_state='00' + '000' + '0' * (n - 1)), [0, 1] + list(list(range(2, n + 5))))
            # p2.append(ZGate().control(n + 4, ctrl_state='00' + '000' + '0' * (n - 1)),
            #           [0, 1] + list(list(range(2, n + 5))))
            # p2.append(XGate().control(n + 4, ctrl_state='00' + '000' + '0' * (n - 1)),
            #           [0, 1] + list(list(range(2, n + 5))))
            # p2.append(ZGate().control(n + 4, ctrl_state='00' + '001' + '0' * (n - 1)),
            #           [0, 1] + list(list(range(2, n + 5))))
            # p2.append(s_minus.to_gate(label='s_-1').control(3, '000'), [0, 1, 2] + list(range(5, n + 5)))
            #
            # p2.append(ZGate().control(n + 4, ctrl_state='00' + '100' + '1' * (n - 1)),
            #           [0, 1] + list(list(range(2, n + 5))))
            # p2.append(XGate().control(n + 4, ctrl_state='00' + '101' + '1' * (n - 1)),
            #           [0, 1] + list(list(range(2, n + 5))))
            # p2.append(ZGate().control(n + 4, ctrl_state='00' + '101' + '1' * (n - 1)),
            #           [0, 1] + list(list(range(2, n + 5))))
            # p2.append(XGate().control(n + 4, ctrl_state='00' + '101' + '1' * (n - 1)),
            #           [0, 1] + list(list(range(2, n + 5))))
            # p2.append(s_1.to_gate(label='s_1').control(3, '001'), [0, 1, 2] + list(range(5, n + 5)))
            # p2.append(HGate().control(2, ctrl_state='00'), [0, 1] + [2])
            # p2.append(HGate().control(2, ctrl_state='00'), [0, 1] + [3])
            # p2.append(HGate().control(2, ctrl_state='00'), [0, 1] + [4])
            #
            # p2.append(ZGate().control(n + 1, ctrl_state='10' + '1' * (n - 1)), [0, 1] + list(range(5, n + 5)))
            # p2.append(XGate().control(n + 1, ctrl_state='11' + '0' * (n - 1)), [0, 1] + list(range(5, n + 5)))
            # p2.append(ZGate().control(n + 1, ctrl_state='11' + '0' * (n - 1)), [0, 1] + list(range(5, n + 5)))
            # p2.append(XGate().control(n + 1, ctrl_state='11' + '0' * (n - 1)), [0, 1] + list(range(5, n + 5)))
            #
            # p2.append(auxiliary_for_p2_transpose, range(2))

        else:
            p2 = GateSequence()

            auxiliary_for_p2_qubits, auxiliary_for_p2, auxiliary_for_p2_modified2_constant = lcu_auxiliary(
                [1 / 2, -1 / 2, 1, 1 / 2, -1 / 2, 1, delta / b, -delta / a, -2-delta/b+delta/a],
                False, style=style)
            _, auxiliary_for_p2_transpose, _ = lcu_auxiliary([1 / 2, -1 / 2, 1, 1 / 2, -1 / 2, 1, delta / b, -delta / a, -2-delta/b+delta/a],
                                                             True, style=style)

            p2.append(auxiliary_for_p2, range(4))

            p2.mcx(list(range(n + 3)), n + 3, '0000' + '0' * (n - 1))
            p2.mcz(list(range(n + 3)), n + 3, '0000' + '0' * (n - 1))
            p2.mcx(list(range(n + 3)), n + 3, '0000' + '0' * (n - 1))
            p2.mcz(list(range(n + 3)), n + 3, '0001' + '0' * (n - 1))
            p2.append(s_minus, range(4, n + 4), control=[0, 1, 2], control_sequence='000')
            p2.append(s_minus, range(4, n + 4), control=[0, 1, 2, 3], control_sequence='0010')

            p2.mcz(list(range(n + 3)), n + 3, '0011' + '1' * (n - 1))
            p2.mcx(list(range(n + 3)), n + 3, '0100' + '1' * (n - 1))
            p2.mcz(list(range(n + 3)), n + 3, '0100' + '1' * (n - 1))
            p2.mcx(list(range(n + 3)), n + 3, '0100' + '1' * (n - 1))
            p2.append(s_1, range(4, n + 4), control=[0, 1, 2, 3], control_sequence='0011')
            p2.append(s_1, range(4, n + 4), control=[0, 1, 2], control_sequence='010')

            p2.mcz(list(range(n + 3)), n + 3, '0110' + '1' * (n - 1))
            p2.mcx(list(range(n + 3)), n + 3, '0111' + '0' * (n - 1))
            p2.mcz(list(range(n + 3)), n + 3, '0111' + '0' * (n - 1))
            p2.mcx(list(range(n + 3)), n + 3, '0111' + '0' * (n - 1))

            p2.append(auxiliary_for_p2_transpose, range(4))

            # off_diagonal_part = GateSequence()
            # off_diagonal_part.h(0)
            # off_diagonal_part.h(1)
            # off_diagonal_part.h(2)
            # off_diagonal_part.cz([1], 2, ctrl_state='0')
            # off_diagonal_part.mcx(list(range(n + 2)), n + 2, '000' + '0' * (n - 1))
            # off_diagonal_part.mcz(list(range(n + 2)), n + 2, '000' + '0' * (n - 1))
            # off_diagonal_part.mcx(list(range(n + 2)), n + 2, '000' + '0' * (n - 1))
            # off_diagonal_part.mcz(list(range(n + 2)), n + 2, '001' + '0' * (n - 1))
            #
            # off_diagonal_part.append(s_minus, range(3, n + 3), control=[0], control_sequence='0')
            # off_diagonal_part.mcz(list(range(n + 2)), n + 2, '100' + '1' * (n - 1))
            # off_diagonal_part.mcx(list(range(n + 2)), n + 2, '101' + '1' * (n - 1))
            # off_diagonal_part.mcz(list(range(n + 2)), n + 2, '101' + '1' * (n - 1))
            # off_diagonal_part.mcx(list(range(n + 2)), n + 2, '101' + '1' * (n - 1))
            # off_diagonal_part.append(s_1, range(3, n + 3), control=[0], control_sequence='1')
            # off_diagonal_part.h(0)
            # off_diagonal_part.h(1)
            # off_diagonal_part.h(2)
            #
            # auxiliary_for_p2_qubits, auxiliary_for_p2, auxiliary_for_p2_modified2_constant = lcu_auxiliary([4, -2-delta/b+delta/a, delta/b, -delta/a],
            #                                                                                                False, style = style)
            # _, auxiliary_for_p2_transpose, _ = lcu_auxiliary([4, -2-delta/b+delta/a, delta/b, -delta/a], True, style = style)
            #
            #
            # p2.append(auxiliary_for_p2, range(2))
            # p2.append(off_diagonal_part, range(2, n + 5), control=[0, 1], control_sequence='00')
            # p2.mcz([0, 1] + list(range(5, n + 4)), n + 4, '10' + '1' * (n - 1))
            #
            # p2.mcx([0, 1] + list(range(5, n + 4)), n + 4, '11' + '0' * (n - 1))
            # p2.mcz([0, 1] + list(range(5, n + 4)), n + 4, '11' + '0' * (n - 1))
            # p2.mcx([0, 1] + list(range(5, n + 4)), n + 4, '11' + '0' * (n - 1))
            #
            # p2.append(auxiliary_for_p2_transpose, range(2))

        p2_factor = auxiliary_for_p2_modified2_constant / delta ** 2
        p2_ancilla = 4
        p2_qubit_number = n + 4

    return p2, p2_factor, p2_ancilla, p2_qubit_number



def shift_operator(n, j, style=None):
    if style == 'qiskit':
        qc = QuantumCircuit(n, name = 'Shift_Operator' + str(j))
    else:
        qc = GateSequence()
    for i in range(n - 1):
        qc.mcx(list(range(i + 1, n)), i)
    qc.x(n - 1)
    if j == -1:
        if style == 'qiskit':
            return qc.inverse()
        else:
            return qc.dagger()
    return qc


def lcu_auxiliary(vec, transpose, style=None):

    if not isinstance(vec, np.ndarray):
        vec = np.array(vec, dtype=np.complex128)
    n = len(vec)
    number_of_qubits = int(np.ceil(np.log2(n)))
    normalization_constant = np.sqrt(np.sum(np.abs(vec)))

    state_vector = np.zeros(2 ** number_of_qubits, dtype=np.complex128)
    for i in range(n):
        state_vector[i] = vec[i] ** 0.5 / normalization_constant

    if transpose:
        qc = state_preparation(state_vector.conj(), style=style).inverse()
    else:
        qc = state_preparation(state_vector, style=style)

    if style is None:
        qc = qc.reverse(number_of_qubits)

    return  number_of_qubits, qc, normalization_constant ** 2

def Ox(n, style=None):
    # gate_sequence = []

    number_of_ancilla, ux = Ux(n, False, style=style)
    _, ux_transpose = Ux(n, True, style=style)
    total_number_of_qubits = number_of_ancilla + n

    if style == 'qiskit':
        qc = QuantumCircuit(total_number_of_qubits, name = 'Ox')
    else:
        qc = GateSequence()


    if style == 'qiskit':
        ux.name = 'ux'
        ux_transpose.name = 'ux_transpose'
        qc.append(ux, qargs = list(range(number_of_ancilla)))
        for i in range(n):
            mcz = ZGate().control(number_of_ancilla, ctrl_state = binary_form_of_integer(i, number_of_ancilla))
            qc.append(mcz, list(range(number_of_ancilla)) + [total_number_of_qubits - 1 - i])
        qc.append(ux_transpose, qargs = list(range(number_of_ancilla)))
    else:
        qc.append(ux, list(range(number_of_ancilla)))
        for i in range(n):
            qc.mcz(control = list(range(number_of_ancilla)), target = [total_number_of_qubits - 1 - i], ctrl_state = binary_form_of_integer(i, number_of_ancilla))
        qc.append(ux_transpose, list(range(total_number_of_qubits)))

    # gate_sequence.append({'name': 'zoom_in', 'block_gate_sequence': ux, 'target': list(range(number_of_ancilla))})
    #
    # for i in range(n):
    #     gate_sequence.append({'name': 'z', 'target': [total_number_of_qubits - 1 - i], 'control': list(range(number_of_ancilla)), 'control_sequence': i})
    #
    # gate_sequence.append({'name': 'zoom_in', 'block_gate_sequence': ux_transpose, 'target': list(range(number_of_ancilla))})

    return total_number_of_qubits, number_of_ancilla, qc

def Ox_general(n, a, b, style=None):
    # gate_sequence = []

    number_of_ancilla, ux = Ux_general(n, a, b, False, style=style)
    _, ux_transpose = Ux_general(n, a, b, True, style=style)
    total_number_of_qubits = number_of_ancilla + n

    if style == 'qiskit':
        qc = QuantumCircuit(total_number_of_qubits, name = 'Ox')
    else:
        qc = GateSequence()

    if style == 'qiskit':
        ux.name = 'ux'
        ux_transpose.name = 'ux_transpose'
        qc.append(ux.to_gate(), qargs=list(range(number_of_ancilla)))
        for i in range(n):
            mcz = ZGate().control(number_of_ancilla, ctrl_state=binary_form_of_integer(i, number_of_ancilla))
            qc.append(mcz, list(range(number_of_ancilla)) + [total_number_of_qubits - 1 - i])
        qc.append(ux_transpose.to_gate(), qargs=list(range(number_of_ancilla)))
    else:
        qc.append(ux, list(range(number_of_ancilla)))
        for i in range(n):
            qc.mcz(control = list(range(number_of_ancilla)), target = [total_number_of_qubits - 1 - i], ctrl_state = binary_form_of_integer(i, number_of_ancilla))
        qc.append(ux_transpose, list(range(total_number_of_qubits)))

    # gate_sequence.append({'name': 'zoom_in', 'block_gate_sequence': ux, 'target': list(range(number_of_ancilla))})
    #
    # for i in range(n):
    #     gate_sequence.append({'name': 'z', 'target': [total_number_of_qubits - 1 - i], 'control': list(range(number_of_ancilla)), 'control_sequence': i})
    #
    # gate_sequence.append({'name': 'zoom_in', 'block_gate_sequence': ux_transpose, 'target': list(range(number_of_ancilla))})


    return total_number_of_qubits, number_of_ancilla, qc


def Ux(n, transpose, style=None):

    number_of_qubits = int(np.ceil(np.log2(n)))

    state_vector = np.zeros(2 ** number_of_qubits, dtype=np.complex128)
    for i in range(n):
        state_vector[i] = 1j * 2 ** (i/2) / np.sqrt(2 ** n - 1)

    if transpose:
        qc = state_preparation(state_vector.conj(), style=style).inverse()
    else:
        qc = state_preparation(state_vector, style=style)

    if style is None:
        qc = qc.reverse(number_of_qubits)
    return  number_of_qubits, qc

def Ux_general(n, a, b, transpose, style=None):
    """
    Auxiliary unitary for Ox whose domain is [a,b], b > a >= 0
    :param n:
    :param transpose:
    :return:
    """
    if b <= a :
        raise ValueError("b must be strictly greater than a!")
    factor = max(abs(a), abs(b))
    alpha = (a + b) / (2 * factor)
    beta = (b - a) / (2 * factor)


    number_of_qubits = int(np.ceil(np.log2(n + 1)))

    state_vector = np.zeros(2 ** number_of_qubits, dtype=np.complex128)
    for i in range(n):
        state_vector[i] = 1j * 2 ** (i/2) / np.sqrt(2 ** n - 1) * beta ** 0.5
    state_vector[n] = alpha ** 0.5

    if transpose:
        qc = state_preparation(state_vector.conj(), style=style).inverse()
    else:
        qc = state_preparation(state_vector, style=style)

    if style is None:
        qc = qc.reverse(number_of_qubits)

    return  number_of_qubits, qc

def state_preparation(v, style=None):
    if isinstance(v, list):
        v = np.array(v)
    eps = 1e-12
    if abs(np.linalg.norm(v) - 1) > eps:
        raise ValueError('The vector is not unit!')
    
    nx = int(np.log2(v.shape[0]))
    if style == 'qiskit':
        qc = QuantumCircuit(nx, name='state')
    else:
        qc= GateSequence()

    if nx == 1:
        p1 = np.angle(v[0])
        p2 = np.angle(v[1])
        theta = np.arccos(np.abs(v[0]))

        if abs(p1) > eps:
            if style == 'qiskit':
                qc.global_phase = p1
            else:
                qc.gp(p1, 0)

        if abs(theta) > eps:
            qc.ry(2 * theta, 0)
        
        if abs(p2-p1) > eps:
            qc.p(p2-p1, 0)

        return qc
    
    v1, v2 = v[:2**(nx-1)], v[2**(nx-1):]
    norm1, norm2 = np.linalg.norm(v1), np.linalg.norm(v2)
    theta = np.arccos(norm1)
    qc.ry(2 * theta, nx-1)
    if abs(norm1) > eps:
        qc.append(state_preparation(v1/norm1, style=style).control(ctrl_state='0'), [nx-1] + list(range(nx-1)))
    if abs(norm2) > eps:
        qc.append(state_preparation(v2/norm2, style=style).control(ctrl_state='1'), [nx-1] + list(range(nx-1)))

    if style == 'qiskit':
        qc = qc.decompose(gates_to_decompose=['state', 'c_state', 'cstate', 'cstate_o0'], reps=3)
        #qc = qc.reverse_bits()  # Because the qubit order in Qiskit's quantum circuits is the exact opposite of ours
    return qc


def Ox_qiskit(n):
    number_of_ancilla, ux = Ux(n, False, style='qiskit')
    _, ux_transpose = Ux(n, True, style='qiskit')

    rx = QuantumRegister(n, name='η')
    ra = QuantumRegister(number_of_ancilla, name='a')
    qc = QuantumCircuit(rx, ra)

    qc.append(ux, ra)

    for i in range(n):
        state = bin(i)[2:].zfill(number_of_ancilla)
        for j in range(number_of_ancilla):
            qc.cz(ra[j], rx[i], state[j])

    qc.append(ux_transpose, ra)

    return qc.decompose()
