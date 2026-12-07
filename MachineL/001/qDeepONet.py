import os
import numpy as np
from time import time

import torch
import pennylane as qml
import matplotlib.pyplot as plt


def circuit(branch_inputs, trunk_inputs, weights, coefficients, n_branch_layers, n_trunk_layers):
    """
    量子电路定义函数
    参数:
        branch_inputs: 分支网络的输入
        trunk_inputs: 主干网络的输入
        weights: 可训练权重参数
        coefficients: 可训练系数参数
        n_branch_layers: 分支网络层数
        n_trunk_layers: 主干网络层数
    """
    branch_size = branch_inputs.shape[-1]
    trunk_size = trunk_inputs.shape[-1]
    n_hidden_layers = weights.shape[1]
    n_wires = weights.shape[-1]

    def entangle(wires):
        """量子纠缠操作"""
        n_wires = len(wires)
        for i in range(n_wires):
            qml.CNOT(wires=[wires[i], wires[(i + 1) % n_wires]])

    def ansatz(weights, wires):
        """量子变分电路模板"""
        qml.AngleEmbedding(weights[0], wires=wires, rotation='Y')
        qml.AngleEmbedding(weights[1], wires=wires, rotation='Z')
        qml.AngleEmbedding(weights[2], wires=wires, rotation='Y')

    def encode(coefficients, features, wires):
        """编码输入数据到量子态"""
        qml.AngleEmbedding(
            features * coefficients[0] + coefficients[1], wires=wires, rotation='X')

    # 分支网络部分
    for i in range(n_branch_layers):
        start = i * n_wires % branch_size
        branch = torch.stack([branch_inputs[:, (start + j) % branch_size]
                              for j in range(n_wires)], dim=1).to(coefficients.device)
        encode(coefficients[i], branch, range(n_wires))
        for h in range(n_hidden_layers):
            ansatz(weights[i][h], range(n_wires))
            entangle(range(n_wires))

    # 主干网络部分
    for i in range(n_trunk_layers):
        start = i * n_wires % trunk_size
        trunk = torch.stack([trunk_inputs[:, (start + j) % trunk_size]
                             for j in range(n_wires)], dim=1).to(coefficients.device)
        for h in range(n_hidden_layers):
            entangle(range(n_wires))
            ansatz(weights[i + n_branch_layers][h], range(n_wires))
        encode(coefficients[i + n_branch_layers],
               trunk, range(n_wires))


def get_noise(n_wires, prob_depol=0.001, prob_bit_flip=0.001, exc_population=0.001):
    """
    创建噪声模型
    参数:
        n_wires: 量子比特数
        prob_depol: 去极化概率
        prob_bit_flip: 比特翻转概率
        exc_population: 激发态布居数
    返回:
        PennyLane噪声模型
    """
    # 单量子比特门的去极化误差
    gate1_fcond = qml.noise.op_in(
        ["RX", "RY", "RZ"]) & qml.noise.wires_in(range(n_wires))
    gate1_noise = qml.noise.partial_wires(qml.DepolarizingChannel, prob_depol)

    # 双量子比特门的比特翻转误差
    gate2_fcond = qml.noise.op_eq("CNOT")

    def gate2_noise(op, **metadata):
        qml.BitFlip(prob_bit_flip, op.wires[1])

    # 测量时的读出误差
    rmeas_fcond = qml.noise.meas_eq(qml.counts)
    prob_ampl_damp = np.random.default_rng(42).uniform(0, 0.2, n_wires)

    def rmeas_noise(op, **metadata):
        for wire in op.wires:
            qml.GeneralizedAmplitudeDamping(
                prob_ampl_damp[wire], 1 - exc_population, wire)

    # 构建PennyLane噪声模型
    model_pl = qml.NoiseModel(
        {gate1_fcond: gate1_noise, gate2_fcond: gate2_noise}, {
            rmeas_fcond: rmeas_noise},
    )

    print("噪声模型:", model_pl)
    return model_pl


def draw_and_save_quantum_circuit(branch_inputs, trunk_inputs, weights, coefficients, n_branch_layers, n_trunk_layers,
                                  n_qubits, filename="qDeepOnet.png"):
    """
    绘制量子电路并保存为图片。
    参数:
        branch_inputs: 分支网络的输入
        trunk_inputs: 主干网络的输入
        weights: 可训练权重参数
        coefficients: 可训练系数参数
        n_branch_layers: 分支网络层数
        n_trunk_layers: 主干网络层数
        n_qubits: 量子比特数
        filename: 图片文件名
    """
    dev = qml.device('default.qubit', wires=n_qubits)

    @qml.qnode(dev)
    def circuit_for_drawing(branch_inputs, trunk_inputs, weights, coefficients):
        circuit(branch_inputs, trunk_inputs, weights, coefficients, n_branch_layers, n_trunk_layers)
        return [qml.expval(qml.PauliZ(w)) for w in range(n_qubits)]

    fig, ax = qml.draw_mpl(circuit_for_drawing)(branch_inputs, trunk_inputs, weights, coefficients)
    fig.savefig(filename, bbox_inches='tight')
    plt.close(fig)
    print(f"量子电路图已保存为: {filename}")


