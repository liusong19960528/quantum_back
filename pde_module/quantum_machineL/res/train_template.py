import os
import sys
import json
import numpy as np
from time import time
import torch
from torch import nn, optim
from torch.utils.data import Dataset, DataLoader

print("=" * 80, flush=True)
print("Initializing train.py...", flush=True)
print("=" * 80, flush=True)

from qDeepONet_pl import QDeepONet

print("[OK] All modules imported successfully", flush=True)


PROJECT_ROOT = {project_root}  # Qt project root (injected externally)
TASK_ROOT = start_dir = os.path.abspath(os.path.dirname(__file__))

# Prefer local TASK_ROOT directories
DATA_DIR_LOCAL = os.path.join(TASK_ROOT, "data")
CKPT_DIR_LOCAL = os.path.join(TASK_ROOT, "checkpoints")

# Fallback: directories under PROJECT_ROOT
DATA_DIR_GLOBAL = os.path.join(PROJECT_ROOT, "data")
CKPT_DIR_GLOBAL = os.path.join(PROJECT_ROOT, "checkpoints")


class QuantumDataset(Dataset):
    """
    Dataset for operator learning.

    Fields:
    - branch_input: discretized function values
    - trunk_input: query point coordinates
    - targets: target outputs
    """

    def __init__(self, branch_input, trunk_input, targets):
        """
        Initialize dataset.

        Args:
            branch_input: (N, branch_size)
            trunk_input: (N, trunk_size)
            targets: (N, 1)
        """
        self.branch_input = torch.tensor(branch_input, dtype=torch.float32)
        self.trunk_input = torch.tensor(trunk_input, dtype=torch.float32)
        self.targets = torch.tensor(targets, dtype=torch.float32)

    def __len__(self):
        """Return dataset size"""
        return len(self.branch_input)

    def __getitem__(self, idx):
        """Get a single sample"""
        return self.branch_input[idx], self.trunk_input[idx], self.targets[idx]


def get_dataset(
    model_name,
    num_train=1000,
    num_test=1000,
    num_points=100,
    train_sample_num=10,
    test_sample_num=100,
    dataset_upload_path="",
):
    # Prefer uploaded dataset if provided
    if dataset_upload_path and os.path.exists(dataset_upload_path):
        try:
            print("Using uploaded dataset:", dataset_upload_path)
            dataset = np.load(dataset_upload_path, allow_pickle=True)
            train_branch_input = dataset["train_branch_input"]
            train_trunk_input = dataset["train_trunk_input"]
            train_output = dataset["train_output"]
            test_branch_input = dataset["test_branch_input"]
            test_trunk_input = dataset["test_trunk_input"]
            test_output = dataset["test_output"]
            train_dataset = QuantumDataset(
                train_branch_input, train_trunk_input, train_output
            )
            test_dataset = QuantumDataset(
                test_branch_input, test_trunk_input, test_output
            )
            return train_dataset, test_dataset
        except Exception as e:
            print(f"Failed to load uploaded dataset: {e}")
            print("Falling back to built-in dataset.")

    dataset_filename = f"{model_name}_Operator_dataset_{num_train}_{num_test}_{num_points}_{train_sample_num}_{test_sample_num}.npz"

    # Prefer local dataset; fallback to global
    path_local = os.path.join(DATA_DIR_LOCAL, model_name, dataset_filename)
    path_global = os.path.join(DATA_DIR_GLOBAL, model_name, dataset_filename)
    path = path_local if os.path.exists(path_local) else path_global

    if os.path.exists(path):
        abs_dataset_path = os.path.abspath(path)
        print("\n" + "=" * 80)
        print("Loading built-in dataset:")
        print(f"  Filename: {dataset_filename}")
        print(f"  Path: {abs_dataset_path}")
        print("=" * 80 + "\n")

        dataset = np.load(path, allow_pickle=True)
        train_branch_input = dataset["train_branch_input"]
        train_trunk_input = dataset["train_trunk_input"]
        train_output = dataset["train_output"]
        test_branch_input = dataset["test_branch_input"]
        test_trunk_input = dataset["test_trunk_input"]
        test_output = dataset["test_output"]
        train_dataset = QuantumDataset(
            train_branch_input, train_trunk_input, train_output
        )
        test_dataset = QuantumDataset(test_branch_input, test_trunk_input, test_output)
    else:
        print("\n" + "=" * 80)
        print("Dataset not found!")
        print(f"  Searched at:")
        print(f"    Local:  {os.path.abspath(path_local)}")
        print(f"    Global: {os.path.abspath(path_global)}")
        print("=" * 80 + "\n")
        raise FileNotFoundError(
            f"Dataset not found at {path_local} or {path_global}, please generate it first"
        )
    return train_dataset, test_dataset


