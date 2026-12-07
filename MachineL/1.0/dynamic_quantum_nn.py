import torch
import torch.nn as nn
import torch.optim as optim
import pennylane as qml
from config import EMBEDDINGS, LAYERS
from generate_params import generate_parameters


class QuantumNeuralNetwork(nn.Module):
    def __init__(self, n_qubits, embedding_type, layer_types, n_layers=1, measurement_ops=None, repeat_times=1,
                 shots=None):
        super().__init__()
        self.n_qubits = n_qubits
        self.embedding_type = embedding_type
        self.layer_types = layer_types
        self.n_layers = n_layers
        self.measurement_ops = measurement_ops
        self.repeat_times = repeat_times
        self.shots = shots

        # 检查测量类型是否支持反向传播
        if isinstance(measurement_ops, qml.measurements.SampleMP):
            raise ValueError("qml.sample 不支持反向传播，请使用 qml.expval 或 qml.probs")

        # 检查输入维度
        self.required_input_dim = EMBEDDINGS[embedding_type]["input_shape"](n_qubits)

        # 初始化参数（只获取权重）
        embed_weights, layer_weights = generate_parameters(n_qubits, embedding_type, layer_types, n_layers,
                                                           repeat_times)

        # 注册可训练参数
        self.embed_weights = nn.ParameterList([
            nn.Parameter(torch.tensor(w, requires_grad=True, dtype=torch.float))
            for w in embed_weights
        ]) if embedding_type == "QAOAEmbedding" else nn.ParameterList()

        self.layer_weights = nn.ParameterList()
        for layer_group in layer_weights:
            for w in layer_group:
                if isinstance(w, list):  # SimplifiedTwoDesign
                    for sub_w in w:
                        self.layer_weights.append(
                            nn.Parameter(torch.tensor(sub_w, requires_grad=True, dtype=torch.float))
                        )
                else:
                    self.layer_weights.append(
                        nn.Parameter(torch.tensor(w, requires_grad=True, dtype=torch.float))
                    )

        # 设备参数
        device_kwargs = {
            "wires": n_qubits,
            "shots": shots if isinstance(measurement_ops, qml.measurements.SampleMP) else None
        }
        self.dev = qml.device("lightning.qubit", **device_kwargs)
        self.qnode = qml.QNode(self._circuit, self.dev, interface="torch")

    def _circuit(self, features):
        embed_conf = EMBEDDINGS[self.embedding_type]
        if self.embedding_type == "QAOAEmbedding":
            for w in self.embed_weights:
                embed_conf["func"](features=features, weights=w, wires=range(self.n_qubits), **embed_conf["params"])
        else:
            embed_conf["func"](features=features, wires=range(self.n_qubits), **embed_conf["params"])

        weight_idx = 0
        for i in range(self.repeat_times):
            for layer_type in self.layer_types:
                layer_conf = LAYERS[layer_type]
                if layer_type == "SimplifiedTwoDesign":
                    initial_weights = self.layer_weights[weight_idx]
                    weights = self.layer_weights[weight_idx + 1]
                    layer_conf["func"](initial_layer_weights=initial_weights, weights=weights,
                                       wires=range(self.n_qubits))
                    weight_idx += 2
                else:
                    w = self.layer_weights[weight_idx]
                    layer_conf["func"](weights=w, wires=range(self.n_qubits), **layer_conf["params"])
                    weight_idx += 1

        if self.measurement_ops is None:
            return None

        if isinstance(self.measurement_ops, qml.measurements.ProbabilityMP):
            return qml.probs(wires=self.measurement_ops.wires)

        ops = self.measurement_ops if isinstance(self.measurement_ops, (list, tuple)) else [self.measurement_ops]
        return [qml.expval(op) for op in ops]

    def forward(self, x):
        if x.shape[1] != self.required_input_dim:
            raise ValueError(f"输入维度必须是 {self.required_input_dim}, 但得到 {x.shape[1]}")

        outputs = []
        for i in range(x.shape[0]):
            out = self.qnode(x[i])
            if isinstance(out, (list, tuple)):
                out = torch.stack([o.to(dtype=torch.float64) for o in out])  # 强制转换为 float64
            else:
                out = out.to(dtype=torch.float64)  # 强制转换为 float64
            outputs.append(out)

        output = torch.stack(outputs)
        return output


