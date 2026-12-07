# config.py
import pennylane as qml

# Optional embedding templates (discrete qubits only)
EMBEDDINGS = {
    "AmplitudeEmbedding": {
        "func": qml.AmplitudeEmbedding,
        "params": {"normalize": True},
        "input_shape": lambda n_qubits: 2 ** n_qubits,
    },
    "AngleEmbedding": {
        "func": qml.AngleEmbedding,
        "params": {"rotation": "Y"},
        "input_shape": lambda n_qubits: n_qubits,
    },
    "BasisEmbedding": {
        "func": qml.BasisEmbedding,
        "params": {},
        "input_shape": lambda n_qubits: n_qubits,
    },
    "IQPEmbedding": {
        "func": qml.IQPEmbedding,
        "params": {"n_repeats": 1},
        "input_shape": lambda n_qubits: n_qubits,
    },
    "QAOAEmbedding": {
        "func": qml.QAOAEmbedding,
        "params": {"local_field": "X"},
        "input_shape": lambda n_qubits: n_qubits,
    }
}

# Optional layer templates (discrete qubits only)
LAYERS = {
    "StronglyEntanglingLayers": {
        "func": qml.StronglyEntanglingLayers,
        "params": {},
        "weight_shape": lambda n_qubits, n_layers: (n_layers, n_qubits, 3),
    },
    "BasicEntanglerLayers": {
        "func": qml.BasicEntanglerLayers,
        "params": {},
        "weight_shape": lambda n_qubits, n_layers: (n_layers, n_qubits),
    },
    "RandomLayers": {
        "func": qml.RandomLayers,
        "params": {"ratio_imprim": 0.3},
        "weight_shape": lambda n_qubits, n_layers: (n_layers, n_qubits * 2),
    },
    "SimplifiedTwoDesign": {
        "func": qml.SimplifiedTwoDesign,
        "params": {},
        "weight_shape": lambda n_qubits, n_layers: [
            (n_qubits,),
            (n_layers, n_qubits - 1, 2)
        ],
    }
}