def get_dataloader(train_dataset, test_dataset, batch_size):
    if train_dataset is not None:
        train_loader = DataLoader(
            train_dataset, batch_size, shuffle=True, pin_memory=True, num_workers=0
        )
    else:
        train_loader = None
    if test_dataset is not None:
        test_loader = DataLoader(
            test_dataset, batch_size, shuffle=False, pin_memory=True, num_workers=0
        )
    else:
        test_loader = None
    return train_loader, test_loader


def train(model, train_loader, device, model_name, lr=0.001, n_epochs=100):
    """
    Train QDeepONet

    Features:
    - Auto-save best model weights
    - Resume training from checkpoints
    - GPU acceleration
    """
    print(f"Device: {device}", flush=True)
    model = model.to(device)
    model.train()

    # Prefer local checkpoint dir; fallback to global
    checkpoint_dir_local = os.path.join(CKPT_DIR_LOCAL, model_name, model.file_name)
    checkpoint_dir_global = os.path.join(CKPT_DIR_GLOBAL, model_name, model.file_name)

    # Prefer saving to local dir
    os.makedirs(checkpoint_dir_local, exist_ok=True)
    save_path = os.path.join(checkpoint_dir_local, "model.pt")

    # Load existing weights (resume): prefer local; fallback to global
    load_path_local = os.path.join(checkpoint_dir_local, "model.pt")
    load_path_global = os.path.join(checkpoint_dir_global, "model.pt")

    if os.path.exists(load_path_local):
        print(f"Loading weights from {load_path_local}", flush=True)
        model.load_state_dict(
            torch.load(load_path_local, weights_only=True, map_location=device)
        )
    elif os.path.exists(load_path_global):
        print(f"Loading weights from {load_path_global}", flush=True)
        model.load_state_dict(
            torch.load(load_path_global, weights_only=True, map_location=device)
        )

    criterion = nn.MSELoss()  # mean squared error loss
    optimizer = optim.Adam(model.parameters(), lr=lr)  # Adam optimizer

    loss_list = []
    best_loss = float("inf")
    start = time()
    print(f"Training started: {n_epochs} epochs", flush=True)

    # Main training loop
    for epoch in range(n_epochs):
        epoch_loss = []

        for i, (branch, trunk, targets) in enumerate(train_loader):
            branch = branch.to(device)
            trunk = trunk.to(device)
            targets = targets.to(device)

            optimizer.zero_grad()
            outputs = model(branch, trunk).unsqueeze(1)  # match targets shape

            # Ensure dtype consistency
            if outputs.dtype != targets.dtype:
                targets = targets.to(outputs.dtype)
            loss = criterion(outputs, targets)
            loss.backward()
            optimizer.step()

            epoch_loss.append(loss.item())

            # Log progress every 50 iterations
            if (i + 1) % 50 == 0:
                now = time() - start
                print(
                    f"Epoch {epoch + 1}/{n_epochs}, Iter {i + 1}: loss {loss.item():.8f}, "
                    f"time {now // 60:.0f}m {now % 60:.0f}s",
                    flush=True,
                )

        epoch_loss = sum(epoch_loss) / len(epoch_loss)
        loss_list.append(epoch_loss)

        # Save best model (by validation loss)
        if epoch_loss < best_loss:
            best_loss = epoch_loss
            torch.save(model.state_dict(), save_path)
            print(f"Saved best model, loss: {best_loss:.8f}", flush=True)

        now = time() - start
        print(
            f"Epoch {epoch + 1}/{n_epochs}: loss {epoch_loss:.8f}, "
            f"time {now // 60:.0f}m {now % 60:.0f}s",
            flush=True,
        )

    print("Training complete", flush=True)
    return loss_list


def test(model, test_loader, device, model_name):
    """
    Evaluate QDeepONet performance on the test set.

    Returns:
        tuple: (predictions, targets, test_loss)
    """
    print("Device: ", device)

    # Build weight paths: prefer local, fallback to global
    checkpoint_dir_local = os.path.join(CKPT_DIR_LOCAL, model_name, model.file_name)
    checkpoint_dir_global = os.path.join(CKPT_DIR_GLOBAL, model_name, model.file_name)
    load_path_local = os.path.join(checkpoint_dir_local, "model.pt")
    load_path_global = os.path.join(checkpoint_dir_global, "model.pt")

    if os.path.exists(load_path_local):
        print("Loading best model weights from " + load_path_local)
        model.load_state_dict(
            torch.load(load_path_local, weights_only=True, map_location=device)
        )
    elif os.path.exists(load_path_global):
        print("Loading best model weights from " + load_path_global)
        model.load_state_dict(
            torch.load(load_path_global, weights_only=True, map_location=device)
        )
    else:
        print(f"No model weights found at {load_path_local} or {load_path_global}")
        return None, None, None

    model = model.to(device)
    model.eval()
    criterion = nn.MSELoss()
    test_loss = []
    all_outputs = []
    all_targets = []
    # Test loop (no gradients)
    with torch.no_grad():
        for branch, trunk, targets in test_loader:
            branch = branch.to(device)
            trunk = trunk.to(device)
            targets = targets.to(device)
            outputs = model(branch, trunk).unsqueeze(1)
            if outputs.dtype != targets.dtype:
                targets = targets.to(outputs.dtype)
            loss = criterion(outputs, targets)
            test_loss.append(loss.item())

            # Remove verbose per-batch loss logging
            # print(f"  batch loss: {loss.item():.6f}")

            # Collect results (move to CPU)
            all_outputs.append(outputs.cpu())
            all_targets.append(targets.cpu())
            print(f"  batch loss: {loss.item():.6f}")
    test_loss = sum(test_loss) / len(test_loss)
    all_outputs = torch.cat(all_outputs, dim=0)
    all_targets = torch.cat(all_targets, dim=0)

    print(f"Average test loss: {test_loss:.6f}")
    return all_outputs, all_targets, test_loss


