from testAlgorithm.src.fundamental_gates_functions import dagger
from testAlgorithm.src.fundamental_digital_functions import binary_form_of_integer
from testAlgorithm.src.transfer_sequence import GateSequence
from testAlgorithm.block.QSP_matrix_function_block_encoding import QSP_block_encoding
from qiskit import QuantumCircuit, QuantumRegister
from qiskit.circuit.library import ZGate, XGate
import numpy as np


def Heat_Equation_Hamiltonian_periodic(nx, na, left_x, right_x, R, style=None):
    Na = 2 ** na
    delta_x = (right_x - left_x) / 2 ** nx
    s_1 = shift_operator(nx, 1, style=style)
    s_minus = shift_operator(nx, -1, style=style)
    auxiliary_for_p2_qubits, auxiliary_for_p2, auxiliary_for_p2_constant = lcu_auxiliary([-1, 2, -1], False,
                                                                                         style=style)
    _, auxiliary_for_p2_transpose, _ = lcu_auxiliary([-1, 2, -1], True, style=style)

    if style == 'qiskit':
        p2 = QuantumCircuit(auxiliary_for_p2_qubits + nx, name='p2')
        auxiliary_for_p2.name = 'auxiliary_for_p2'
        auxiliary_for_p2_transpose.name = 'auxiliary_for_p2_transpose'
        s_1.name = 's_1'
        s_minus.name = 's_-1'
        p2.append(auxiliary_for_p2, list(range(auxiliary_for_p2_qubits)))
        p2.append(s_1.control(auxiliary_for_p2_qubits, '00'), qargs=range(auxiliary_for_p2_qubits + nx))
        p2.append(s_minus.control(auxiliary_for_p2_qubits, '01'), qargs=range(auxiliary_for_p2_qubits + nx))
        p2.append(auxiliary_for_p2_transpose, list(range(auxiliary_for_p2_qubits)))
    else:
        p2 = GateSequence()
        p2.append(auxiliary_for_p2, range(auxiliary_for_p2_qubits))
        p2.append(s_1, range(auxiliary_for_p2_qubits, auxiliary_for_p2_qubits + nx),
                  control=range(auxiliary_for_p2_qubits), control_sequence='00')
        p2.append(s_minus, range(auxiliary_for_p2_qubits, auxiliary_for_p2_qubits + nx),
                  control=range(auxiliary_for_p2_qubits), control_sequence='10')
        p2.append(auxiliary_for_p2_transpose, range(auxiliary_for_p2_qubits))

    p2_factor = auxiliary_for_p2_constant / delta_x ** 2

    o_eta_total_number_of_qubits, o_eta_ancilla, o_eta = Ox_general(na, -Na / 2 / R, (Na / 2 - 1) / R, style=style)
    if style == 'qiskit':
        o_eta.compose(XGate(), qubits=[o_eta_ancilla], front=True, inplace=True)
        o_eta.x(o_eta_ancilla)
    else:
        o_eta.prepend({'name': 'x', 'target': [o_eta_ancilla]})
        o_eta.x(o_eta_ancilla)

    if style == 'qiskit':
        H = QuantumCircuit(auxiliary_for_p2_qubits + o_eta_ancilla + nx + na, name='1D_Heat_Periodic_Hamiltonian')
    else:
        H = GateSequence()
    H.append(p2, list(range(auxiliary_for_p2_qubits)) + list(
        range(auxiliary_for_p2_qubits + o_eta_ancilla, auxiliary_for_p2_qubits + o_eta_ancilla + nx)))
    H.append(o_eta, list(range(auxiliary_for_p2_qubits, auxiliary_for_p2_qubits + o_eta_ancilla)) + list(
        range(auxiliary_for_p2_qubits + o_eta_ancilla + nx,
              auxiliary_for_p2_qubits + o_eta_ancilla + nx + na)))
    H_factor = p2_factor * Na / 2 / R
    H_ancilla = auxiliary_for_p2_qubits + o_eta_ancilla
    H_qubit_number = auxiliary_for_p2_qubits + o_eta_ancilla + nx + na

    return H, H_factor, H_ancilla, H_qubit_number


