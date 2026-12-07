"""
QDeepONet result visualization (advection).
Visualizes predictions of a trained QDeepONet and saves the figure.
"""

# pyright: reportUndefinedVariable=false, reportMissingImports=false

import sympy
import numpy as np
import matplotlib

matplotlib.use("Agg")  # non-interactive backend
import matplotlib.pyplot as plt
from train import get_dataloader, test, QuantumDataset
from qDeepONet_pl import QDeepONet
import torch
import os
import re
import scipy.sparse as sp
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))


def solve_advection_pde(u0, a=1.0):
    """
    Solve advection equation: ∂u/∂t + c∂u/∂x = 0
    Using upwind finite difference scheme with periodic boundary conditions.
    """
    n_points = u0.shape[0]

    x = np.linspace(0, 1, n_points, dtype=np.float32)
    dx = x[1] - x[0]

    # Time stepping parameters
    t_final = 1.0
    dt = 1 * dx / abs(a) if a != 0 else 0.01
    num_t = int(t_final / dt)

    ans = []
    ans.append(u0)

    # Upwind scheme
    for j in range(num_t):
        u_prev = ans[-1].copy()
        u_new = np.zeros_like(u_prev, dtype=np.float32)

        if a > 0:
            # Backward difference for positive advection
            for i in range(n_points):
                if i == 0:
                    u_new[i] = u_prev[i] - a * dt / dx * (u_prev[i] - u_prev[-1])
                else:
                    u_new[i] = u_prev[i] - a * dt / dx * (u_prev[i] - u_prev[i - 1])
        elif a < 0:
            # Forward difference for negative advection
            for i in range(n_points):
                if i == n_points - 1:
                    u_new[i] = u_prev[i] - a * dt / dx * (u_prev[0] - u_prev[i])
                else:
                    u_new[i] = u_prev[i] - a * dt / dx * (u_prev[i + 1] - u_prev[i])
        else:
            u_new = u_prev

        ans.append(u_new)

    u = np.concatenate(ans, axis=0)
    return u


def string_to_function(expression):
    x = sympy.Symbol("x")
    simplified_expr = sympy.simplify(expression)
    return sympy.lambdify(x, simplified_expr, "numpy")


# Config
model_name = "advection"
folder_path = "result"

fun_name = "{fun_name}"

a = {a}

# Data
num_cal = {num_cal}
num_sensors = num_cal
n_points = num_sensors

x_cal = np.linspace(0, 1, num_cal)

try:
    f = string_to_function(fun_name)
    v_cal = f(x_cal)
    print(f"Parsed expression: {fun_name}")
except Exception as e:
    print(f"Failed to parse expression: {e}; fallback to sin(pi*x)")
    v_cal = np.sin(np.pi * x_cal)

x = x_cal[:: int(num_cal / num_sensors)]
v = v_cal[:: int(num_cal / num_sensors)]

# Solve advection equation and take final state
u_series = solve_advection_pde(v.astype(np.float32), a)
u = u_series[-n_points:]

# Build inputs
targets = u.reshape(-1, 1)
branch_inputs = np.repeat(np.expand_dims(v, 0), n_points, axis=0)
trunk_inputs = np.expand_dims(x, 1)

trunk_inputs = np.ones((n_points, 2), dtype=np.float32)
trunk_inputs[:, 0] = x

print("=== Data shapes ===")
print(f"Branch inputs shape: {branch_inputs.shape}")
print(f"Trunk inputs shape: {trunk_inputs.shape}")
print(f"Targets shape: {targets.shape}")

# Model & Test

test_dataset = QuantumDataset(branch_inputs, trunk_inputs, targets)
_, test_loader = get_dataloader(None, test_dataset, num_sensors)

branch_input_size = {branch_input_size}
trunk_input_size = {trunk_input_size}
n_branch_layers = {n_branch_layers}
n_trunk_layers = {n_trunk_layers}
n_hidden_layers = {n_hidden_layers}
n_qubits = {n_qubits}
init_coff = {init_coff}
use_TF = {use_TF}
scale = {scale}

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

device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
print(f"Device: {device}")

print("\n=== Inference ===")
outputs, targets, loss = test(model, test_loader, device, model_name)

if outputs is None or targets is None or loss is None:
    print("\n=== Error ===")
    print("Model weights not found. Train first, then run inference.")
    exit(1)

print("\n=== Test summary ===")
print(f"Test loss: {loss:.6f}")
print(f"Prediction range: [{outputs.min():.4f}, {outputs.max():.4f}]")
print(f"Ground truth range: [{targets.min():.4f}, {targets.max():.4f}]")

# Visualization & Save

import platform


def setup_chinese_font():
    """Configure cross-platform font settings."""
    system = platform.system()

    if system == "Darwin":  # macOS
        fonts = ["PingFang SC", "Arial Unicode MS", "STHeiti", "Heiti TC", "Arial"]
    elif system == "Linux":
        fonts = [
            "WenQuanYi Zen Hei",
            "Noto Sans CJK SC",
            "Droid Sans Fallback",
            "DejaVu Sans",
            "Arial",
        ]
    else:  # Windows
        fonts = ["SimHei", "Microsoft YaHei", "SimSun", "Arial"]

    plt.rcParams["font.sans-serif"] = fonts
    plt.rcParams["axes.unicode_minus"] = False  # show minus signs correctly


setup_chinese_font()

plt.figure(figsize=(10, 6))

plt.plot(
    x,
    outputs.numpy().flatten(),
    "b-",
    linewidth=2,
    label="QDeepONet Prediction",
    marker="o",
    markersize=3,
)
plt.plot(
    x,
    targets.numpy().flatten(),
    "r--",
    linewidth=2,
    label="Analytical (Ground Truth)",
    marker="s",
    markersize=3,
)

plt.xlabel("x", fontsize=12)
plt.ylabel("u(x,t)", fontsize=12)
plt.title(f"Advection PDE Prediction - IC: {fun_name}", fontsize=14, fontweight="bold")

plt.grid(True, alpha=0.3)
plt.legend(fontsize=11, loc="best")

textstr = (
    f"Test loss: {loss:.6f}\nEquation: advection\nIC: {fun_name}\nPoints: {len(x)}"
)
props = dict(boxstyle="round", facecolor="wheat", alpha=0.8)
plt.text(
    0.02,
    0.98,
    textstr,
    transform=plt.gca().transAxes,
    fontsize=10,
    verticalalignment="top",
    bbox=props,
)

plt.tight_layout()

os.makedirs(folder_path, exist_ok=True)
# sanitize filename (Windows)
safe_fun_name = re.sub(r'[<>:"/\\|?*()]', "_", fun_name)
save_path = f"{folder_path}/{model_name}_{safe_fun_name}.png"
plt.savefig(save_path, dpi=300, bbox_inches="tight")
print("\n=== Figure saved ===")
print(f"Path: {save_path}")

plt.close()

print("\n=== Numerical summary ===")
mse = np.mean((outputs.numpy() - targets.numpy()) ** 2)
mae = np.mean(np.abs(outputs.numpy() - targets.numpy()))
print(f"MSE: {mse:.8f}")
print(f"MAE: {mae:.8f}")
print(f"Relative error (%): {(mae/np.mean(np.abs(targets.numpy())))*100:.2f}%")
