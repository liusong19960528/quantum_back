from qiskit import QuantumCircuit, transpile

from qiskit import QuantumRegister
import math
from qiskit.circuit.library import XGate

from qiskit.circuit.library.standard_gates import SGate, TGate

num_spBasis = 3

i_index_bits = 4


qr_qbitze = QuantumRegister(1, name = 'qbitiztn')

qr_Indx = QuantumRegister(i_index_bits, name = 'id')

qr_inFS = QuantumRegister(num_spBasis, name = 'sys')

qr_yP = QuantumRegister(1, name = 'e_P')

#qr_yQ = QuantumRegister(1, name = 'e_Q')

qr_ME = QuantumRegister(1, name = 'me')

qr_valid = QuantumRegister(1, name = 'act')

###############Function definition#################
def binaryStringConverter(val, num_bits):
    binary_str = bin(val)[2:].zfill(num_bits)
    #The [::-1] slice notation is used to reverse the string by stepping backward with a step value of -1. 
    #This reverses the order of the characters in the string.
    #binary_str = binary_str[::-1]
    return binary_str

def toff00(circuit, ctrl_bit1, ctrl_bit2, targ_bit):
    gate_Temp = XGate().control(num_ctrl_qubits = 2, ctrl_state ='00')
    circuit.append(gate_Temp, [ctrl_bit1, ctrl_bit2, targ_bit])
    return

def toff11(circuit, ctrl_bit1, ctrl_bit2, targ_bit):
    gate_Temp = XGate().control(num_ctrl_qubits = 2, ctrl_state ='11')
    circuit.append(gate_Temp, [ctrl_bit1, ctrl_bit2, targ_bit])
    return

def gate_OneBodyMassTerm_constrForward(i_val, indx_p, matElem):
    
    circMassTerm = QuantumCircuit(qr_inFS, qr_yP, qr_ME, qr_valid)
    
    circMassTerm.cx(qr_inFS[indx_p], qr_yP[0])
    
    #circMassTerm.x(qr_yQ[0])
    
    ## Here, only consider cases that the matrix elements are real
    ## if the matrix element is negative, we need to assign a negative sign to the quantum state
    if matElem < 0:
        circMassTerm.x(qr_ME[0])
        circMassTerm.z(qr_ME[0])
        circMassTerm.x(qr_ME[0])
    ## here we only consider the case with negative element. 
    ## However, there are also cases where the matrix element is complex. 
    ## In such cases, we need an additional phase gate to implement Exp[i \theta] to incorporate complex phases.
    ## This can be generalized later...

    absME_val = abs(matElem)
    theta_MEval = math.acos(absME_val)

    circMassTerm.ry(-2*theta_MEval, qr_ME[0])
    
    ## Report that this is indeed an operation
    circMassTerm.x(qr_valid[0])
    
    circ_temp = circMassTerm.to_gate()
    
    # We need to compute the binary string of the index "i"
    # note that "i_index_bits" is a global variable here.
    binary_str_indexI = bin(i_val)[2:].zfill(i_index_bits)
    
    gateCtrl_temp = circ_temp.control(num_ctrl_qubits = i_index_bits, ctrl_state = binary_str_indexI[::1])
    
    return gateCtrl_temp #circ_temp

