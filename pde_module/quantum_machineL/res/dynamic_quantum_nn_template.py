import torch
import torch.nn as nn
import torch.optim as optim
import pennylane as qml
from config import EMBEDDINGS, LAYERS
from generate_params import generate_parameters


class QuantumNeuralNetwork(nn.Module):
    def __init__(
        self,
        n_qubits,
        embedding_type,
        layer_types,
        n_layers=1,
        measurement_ops=None,
        repeat_times=1,
        shots=None,
    ):
        super().__init__()
        self.n_qubits = n_qubits
        self.embedding_type = embedding_type
        self.layer_types = layer_types
        self.n_layers = n_layers
        self.measurement_ops = measurement_ops
        self.repeat_times = repeat_times
        self.shots = shots

        # Validate measurement type compatibility with backprop
        if isinstance(measurement_ops, qml.measurements.SampleMP):
            raise ValueError(
                "qml.sample does not support backpropagation; use qml.expval or qml.probs"
            )
        
        self.required_input_dim = EMBEDDINGS[embedding_type]["input_shape"](n_qubits)
        embed_weights, layer_weights = generate_parameters(
            n_qubits, embedding_type, layer_types, n_layers, repeat_times
        )
        self.embed_weights = (
            nn.ParameterList(
                [
                    nn.Parameter(torch.tensor(w, requires_grad=True, dtype=torch.float))
                    for w in embed_weights
                ]
            )
            if embedding_type == "QAOAEmbedding"
            else nn.ParameterList()
        )

        self.layer_weights = nn.ParameterList()
        for layer_group in layer_weights:
            for w in layer_group:
                if isinstance(w, list):  # SimplifiedTwoDesign
                    for sub_w in w:
                        self.layer_weights.append(
                            nn.Parameter(
                                torch.tensor(
                                    sub_w, requires_grad=True, dtype=torch.float
                                )
                            )
                        )
                else:
                    self.layer_weights.append(
                        nn.Parameter(
                            torch.tensor(w, requires_grad=True, dtype=torch.float)
                        )
                    )
        device_kwargs = {
            "wires": n_qubits,
            "shots": (
                shots
                if isinstance(measurement_ops, qml.measurements.SampleMP)
                else None
            ),
        }
        self.dev = qml.device("lightning.qubit", **device_kwargs)
        self.qnode = qml.QNode(self._circuit, self.dev, interface="torch")

    def _circuit(self, features):
        embed_conf = EMBEDDINGS[self.embedding_type]
        if self.embedding_type == "QAOAEmbedding":
            for w in self.embed_weights:
                embed_conf["func"](
                    features=features,
                    weights=w,
                    wires=range(self.n_qubits),
                    **embed_conf["params"],
                )
        else:
            embed_conf["func"](
                features=features, wires=range(self.n_qubits), **embed_conf["params"]
            )

        weight_idx = 0
        for i in range(self.repeat_times):
            for layer_type in self.layer_types:
                layer_conf = LAYERS[layer_type]
                if layer_type == "SimplifiedTwoDesign":
                    initial_weights = self.layer_weights[weight_idx]
                    weights = self.layer_weights[weight_idx + 1]
                    layer_conf["func"](
                        initial_layer_weights=initial_weights,
                        weights=weights,
                        wires=range(self.n_qubits),
                    )
                    weight_idx += 2
                else:
                    w = self.layer_weights[weight_idx]
                    layer_conf["func"](
                        weights=w, wires=range(self.n_qubits), **layer_conf["params"]
                    )
                    weight_idx += 1

        if self.measurement_ops is None:
            return None

        if isinstance(self.measurement_ops, qml.measurements.ProbabilityMP):
            return qml.probs(wires=self.measurement_ops.wires)

        ops = (
            self.measurement_ops
            if isinstance(self.measurement_ops, (list, tuple))
            else [self.measurement_ops]
        )
        return [qml.expval(op) for op in ops]

    def forward(self, x):
        if x.shape[1] != self.required_input_dim:
            raise ValueError(
                f"Input dimension must be {self.required_input_dim}, got {x.shape[1]}"
            )

        outputs = []
        for i in range(x.shape[0]):
            out = self.qnode(x[i])
            if isinstance(out, (list, tuple)):
                out = torch.stack(
                    [o.to(dtype=torch.float64) for o in out]
                )  # force float64
            else:
                out = out.to(dtype=torch.float64)  # force float64
            outputs.append(out)

        output = torch.stack(outputs)
        return output


def train(
    model, features, targets, optimizer=None, criterion=None, epochs=100, print_every=10
):
    """
    Train a quantum neural network model.

    Args:
        model: QuantumNeuralNetwork instance
        features (torch.Tensor): input features [batch_size, input_dim]
        targets (torch.Tensor): target tensor
        optimizer: optimizer, default Adam
        criterion: loss, default MSELoss
        epochs (int): number of epochs
        print_every (int): logging frequency in epochs

    Returns:
        model: trained model
        loss_history: per-epoch loss list
    """
    if optimizer is None:
        optimizer = optim.Adam(model.parameters(), lr=0.01)
    if criterion is None:
        criterion = torch.nn.MSELoss()

    loss_history = []
    model.train()

    for epoch in range(epochs):
        optimizer.zero_grad()
        output = model(features)
        loss = criterion(output, targets)
        loss.backward()
        optimizer.step()

        loss_history.append(loss.item())

        if (epoch + 1) % print_every == 0:
            print(f"Epoch {epoch + 1}/{epochs}, loss: {loss.item():.6f}")
    return model, loss_history


if __name__ == "__main__":
    n_qubits = {n_qubits}
    batch_size = {batch_size}

    test_cases = [
        {
            "embedding_type": {embedding_type},
            "layer_type": {layer_type},
            "measurement_ops": {measurement_ops},
            "features": {features},
        }
    ]

    for idx, test in enumerate(test_cases):
        print("\n" + "=" * 60)
        print(f"Test case {idx + 1}: {test['embedding_type']} + {test['layer_type']}")
        print("=" * 60)

        model_kwargs = {
            "n_qubits": n_qubits,
            "embedding_type": test["embedding_type"],
            "layer_types": [test["layer_type"]],
            "n_layers": {n_layers},
            "measurement_ops": test["measurement_ops"],
            "repeat_times": {repeat_times},
        }
        model = QuantumNeuralNetwork(**model_kwargs)

        features = test["features"]
        # Normalize features for AmplitudeEmbedding
        if test["embedding_type"] == "AmplitudeEmbedding":
            features = features / torch.norm(features, dim=1, keepdim=True).to(
                dtype=torch.float64
            )
            print(f"Normalized features dtype: {features.dtype}")

        output = model(features)
        if isinstance(test["measurement_ops"], list):
            targets = (
                torch.rand(
                    batch_size, len(test["measurement_ops"]), dtype=torch.float64
                )
                * 2
                - 1
            )
        else:
            n_probs = 2 ** len(test["measurement_ops"].wires)
            targets = torch.softmax(
                torch.rand(batch_size, n_probs, dtype=torch.float64), dim=1
            ).to(dtype=torch.float64)
        model, loss_history = train(model, features, targets, epochs=50, print_every=10)

        final_output = model(features)
        print(f"Final loss: {loss_history[-1]:.6f}")
