import os
import json
from time import time
import torch
from torch import nn, optim
import pennylane as qml
from pennylane import numpy as np
import matplotlib.pyplot as plt


def create_circuit(
    branch_inputs, trunk_inputs, weights, coefficients, n_branch_layers, n_trunk_layers
):
    """
    Build the core quantum circuit for QDeepONet.

    Args:
        branch_inputs: branch input (batch_size, branch_input_size)
        trunk_inputs: trunk input (batch_size, trunk_input_size)
        weights: gate parameters (n_layers, n_hidden_layers, 3, n_wires)
        coefficients: encoding coefficients (n_layers, 2, n_wires)
        n_branch_layers: number of branch layers
        n_trunk_layers: number of trunk layers
    """
    # Get input dimensions and circuit parameters
    branch_size = branch_inputs.shape[-1]
    trunk_size = trunk_inputs.shape[-1]
    n_hidden_layers = weights.shape[1]
    n_wires = weights.shape[-1]

    def entangle(wires):
        """
        Entanglement layer using ring CNOTs.

        Args:
            wires: qubit indices
        """
        n_wires = len(wires)
        for i in range(n_wires):
            qml.CNOT(wires=[wires[i], wires[(i + 1) % n_wires]])

    def ansatz(weights, wires):
        """
        Parameterized layer using rotation gates.

        Args:
            weights: [RY, RZ, RY]
            wires: qubit indices
        """
        qml.AngleEmbedding(weights[0], wires=wires, rotation="Y")
        qml.AngleEmbedding(weights[1], wires=wires, rotation="Z")
        qml.AngleEmbedding(weights[2], wires=wires, rotation="Y")

    def encode(coefficients, features, wires):
        """
        Data encoding layer.

        Args:
            coefficients: [scale, bias]
            features: input features
            wires: qubit indices
        """
        qml.AngleEmbedding(
            features * coefficients[0] + coefficients[1], wires=wires, rotation="X"
        )

    # Branch network
    for i in range(n_branch_layers):
        branch = qml.math.stack(
            [branch_inputs[:, (i * n_wires + j) % branch_size] for j in range(n_wires)],
            axis=1,
        )
        encode(coefficients[i], branch, range(n_wires))
        for h in range(n_hidden_layers):
            ansatz(weights[i][h], range(n_wires))
            entangle(range(n_wires))

    # Trunk network
    for i in range(n_trunk_layers):
        trunk = qml.math.stack(
            [trunk_inputs[:, (i * n_wires + j) % trunk_size] for j in range(n_wires)],
            axis=1,
        )
        for h in range(n_hidden_layers):
            entangle(range(n_wires))
            ansatz(weights[i + n_branch_layers][h], range(n_wires))
        encode(coefficients[i + n_branch_layers], trunk, range(n_wires))