def gate_OneBodyInteractionTerm_constrForward(i_val, indx_q, indx_p, matElem):
    ## a^+(q)a(p)
    #one-body transition term

    circTransTerm = QuantumCircuit(qr_inFS, qr_yP, qr_ME, qr_valid)

    ### 1. We first check the occupations by a toffoli gate controlled by 01 or 10
    ###     where 0 should correspond to the q-basis.
    ###     Here, index_q denotes the orbit where the creation operator acts on 

    circTransTerm.x(qr_inFS[indx_q])

    toff11(circTransTerm, qr_inFS[indx_p], qr_inFS[indx_q], qr_yP)

    circTransTerm.x(qr_inFS[indx_q])

    ### 2. Flip the qubit states. 
    ###    The states |0> and |1> correspond to vacant and occupied.

    circTransTerm.x(qr_inFS[indx_p])

    circTransTerm.x(qr_inFS[indx_q])

    ### 3.We compute the phases due to the anticommutation relation
    ###   i.e., we count the |1> state of all the qubits in the range (p,q), with p<q
    ### We use a set of Z gates for this construction. 
    ### The overall phase will eventually yield a (-1)**Mod(occ,2).
    if abs(indx_q - indx_p) > 1:
        smaller_pq = min(indx_q, indx_p)
        larger_pq = max(indx_q, indx_p)
    
        for jjpq in range(smaller_pq + 1, larger_pq):
            circTransTerm.z(qr_inFS[jjpq])

    ## 4. We encode the matrix elements
    ## Here, only consider cases that the matrix elements are real
    ## if the matrix element is negative, we need to assign a negative sign to the quantum state
    if matElem < 0:
        circTransTerm.x(qr_ME[0])
        circTransTerm.z(qr_ME[0])
        circTransTerm.x(qr_ME[0])
    ## here we only consider the case with negative element. 
    ## However, there are also cases where the matrix element is complex. 
    ## In such cases, we need an additional phase gate to implement Exp[i \theta] to incorporate complex phases.
    ## This can be generalized later...

    absME_val = abs(matElem)
    theta_MEval = math.acos(absME_val)

    circTransTerm.ry(-2*theta_MEval, qr_ME[0])

    ## 5. Report that this is indeed an operation
    circTransTerm.x(qr_valid[0])
    
    circ_temp = circTransTerm.to_gate()
    
    # We need to compute the binary string of the index "i"
    # note that "i_index_bits" is a global variable here.
    binary_str_indexI = bin(i_val)[2:].zfill(i_index_bits)
    
    gateCtrl_temp = circ_temp.control(num_ctrl_qubits = i_index_bits, ctrl_state = binary_str_indexI[::1])
    
    return gateCtrl_temp #circ_temp

list_all_terms = [[0, 0, 0, -0.858836], [1, 0, 1, 0.442693], [2, 0, 2, -0.247958],\
                  [3, 1, 0, 0.442693], [4, 1, 1, -0.0911024], [5, 1, 2, 0.0858634],\
                  [6, 2, 0, -0.247958], [7, 2, 1, 0.0858634], [8, 2, 2, 0.234387]]

list_qb_total = []

for qb in qr_Indx:
    list_qb_total.append(qb)

for qb in qr_inFS:
    list_qb_total.append(qb)

for qb in qr_yP:
    list_qb_total.append(qb)
    
#for qb in qr_yQ:
#    list_qb_total.append(qb)

for qb in qr_ME:
    list_qb_total.append(qb)
    
for qb in qr_valid:
    list_qb_total.append(qb)
qc_circ_forward = QuantumCircuit(qr_qbitze, qr_Indx, qr_inFS, qr_yP, qr_ME, qr_valid)

for ii in range(i_index_bits):
    qc_circ_forward.h(qr_Indx[ii])
    
qc_circ_forward.x(qr_yP[0])
#qc_circ_forward.x(qr_yQ[0])
qc_circ_forward.x(qr_valid[0])

for ii in range(len(list_all_terms)):
    elem_subList = list_all_terms[ii]
    
    if len(elem_subList) == 4:
        [i_val, indx_q, indx_p, matElem] = elem_subList
        
        if indx_q == indx_p:
            
            gateOneBodyMassMonomial = gate_OneBodyMassTerm_constrForward(i_val, indx_p, matElem)
            
            qc_circ_forward.append(gateOneBodyMassMonomial, list_qb_total)
        
        else:
            
            gateOneBodyInteractionMonomial = gate_OneBodyInteractionTerm_constrForward(i_val, indx_q, indx_p, matElem)
            
            qc_circ_forward.append(gateOneBodyInteractionMonomial, list_qb_total)
            
print("Original circuit:")
print(qc_circ_forward.draw(output='text'))

# Decompose/transpile to a basis compatible with downstream tooling
decomp = transpile(qc_circ_forward, basis_gates=['rz', 'rx', 'ry', 'cz'], optimization_level=3)
print("\nDecomposed circuit (basis rz, rx, ry, cz):")
# print(decomp.draw(output='text'))

# Metrics: two-qubit gates, total gates, and depth
name_counts = decomp.count_ops()
two_qubit_names = {'cz', 'cx', 'cp', 'swap'}
two_qubit_count = int(sum(name_counts.get(n, 0) for n in two_qubit_names))
total_gates = int(sum(name_counts.values()))
depth = decomp.depth()
print(f"\nMetrics: 2q_gates={two_qubit_count}, total_gates={total_gates}, depth={depth}")