def Black_Scholes_Hamiltonian(n_s, n_p, R, r, sigma, S_max):
    N_s = 2 ** n_s
    dS = S_max / N_s

    # Shift operator
    s_1 = shift_operator(n_s, 1).data()
    s_minus = shift_operator(n_s, -1).data()

    # Create the block-encoding of the first order derivative \partial/\partial S
    s_1_modified = [{'name': 'zoom_in', 'block_gate_sequence': s_1, 'target': list(range(1, n_s + 1))}]
    s_1_modified += [{'name': 'H', 'target': [0]}]
    s_1_modified += [{'name': 'X', 'target': [n_s], 'control_sequence': [0] * n_s, 'control': list(range(n_s))}]
    s_1_modified += [{'name': 'Z', 'target': [n_s], 'control_sequence': [0] * n_s, 'control': list(range(n_s))}]
    s_1_modified += [{'name': 'X', 'target': [n_s], 'control_sequence': [0] * n_s, 'control': list(range(n_s))}]
    s_1_modified += [
        {'name': 'Z', 'target': [n_s], 'control_sequence': [0] + [1] * (n_s - 1), 'control': list(range(n_s))}]
    s_1_modified += [{'name': 'H', 'target': [0]}]

    s_minus_modified = [{'name': 'zoom_in', 'block_gate_sequence': s_minus, 'target': list(range(1, n_s + 1))}]
    s_minus_modified += [{'name': 'H', 'target': [0]}]
    s_minus_modified += [
        {'name': 'Z', 'target': [n_s], 'control_sequence': [0] + [1] * (n_s - 1), 'control': list(range(n_s))}]
    s_minus_modified += [{'name': 'H', 'target': [0]}]

    p = [{'name': 'H', 'target': [0]}]
    p += [{'name': 'Z', 'target': [0]}]
    p += [{'name': 'zoom_in', 'block_gate_sequence': s_1_modified, 'target': list(range(1, n_s + 2)),
           'control_sequence': [1], 'control': [0]}]
    p += [{'name': 'zoom_in', 'block_gate_sequence': s_minus_modified, 'target': list(range(1, n_s + 2)),
           'control_sequence': [0], 'control': [0]}]
    p += [{'name': 'H', 'target': [0]}]

    p_ancilla = 2
    p_factor = 1 / dS
    p_qubit_number = n_s + 2

    # Create the block-encoding of the second order derivative \partial^2/\partial S^2
    auxiliary_for_s_1_modified2_qubits, auxiliary_for_s_1_modified2, auxiliary_for_s_1_modified2_constant = lcu_auxiliary(
        [1, 2, -1], False)
    auxiliary_for_s_1_modified2 = auxiliary_for_s_1_modified2.data()
    _, auxiliary_for_s_1_modified2_transpose, _ = lcu_auxiliary([1, 2, -1], True)
    auxiliary_for_s_1_modified2_transpose = auxiliary_for_s_1_modified2_transpose.data()

    s_1_modified2 = [{'name': 'zoom_in', 'block_gate_sequence': s_1, 'target': list(range(2, n_s + 2))}]
    s_1_modified2 += [{'name': 'zoom_in', 'block_gate_sequence': auxiliary_for_s_1_modified2, 'target': [0, 1]}]
    s_1_modified2 += [
        {'name': 'X', 'target': [n_s + 1], 'control_sequence': [0] * (n_s + 1), 'control': list(range(n_s + 1))}]
    s_1_modified2 += [
        {'name': 'Z', 'target': [n_s + 1], 'control_sequence': [0] * (n_s + 1), 'control': list(range(n_s + 1))}]
    s_1_modified2 += [
        {'name': 'X', 'target': [n_s + 1], 'control_sequence': [0] * (n_s + 1), 'control': list(range(n_s + 1))}]
    s_1_modified2 += [{'name': 'Z', 'target': [n_s + 1], 'control_sequence': [1] + [0] + [1] * (n_s - 1),
                       'control': list(range(n_s + 1))}]
    s_1_modified2 += [
        {'name': 'zoom_in', 'block_gate_sequence': auxiliary_for_s_1_modified2_transpose, 'target': [0, 1]}]

    auxiliary_for_p2_qubits, auxiliary_for_p2, auxiliary_for_p2_modified2_constant = lcu_auxiliary([2, -2, 1], False)
    auxiliary_for_p2 = auxiliary_for_p2.data()
    _, auxiliary_for_p2_transpose, _ = lcu_auxiliary([2, -2, 1], True)
    auxiliary_for_p2_transpose = auxiliary_for_p2_transpose.data()

    p2 = [{'name': 'zoom_in', 'block_gate_sequence': auxiliary_for_p2, 'target': [0, 1]}]
    p2 += [{'name': 'zoom_in', 'block_gate_sequence': s_1_modified2, 'target': list(range(2, n_s + 4)),
            'control_sequence': [0, 0], 'control': [0, 1]}]
    p2 += [{'name': 'zoom_in', 'block_gate_sequence': s_minus_modified, 'target': list(range(3, n_s + 4)),
            'control_sequence': [1, 0], 'control': [0, 1]}]
    p2 += [{'name': 'zoom_in', 'block_gate_sequence': auxiliary_for_p2_transpose, 'target': [0, 1]}]

    p2_ancilla = 4
    p2_factor = 5 / dS ** 2
    p2_qubit_number = n_s + 4

    # Block-encoding of the position operator for variable S
    _, position_operator_ancilla, position_operator = Ox_general(n_s, dS, S_max)
    position_operator = position_operator.data()

    # S\partial V/\partial S term
    s_times_p = [{'name': 'zoom_in', 'block_gate_sequence': p, 'target': list(range(p_ancilla)) + list(
        range(p_ancilla + position_operator_ancilla, p_ancilla + position_operator_ancilla + n_s))}]
    s_times_p += [{'name': 'zoom_in', 'block_gate_sequence': position_operator,
                   'target': list(range(p_ancilla, p_ancilla + position_operator_ancilla + n_s))}]
    s_times_p_ancilla = p_ancilla + position_operator_ancilla
    s_times_p_factor = S_max / dS

    # S^2\partial^2 V/\partial S^2 term
    coef_poly = [0, 0, 0.99]  # 0.99 x^2
    parity = 0
    opts = {
        'maxiter': 200,
        'criteria': 1e-13,
        'useReal': True,
        'targetPre': True,
        'method': 'Newton'  # Fixed Point Iteration method
    }

    position_operator_square = QSP_block_encoding(False, coef_poly, parity, opts, position_operator, n_s,
                                                  position_operator_ancilla)
    position_operator_square_ancilla = position_operator_ancilla + 1
    position_operator_square_factor = S_max ** 2 / 0.99
    s_square_times_p2 = [{'name': 'zoom_in', 'block_gate_sequence': p2, 'target': list(range(p2_ancilla)) + list(
        range(p2_ancilla + position_operator_square_ancilla, p2_ancilla + position_operator_square_ancilla + n_s))}]
    s_square_times_p2 += [{'name': 'zoom_in', 'block_gate_sequence': position_operator_square,
                           'target': list(range(p2_ancilla, p2_ancilla + position_operator_square_ancilla + n_s))}]
    s_square_times_p2_ancilla = p2_ancilla + position_operator_square_ancilla
    s_square_times_p2_factor = S_max ** 2 / 0.99 * 5 / dS ** 2

    # Block-encoding of the ODE system matrix
    theta1 = 2 * np.arccos(np.sqrt((sigma ** 2 / 2 * s_square_times_p2_factor) / (
            sigma ** 2 / 2 * s_square_times_p2_factor + r * s_times_p_factor)))
    A_auxiliary = [{'name': 'ry', 'parameter': theta1, 'target': [0]}]
    A_auxiliary += [{'name': 'zoom_in', 'block_gate_sequence': s_square_times_p2,
                     'target': list(range(1, 1 + s_square_times_p2_ancilla + n_s)), 'control_sequence': [0],
                     'control': [0]}]
    A_auxiliary += [{'name': 'zoom_in', 'block_gate_sequence': s_times_p,
                     'target': list(range(4, 1 + s_square_times_p2_ancilla + n_s)), 'control_sequence': [1],
                     'control': [0]}]
    A_auxiliary += [{'name': 'ry', 'parameter': -theta1, 'target': [0]}]
    A_auxiliary_ancilla = 1 + s_square_times_p2_ancilla
    A_auxiliary_factor = sigma ** 2 / 2 * s_square_times_p2_factor + r * s_times_p_factor

    theta2 = 2 * np.arccos(np.sqrt(A_auxiliary_factor / (A_auxiliary_factor + r)))
    A = [{'name': 'ry', 'parameter': theta2, 'target': [0]}]
    A += [
        {'name': 'zoom_in', 'block_gate_sequence': A_auxiliary, 'target': list(range(1, 1 + A_auxiliary_ancilla + n_s)),
         'control_sequence': [0], 'control': [0]}]
    A += [{'name': 'ry', 'parameter': theta2, 'target': [0]}]
    A_ancilla = 1 + A_auxiliary_ancilla
    A_factor = A_auxiliary_factor + r

    def control_ua_phi(ua, number_of_ancilla_ua, number_of_register_ua, factor_ua, phi):
        """
        This function create a block-encoding of the matrix [A & 0 // 0 & e^{i \phi}I]
        """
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
                                                                                                                 n_s,
                                                                                                                 A_factor,
                                                                                                                 0)
    control_ua_dagger_block_encoding_pi, _, _, _ = control_ua_phi(dagger(A), A_ancilla, n_s, A_factor, np.pi)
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

    # Block-encoding of H1
    S1_factor = A_plus_A_dagger_over_2_factor + 1 / 2
    S1_ancilla = A_plus_A_dagger_over_2_ancilla + 1
    S1_qubit_number = A_plus_A_dagger_over_2_qubit_number + 1
    theta = 2 * np.arccos(np.sqrt(A_plus_A_dagger_over_2_factor) / np.sqrt(S1_factor))
    S1 = [{'name': 'ry', 'parameter': theta, 'target': [0]}]
    S1 += [{'name': 'zoom_in', 'block_gate_sequence': A_plus_A_dagger_over_2, 'target': list(range(1, S1_qubit_number)),
            'control': [0], 'control_sequence': [0]}]
    S1 += [{'name': 'x', 'target': [2 + A_ancilla], 'control': [0], 'control_sequence': [1]}]
    S1 += [{'name': 'ry', 'parameter': -theta, 'target': [0]}]

    # Block-encoding of H2
    control_ua_dagger_block_encoding_0, _, _, _ = control_ua_phi(dagger(A), A_ancilla, n_s, A_factor, 0)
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

    ## Add Schr\"{o}dingersation variable p dimension
    N_p = 2 ** n_p

    o_eta_total_number_of_qubits, o_eta_ancilla, o_eta = Ox_general(n_p, -N_p / 2 / R, (N_p / 2 - 1) / R)
    o_eta = o_eta.data()

    o_eta.append({'name': 'x', 'target': [o_eta_ancilla]})
    o_eta.insert(0, {'name': 'x', 'target': [o_eta_ancilla]})

    H_factor = S1_factor * (1 + N_p / 2 / R)
    H_ancilla = 1 + S1_ancilla + o_eta_ancilla
    H_qubit_number = 1 + S1_qubit_number + o_eta_total_number_of_qubits
    theta = 2 * np.arccos(np.sqrt(S1_factor * N_p / 2 / R) / np.sqrt(H_factor))
    H = [{'name': 'ry', 'parameter': theta, 'target': [0]}]
    H += [{'name': 'zoom_in', 'block_gate_sequence': S1, 'target': list(range(1, 1 + S1_ancilla)) + list(
        range(1 + S1_ancilla + o_eta_ancilla, 1 + S1_qubit_number + o_eta_ancilla)), 'control': [0],
           'control_sequence': [0]}]
    H += [{'name': 'zoom_in', 'block_gate_sequence': o_eta,
           'target': list(range(1 + S1_ancilla, 1 + S1_ancilla + o_eta_ancilla)) + list(
               range(1 + S1_qubit_number + o_eta_ancilla, 1 + S1_qubit_number + o_eta_ancilla + n_p)), 'control': [0],
           'control_sequence': [0]}]
    H += [{'name': 'zoom_in', 'block_gate_sequence': S2, 'target': list(range(1, 1 + S1_ancilla)) + list(
        range(1 + S1_ancilla + o_eta_ancilla, 1 + S1_qubit_number + o_eta_ancilla)), 'control': [0],
           'control_sequence': [1]}]
    H += [{'name': 'ry', 'parameter': -theta, 'target': [0]}]

    return H, H_factor, H_ancilla, H_qubit_number


