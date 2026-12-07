from qiskit import QuantumCircuit, QuantumRegister, transpile
from qiskit.circuit.library import MCXGate


def build_reflection_circuit():
	"""Construct the reflection circuit with a 7-controlled X on qr_qbitze[0]."""
	qr_qbitze = QuantumRegister(1, 'qbitze')
	qr_Indx = QuantumRegister(7, 'Indx')
	qc = QuantumCircuit(qr_qbitze, qr_Indx)

	# 7-controlled X, controls in state |0000000>
	gate_TempXX = MCXGate(num_ctrl_qubits=7, ctrl_state='0000000')
	controls = [q for q in qr_Indx]
	target = [qr_qbitze[0]]

	qc.append(gate_TempXX, controls + target)
	qc.x(qr_qbitze[0])
	qc.z(qr_qbitze[0])
	qc.x(qr_qbitze[0])
	qc.append(gate_TempXX, controls + target)

	return qc


if __name__ == "__main__":
	qc = build_reflection_circuit()
	print("Original circuit:")
	print(qc.draw(output='text'))

	# Decompose/transpile to a basis compatible with downstream tooling
	decomp = transpile(qc, basis_gates=['rz', 'rx', 'ry', 'cz'], optimization_level=3)
	print("\nDecomposed circuit (basis rz, rx, ry, cz):")
	# print(decomp.draw(output='text'))

	# Metrics: two-qubit gates, total gates, and depth
	name_counts = decomp.count_ops()
	# Count two-qubit gates by common names; extend if needed
	two_qubit_names = {'cz', 'cx', 'cp', 'swap'}
	two_qubit_count = int(sum(name_counts.get(n, 0) for n in two_qubit_names))
	total_gates = int(sum(name_counts.values()))
	depth = decomp.depth()
	print(f"\nMetrics: 2q_gates={two_qubit_count}, total_gates={total_gates}, depth={depth}")

# reflectionOP = QuantumCircuit(qr_qbitze, qr_Indx, qr_inFS, qr_yP, qr_ME, qr_valid)

# gate_TempXX = XGate().control(num_ctrl_qubits = 7, ctrl_state ='0000000')

# list_qb_Reflect = []

# for qb in qr_Indx:
#     list_qb_Reflect.append(qb)

# #for qb in qr_inFS:
# #    list_qb_Reflect.append(qb)
    
# for qb in qr_yP:
#     list_qb_Reflect.append(qb)

# for qb in qr_ME:
#     list_qb_Reflect.append(qb)
    
# for qb in qr_valid:
#     list_qb_Reflect.append(qb)   

# for qb in qr_qbitze:
#     list_qb_Reflect.append(qb)

# reflectionOP.append(gate_TempXX, list_qb_Reflect)

# reflectionOP.x(qr_qbitze[0])
# reflectionOP.z(qr_qbitze[0])
# reflectionOP.x(qr_qbitze[0])
    
# reflectionOP.append(gate_TempXX, list_qb_Reflect)

# reflectionOP.draw()