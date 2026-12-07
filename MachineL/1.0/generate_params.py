# generate_params.py
from pennylane import numpy as np
import argparse
from config import EMBEDDINGS, LAYERS


def generate_parameters(n_qubits, embedding_type, layer_types, n_layers=1, repeat_times=1):
    """动态生成权重（嵌入权重和层权重），仅支持离散量子比特操作"""
    # 生成多组layer权重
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

    # 对于QAOAEmbedding，生成正确形状的多组embedding权重
    embed_weights = []
    if embedding_type == "QAOAEmbedding":
        weight_shape = (n_layers, n_qubits * 2)
        embed_weights = [np.random.rand(*weight_shape) for _ in range(repeat_times)]

    return embed_weights, all_layer_weights