def shift_operator(n, j, style=None):
    if style == 'qiskit':
        qc = QuantumCircuit(n, name='Shift_Operator' + str(j))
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

    return number_of_qubits, qc, normalization_constant ** 2


def Ox(n, style=None):
    # gate_sequence = []

    number_of_ancilla, ux = Ux(n, False, style=style)
    _, ux_transpose = Ux(n, True, style=style)
    total_number_of_qubits = number_of_ancilla + n

    if style == 'qiskit':
        qc = QuantumCircuit(total_number_of_qubits, name='Ox')
    else:
        qc = GateSequence()

    if style == 'qiskit':
        ux.name = 'ux'
        ux_transpose.name = 'ux_transpose'
        qc.append(ux, qargs=list(range(number_of_ancilla)))
        for i in range(n):
            mcz = ZGate().control(number_of_ancilla, ctrl_state=binary_form_of_integer(i, number_of_ancilla))
            qc.append(mcz, list(range(number_of_ancilla)) + [total_number_of_qubits - 1 - i])
        qc.append(ux_transpose, qargs=list(range(number_of_ancilla)))
    else:
        qc.append(ux, list(range(number_of_ancilla)))
        for i in range(n):
            qc.mcz(control=list(range(number_of_ancilla)), target=[total_number_of_qubits - 1 - i],
                   ctrl_state=binary_form_of_integer(i, number_of_ancilla))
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
        qc = QuantumCircuit(total_number_of_qubits, name='Ox')
    else:
        qc = GateSequence()

    if style == 'qiskit':
        ux.name = 'ux'
        ux_transpose.name = 'ux_transpose'
        qc.append(ux, qargs=list(range(number_of_ancilla)))
        for i in range(n):
            mcz = ZGate().control(number_of_ancilla, ctrl_state=binary_form_of_integer(i, number_of_ancilla))
            qc.append(mcz, list(range(number_of_ancilla)) + [total_number_of_qubits - 1 - i])
        qc.append(ux_transpose, qargs=list(range(number_of_ancilla)))
    else:
        qc.append(ux, list(range(number_of_ancilla)))
        for i in range(n):
            qc.mcz(control=list(range(number_of_ancilla)), target=[total_number_of_qubits - 1 - i],
                   ctrl_state=binary_form_of_integer(i, number_of_ancilla))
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
        state_vector[i] = 1j * 2 ** (i / 2) / np.sqrt(2 ** n - 1)

    if transpose:
        qc = state_preparation(state_vector.conj(), style=style).inverse()
    else:
        qc = state_preparation(state_vector, style=style)

    if style is None:
        qc = qc.reverse(number_of_qubits)
    return number_of_qubits, qc