def train(model, features, targets, optimizer=None, criterion=None, epochs=100, print_every=10):
    """
    训练量子神经网络模型。

    参数:
        model: QuantumNeuralNetwork 实例
        features (torch.Tensor): 输入特征张量，形状为 [batch_size, input_dim]
        targets (torch.Tensor): 目标张量，形状与模型输出一致
        optimizer: 优化器，默认为 Adam
        criterion: 损失函数，默认为 MSELoss
        epochs (int): 训练轮数，默认为 100
        print_every (int): 每多少轮打印一次损失，默认为 10

    返回:
        model: 训练后的模型
        loss_history: 每轮的损失列表
    """
    if optimizer is None:
        optimizer = optim.Adam(model.parameters(), lr=0.01)
    if criterion is None:
        criterion = torch.nn.MSELoss()

    loss_history = []
    model.train()

    for epoch in range(epochs):
        optimizer.zero_grad()  # 清空梯度
        output = model(features)  # 前向传播
        loss = criterion(output, targets)  # 计算损失
        loss.backward()  # 反向传播
        optimizer.step()  # 更新参数

        loss_history.append(loss.item())

        if (epoch + 1) % print_every == 0:
            print(f"轮次 {epoch + 1}/{epochs}, 损失: {loss.item():.6f}")

    return model, loss_history


if __name__ == "__main__":
    # 设置量子比特数和批次大小
    n_qubits = 4
    batch_size = 2

    #自定义参数
    test_cases = [
        {
            "embedding_type": "AmplitudeEmbedding",
            "layer_type": "RandomLayers",
            "measurement_ops": [qml.PauliX(i) for i in range(4)],
            "features": torch.tensor([
                [0.25] * 16,  # 2^4 = 16，归一化后
                [0.25] * 16
            ], dtype=torch.float64) / torch.sqrt(torch.tensor(16 * 0.25 ** 2))
        }
    ]

    # 为每个测试用例运行训练
    for idx, test in enumerate(test_cases):
        print("\n" + "=" * 60)
        print(f"测试用例 {idx + 1}: {test['embedding_type']} + {test['layer_type']}")
        print("=" * 60)

        # 构建模型
        model_kwargs = {
            "n_qubits": n_qubits,
            "embedding_type": test["embedding_type"],
            "layer_types": [test["layer_type"]],
            "n_layers": 1,
            "measurement_ops": test["measurement_ops"],
            "repeat_times": 1,
        }
        model = QuantumNeuralNetwork(**model_kwargs)

        # 生成目标值
        features = test["features"]
        # 做归一化处理
        if test["embedding_type"] == "AmplitudeEmbedding":
            features = features / torch.norm(features, dim=1, keepdim=True).to(dtype=torch.float64)
            print(f"Normalized features dtype: {features.dtype}")

        output = model(features)
        if isinstance(test["measurement_ops"], list):
            targets = torch.rand(batch_size, len(test["measurement_ops"]), dtype=torch.float64) * 2 - 1
        else:
            n_probs = 2 ** len(test["measurement_ops"].wires)
            targets = torch.softmax(torch.rand(batch_size, n_probs, dtype=torch.float64), dim=1).to(dtype=torch.float64)

        print(f"输入特征: {features.numpy().round(3)}")
        print(f"目标值: {targets.numpy().round(3)}")

        model, loss_history = train(model, features, targets, epochs=50, print_every=10)

        final_output = model(features)
        print(f"最终输出: {final_output.detach().numpy().round(3)}")
        print(f"最终损失: {loss_history[-1]:.6f}") 