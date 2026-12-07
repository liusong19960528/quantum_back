# Differential Equation Solving Help Document

This document explains the parameters, boundary value conditions, initial conditions, and discrete formats for various differential equations we solve. Finally, it describes the Schrödingerization method used. For a detailed introduction to the Schrödingerization method, please refer to [Schrödingerization](https://randbatch.com/unitarylab/Quantum_Computing_Guide.html#basic-introduction-to-schrodingerization-method).

## Equation Types

<!-- Fancy collapsible styling -->
<style>
/* Make every blockquote look like a blue callout */
blockquote {
  background: #eef6ff;
  border-left: 4px solid #3b82f6;
  padding: .75rem 1rem;
  margin: 1rem 0;
  border-radius: 8px;
}
</style>
<style>
  details.fold {
    border: 1px solid #e5e7eb;
    border-radius: 10px;
    margin: .75rem 0;
    box-shadow: 0 1px 2px rgba(0,0,0,.04);
    background: #fff;
  }
  details.fold > summary {
    list-style: none;
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: .6rem;
    padding: .85rem 1rem;
    font-weight: 700;
    font-size: 0.9rem;           /* <-- adjust size here */
    line-height: 1.2;
    user-select: none;
  }
  /* hide native markers */
  details.fold > summary::-webkit-details-marker { display: none; }
  details.fold > summary::marker { content: ""; }
  /* chevron */
  details.fold > summary::before {
    content: "▸";
    font-size: 1.05rem;
    transition: transform .18s ease;
    transform-origin: center;
  }
  details.fold[open] > summary::before { transform: rotate(90deg); }
  /* subtle open state */
  details.fold[open] { background: #fafafa; }
  details.fold .fold-content {
    padding: .5rem 1rem 1rem 2.05rem;
    font-size: 0.98rem;
  }
  /* optional: improve spacing for nested headings/lists */
  details.fold .fold-content h5, 
  details.fold .fold-content h6 { margin: .75rem 0 .35rem; }
  details.fold .fold-content p { margin: .35rem 0; }
</style>

### 1D Heat Equation
- **Mathematical expression**:

$$
\frac{\partial u}{\partial t}
\;=\;
a\,\frac{\partial^{2}u}{\partial x^{2}}
\;+\; f(x)
$$

- **Description**: It describes the process of heat conduction from high to low temperature in a medium, reflecting the diffusion law of energy through molecular thermal motion. A larger diffusion coefficient $a$ leads to faster heat conduction. It is applicable to scenarios such as temperature field calculation in metal heat treatment, thermal insulation design of building walls, and thermal loss analysis of semiconductor chips, and can predict the temperature distribution change of an object during heating or cooling.

---
#### Hamiltonian after Schrödingerization

##### I. Periodic (Fourier) quick form

$$
H
\;=\;
-\,a\,\hat{\eta}\,\otimes\,\hat{p}^2
\;\;\approx\;\;
a\,D_{\eta}\,\otimes\,D^{\Delta}.
$$

Here $\hat{\eta}$ is the auxiliary operator introduced by Schrödingerization, $D_{\eta}$ is its truncated (diagonal) discretization after Fourier embedding, and $D^{\Delta}$ is the discrete Laplacian.

> **When does this simple periodic form apply?**  
> It is valid **only if all three conditions hold**:
> 1. After discretization, the matrix representing $-i\,\partial/\partial x$ (i.e., $p$) is a **Hermitian** matrix.  
> 2. **Periodic boundary** conditions with a **symmetric difference scheme** for the spatial derivative are used.  
> 3. **Source-free** case $f=0$.  
> 
> When these are satisfied, the simplification follows from the Fourier mapping induced by the auxiliary construction, namely $\partial_x \leftrightarrow i\,x$. Otherwise, use the [general construction](#schrodinger-general).


<details class="fold">
  <summary> Parameter description</summary>
  <div class="fold-content">

- **a**: Diffusion coefficient, which determines the heat diffusion speed. It is required that $a > 0$.  
- **L**: Length of the calculation region. The default calculation region is $[0, L]$.  
- **T**: Final calculation time. The default calculation time is $[0, T]$.  
- **f**: Source term, which can be a constant (for intermediate users) or a custom function (for advanced users). It determines the distribution of the heat source.

  </div>
</details>

<details class="fold">
  <summary> Boundary Conditions</summary>
  <div class="fold-content">

Dirichlet BC
- **Mathematical expression**: $u(0, t) = g_1, u(L, t) = g_2$  
- **Description**: It directly fixes the physical quantity at the boundary to a constant value (such as temperature or displacement). For example, both ends of a metal rod are maintained at a constant temperature of 0°C, or the displacement of the fixed end of a bridge support is always 0. It is used to simulate physical systems with definite boundary values.

Periodic BC
- **Mathematical expression**: $u(0, t) = u(L, t)$  
- **Description**: The physical quantities on both sides of the boundary satisfy periodic continuity (such as $u(0,t)=u(L,t)$), similar to closing the space into a loop. It is commonly used in atmospheric circulation models (to simulate the closed boundary of global climate) or the calculation of crystal electron wave functions to eliminate artificial boundary interference.

  </div>
</details>

<details class="fold">
  <summary> Initial Condition</summary>
  <div class="fold-content">

Sine Function Initial Condition
- **Mathematical expression**: $u(x, 0) = \sin(2\pi x / L)$  
- **Description**: It sets the initial physical quantity distribution with a sine function and is suitable for simulating periodic initial disturbances, such as the initial waveform of string vibration or the periodic temperature distribution in heat conduction.  


Discontinuous Function Initial Condition
- **Mathematical expression**: $u(x, 0) = 0, \ x\in [0, L/2); \quad u(x, 0) = 1, \ x\in [L/2, L]$  
- **Description**: It uses piecewise constants to describe the initial discontinuous physical quantity and is commonly used to simulate the initial states with mutation interfaces such as shock waves and shock fronts, or the physical quantity mutation at the material interface.

  </div>
</details>

<details class="fold">
  <summary>Finite-difference scheme</summary>
  <div class="fold-content">

**Central Difference Scheme**  
- **Mathematical expression**: $\Delta u_{i} \approx \frac{\Delta t}{\Delta x^2} (u_{i+1}^{n} - 2u_{i}^{n} + u_{i-1}^{n})$  
- **Description**: It approximates the spatial derivative with the second-order difference of adjacent node values and is suitable for the uniform grid discretization of smooth physical fields, such as the calculation of temperature gradients in heat conduction problems.  
- **Parameter description**:  
  - **nx**: Number of spatial qubits, which determines the spatial discretization accuracy. The default value is 4.

  </div>
</details>


### 2D Heat Equation
- **Mathematical expression**:

$$
\frac{\partial u}{\partial t}
\;=\;
a_1\,\frac{\partial^{2}u}{\partial x^{2}}
\;+\;
a_2\,\frac{\partial^{2}u}{\partial y^{2}}
\;+\; f(x,y)
$$

- **Description**: It extends heat conduction to a two-dimensional plane, accounting for temperature gradients along both $x$ and $y$. Typical uses include thin plates, chip/PCB thermal analysis, and crustal heat-flow modeling.

---
#### Hamiltonian after Schrödingerization

##### I. Periodic (Fourier) quick form

$$
H
\;=\;
-\,\hat{\eta}\,\otimes\!\left(a_1\,\hat{p}_x^{\,2}+a_2\,\hat{p}_y^{\,2}\right)
\;\;\approx\;\;
D_{\eta}\,\otimes\!\left(a_1\,D^{\Delta}_x \;+\; a_2\,D^{\Delta}_y\right).
$$

Here $\hat{\eta}$ is the auxiliary operator introduced by Schrödingerization, $D_{\eta}$ is its truncated (diagonal) discretization after Fourier embedding, and $D^{\Delta}_{x},D^{\Delta}_{y}$ are the discrete Laplacians along $x$ and $y$.

> **When does this simple periodic form apply?**  
> It is valid **only if all three conditions hold**:
> 1) After discretization, the matrices for $-i\,\partial/\partial x$ and $-i\,\partial/\partial y$ (i.e., $p_x,p_y$) are **Hermitian**.  
> 2) **Periodic boundary** conditions are used in both directions with a **symmetric difference scheme** for the spatial derivatives.  
> 3) **Source-free** case $f=0$.  
>
> When these are satisfied, the simplification follows from the Fourier mapping induced by the auxiliary construction, namely $\partial_x \leftrightarrow i\,x$. Otherwise, use the [general construction](#schrodinger-general).

<details class="fold">
  <summary>Parameter description</summary>
  <div class="fold-content">

- **$a_1,a_2$**: Diffusion coefficients in $x$ and $y$.  
- **$L_x,L_y$**: Domain lengths; default computational domains $[0,L_x]\times[0,L_y]$.  
- **$T$**: Final simulation time $[0,T]$.  
- **$f(x,y)$**: Source term; constant (intermediate) or function (advanced).

  </div>
</details>

<details class="fold">
  <summary>Boundary Conditions</summary>
  <div class="fold-content">

Homogeneous Dirichlet BC (per side)
- **Mathematical expression**: $u|_{\partial\Omega}=0$  
- **Description**: Fixes the field value on the boundary (e.g., edges of a plate held at fixed temperature).  
  It directly fixes the physical quantity at the boundary to a constant value (such as temperature or displacement). For example, both ends of a metal rod are maintained at a constant temperature of 0°C, or the displacement of the fixed end of a bridge support is always 0. It is used to simulate physical systems with definite boundary values.

Periodic BC (per direction)
- **Mathematical expression**: $u(0,y,t)=u(L_x,y,t),\;u(x,0,t)=u(x,L_y,t)$  
- **Description**: Opposite sides are identified to remove boundary artifacts and emulate tiled/extended media.  
  The physical quantities on both sides of the boundary satisfy periodic continuity (such as $u(0,t)=u(L,t)$), similar to closing the space into a loop. It is commonly used in atmospheric circulation models (to simulate the closed boundary of global climate) or the calculation of crystal electron wave functions to eliminate artificial boundary interference.

  </div>
</details>

<details class="fold">
  <summary>Initial Condition</summary>
  <div class="fold-content">

2D Sine Function Initial Condition
- **Mathematical expression**: $u(x,y,0)=\sin(\pi x/L_x)\,\sin(\pi y/L_y)$  
- **Description**: Periodic-type perturbation suitable for plate-like diffusion tests, such as the initial waveform of string vibration or the periodic temperature distribution in heat conduction.

  </div>
</details>

<details class="fold">
  <summary>Finite-difference scheme</summary>
  <div class="fold-content">

Central Difference Scheme
- **Mathematical expression** (on a tensor grid with spacings $\Delta x,\Delta y$):

$$
\Delta u_{i,j}
\;\approx\;
\Delta t\left[
a_1\,\frac{u^{n}_{i+1,j}-2u^{n}_{i,j}+u^{n}_{i-1,j}}{(\Delta x)^2}
\;+\;
a_2\,\frac{u^{n}_{i,j+1}-2u^{n}_{i,j}+u^{n}_{i,j-1}}{(\Delta y)^2}
\right]
$$

- **Description**:  It approximates the spatial derivative with the second - order difference of adjacent node values and is suitable for the uniform grid discretization of smooth physical fields, such as the calculation of temperature gradients in heat conduction problems.
- **Parameter description**:  
  - **$n_x,n_y$**: Number of spatial qubits (log-grid size) per dimension, controlling resolution.

  </div>
</details>


### Advection Equation
- **Mathematical expression**:

$$
\frac{\partial u}{\partial t}
\;=\;
a\,\frac{\partial u}{\partial x}
$$

- **Description**: It describes the transport process of substances (such as pollutants and water vapor) with fluid motion. The velocity $a$ determines the migration direction and rate of the physical quantity. In environmental science, it can simulate the diffusion path of river pollutants with water flow. In meteorology, it is used to analyze the transport of water vapor in the atmospheric troposphere. In petroleum engineering, it describes the flow law of crude oil in the reservoir.

---
#### Hamiltonian (unitary) form

##### I. Periodic (Fourier / symmetric) quick form

$$
H \;=\; -\,a\,\hat{p}
\;\;\approx\;\;
a\,\frac{D^{\pm}}{i}.
$$

Here $\hat{p}$ is the discrete momentum operator corresponding to $-i\,\partial/\partial x$, and $D^{\pm}$ is the **symmetric (central) first-difference** matrix.

> **When does this simple form apply?**  
> It is valid **only if all the following hold**:
> 1) After discretization, the matrix for $-i\,\partial/\partial x$ (i.e., $p$) is **Hermitian** (use a **symmetric/central** difference).  
> 2) **Periodic boundary** conditions are used.
>
> **If these conditions are satisfied, the discretized dynamics is already a Schrödinger equation (no Schrödingerization needed).**  
> Otherwise, use the [general construction](#schrodinger-general) to Schrödingerize the non-Hermitian discretization.

<details class="fold">
  <summary>Parameter description</summary>
  <div class="fold-content">

- **a**: Convection velocity, which determines the wave propagation speed. The upwind scheme is related to the sign of $a$.
- **L**: Length of the calculation region. The default calculation region is $[0, L]$. 
- **T**: Final calculation time. The default calculation time is $[0, T]$.

  </div>
</details>

<details class="fold">
  <summary>Boundary Conditions</summary>
  <div class="fold-content">

Dirichlet Boundary
- **Mathematical expression**: $u(0, t) = g_1, \; u(L, t) = g_2$  
- **Description**: It directly fixes the physical quantity at the boundary to a constant value (such as temperature or displacement). For example, both ends of a metal rod are maintained at a constant temperature of 0°C, or the displacement of the fixed end of a bridge support is always 0. It is used to simulate physical systems with definite boundary values.  


Periodic Boundary
- **Mathematical expression**: $u(0, t) = u(L, t)$  
- **Description**: The physical quantities on both sides of the boundary satisfy periodic continuity, similar to closing the space into a loop. It is commonly used in atmospheric circulation models (to simulate the closed boundary of global climate) or the calculation of crystal electron wave functions to eliminate artificial boundary interference.

  </div>
</details>

<details class="fold">
  <summary>Initial Conditions</summary>
  <div class="fold-content">

Sine Function Initial Condition
- **Mathematical expression**: $u(x, 0) = \sin\!\big(2\pi x/L\big)$  
- **Description**: It sets the initial physical quantity distribution with a sine function and is suitable for simulating periodic initial disturbances, such as the initial waveform of string vibration or the periodic temperature distribution in heat conduction.  


Discontinuous Function Initial Condition
- **Mathematical expression**: $u(x, 0) = 0, \ x\in [0, L/2), \quad u(x, 0) = 1, \ x\in [L/2, L]$  
- **Description**: It uses piecewise constants to describe the initial discontinuous physical quantity and is commonly used to simulate the initial states with mutation interfaces such as shock waves and shock fronts, or the physical quantity mutation at the material interface.  


  </div>
</details>

<details class="fold">
  <summary>Discrete Formats</summary>
  <div class="fold-content">

Central Difference Scheme
- **Mathematical expression**:

$$
\Delta u_{i}
\;\approx\;
a\,\frac{\Delta t}{2\,\Delta x}\,\big(u_{i+1}^{\,n}-u_{i-1}^{\,n}\big)
$$

- **Description**: It approximates the spatial derivative with the first-order (central) difference of adjacent node values and is suitable for uniform grids of smooth fields.  
- **Parameter description**:  
  - **nx**: Number of spatial qubits, which determines the spatial discretization accuracy.

Upwind Scheme
- **Mathematical expression** (for $a>0$):
- 
$$
\Delta u_{i}
\;\approx\;
a\,\frac{\Delta t}{\Delta x}\,\big(u_{i}^{\,n}-u_{i-1}^{\,n}\big)
$$

- **Description**: It selects the upstream node value to approximate the derivative according to the convection velocity direction, which can avoid numerical oscillations in convection problems.  
- **Parameter description**:  
  - **nx**: Number of spatial qubits, which determines the spatial discretization accuracy.

  </div>
</details>


### Black–Scholes Equation
- **Description**: Core model for European option pricing. Using the risk-free rate $r$ and volatility $\sigma$, the PDE governs the time evolution of the option value $u(t,x)$ (with $x$ typically the log-price). The factor $a$ allows optional scaling in our framework.

- **Log-price form used in this doc**:

$$
\frac{\partial u}{\partial t}
\;=\;
a\!\left( r-\frac{\sigma^{2}}{2} \right)\frac{\partial u}{\partial x}
\;+\;
\frac{\sigma^{2}}{2}\,\frac{\partial^{2}u}{\partial x^{2}}
\;-\;
r\,u
$$

**Note (change of variables)**: The log-price form above is obtained from the classical one by $S=e^{x}$ with $u(t,x)=V(t,e^{x})$.

- **Classical (price-space) PDE**:

$$
\frac{\partial V}{\partial t}
\;+\;
\frac{1}{2}\,\sigma^{2} S^{2}\,\frac{\partial^{2} V}{\partial S^{2}}
\;+\;
r\,S\,\frac{\partial V}{\partial S}
\;-\;
r\,V
\;=\;0
$$



---
#### Hamiltonian after Schrödingerization (Homogenization and block form (for unitary simulation))

To absorb the right boundary condition $u_N(t)=-K e^{-rt}$, introduce an auxiliary variable $\mathbf{v}$ with

$$
\mathbf{v}_t=-r\,\mathbf{v},
\qquad
\mathbf{v}_0=\Big[0;\ldots;0;\,-K\!\left(\frac{r-\frac{\sigma^2}{2}}{2h}+\frac{\sigma^2}{2h^{2}}\right)\Big].
$$

Define the semi-discrete state $\mathbf{u}(t)$ and matrix

$$
\mathbf{A}
\;=\;
a\!\left( r-\frac{\sigma^{2}}{2} \right) D^{\pm}
\;+\;
\frac{\sigma^{2}}{2}\,D^{\Delta}
\;-\;
r\,I,
$$

then

$$
\frac{d\mathbf{u}}{dt}
=
\mathbf{A}\,\mathbf{u}
\;+\;
\mathbf{e}_N \mathbf{e}_N^{\!\top}\mathbf{v},
\qquad
\frac{d}{dt}
\begin{bmatrix}
\mathbf{u}\\[2pt]\mathbf{v}
\end{bmatrix}
=
\underbrace{
\begin{bmatrix}
\mathbf{A} & \mathbf{e}_N \mathbf{e}_N^{\!\top}\\[2pt]
\mathbf{0} & -r\,\mathbf{I}
\end{bmatrix}
}_{\displaystyle \tilde{H}_1+i\tilde{H}_2}
\begin{bmatrix}
\mathbf{u}\\[2pt]\mathbf{v}
\end{bmatrix}.
$$

Let

$$
H_1=\frac{\mathbf{A}+\mathbf{A}^{\dagger}}{2},
\qquad
H_2=\frac{\mathbf{A}-\mathbf{A}^{\dagger}}{2i}.
$$

Then the real/imaginary blocks are

$$
\tilde{H}_1
=
\ket{0}\!\bra{0}\otimes H_1
\;+\;
X\otimes\ket{1}\!\bra{1}^{\,n}
\;-\;
\ket{1}\!\bra{1}\otimes rI,
\qquad
\tilde{H}_2
=
\ket{0}\!\bra{0}\otimes H_2
\;+\;
Y\otimes\ket{1}\!\bra{1}^{\,n}.
$$

---
#### Hamiltonian

$$
H
\;=\;
\hat{\eta}\otimes\!\Big(\,|0\rangle\!\langle 0|\otimes H_1
\;-\;
|1\rangle\!\langle 1|\otimes rI
\;+\;
X\otimes |1\rangle\!\langle 1|^{n}\Big)
\;+\;
I\otimes\!\Big(\,|0\rangle\!\langle 0|\otimes H_2
\;+\;
Y\otimes |1\rangle\!\langle 1|^{n}\Big).
$$


<details class="fold">
  <summary>Parameter description</summary>
  <div class="fold-content">

- **$K$**: Strike price, which determines the stock price when exercising the right. 
- **$r$**: Risk - free interest rate, the annualized return rate of risk - free assets. 
- **$\sigma$**: Volatility, the standard deviation of the stock price change.
- **$L_1,L_2$**: Log-price domain endpoints; defaults $L_1=\log(1\mathrm{e}{-}4)$, $L_2=\log(10K)$.  
- **$T$**: Final calculation time. The default calculation time is $[0,T]$.

  </div>
</details>

<details class="fold">
  <summary>Boundary Conditions</summary>
  <div class="fold-content">

**BS – European option boundary**  
- **Mathematical expression**: $u(x,t)=-e^{x}$ as $x\to -\infty$,  $u(x,t)=-K e^{-rt}$ as $x\to +\infty$.  
- **Description**: It represents the option value limit of the underlying asset price in extreme cases in the financial model. It is used to handle the boundary conditions when the stock price approaches zero or infinity in European option pricing to ensure the rationality of the pricing.

  </div>
</details>

<details class="fold">
  <summary>Initial Condition</summary>
  <div class="fold-content">

**European put (log-price) payoff**  
- **Mathematical expression**: $u(x,0)=\max(-K,\,-e^{x})$.  
- **Description**: Terminal payoff expressed in log-price coordinates (sign-convention consistent with our semi-discretization).

  </div>
</details>

<details class="fold">
  <summary>Discrete Format</summary>
  <div class="fold-content">

Central Difference (drift + diffusion + discount)
- **Mathematical expression**:
- 
$$
\Delta u_i
\;\approx\;
\left( r-\frac{\sigma^{2}}{2}\right)
\frac{\Delta t}{2\Delta x}\big(u^{n}_{i+1}-u^{n}_{i-1}\big)
\;+\;
\frac{\sigma^{2}}{2}\,\frac{\Delta t}{(\Delta x)^2}\big(u^{n}_{i+1}-2u^{n}_{i}+u^{n}_{i-1}\big)
\;-\;
r\,\Delta t\,u^{n}_{i}.
$$

- **Description**: It approximates the first - and second - order spatial derivatives with the first - and second - order differences of adjacent node values and is suitable for the uniform grid discretization of smooth fields (depending on $\Delta t,\Delta x,r,\sigma$).  
- **Parameter**: **$n_x$** — number of spatial qubits (grid resolution).

  </div>
</details>


### 1D Elastic Wave Equation
- **Mathematical expression**:

$$
\rho\,\frac{\partial^{2} u}{\partial t^{2}}
\;=\;
(\lambda+2\mu)\,\frac{\partial^{2} u}{\partial x^{2}}
$$

- **Description**: It describes the propagation of mechanical waves (such as seismic waves and ultrasonic waves) in an elastic medium. The Lamé coefficients $\lambda$
 and $\mu$
 together with the medium density $\rho$
 determine the wave speed. In seismology, it is used to invert the internal structure of the earth. In non-destructive testing, ultrasonic waves are used to detect cracks in metal components. In petroleum exploration, seismic wave data are used to locate underground oil and gas reservoirs.
---
#### First-order velocity–stress reduction (unitary-ready form)

Introduce velocity $v=\partial_t u$ and stress $\sigma=(\lambda+2\mu)\,\partial_x u$.  
Let $c_p=\sqrt{\dfrac{\lambda+2\mu}{\rho}}$ and rescale $\tilde{\sigma}=\sigma/\sqrt{(\lambda+2\mu)\rho}$.
Then the system becomes

$$
\partial_t v \;=\; c_p\,\partial_x \tilde{\sigma},
\qquad
\partial_t \tilde{\sigma} \;=\; c_p\,\partial_x v.
$$

This already has the form of a skew-Hermitian generator (up to $i$), hence admits direct unitary simulation under the conditions below.

---
#### Hamiltonian (unitary) form

##### I. Periodic (Fourier / symmetric) quick form

$$
H
\;=\;
-\,c_p\Big(\,|0\rangle\!\langle 1| \otimes \hat{p}
\;+\;
|1\rangle\!\langle 0| \otimes \hat{p}\Big)
\;\;\approx\;\;
c_p\Big(\,|0\rangle\!\langle 1| \otimes \tfrac{D^{\pm}}{i}
\;+\;
|1\rangle\!\langle 0| \otimes \tfrac{D^{\pm}}{i}\Big).
$$

Here $\hat{p}$ is the discrete momentum for $-i\,\partial/\partial x$, and $D^{\pm}$ is the **symmetric (central) first-difference** matrix.

<details class="fold">
  <summary>Parameter description</summary>
  <div class="fold-content">

- **$\rho$**: Medium density, which affects the wave propagation speed.  
- **$\lambda$**: First Lamé parameter.  
- **$\mu$**: Second Lamé parameter (shear modulus).  
- **$L$**: Domain length with computational interval $[0,L]$.  
- **$T$**: Final simulation time with interval $[0,T]$.

  </div>
</details>

<details class="fold">
  <summary>Boundary Conditions</summary>
  <div class="fold-content">

Periodic Boundary
- **Mathematical expression**: $u(0,t)=u(L,t)$ (and likewise for $v,\sigma$).  
- **Description**: The physical quantities on both sides of the boundary satisfy periodic continuity, similar to closing the space into a loop. It is commonly used in atmospheric circulation models (to simulate the closed boundary of global climate) or the calculation of crystal electron wave functions to eliminate artificial boundary interference.

  </div>
</details>

<details class="fold">
  <summary>Initial Conditions</summary>
  <div class="fold-content">

**Velocity–stress initialization**  
- **Mathematical expression**: $v(x,0)=0,\quad \sigma(x,0)=\exp\!\big(-(x-x_0)^{5}\big)$ (choose $x_0$ inside the domain).  
- **Description**: Sets the initial velocity of the elastic medium to 0 and the stress to a Gaussian distribution, simulating the initial state of an elastic wave excited by local stress, such as the initial condition of a seismic wave source or material percussion.

  </div>
</details>

<details class="fold">
  <summary>Discrete Format</summary>
  <div class="fold-content">

Central Difference Scheme (first-order system)
- **Mathematical expression** (uniform grid with spacing $\Delta x$ and step $\Delta t$):

$$
\Delta v_i
\;\approx\;
c_p\,\frac{\Delta t}{2\Delta x}\,\big(\tilde{\sigma}^{\,n}_{i+1}-\tilde{\sigma}^{\,n}_{i-1}\big),
\qquad
\Delta \tilde{\sigma}_i
\;\approx\;
c_p\,\frac{\Delta t}{2\Delta x}\,\big(v^{\,n}_{i+1}-v^{\,n}_{i-1}\big).
$$

- **Description**: It approximates the spatial derivative with the difference of adjacent node values and is suitable for the uniform grid discretization of smooth physical fields.  
- **Parameters**: **$n_x$** — number of spatial qubits (grid resolution per field).

  </div>
</details>


### One - Dimensional Burgers' Equation
- **Mathematical expression**:

 $$ 
\frac{\partial u}{\partial t}
\;+\;
u\,\frac{\partial u}{\partial x}
\;=\;
\nu\,\frac{\partial^{2}u}{\partial x^{2}}
$$ 

- **Description**: It describes the wave behavior under the combined action of nonlinear convection and viscous diffusion. It is a basic model for simulating the formation of shock waves in fluid mechanics. The parameter $\nu$ represents the kinematic viscosity coefficient, which controls the intensity of the diffusion effect. When $\nu = 0$, the equation degenerates into the inviscid Burgers' equation, and discontinuous shock waves may appear in the solution. When $\nu>0$, the viscous effect makes the shock wave transition to a smooth traveling-wave solution.

- **Equation pre-processing**:

Level set method: Take different level values $l$ within the expected value range and transform the nonlinear equation into a higher-dimensional linear Liouville equation.

Define the level set function $\phi(t,x,p=u(t,x))=0$. For each level value $l$, solve

 $$ 
\partial_t \phi \;+\; l \nabla_x \phi \;=\; 0,
\qquad
\phi(0,x,l)=\delta\!\big(l-u(0,x)\big),
$$ 

and reconstruct

 $$ 
u(t,x)
\;=\;
\frac{\displaystyle \int l\,\phi(t,x,l)\,dl}{\displaystyle \int \phi(t,x,l)\,dl}.
$$ 

---

#### Hamiltonian after Schrödingerization

 $$ 
H \;=\; l\,\hat{p}\;-\;\nu\,\hat{p}^{\,2}
$$ 

> **When does this simple form apply?**  
> It is valid **only if all the following hold**:
> 1) After discretization, the matrix for $-i\,\partial/\partial x$ (i.e., $p$) is **Hermitian** (use a **symmetric/central** difference).  
> 2) **Periodic boundary** conditions are used.
>
> **If these conditions are satisfied, the discretized dynamics is already a Schrödinger equation (no Schrödingerization needed).**  
> Otherwise, use the [general construction](#schrodinger-general) to Schrödingerize the non-Hermitian discretization.

<details class="fold">
  <summary>Parameter description</summary>
  <div class="fold-content">

- **$\nu$**: Diffusion coefficient (kinematic viscosity).  
- **L**: Length of the calculation region; computational domain $[0,L]$.  
- **T**: Final calculation time; time interval $[0,T]$.

  </div>
</details>

<details class="fold">
  <summary>Boundary Conditions</summary>
  <div class="fold-content">

Homogeneous Dirichlet Boundary  
- **Mathematical expression**: $u(0,t)=g_1,\;u(L,t)=g_2$  
- **Description**: Fixes the physical quantity at the boundary to constant values.

Periodic Boundary  
- **Mathematical expression**: $u(0,t)=u(L,t)$  
- **Description**: Enforces periodic continuity to eliminate boundary artifacts.

  </div>
</details>

<details class="fold">
  <summary>Initial Conditions</summary>
  <div class="fold-content">

Sine Function Initial Condition  
- **Mathematical expression**:  $u(x,0)=b\,\sin\!\big(2\pi(x+c)/L\big)$  
- **Description**: Periodic initial disturbance.

Discontinuous Function Initial Condition  
- **Mathematical expression**: 

 $$ 
u(x,0)=
\begin{cases}
b, & x\in[0,L/2),\\
c, & x\in[L/2,L].
\end{cases}
$$ 

- **Description**: Piecewise constant jump to probe shock formation and viscous smoothing.

Gaussian Initial Condition  
- **Mathematical expression**:  $u(x,0)=e^{-(x-L/2)^2}$  
- **Description**: Exhibits nonlinear steepening and viscous smoothing.

  </div>
</details>

<details class="fold">
  <summary>Discrete Formats</summary>
  <div class="fold-content">

Central Difference Scheme  
- **Mathematical expression**: 

 $$ 
\Delta u_{i}
\;\approx\;
-\,l\,\frac{\Delta t}{2 \Delta x}\,\big(u_{i+1}^{n}-u_{i-1}^{n}\big)
\;+\;
\frac{\Delta t}{\Delta x^2}\,\big(u_{i+1}^{n}+u_{i-1}^{n}-2u_i^{n}\big)
$$ 

- **Description**: Central differences for convection and diffusion on a uniform grid.  
- **Parameter description**:  
  - **nx**: Number of spatial qubits, which determines the spatial discretization accuracy.

Upwind Scheme  
- **Mathematical expression**:

 $$ 
\Delta u_{i}
\;\approx\;
-\,l\,\frac{\Delta t}{\Delta x}\,\big(u_{i}^{n}-u_{i-1}^{n}\big)
\;+\;
\frac{\Delta t}{\Delta x^2}\,\big(u_{i+1}^{n}+u_{i-1}^{n}-2u_i^{n}\big),
\quad l<0
$$ 

- **Description**: Upwind for the convective term to avoid numerical oscillations; central for diffusion.  
- **Parameter description**:  
  - **nx**: Number of spatial qubits, which determines the spatial discretization accuracy.

  </div>
</details>


## <h2 id="schrodinger-general"> General [Schrödingerisation](https://randbatch.com/unitarylab/Quantum_Computing_Guide.html#basic-introduction-to-schrodingerization-method) procedure for mapping to unitary dynamics</h2>

**Space semi-discretization (method of lines).** Build the state vector  
$\mathbf{u}(t)=\big(u(x_0,t),\ldots,u(x_{N-1},t)\big)^{\top}$ and obtain

$$
\dot{\mathbf{u}}(t)\;=\;A\,\mathbf{u}(t)\;+\;\mathbf{v},
$$

where $A$ comes from the chosen spatial discretization/boundary treatment and $\mathbf{v}$ collects inhomogeneous/source terms.

**Augment to a homogeneous linear system (diagonal inhomogeneity).**  
Use a vector of ones $\mathbf{1}_N=(1,\ldots,1)^{\top}$ and set

$$
\mathbf{w}(t)=
\begin{bmatrix}
\mathbf{u}(t)\\[2pt]
\mathbf{1}_N
\end{bmatrix},
\qquad
\dot{\mathbf{w}}(t)
\;=\;
S\,\mathbf{w}(t),
\quad
S \;=\;
\begin{bmatrix}
A & B\\[2pt]
\mathbf{0} & \mathbf{0}
\end{bmatrix},
$$

with **$B=\mathrm{diag}(v_0,\dots,v_{N-1})$** so that $B\,\mathbf{1}_N=\mathbf{v}$.

**Split and Schrödingerize.** Define

$$
S_1=\frac{S+S^{\dagger}}{2},
\qquad
S_2=\frac{S-S^{\dagger}}{2i},
$$

introduce the auxiliary continuous variable and move to its Fourier-conjugate domain so the evolution is unitary. The resulting Hamiltonian has the standard block structure

$$
H_{\text{general}}
\;=\;
S_1 \otimes x_{\xi} \;+\; S_2 \otimes \mathbf{1}_{\xi},
$$

with explicit blocks

$$
S_1=\begin{pmatrix}
\frac{A+A^{\dagger}}{2} & B/2\\[4pt]
B/2 & 0
\end{pmatrix},
\qquad
S_2=\begin{pmatrix}
\frac{A-A^{\dagger}}{2i} & B/(2i)\\[4pt]
-\;B/(2i) & 0
\end{pmatrix}.
$$

## Boundary Conditions

### Homogeneous Dirichlet Boundary
- **Mathematical expression**: $u(0, t) = g_1, u(L, t) = g_2$
- **Description**: It directly fixes the physical quantity at the boundary to a constant value (such as temperature or displacement). For example, both ends of a metal rod are maintained at a constant temperature of 0°C, or the displacement of the fixed end of a bridge support is always 0. It is used to simulate physical systems with definite boundary values.
- **Currently supported equations**: Heat equation, Advection equation, Burgers' equation
- **Parameter description**:
    - **g1**: Constant value at the left boundary, fixed at 0.
    - **g2**: Constant value at the right boundary, fixed at 0.

### Constant Dirichlet Boundary
- **Mathematical expression**: $u(0, t) = g_1, u(L, t) = g_2$
- **Description**: It directly fixes the physical quantity at the boundary to a constant value (such as temperature or displacement). For example, both ends of a metal rod are maintained at a constant temperature of 0°C, or the displacement of the fixed end of a bridge support is always 0. It is used to simulate physical systems with definite boundary values.
- **Currently supported equations**: Under development, will be supported soon.
- **Parameter description**:
    - **g1**: Constant value at the left boundary, default value is 0.
    - **g2**: Constant value at the right boundary, default value is 0.

### Periodic Boundary
- **Mathematical expression**: $u(0, t) = u(L, t)$
- **Currently supported equations**: Heat equation, Advection equation, Elastic wave equation, Burgers' equation
- **Description**: The physical quantities on both sides of the boundary satisfy periodic continuity (such as $u(0,t)=u(L,t)$), similar to closing the space into a loop. It is commonly used in atmospheric circulation models (to simulate the closed boundary of global climate) or the calculation of crystal electron wave functions to eliminate artificial boundary interference.


### Constant Neumann Boundary
- **Mathematical expression**: $\frac{\partial u}{\partial x}(0, t) = g_1, \frac{\partial u}{\partial x}(L, t) = g_2$
- **Description**: It specifies the gradient of the physical quantity at the boundary to be a constant (such as heat flux density or stress). For example, the heat flux density of an adiabatic boundary is 0 (the temperature gradient is 0), or the normal velocity of a sound wave on a rigid wall is 0. It is suitable for describing the energy/momentum transfer constraints at the boundary.
- **Currently supported equations**: Under development, will be supported soon.
- **Parameter description**:
    - **g1**: Derivative value at the left boundary, default value is 0.
    - **g2**: Derivative value at the right boundary, default value is 0.

### BS - European Option Boundary
- **Mathematical expression**: $u(x, t) = -e^{x}, \ x \to -\infty, \quad u(x, t) = -Ke^{-rt}, \ x \to +\infty$
- **Currently supported equations**: Black - Scholes equation
- **Description**: It represents the option value limit of the underlying asset price in extreme cases in the financial model ($u=-e^x$ when $x\rightarrow -\infty$ and $u=-Ke^{-rt}$ when $x\rightarrow +\infty$). It is used to handle the boundary conditions when the stock price approaches zero or infinity in European option pricing to ensure the rationality of the pricing.


### Non - homogeneous Dirichlet Boundary
- **Mathematical expression**: $u(0, t) = g_1(t), u(L, t) = g_2(t)$
- **Description**: The physical quantity at the boundary changes dynamically with time (such as $u(0,t)=b \sin(t)$). For example, the temperature of the engine cylinder wall changes periodically according to a sine law, or the potential of the conductor boundary fluctuates in an alternating electric field. It is suitable for simulating time - varying boundary scenarios.
- **Currently supported equations**: Under development, will be supported soon.
- **Parameter description**:
    - **g1(t)**: Non - homogeneous function at the left boundary, $g_1(t) = b \sin(t)$, the default value of $b$ is 1.
    - **g2(t)**: Non - homogeneous function at the right boundary, $g_2(t) = c \sin(t)$, the default value of $c$ is 1.

## Initial Conditions

### Sine Function Initial Condition
- **Mathematical expression**: $u(x, 0) = b \sin(2\pi(x + c) / L)$
- **Description**: It sets the initial physical quantity distribution with a sine function and is suitable for simulating periodic initial disturbances, such as the initial waveform of string vibration or the periodic temperature distribution in heat conduction.
- **Currently supported equations**: Heat equation, Advection equation, Burgers' equation
- **Parameter description**:
    - **b**: Amplitude of the sine function, default value is 1.
    - **c**: Phase of the sine function, default value is 0.
    - **Currently fixed parameters, will support custom parameters soon.**

### Discontinuous Function Initial Condition
- **Mathematical expression**: $u(x, 0) = b, \ x\in [0, L/2), \quad u(x, 0) = c, \ x\in [L/2, L]$
- **Description**: It uses piecewise constants to describe the initial discontinuous physical quantity and is commonly used to simulate the initial states with mutation interfaces such as shock waves and shock fronts, or the physical quantity mutation at the material interface.
- **Currently supported equations**: Heat equation, Advection equation, Burgers' equation
- **Parameter description**:
    - **b**: Left - hand value of the discontinuous function, default value is 0.
    - **c**: Right - hand value of the discontinuous function, default value is 1.
    - **Currently fixed parameters, will support custom parameters soon.**

### BS - European Option Initial Condition
- **Mathematical expression**: $u(x, 0) = \max(-K, -e^{x})$
- **Description**: Initial value of the European option.
- **Currently supported equations**: Black - Scholes equation

### Elastic Wave Equation Initial Condition
- **Mathematical expression**: $v(x, 0) = 0, \quad \sigma(x,0) = \exp(-(x - 5)^5)$
- **Description**: It sets the initial velocity of the elastic medium to 0 and the stress to a Gaussian distribution, simulating the initial state of an elastic wave excited by local stress, such as the initial condition of a seismic wave source or material percussion.
- **Currently supported equations**: Elastic wave equation

### Custom Initial Function
- **Mathematical expression**: $u(x, 0) = u_0(x)$
- **Currently supported equations**: Under development, will be supported soon.
- **Parameter description**:
    - **u0(x)**: Custom initial condition function, $u_0(x) = c \sin(x)$, the default value of $c$ is 1.

### Custom Initial Quantum State
- **Mathematical expression**: $u(0) = \left\| \psi \right\rangle$
- **Currently supported equations**: Under development, will be supported soon.
- **Parameter description**:
    - **ψ**: Initial quantum state, $\left\| \psi \right\rangle = c * \left| 00000001 \right\rangle$, the default value of $c$ is 1.

## Discrete Formats

### Central Difference Scheme
- **Mathematical expression**: $\Delta u_{i} \approx \frac{\Delta t}{\Delta x^2} (u_{i+1}^{n} - 2u_{i}^{n} + u_{i-1}^{n})$
- **Description**: It approximates the spatial derivative with the second - order difference of adjacent node values and is suitable for the uniform grid discretization of smooth physical fields, such as the calculation of temperature gradients in heat conduction problems.
- **Currently supported equations**: Heat equation, Advection equation, Black - Scholes equation, Elastic wave equation, Burgers' equation
- **Parameter description**:
    - **nx**: Number of spatial qubits, which determines the spatial discretization accuracy. The default value is 4.

### Upwind Scheme
- **Mathematical expression**: $\Delta u_{i} \approx \frac{\Delta t}{\Delta x} (u_{i}^{n} - u_{i-1}^{n}), a > 0$
- **Description**: It selects the upstream node value to approximate the derivative according to the convection velocity direction, which can avoid numerical oscillations in convection problems. It is commonly used in the simulation of directional transport such as river pollutant diffusion and atmospheric convection.
- **Currently supported equations**: Advection equation, Burgers' equation
- **Parameter description**:
    - **nx**: Number of spatial qubits, which determines the spatial discretization accuracy. The default value is 4.


## Schrödingerization Methods
### Schrödingerization + Classical Implementation
- **Mathematical expression**: $U = \exp(-iHt) = \exp(-i (\eta H_1 + H_2) t)$
- **Description**: It maps the classical partial differential equation to the quantum Schrödinger equation and realizes quantum simulation by truncating the momentum space ($R = 4$) and using auxiliary qubits ($n_a = 5$). It is suitable for the classical approximate solution of quantum heat conduction or quantum transport problems. After discretization, the evolution operator $\exp(-iHt)$ is directly obtained through **classical calculation**, for example, using the `scipy.linalg.expm` function.
- **Currently supported equations**: Heat equation, Advection equation, Black - Scholes equation, Elastic wave equation, Burgers' equation
- **Parameter description**:
    - **R**: Truncation region, which determines the maximum truncation value of $p$. The default value is 4.
    - **na**: Number of auxiliary qubits, which determines the discrete accuracy of $p$. The default value is 5.
    - **eps**: Simulation accuracy, which determines the target accuracy of the quantum circuit. The default value is 0.0001.
    - **p**: Measurement point, which determines the measurement point of $p$ at the end of the circuit. The default value is 0.
    - **order**: Smoothness of the initial condition. The better the smoothness, the higher the convergence. The default value is 1.

### Schrödingerization + Lie - Trotter
- **Mathematical expression**: $U \approx \left( \sum_{k = 0}^{N_p-1} U_{1}^{k - N_p/2}\left( \frac{\tau}{R} \right) \otimes |k\rangle \langle k| \right) \left( U_{2}(\tau) \otimes \mathbf{I} \right)$
- **Description**: It uses the Lie - Trotter decomposition to split the complex Hamiltonian into commutable terms and evolves step - by - step with a time step of $dt = 0.05$. It is suitable for the numerical simulation of quantum many - body systems or time - dependent quantum systems. Improving the time discretization accuracy can improve the final accuracy. Here, $U_1(t)=\exp(-iH_1t)$ and $U_2(t)=\exp(-iH_2t)$ are the Hamiltonian simulations of the sub - matrices respectively, and can be applied to the Hamiltonian simulation of the difference operator. [HJLZ2024](https://doi.org/10.22331/q-2024-12-12-1563)
- **Currently supported equations**: Heat equation, Advection equation, Black - Scholes equation, Elastic wave equation, Burgers' equation
- **Parameter description**:
    - **R**: Truncation region, which determines the maximum truncation value of $p$. The default value is 4.
    - **na**: Number of auxiliary qubits, which determines the discrete accuracy of $p$. The default value is 5.
    - **eps**: Simulation accuracy, which determines the target accuracy of the quantum circuit. The default value is 0.0001.
    - **p**: Measurement point, which determines the measurement point of $p$ at the end of the circuit. The default value is 0.
    - **dt**: Time step, which determines the time discretization accuracy. The default value is 0.05.
    - **order**: Smoothness of the initial condition. The better the smoothness, the higher the convergence. The default value is 1.

### Schrödingerization + Block - encoding
- **Mathematical expression**: $U\approx e^{i\phi_{1}(2\widetilde{\Pi} - I)} U_H \prod_{j = 1}^{(n - 1)/2} \left( e^{i\phi_{2j}(2\Pi - I)} U_H^{\dagger} e^{i\phi_{2j+1}(2\widetilde{\Pi} - I)} U_H \right)$
- **Description**: It represents the Hamiltonian through the quantum block - encoding technology, and then uses quantum signal processing ([QSP](https://doi.org/10.22331/q-2019-07-12-163)) or quantum singular value transformation ([QSVT](https://doi.org/10.1145/3313276.3316366)) to obtain the Hamiltonian evolution operator.
- **Currently supported equations**: Heat equation (without source term)
- **Parameter description**:
    - **R**: Truncation region, which determines the maximum truncation value of $p$. The default value is 4.
    - **na**: Number of auxiliary qubits, which determines the discrete accuracy of $p$. The default value is 5.
    - **eps**: Simulation accuracy, which determines the target accuracy of the quantum circuit. The default value is 0.0001.
    - **p**: Measurement point, which determines the measurement point of $p$ at the end of the circuit. The default value is 0.
    - **order**: Smoothness of the initial condition. The better the smoothness, the higher the convergence. The default value is 1.