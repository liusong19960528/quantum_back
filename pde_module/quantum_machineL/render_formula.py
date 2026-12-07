import os
import sys
import matplotlib.pyplot as plt
from matplotlib import rc, rcParams

# Settings from LatexRender.py
rc("mathtext", fontset="cm")
rc("savefig", dpi=300)
rc("figure", dpi=300)
if sys.platform == "win32":
    rcParams["font.family"] = "sans-serif"
    rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica"]


def render_one_formula(formula: str, output_path: str) -> None:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    figure, axis = plt.subplots(figsize=(18, 2.2), dpi=300)
    axis.axis("off")
    # Smaller font, centered text
    axis.text(0.5, 0.5, formula, fontsize=48, ha="center", va="center", color="white")
    # Save with more padding
    figure.savefig(
        output_path,
        dpi=300,
        transparent=True,
        bbox_inches="tight",
        pad_inches=0.5,
        facecolor="none",
        edgecolor="none",
    )
    plt.close(figure)


if __name__ == "__main__":
    formula = r"$\frac{\partial u}{\partial t}+u\frac{\partial u}{\partial x}=a\frac{\partial^2u}{\partial x^2}, u(0,x)=u_0(x)$"
    formula1 = r"$\frac{\partial u}{\partial t}+a\frac{\partial u}{\partial x}=0, u(0,x)=u_0(x)$"
    formula2 = r"$\frac{\partial u}{\partial t}=a\frac{\partial^2u}{\partial x^2}, u(0,x)=u_0(x)$"

    render_one_formula(formula, "./quantum_machineL/assets/image/Burgers.png")
    render_one_formula(formula1, "./quantum_machineL/assets/image/Advection.png")
    render_one_formula(formula2, "./quantum_machineL/assets/image/Heat.png")