if __name__ == "__main__":
    """
    Entry point: train and test QDeepONet.

    Workflow:
    1. Load dataset config
    2. Create and configure model
    3. Prepare train/test data
    4. Execute training or testing
    5. Validate output scale factor
    """

    # ================================
    # Dataset configuration
    # ================================
    print("=" * 80, flush=True)
    print("Starting QDeepONet Training", flush=True)
    print("=" * 80, flush=True)
    # Literal placeholder: injected by generator without quotes
    model_name = "{model_name_literal}"

    # Use parameters from template placeholders (UI)
    num_train = {num_train}
    num_test = {num_test}
    num_points = {num_points}
    train_sample_num = {train_sample_num}
    test_sample_num = {test_sample_num}
    # Explicit uploaded dataset path (generator injects r"..."/r"")
    dataset_upload_path = {dataset_upload_path}

    # For antiderivative operator: branch input equals num_points; trunk input is 1
    branch_input_size = {branch_input_size}
    trunk_input_size = {trunk_input_size}

    print(f"Operator: {model_name}", flush=True)
    print(
        f"Dataset: train={num_train}, test={num_test}, points={num_points}", flush=True
    )

    # ================================
    # Model hyperparameters
    # ================================
    n_branch_layers = {n_branch_layers}
    n_trunk_layers = {n_trunk_layers}
    n_hidden_layers = {n_hidden_layers}
    n_qubits = {n_qubits}
    init_coff = {init_coff}
    use_TF = {use_TF}
    scale = {scale}

    # Create model instance
    print(f"\n=== Creating QDeepONet Model ===", flush=True)
    model = QDeepONet(
        branch_input_size,
        trunk_input_size,
        n_branch_layers,
        n_trunk_layers,
        n_hidden_layers,
        n_qubits,
        init_coff,
        use_TF,
        scale,
    )

    # ================================
    # Training hyperparameters
    # ================================
    batch_size = {batch_size}
    learning_rate = {learning_rate}
    epochs = {epochs}

    device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}", flush=True)

    print(f"\n=== Loading Dataset ===", flush=True)
    train_dataset, test_dataset = get_dataset(
        model_name,
        num_train,
        num_test,
        num_points,
        train_sample_num,
        test_sample_num,
        dataset_upload_path,
    )
    train_loader, test_loader = get_dataloader(train_dataset, test_dataset, batch_size)

    print(f"Train: {train_dataset.branch_input.shape[0]} samples", flush=True)
    print(f"Test: {test_dataset.branch_input.shape[0]} samples", flush=True)

    # ================================
    # Data range validation and scale factor check
    # ================================
    train_targets_max, train_targets_min = (
        train_dataset.targets.max(),
        train_dataset.targets.min(),
    )
    test_targets_max, test_targets_min = (
        test_dataset.targets.max(),
        test_dataset.targets.min(),
    )

    # Compute max absolute target value (validate scale factor)
    max_abs_value = max(
        abs(train_targets_min),
        abs(train_targets_max),
        abs(test_targets_min),
        abs(test_targets_max),
    )

    assert (
        scale >= max_abs_value
    ), f"Scale factor {scale} is too small, suggested at least {max_abs_value:.2f}"

    print(
        f"Target range: [{train_targets_min:.4f}, {train_targets_max:.4f}], Scale: {scale}",
        flush=True,
    )
    print(f"\n=== Starting Training ===", flush=True)
    train_loss_history = train(
        model, train_loader, device, model_name, lr=learning_rate, n_epochs=epochs
    )
    print(f"Training finished, final loss: {train_loss_history[-1]:.6f}", flush=True)

    print(f"\n=== Starting Testing ===", flush=True)
    test_result = test(model, test_loader, device, model_name)
    if not test_result or any(v is None for v in test_result):
        print("No trained weights found", flush=True)
    else:
        test_outputs, test_targets, test_loss = test_result
        print(f"Test loss: {test_loss:.6f}", flush=True)

    print(f"\n=== Training Complete ===", flush=True)
