# generate_params.py
from pennylane import numpy as np
import argparse
from config import EMBEDDINGS, LAYERS


def generate_parameters(n_qubits, embedding_type, layer_types, n_layers=1, repeat_times=1):
    """Dynamically generate weights (embedding and layer weights); supports discrete qubit operations only."""
    # Generate multiple sets of layer weights
    all_layer_weights = []
    for _ in range(repeat_times):
        layer_weights = []
        for layer in layer_types:
            layer_conf = LAYERS[layer]
            shapes = layer_conf["weight_shape"](n_qubits, n_layers)
            if layer == "SimplifiedTwoDesign":
                init_shape = shapes[0]
                entang_shape = shapes[1]
                init_weights = np.random.rand(*init_shape)
                entang_weights = np.random.rand(*entang_shape)
                layer_weights.append([init_weights, entang_weights])
            else:
                layer_weights.append(np.random.rand(*shapes))
        all_layer_weights.append(layer_weights)

    # For QAOAEmbedding, generate correctly shaped multiple embedding weights
    embed_weights = []
    if embedding_type == "QAOAEmbedding":
        weight_shape = (n_layers, n_qubits * 2)
        embed_weights = [np.random.rand(*weight_shape) for _ in range(repeat_times)]

    return embed_weights, all_layer_weights