from testAlgorithm.src.fundamental_gates_functions import dagger
from testAlgorithm.src.qasm_exporter import gate_sequence_to_openqasm3
from testAlgorithm.src.qasm_importer import openqasm3_to_gate_sequence

class GateSequence:
    def __init__(self, initial_data=None):
        if initial_data is not None and not isinstance(initial_data, list):
            raise TypeError("initial_data must be a list or None")
            
        self._data = []
        self.qubits = set()
        
        if initial_data:
            self._data = initial_data
            for gate in initial_data:
                self.qubits.update(gate['target'])
                self.qubits.update(gate['control'])

    def update(self, name, target, control_sequence=[], control=[], parameter=None, block_gate_sequence=None):
        if isinstance(target, int):
            target = [target]
        if isinstance(target, range):
            target = list(target)
        if isinstance(control, int):
            control = [control]
        if isinstance(control, range):
            control = list(control)
        if isinstance(control_sequence, int):
            control_sequence = [control_sequence]
        if (control) and (not control_sequence):
            control_sequence = [1] * len(control)
        if isinstance(control_sequence, str):
            control_sequence = [int(x) for x in control_sequence]
        if len(control_sequence) != len(control):
            raise ValueError("control_sequence length must be equal to control length!")

        new_gate = {"name": name, "control_sequence": control_sequence, "control": control, "target": target}
        if parameter is not None:
            new_gate["parameter"] = parameter
        if block_gate_sequence is not None:
            new_gate["block_gate_sequence"] = block_gate_sequence
        self.add(new_gate)

    def multiTargetUpdate(self, name, target, control_sequence=[], control=[], parameter=None):
        if isinstance(target, int):
            target = [target]
        for tar in target:
            self.update(name, tar, control_sequence, control, parameter)

    def add(self, item):
        if not isinstance(item, dict):
            raise TypeError("item must be a dict")
        self._data.append(item)
        self.qubits.update(item.get('target', []))
        self.qubits.update(item.get('control', []))

    def prepend(self, item: dict):
        if not isinstance(item, dict):
            raise TypeError("item must be a dict")
        self._data.insert(0, item)
        self.qubits.update(item.get('target', []))
        self.qubits.update(item.get('control', []))

    def append(self, block_gate_sequence, target, control=[], control_sequence=[]):
        if isinstance(block_gate_sequence, GateSequence):
            if len(target) < len(block_gate_sequence.qubits):
                raise ValueError("target length must be equal to block_gate_sequence qubits length")
            block_gate_sequence = block_gate_sequence.data()
        self.update("zoom_in", target, control_sequence, control, block_gate_sequence=block_gate_sequence)

    def repeat(self, cnt):
        new = GateSequence()
        new.qubits = self.qubits
        for i in range(cnt):
            new._data += self._data
        return new
    
    def reverse(self, n):
        new = GateSequence()
        new.qubits = set(range(n-1, -1, -1))
        new.append(self._data, range(n-1, -1, -1))
        return new

    def x(self, target):
        self.multiTargetUpdate("x", target)

    def y(self, target):
        self.multiTargetUpdate("y", target)
    
    def z(self, target):
        self.multiTargetUpdate("z", target)
    
    def h(self, target):
        self.multiTargetUpdate("h", target)
    
    def s(self, target):
        self.multiTargetUpdate("s", target)

    def sw(self, target):
        self.multiTargetUpdate("swap", target)

    def p(self, parameter, target):
        self.multiTargetUpdate("phase_gate", target, parameter=parameter)

    def gp(self, parameter, target):
        self.multiTargetUpdate("global_phase", target, parameter=parameter)

    def t(self, target):
        self.multiTargetUpdate("t", target)

    def rx(self, parameter, target):
        self.multiTargetUpdate("rx", target, parameter=parameter)
    
    def ry(self, parameter, target):
        self.multiTargetUpdate("ry", target, parameter=parameter)

    def rz(self, parameter, target):
        self.multiTargetUpdate("rz", target, parameter=parameter)

    def ch(self, control, target, state=''):
        self.multiTargetUpdate("h", target, control_sequence=state, control=control)

    def cs(self, control, target, state=''):
        self.multiTargetUpdate("s", target, control_sequence=state, control=control)

    def cx(self, control, target, ctrl_state=''):
        self.multiTargetUpdate("x", target, control_sequence=ctrl_state, control=control)

    def cy(self, control, target, ctrl_state=''):
        self.multiTargetUpdate("y", target, control_sequence=ctrl_state, control=control)

    def cz(self, control, target, ctrl_state=''):
        self.multiTargetUpdate("z", target, control_sequence=ctrl_state, control=control)
        
    def mch(self, control, target, ctrl_state=''):
        self.multiTargetUpdate("h", target, control_sequence=ctrl_state, control=control)

    def mcx(self, control, target, ctrl_state=''):
        self.multiTargetUpdate("x", target, control_sequence=ctrl_state, control=control)

    def mcy(self, control, target, ctrl_state=''):
        self.multiTargetUpdate("y", target, control_sequence=ctrl_state, control=control)

    def mcz(self, control, target, ctrl_state=''):
        self.multiTargetUpdate("z", target, control_sequence=ctrl_state, control=control)

    def mcrx(self, parameter, control, target, state=''):
        self.update("rx", target, control_sequence=state, control=control, parameter=parameter)

    def mcry(self, parameter, control, target, state=''):
        self.update("ry", target, control_sequence=state, control=control, parameter=parameter)

    def mcrz(self, parameter, control, target, state=''):
        self.update("rz", target, control_sequence=state, control=control, parameter=parameter)

    def mcp(self, parameter, control, target, state=''):
        self.update("phase_gate", target, control_sequence=state, control=control, parameter=parameter)

    def control(self, num_ctrl_qubits=1, ctrl_state=''):
        new = GateSequence()
        n = len(self.qubits)
        new.qubits = set(range(n+num_ctrl_qubits))
        new.append(self._data, target=range(num_ctrl_qubits, n+num_ctrl_qubits), control=range(num_ctrl_qubits), control_sequence=ctrl_state)
        return new

    def dagger(self):
        new = GateSequence()
        new.qubits = self.qubits
        new._data = dagger(self._data)
        return new

    def inverse(self):
        new = GateSequence()
        new.qubits = self.qubits
        new._data = dagger(self._data)
        return new

    def data(self):
        return self._data

    def to_openqasm(self):
        qasm = gate_sequence_to_openqasm3(self._data)
        return qasm

    def from_openqasm(self, qasm):
        self._data = openqasm3_to_gate_sequence(qasm)
    