class QDeepONet(torch.nn.Module):
    """量子深度算子网络模型"""

    def __init__(self, branch_size, trunk_size, n_branch_layers, n_trunk_layers, n_hidden_layers=4, n_wires=5,
                 init_coff=0.01, use_TF=True):
        """
        初始化量子深度算子网络
        参数:
            branch_size: 分支网络输入大小
            trunk_size: 主干网络输入大小
            n_branch_layers: 分支网络层数
            n_trunk_layers: 主干网络层数
            n_hidden_layers: 隐藏层数
            n_wires: 量子比特数
            init_coff: 系数初始化值
            use_TF: 是否使用可训练系数
        """
        super().__init__()
        self.trunk_size = trunk_size
        self.branch_size = branch_size

        # 量子设备配置
        dev_ideal = qml.device('lightning.qubit', wires=n_wires)

        # 定义量子预测函数
        def _qpred(branch_inputs, trunk_inputs, weights, coefficients):
            circuit(branch_inputs, trunk_inputs, weights,
                    coefficients, n_branch_layers, n_trunk_layers)
            return qml.expval(sum([qml.PauliZ(wires=i) for i in range(n_wires)]))

        # 初始化参数
        n_layers = n_trunk_layers + n_branch_layers
        self.coefficients = torch.nn.Parameter(
            torch.stack([init_coff * torch.ones([n_layers, n_wires]), torch.zeros([n_layers, n_wires])], dim=1),
            requires_grad=use_TF)
        self.weights = torch.nn.Parameter(
            torch.rand([n_layers, n_hidden_layers, 3, n_wires]), requires_grad=True)

        # 创建量子节点
        self.qpred_ideal = qml.QNode(_qpred, dev_ideal)

        # 模型信息
        self.file_name = "_".join(
            str(i) for i in
            [branch_size, trunk_size, n_branch_layers, n_trunk_layers, n_hidden_layers, n_wires, init_coff, use_TF])
        self.checkpoint_dir = os.path.join("checkpoints", self.file_name)
        self.num_trainable_parameters = sum(
            p.numel() for p in self.parameters() if p.requires_grad)

        print(f"模型名称: {self.file_name}")
        print(f"可训练参数数量: {self.num_trainable_parameters}")

    def forward(self, branch_inputs, trunk_inputs):
        """前向传播"""
        outputs = self.qpred_ideal(branch_inputs, trunk_inputs,
                                   self.weights, self.coefficients)
        return outputs


if __name__ == "__main__":
    # 关键参数配置
    branch_input_size = 1  # 分支网络输入大小
    trunk_input_size = 1  # 主干网络输入大小
    n_branch_layers = 20  # 分支网络层数
    n_trunk_layers = 10  # 主干网络层数
    n_hidden_layers = 2  # 隐藏层数
    n_qubits = 5  # 量子比特数
    init_coff = 0.01  # 系数初始化值
    use_TF = True  # 是否使用可训练系数
    weight_path = "D:/ClientProject/quantlab_client/quantum-lab/MachineL/001/weights.npz"  # 预训练权重文件
    coefficient_path = "D:/ClientProject/quantlab_client/quantum-lab/MachineL/001/coefficients.npz"  # 预训练系数文件

    # 创建模型
    print("正在创建模型...")
    model = QDeepONet(branch_input_size, trunk_input_size, n_branch_layers,
                      n_trunk_layers, n_hidden_layers, n_qubits, init_coff, use_TF)

    # 加载预训练参数
    print("正在加载预训练参数...")
    model.weights.data = torch.tensor(np.load(weight_path)['weights'])
    model.coefficients.data = torch.tensor(np.load(coefficient_path)['coefficients'])

    # 准备输入数据
    print("正在准备输入数据...")
    branch_inputs = torch.arange(branch_input_size).reshape(1, branch_input_size)
    trunk_inputs = torch.ones(1, trunk_input_size)
    branch_inputs += 1023

    # 运行模型
    print("开始运行模型...")
    start_time = time()
    outputs = model(branch_inputs, trunk_inputs)
    inference_time = time() - start_time

    # 计算损失
    loss = torch.mean(outputs)

    # 反向传播
    start_backward = time()
    loss.backward()
    backward_time = time() - start_backward

    # 打印结果
    print("\n模型输出结果:", outputs)
    print("损失值:", loss.item())
    print("推理时间: %.4f秒" % inference_time)
    print("反向传播时间: %.4f秒" % backward_time)
    print("总运行时间: %.4f秒" % (time() - start_time))

    # 保存量子电路图为图片
    print("\n正在绘制量子线路图...")
    draw_and_save_quantum_circuit(
        branch_inputs, trunk_inputs, model.weights.data, model.coefficients.data,
        n_branch_layers, n_trunk_layers, n_qubits, filename="circuit.png"
    )