def Ux_general(n, a, b, transpose, style=None):
    """
    Auxiliary unitary for Ox whose domain is [a,b], b > a >= 0
    :param n:
    :param transpose:
    :return:
    """
    if b <= a:
        raise ValueError("b must be strictly greater than a!")
    factor = max(abs(a), abs(b))
    alpha = (a + b) / (2 * factor)
    beta = (b - a) / (2 * factor)

    number_of_qubits = int(np.ceil(np.log2(n + 1)))

    state_vector = np.zeros(2 ** number_of_qubits, dtype=np.complex128)
    for i in range(n):
        state_vector[i] = 1j * 2 ** (i / 2) / np.sqrt(2 ** n - 1) * beta ** 0.5
    state_vector[n] = alpha ** 0.5

    if transpose:
        qc = state_preparation(state_vector.conj(), style=style).inverse()
    else:
        qc = state_preparation(state_vector, style=style)

    if style is None:
        qc = qc.reverse(number_of_qubits)

    return number_of_qubits, qc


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
        qc = GateSequence()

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

        if abs(p2 - p1) > eps:
            qc.p(p2 - p1, 0)

        return qc

    v1, v2 = v[:2 ** (nx - 1)], v[2 ** (nx - 1):]
    norm1, norm2 = np.linalg.norm(v1), np.linalg.norm(v2)
    theta = np.arccos(norm1)
    qc.ry(2 * theta, nx - 1)
    if abs(norm1) > eps:
        qc.append(state_preparation(v1 / norm1, style=style).control(ctrl_state='0'), [nx - 1] + list(range(nx - 1)))
    if abs(norm2) > eps:
        qc.append(state_preparation(v2 / norm2, style=style).control(ctrl_state='1'), [nx - 1] + list(range(nx - 1)))

    if style == 'qiskit':
        qc = qc.decompose(gates_to_decompose=['state', 'c_state', 'cstate', 'cstate_o0'], reps=3)
        # qc = qc.reverse_bits()  # Because the qubit order in Qiskit's quantum circuits is the exact opposite of ours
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