def draw_and_save_quantum_circuit(
    branch_inputs,
    trunk_inputs,
    weights,
    coefficients,
    n_branch_layers,
    n_trunk_layers,
    n_qubits,
    filename="qDeepOnet.png",
    max_width=4000,
    max_height=2000,
    use_svg=False,
    disable_fold=False,
    schematic_mode=True,
):
    """
    Draw and save the quantum circuit using Qiskit (with adaptive optimization).

    Args:
        branch_inputs: branch inputs (to fetch actual parameter values)
        trunk_inputs: trunk inputs (to fetch actual parameter values)
        weights: trainable weight parameters
        coefficients: trainable coefficient parameters
        n_branch_layers: number of branch layers
        n_trunk_layers: number of trunk layers
        n_qubits: number of qubits
        filename: output image filename
        max_width: max width (px); may trigger folding
        max_height: max height (px)
        use_svg: use SVG vector format
        disable_fold: disable folding entirely
        schematic_mode: use schematic mode (True) vs full circuit (False)
    """
    try:
        from qiskit import QuantumCircuit
        from qiskit.visualization import circuit_drawer
    except ImportError:
        print("Warning: qiskit not installed; cannot draw circuit.")
        print("Install with: pip install qiskit qiskit-aer")
        return

    if isinstance(weights, torch.Tensor):
        weights = weights.detach().cpu().numpy()
    else:
        weights = np.asarray(weights, dtype=float)

    if isinstance(coefficients, torch.Tensor):
        coefficients = coefficients.detach().cpu().numpy()
    else:
        coefficients = np.asarray(coefficients, dtype=float)

    if isinstance(branch_inputs, torch.Tensor):
        branch_inputs = branch_inputs.detach().cpu().numpy()
    else:
        branch_inputs = np.asarray(branch_inputs, dtype=float)

    if isinstance(trunk_inputs, torch.Tensor):
        trunk_inputs = trunk_inputs.detach().cpu().numpy()
    else:
        trunk_inputs = np.asarray(trunk_inputs, dtype=float)

    qc = QuantumCircuit(n_qubits)

    branch_size = branch_inputs.shape[-1]
    trunk_size = trunk_inputs.shape[-1]
    n_hidden_layers = weights.shape[1]

    branch_sample = branch_inputs[0]
    trunk_sample = trunk_inputs[0]

    def add_entangle_layer(qc, n_qubits):
        """Add ring CNOT entanglement layer"""
        for i in range(n_qubits):
            qc.cx(i, (i + 1) % n_qubits)

    def add_ansatz_layer(qc, weight_params, n_qubits):
        """Add parameterized layer: RY -> RZ -> RY"""
        for qubit in range(n_qubits):
            qc.ry(float(weight_params[0][qubit]), qubit)
        for qubit in range(n_qubits):
            qc.rz(float(weight_params[1][qubit]), qubit)
        for qubit in range(n_qubits):
            qc.ry(float(weight_params[2][qubit]), qubit)

    def add_encode_layer(qc, coeff_params, features, n_qubits):
        """Add data encoding layer: RX(features * scale + bias)"""
        scale = coeff_params[0]
        bias = coeff_params[1]
        for qubit in range(n_qubits):
            angle = float(features[qubit] * scale[qubit] + bias[qubit])
            qc.rx(angle, qubit)

    # Schematic vs full mode
    if schematic_mode:
        print("Using schematic mode: draw representative structure only")

        # ===== 分支网络：只画第1层和最后1层 =====
        qc.barrier(label=f"Branch Network ({n_branch_layers} layers)")

        # 第1层
        layer_idx = 0
        branch_features = np.array(
            [
                branch_sample[(layer_idx * n_qubits + j) % branch_size]
                for j in range(n_qubits)
            ]
        )
        add_encode_layer(qc, coefficients[layer_idx], branch_features, n_qubits)

        for h in range(min(1, n_hidden_layers)):  # 只画1个隐藏层作为示例
            add_ansatz_layer(qc, weights[layer_idx][h], n_qubits)
            add_entangle_layer(qc, n_qubits)

        # 如果有多个隐藏层，标注省略
        if n_hidden_layers > 1:
            qc.barrier(label=f"... ×{n_hidden_layers} hidden")

        # 如果有多层，标注省略的中间层
        if n_branch_layers > 2:
            qc.barrier(label=f"... ({n_branch_layers-2} more layers)")

        # 最后1层（如果总层数>1）
        if n_branch_layers > 1:
            layer_idx = n_branch_layers - 1
            branch_features = np.array(
                [
                    branch_sample[(layer_idx * n_qubits + j) % branch_size]
                    for j in range(n_qubits)
                ]
            )
            add_encode_layer(qc, coefficients[layer_idx], branch_features, n_qubits)
            for h in range(min(1, n_hidden_layers)):
                add_ansatz_layer(qc, weights[layer_idx][h], n_qubits)
                add_entangle_layer(qc, n_qubits)

        # ===== 分界线 =====
        qc.barrier()
        qc.barrier(label=f"Trunk Network ({n_trunk_layers} layers)")

        # ===== 主干网络：只画第1层和最后1层 =====
        # 第1层
        layer_idx = 0
        trunk_features = np.array(
            [
                trunk_sample[(layer_idx * n_qubits + j) % trunk_size]
                for j in range(n_qubits)
            ]
        )
        for h in range(min(1, n_hidden_layers)):
            add_entangle_layer(qc, n_qubits)
            add_ansatz_layer(qc, weights[layer_idx + n_branch_layers][h], n_qubits)
        add_encode_layer(
            qc, coefficients[layer_idx + n_branch_layers], trunk_features, n_qubits
        )

        if n_hidden_layers > 1:
            qc.barrier(label=f"... ×{n_hidden_layers} hidden")

        if n_trunk_layers > 2:
            qc.barrier(label=f"... ({n_trunk_layers-2} more layers)")

        # 最后1层（如果总层数>1）
        if n_trunk_layers > 1:
            layer_idx = n_trunk_layers - 1
            trunk_features = np.array(
                [
                    trunk_sample[(layer_idx * n_qubits + j) % trunk_size]
                    for j in range(n_qubits)
                ]
            )
            for h in range(min(1, n_hidden_layers)):
                add_entangle_layer(qc, n_qubits)
                add_ansatz_layer(qc, weights[layer_idx + n_branch_layers][h], n_qubits)
            add_encode_layer(
                qc, coefficients[layer_idx + n_branch_layers], trunk_features, n_qubits
            )

        qc.barrier()

    else:
        print("Using full mode: draw all layers")

        for layer_idx in range(n_branch_layers):
            if layer_idx > 0:
                qc.barrier()

            branch_features = np.array(
                [
                    branch_sample[(layer_idx * n_qubits + j) % branch_size]
                    for j in range(n_qubits)
                ]
            )
            add_encode_layer(qc, coefficients[layer_idx], branch_features, n_qubits)

            for h in range(n_hidden_layers):
                add_ansatz_layer(qc, weights[layer_idx][h], n_qubits)
                add_entangle_layer(qc, n_qubits)

        qc.barrier()

        for layer_idx in range(n_trunk_layers):
            if layer_idx > 0:
                qc.barrier()

            trunk_features = np.array(
                [
                    trunk_sample[(layer_idx * n_qubits + j) % trunk_size]
                    for j in range(n_qubits)
                ]
            )

            for h in range(n_hidden_layers):
                add_entangle_layer(qc, n_qubits)
                add_ansatz_layer(qc, weights[layer_idx + n_branch_layers][h], n_qubits)

            add_encode_layer(
                qc, coefficients[layer_idx + n_branch_layers], trunk_features, n_qubits
            )

    # Adaptive optimization
    # 1) Estimate circuit complexity (gate count)
    total_layers = n_branch_layers + n_trunk_layers

    if schematic_mode:
        layers_to_draw = min(2, n_branch_layers) + min(2, n_trunk_layers)
        hidden_to_draw = min(1, n_hidden_layers)
        gates_per_layer = n_qubits * 3 + n_qubits
        gates_per_hidden = n_qubits * 3 + n_qubits
        estimated_gates = (
            layers_to_draw * gates_per_layer
            + layers_to_draw * hidden_to_draw * gates_per_hidden
        )
        print(
            f"Schematic mode: {n_qubits} qubits, showing {layers_to_draw} representative layers (total {total_layers})"
        )
    else:
        gates_per_layer = n_qubits * 3 + n_qubits
        gates_per_hidden = n_qubits * 3 + n_qubits
        estimated_gates = (
            total_layers * gates_per_layer
            + total_layers * n_hidden_layers * gates_per_hidden
        )
        print(
            f"Full mode: {n_qubits} qubits, {total_layers} layers, "
            f"{n_hidden_layers} hidden layers, ~{estimated_gates} gates"
        )

    # 2) Adjust drawing parameters based on complexity
    if schematic_mode:
        fold_width = -1
        scale = 0.8
        dpi = 240
        print("Schematic mode: no folding, high DPI")
    elif disable_fold:
        fold_width = -1
        scale = 0.6
        dpi = 200
        print("Folding disabled: showing full circuit (image may be large)")
    elif estimated_gates > 500:
        fold_width = 150
        scale = 0.5
        dpi = 180
        print("Detected very large circuit: enable moderate folding for readability")
    elif estimated_gates > 200:
        fold_width = 180
        scale = 0.6
        dpi = 200
        print("Detected large circuit: enable loose folding")
    elif estimated_gates > 100:
        fold_width = 200
        scale = 0.65
        dpi = 220
        print("Detected medium circuit: wide display")
    else:
        fold_width = -1
        scale = 0.7
        dpi = 240
        print("Small circuit: no folding")

    # Use SVG output (vector, non-blurry)
    if use_svg:
        output_format = "mpl"  # SVG uses matplotlib backend
        if not filename.endswith(".svg"):
            filename = filename.rsplit(".", 1)[0] + ".svg"
        print(f"Using SVG vector format (non-blurry)")
    else:
        output_format = "mpl"

    circuit_style = {
        "backgroundcolor": "#0d1117",
        "textcolor": "#FFFFFF",
        "gatetextcolor": "#FFFFFF",
        "subtextcolor": "#FFFFFF",
        "linecolor": "#686868",
        "creglinecolor": "#686868",
        "gatefacecolor": "#0057FF",
        "barrierfacecolor": "#686868",
        "edgecolor": None,
        "fontsize": 13,
        "subfontsize": 8,
        "showindex": False,
        "creglinestyle": "doublet",
        "displaytext": {
            "rx": "R_X",
            "ry": "R_Y",
            "rz": "R_Z",
            "cx": "CX",
        },
        "displaycolor": {
            "rx": ["#0057FF", "#FFFFFF"],
            "ry": ["#0057FF", "#FFFFFF"],
            "rz": ["#0057FF", "#FFFFFF"],
            "cx": ["#935AF6", "#FFFFFF"],
        },
    }

    with plt.style.context("dark_background"):
        fig = circuit_drawer(
            qc,
            output=output_format,
            style=circuit_style,
            fold=fold_width,  # 自适应折叠
            scale=scale,  # 自适应缩放
        )

        fig.patch.set_facecolor("#0d1117")

        fig_width, fig_height = fig.get_size_inches()
        fig_width_px = fig_width * dpi
        fig_height_px = fig_height * dpi

        if fig_width_px > max_width or fig_height_px > max_height:
            scale_factor = min(max_width / fig_width_px, max_height / fig_height_px)
            dpi = int(dpi * scale_factor * 0.9)
            print(
                f"Image too large; adjust DPI to {dpi} for {max_width}x{max_height} limit"
            )

        if use_svg:
            fig.savefig(
                filename,
                format="svg",
                bbox_inches="tight",
                facecolor="#0d1117",
                edgecolor="none",
            )
        else:
            fig.savefig(
                filename,
                format="png",
                bbox_inches="tight",
                facecolor="#0d1117",
                edgecolor="none",
                dpi=dpi,
            )
        plt.close(fig)

    final_size = os.path.getsize(filename) / 1024  # KB
    print(f"Quantum circuit image saved: {filename} (Qiskit, {final_size:.1f} KB)")

    try:
        cfg_path = os.path.join(os.getcwd(), "task_config.json")
        cfg = {}
        if os.path.exists(cfg_path):
            with open(cfg_path, "r", encoding="utf-8") as f:
                try:
                    cfg = json.load(f) or {}
                except Exception:
                    cfg = {}
        cfg["picture"] = filename
        with open(cfg_path, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
        print(f"Updated {cfg_path}: picture={filename}")
    except Exception as e:
        print(f"Failed to update task_config.json: {e}")


class QDeepONet(torch.nn.Module):
    """
    Quantum Deep Operator Network (QDeepONet) implemented with PennyLane.
    Learns operator mappings G: u -> G(u) by fusing branch and trunk inputs.
    """

    def __init__(
        self,
        branch_size,
        trunk_size,
        n_branch_layers,
        n_trunk_layers,
        n_hidden_layers=4,
        n_wires=5,
        init_coff=0.01,
        use_TF=True,
        scale=5.0,
    ):
        """
        Initialize QDeepONet.

        Args:
            branch_size: branch input size
            trunk_size: trunk input size
            n_branch_layers: branch layers
            n_trunk_layers: trunk layers
            n_hidden_layers: hidden layers per block
            n_wires: number of qubits
            init_coff: init coefficient for encoding
            use_TF: train encoding coefficients
            scale: output scale factor
        """
        super().__init__()
        self.trunk_size = trunk_size
        self.branch_size = branch_size
        self.n_wires = n_wires
        self.scale = scale
        n_layers = n_trunk_layers + n_branch_layers

        try:
            dev_ideal = qml.device("lightning.gpu", wires=n_wires)
            print(f"Using PennyLane GPU backend ({n_wires} qubits)", flush=True)
        except Exception:
            dev_ideal = qml.device("default.qubit", wires=n_wires)
            print(f"Using PennyLane CPU backend ({n_wires} qubits)", flush=True)

        def _qpred(branch_inputs, trunk_inputs, weights, coefficients):
            """
            Quantum prediction function: build circuit and measure expectation.
            """
            # Measurement operator: Pauli-Z on all qubits
            coeffs = [1.0] * n_wires
            obs = [qml.PauliZ(wires=i) for i in range(n_wires)]
            # Build the circuit
            create_circuit(
                branch_inputs,
                trunk_inputs,
                weights,
                coefficients,
                n_branch_layers,
                n_trunk_layers,
            )
            # Return Hamiltonian expectation
            return qml.expval(qml.Hamiltonian(coeffs, obs))

        self.coefficients = torch.nn.Parameter(
            torch.stack(
                [
                    init_coff * torch.ones([n_layers, n_wires]),
                    torch.zeros([n_layers, n_wires]),
                ],
                dim=1,
            ),
            requires_grad=use_TF,
        )

        self.weights = torch.nn.Parameter(
            torch.rand([n_layers, n_hidden_layers, 3, n_wires]), requires_grad=True
        )

        self.qpred_ideal = qml.QNode(_qpred, dev_ideal)

        self.file_name = "_".join(
            str(i)
            for i in [
                branch_size,
                trunk_size,
                n_branch_layers,
                n_trunk_layers,
                n_hidden_layers,
                n_wires,
                init_coff,
                use_TF,
            ]
        )

        self.num_trainable_parameters = sum(
            p.numel() for p in self.parameters() if p.requires_grad
        )
        print(
            f"Model: {self.file_name}, Parameters: {self.num_trainable_parameters}",
            flush=True,
        )

    def forward(self, branch_inputs, trunk_inputs):
        """
        Forward pass: run the quantum circuit and return predictions.
        """
        # Note: First call to QNode will trigger circuit compilation
        outputs = self.qpred_ideal(
            branch_inputs, trunk_inputs, self.weights, self.coefficients
        )
        return outputs * (self.scale / self.n_wires)


if __name__ == "__main__":
    """
    Basic test: learn the antiderivative operator f(x) -> ∫f(x)dx.
    Example input: f(x)=x; expected F(x)=x²/2.
    Loads pretrained weights if available.
    """
    branch_input_size = {branch_input_size}  # branch input size
    trunk_input_size = {trunk_input_size}  # trunk input size
    n_branch_layers = {n_branch_layers}  # branch layers
    n_trunk_layers = {n_trunk_layers}  # trunk layers
    n_hidden_layers = {n_hidden_layers}  # hidden layers
    n_qubits = {n_qubits}  # qubits
    init_coff = {init_coff}  # init coefficient
    use_TF = {use_TF}  # train coefficients

    model = QDeepONet(
        branch_input_size,
        trunk_input_size,
        n_branch_layers,
        n_trunk_layers,
        n_hidden_layers,
        n_qubits,
        init_coff,
        use_TF,
    )

    # Generate test data: f(x)=x -> F(x)=x²/2
    num_sensors = 100  # number of discretization points
    n_points = num_sensors
    fun_y = np.linspace(0, 1, num_sensors)  # input function f(x)=x
    x = fun_y  # query points

    # Build network inputs
    branch_inputs = np.repeat(fun_y[np.newaxis, :], n_points, axis=0)
    trunk_inputs = x[:, np.newaxis]
    targets = x**2 / 2  # ground truth

    print("Data shapes:")
    print(f"Branch inputs: {branch_inputs.shape}")
    print(f"Trunk inputs: {trunk_inputs.shape}")
    print(f"Targets: {targets.shape}")

    # Convert to PyTorch tensors
    branch_inputs = torch.tensor(branch_inputs, dtype=torch.float32)
    trunk_inputs = torch.tensor(trunk_inputs, dtype=torch.float32)
    targets = torch.tensor(targets, dtype=torch.float32)

    # Load pretrained parameters if available
    try:
        cofficents = np.load("coefficients.npz")["coefficients"]
        weights = np.load("weights.npz")["weights"]
        print("\nLoading pretrained parameters:")
        print(f"Coefficients shape: {cofficents.shape}")
        print(f"Weights shape: {weights.shape}")
        model.coefficients.data = torch.tensor(cofficents)
        model.weights.data = torch.tensor(weights)
        print("Successfully loaded pretrained weights")
    except FileNotFoundError:
        print("\nNo pretrained weights found; using random initialization")

    # Save circuit image with adaptive optimization
    print("\nDrawing quantum circuit...")
    draw_and_save_quantum_circuit(
        branch_inputs,
        trunk_inputs,
        model.weights.data,
        model.coefficients.data,
        n_branch_layers,
        n_trunk_layers,
        n_qubits,
        filename="circuit.png",
        max_width=4000,
        max_height=2000,
        use_svg=False,
        disable_fold=False,
        schematic_mode=True,
    )
    print("Quantum circuit image generated!")
