# Differential Equation Solving Help Document

This document explains the parameters, boundary value conditions, initial conditions, and discrete formats for various differential equations we solve. Finally, it describes the Schrödingerization method used. For a detailed introduction to the Schrödingerization method, please refer to [schrödingerization](https://randbatch.com/unitarylab/Quantum_Computing_Guide.html#basic-introduction-to-schrodingerization-method).

## Equation Types

### Heat Equation
- **Mathematical expression**: $\frac{\partial u}{\partial t} = a \frac{\partial^2 u}{\partial x^2} + f(x)$
- **Description**: It describes the process of heat conduction from high to low temperature in a medium, reflecting the diffusion law of energy through molecular thermal motion. A larger diffusion coefficient $a$ leads to faster heat conduction. It is applicable to scenarios such as temperature field calculation in metal heat treatment, thermal insulation design of building walls, and thermal loss analysis of semiconductor chips, and can predict the temperature distribution change of an object during heating or cooling.
- **Hamiltonian after Schrödingerization**: $H = - a \hat{\eta} \otimes \hat{p}^2 \approx a D_{\eta} \otimes D^{\Delta}$ (After Schrödingerization, $H_2 = 0$, and $U_2 = 0$ in Hamiltonian simulation).
#### Parameter description:
- **a**: Diffusion coefficient, which determines the heat diffusion speed. It is required that $a > 0$, and the default value is 0.1.
- **L**: Length of the calculation region. The default calculation region is $[0, L]$, and the default value is 17.
- **T**: Final calculation time. The default calculation time is $[0, T]$, and the default value is 1.
- **f**: Source term, which can be a constant (for intermediate users) or a custom function (for advanced users). It determines the distribution of the heat source, and the default value is 0.

#### Boundary Conditions
##### Homogeneous Dirichlet Boundary
- **Mathematical expression**: $u(0, t) = g_1, u(L, t) = g_2$
- **Description**: It directly fixes the physical quantity at the boundary to a constant value (such as temperature or displacement). For example, both ends of a metal rod are maintained at a constant temperature of 0°C, or the displacement of the fixed end of a bridge support is always 0. It is used to simulate physical systems with definite boundary values.
- **Parameter description**:
    - **g1**: Constant value at the left boundary, fixed at 0.
    - **g2**: Constant value at the right boundary, fixed at 0.

##### Periodic Boundary
- **Mathematical expression**: $u(0, t) = u(L, t)$
- **Description**: The physical quantities on both sides of the boundary satisfy periodic continuity (such as $u(0,t)=u(L,t)$), similar to closing the space into a loop. It is commonly used in atmospheric circulation models (to simulate the closed boundary of global climate) or the calculation of crystal electron wave functions to eliminate artificial boundary interference.

#### Initial Conditions
##### Sine Function Initial Condition
- **Mathematical expression**: $u(x, 0) = b \sin(2\pi(x + c) / L)$
- **Description**: It sets the initial physical quantity distribution with a sine function and is suitable for simulating periodic initial disturbances, such as the initial waveform of string vibration or the periodic temperature distribution in heat conduction.
- **Parameter description**:
    - **b**: Amplitude of the sine function, fixed at 1.
    - **c**: Phase of the sine function, fixed at 0.

##### Discontinuous Function Initial Condition
- **Mathematical expression**: $u(x, 0) = b, \ x\in [0, L/2), \quad u(x, 0) = c, \ x\in [L/2, L]$
- **Description**: It uses piecewise constants to describe the initial discontinuous physical quantity and is commonly used to simulate the initial states with mutation interfaces such as shock waves and shock fronts, or the physical quantity mutation at the material interface.
- **Parameter description**:
    - **b**: Left - hand value of the discontinuous function, fixed at 0.
    - **c**: Right - hand value of the discontinuous function, fixed at 1.

#### Discrete Format
Central Difference Scheme
- **Mathematical expression**: $\Delta u_{i} \approx \frac{\Delta t}{\Delta x^2} (u_{i+1}^{n} - 2u_{i}^{n} + u_{i-1}^{n})$
- **Description**: It approximates the spatial derivative with the second - order difference of adjacent node values and is suitable for the uniform grid discretization of smooth physical fields, such as the calculation of temperature gradients in heat conduction problems.
- **Parameter description**:
    - **nx**: Number of spatial qubits, which determines the spatial discretization accuracy. The default value is 4.


### 2D Heat Equation
- **Mathematical expression**: $\frac{\partial u}{\partial t} = a_1 \frac{\partial^2 u}{\partial x^2} + a_2 \frac{\partial^2 u}{\partial y^2}$
- **Description**: It extends heat conduction to a two - dimensional plane, considering the influence of temperature gradients in both the $x$ and $y$ directions simultaneously. It is applicable to planar structures such as thin plates and integrated circuit boards. For example, it can be used to analyze the temperature field distribution of multiple heat sources on a circuit board to optimize the heat dissipation design, or to simulate the two - dimensional heat flow distribution in the earth's crust to study geothermal resources.
- **Hamiltonian after Schrödingerization**: $H = -\hat{\eta} \otimes \left( a_1 \hat{p}_x^2 + a_2 \hat{p}_y^2 \right) \approx D_{\eta} \otimes \left(a_1 (D^{\pm})^2 \otimes I + a_2 I \otimes (D^{\pm})^2 \right)$ (After Schrödingerization, $H_2 = 0$, and $U_2 = 0$ in Hamiltonian simulation).

#### Parameter description:
- **a**: Diffusion coefficient. The default values in both the $x$ and $y$ directions are 0.1.
- **L**: Length of the calculation region. The default calculation region is $[0, L]$, and the default value is 17.
- **T**: Final calculation time. The default calculation time is $[0, T]$, and the default value is 1.

#### Boundary Conditions
##### Homogeneous Dirichlet Boundary
- **Mathematical expression**: $u(0, t) = g_1, u(L, t) = g_2$
- **Description**: It directly fixes the physical quantity at the boundary to a constant value (such as temperature or displacement). For example, both ends of a metal rod are maintained at a constant temperature of 0°C, or the displacement of the fixed end of a bridge support is always 0. It is used to simulate physical systems with definite boundary values.
- **Parameter description**:
    - **g1**: Constant value at the left boundary, fixed at 0.
    - **g2**: Constant value at the right boundary, fixed at 0.

##### Periodic Boundary
- **Mathematical expression**: $u(0, t) = u(L, t)$
- **Description**: The physical quantities on both sides of the boundary satisfy periodic continuity (such as $u(0,t)=u(L,t)$), similar to closing the space into a loop. It is commonly used in atmospheric circulation models (to simulate the closed boundary of global climate) or the calculation of crystal electron wave functions to eliminate artificial boundary interference.

#### Initial Conditions
##### 2D Sine Function Initial Condition
- **Mathematical expression**: $u(x, y, 0) = \sin(\pi x / L) \sin(\pi y / L)$
- **Description**: It sets the initial physical quantity distribution with a sine function and is suitable for simulating periodic initial disturbances, such as the initial waveform of string vibration or the periodic temperature distribution in heat conduction.

#### Discrete Format
##### Central Difference Scheme
- **Mathematical expression**: $\Delta u_{i} \approx \frac{\Delta t}{\Delta x^2} (u_{i+1}^{n} - 2u_{i}^{n} + u_{i-1}^{n})$
- **Description**: It approximates the spatial derivative with the second - order difference of adjacent node values and is suitable for the uniform grid discretization of smooth physical fields, such as the calculation of temperature gradients in heat conduction problems.
- **Parameter description**:
    - **nx**: Number of spatial qubits, which determines the spatial discretization accuracy. The default value is 4.


### Advection Equation
- **Mathematical expression**: $\frac{\partial u}{\partial t} = a \frac{\partial u}{\partial x}$
- **Description**: It describes the transport process of substances (such as pollutants and water vapor) with fluid motion. The velocity $a$ determines the migration direction and rate of the physical quantity. In environmental science, it can simulate the diffusion path of river pollutants with water flow. In meteorology, it is used to analyze the transport of water vapor in the atmospheric troposphere. In petroleum engineering, it describes the flow law of crude oil in the reservoir.
- **Hamiltonian after Schrödingerization**: $H = -a \hat{p} \approx a \frac{D^{\pm}}{i}$ (Here, it is the central difference, and Hamiltonian simulation can be directly carried out. When using the upwind scheme, Schrödingerization is required).

#### Parameter description
- **a**: Convection velocity, which determines the wave propagation speed. The upwind scheme is related to the sign of $a$. The default value is 0.1.
- **L**: Length of the calculation region. The default calculation region is $[0, L]$, and the default value is 16.
- **T**: Final calculation time. The default calculation time is $[0, T]$, and the default value is 1.

#### Boundary Conditions
##### Homogeneous Dirichlet Boundary
- **Mathematical expression**: $u(0, t) = g_1, u(L, t) = g_2$
- **Description**: It directly fixes the physical quantity at the boundary to a constant value (such as temperature or displacement). For example, both ends of a metal rod are maintained at a constant temperature of 0°C, or the displacement of the fixed end of a bridge support is always 0. It is used to simulate physical systems with definite boundary values.
- **Parameter description**:
    - **g1**: Constant value at the left boundary, fixed at 0.
    - **g2**: Constant value at the right boundary, fixed at 0.

##### Periodic Boundary
- **Mathematical expression**: $u(0, t) = u(L, t)$
- **Description**: The physical quantities on both sides of the boundary satisfy periodic continuity (such as $u(0,t)=u(L,t)$), similar to closing the space into a loop. It is commonly used in atmospheric circulation models (to simulate the closed boundary of global climate) or the calculation of crystal electron wave functions to eliminate artificial boundary interference.

#### Initial Conditions
##### Sine Function Initial Condition
- **Mathematical expression**: $u(x, 0) = b \sin(2\pi(x + c) / L)$
- **Description**: It sets the initial physical quantity distribution with a sine function and is suitable for simulating periodic initial disturbances, such as the initial waveform of string vibration or the periodic temperature distribution in heat conduction.
- **Parameter description**:
    - **b**: Amplitude of the sine function, fixed at 1.
    - **c**: Phase of the sine function, fixed at 0.

##### Discontinuous Function Initial Condition
- **Mathematical expression**: $u(x, 0) = b, \ x\in [0, L/2), \quad u(x, 0) = c, \ x\in [L/2, L]$
- **Description**: It uses piecewise constants to describe the initial discontinuous physical quantity and is commonly used to simulate the initial states with mutation interfaces such as shock waves and shock fronts, or the physical quantity mutation at the material interface.
- **Parameter description**:
    - **b**: Left - hand value of the discontinuous function, fixed at 0.
    - **c**: Right - hand value of the discontinuous function, fixed at 1.

#### Discrete Formats
##### Central Difference Scheme
- **Mathematical expression**: $\Delta u_{i} \approx a\frac{\Delta t}{2 \Delta x} (u_{i+1}^{n} - u_{i-1}^{n})$
- **Description**: It approximates the spatial derivative with the first - order difference of adjacent node values and is suitable for the uniform grid discretization of smooth physical fields.
- **Parameter description**:
    - **nx**: Number of spatial qubits, which determines the spatial discretization accuracy. The default value is 4.

##### Upwind Scheme
- **Mathematical expression**: $\Delta u_{i} \approx a\frac{\Delta t}{\Delta x} (u_{i}^{n} - u_{i-1}^{n}), a > 0$
- **Description**: It selects the upstream node value to approximate the derivative according to the convection velocity direction, which can avoid numerical oscillations in convection problems. It is commonly used in the simulation of directional transport such as river pollutant diffusion and atmospheric convection.
- **Parameter description**:
    - **nx**: Number of spatial qubits, which determines the spatial discretization accuracy. The default value is 4.


### Black - Scholes Equation
- **Mathematical expression**: $\frac{\partial u}{\partial t} = a\left( r - \frac{\sigma^2}{2} \right) \frac{\partial u}{\partial x} + \frac{\sigma^2}{2} \frac{\partial^2 u}{\partial x^2} - ru$
- **Description**: It is a core model in the financial field. Combining the risk - free interest rate $r$ and the volatility $\sigma$ of the underlying asset, it describes the change of the option price over time. It is commonly used for European option pricing, risk hedging of investment portfolios (such as stock option valuation), and capturing arbitrage opportunities between the market price and the theoretical price in quantitative trading.
- **Equation pre - processing**: Use the homogeneous form for pre - processing. Since the boundary condition is $u_N(t)=-K e^{-rt}$, we can introduce a new variable $\mathbf{v}$ that satisfies:

  $$ \mathbf{v}_t = -r \mathbf{v}, \quad \mathbf{v}_0 = \left[0;\cdots;0; -K \left( \frac{r - \frac{\sigma^2}{2}}{2h} + \frac{\sigma^2}{2h^2} \right)\right] $$

    Then the original equation is transformed into

    $$ \frac{d\mathbf{u}}{dt} = \mathbf{A} \mathbf{u} + \mathbf{e}_N \mathbf{e}_N^T \mathbf{v}, \quad \mathbf{A} = a\left( r - \frac{\sigma^2}{2} \right) D^\pm + \frac{\sigma^2}{2} D^\Delta - rI $$

    $$ d \begin{bmatrix}
        \mathbf{u} \\ \mathbf{v}
    \end{bmatrix} / dt= \begin{bmatrix}
        \mathbf{A} & \mathbf{e}_N \mathbf{e}_N^T \\
        \mathbf{0} & -r \mathbf{I}
    \end{bmatrix} \begin{bmatrix}
        \mathbf{u} \\ \mathbf{v}
    \end{bmatrix}  \triangleq (\tilde{H}_1 + i\tilde{H}_2) \tilde{\mathbf{u}}$$

    Let

    $$ H_1 = \frac{\mathbf{A} + \mathbf{A}^\dagger}{2}, \quad H_2 = \frac{\mathbf{A} - \mathbf{A}^\dagger}{2i} $$

    Then

    $$ \tilde{H}_1 = \ket{0}\bra{0} \otimes H_1 + X \otimes \ket{1}\bra{1}^{n} - \ket{1}\bra{1}\otimes rI, \quad \tilde{H}_{2} = \ket{0}\bra{0} \otimes H_2 + Y \otimes \ket{1}\bra{1}^{n} $$

- **Hamiltonian after Schrödingerization**:
  
  $$H = \hat{\eta} \otimes (|0\rangle \langle 0| \otimes H_1 - |1\rangle \langle 1| \otimes rI + X \otimes |1\rangle \langle 1|^n) + I \otimes (|0\rangle \langle 0| \otimes H_2 + Y \otimes |1\rangle \langle 1|^n) $$

#### Parameter description:
- **K**: Strike price, which determines the stock price when exercising the right. The default value is 30.
- **r**: Risk - free interest rate, the annualized return rate of risk - free assets. The default value is 0.02.
- **sigma**: Volatility, the standard deviation of the stock price change. The default value is 0.3.
- **L1**: Leftmost end of the calculation region. The default value is $\log(1e - 4)$.
- **L2**: Rightmost end of the calculation region. The default value is $\log(10 * K)$.
- **T**: Final calculation time. The default calculation time is $[0, T]$, and the default value is 1.

#### Boundary Conditions:
BS - European Option Boundary
- **Mathematical expression**: $u(x, t) = -e^{x}, \ x \to -\infty, \quad u(x, t) = -Ke^{-rt}, \ x \to +\infty$
- **Description**: It represents the option value limit of the underlying asset price in extreme cases in the financial model ($u=-e^x$ when $x\rightarrow -\infty$ and $u=-Ke^{-rt}$ when $x\rightarrow +\infty$). It is used to handle the boundary conditions when the stock price approaches zero or infinity in European option pricing to ensure the rationality of the pricing.

#### Initial Conditions
BS - European Option Initial Condition
- **Mathematical expression**: $u(x, 0) = \max(-K, -e^{x})$
- **Description**: Initial value of the European option.

#### Discrete Format
##### Central Difference Scheme
- **Mathematical expression**: $\Delta u_{i} \approx  \left( r - \frac{\sigma^2}{2} \right) \frac{\Delta t}{2 \Delta x}(u_{i+1}^n - u_{i-1}^n) + \frac{\sigma^2}{2} \frac{\Delta t}{(\Delta x)^2}(u_{i+1}^n + u_{i-1}^n - 2u_i^n) - ru_i^n$
- **Description**: It approximates the first - and second - order spatial derivatives with the first - and second - order differences of adjacent node values and is suitable for the uniform grid discretization of smooth physical fields.
- **Parameter description**:
    - **nx**: Number of spatial qubits, which determines the spatial discretization accuracy. The default value is 4.


### One - Dimensional Elastic Wave Equation
- **Mathematical expression**: $\rho \frac{\partial^2 \mathbf{u}}{\partial t^2} = (\lambda + \mu) \nabla (\nabla \cdot \mathbf{u}) + \mu \nabla^2 \mathbf{u}$
- **Description**: It describes the propagation of mechanical waves (such as seismic waves and ultrasonic waves) in an elastic medium. The Lamé coefficients $\lambda$ and $\mu$ together with the medium density $\rho$ determine the wave speed. In seismology, it is used to invert the internal structure of the earth. In non - destructive testing, ultrasonic waves are used to detect cracks in metal components. In petroleum exploration, seismic wave data are used to locate underground oil and gas reservoirs.
- **Equation pre - processing**:
    Velocity - stress formula: Define velocity and stress operators to transform the original equation into a first - order equation.
    For the one - dimensional case, the elastic wave equation can be simplified as:
    $$ \rho \partial_{tt} u = (\lambda + 2\mu) \partial_{xx} u. $$
    At this time, define the velocity $v = \partial_t u$ and the stress $\sigma = (\lambda + 2\mu) \partial_x u$, then we get:

    $$ \rho \partial_{t} v = \partial_{x} \sigma, \quad \partial_{t} \sigma = (\lambda + 2\mu) \partial_{x} v. $$

    Denote the longitudinal medium wave speed $c_p = \sqrt{\frac{\lambda + 2\mu}{\rho}}$, and let $\tilde{\sigma} = \sigma / \sqrt{(\lambda + 2\mu) \rho}$, then

    $$ \partial_t v = c_p \partial_x \tilde{\sigma}, \quad \partial_t \tilde{\sigma} = c_p \partial_x v. $$
    
    At this time, the equation is transformed into a first - order system of equations, and Hamiltonian simulation can be carried out without Schrödingerization.

- **Hamiltonian after Schrödingerization**: $H = -|0\rangle \langle 1| \otimes \hat{p} - |1\rangle \langle 0| \otimes \hat{p} \approx \ket{0}\bra{1} \otimes \frac{D^\pm}{i} + \ket{1}\bra{0} \otimes \frac{D^\pm}{i}$
#### Parameter description:
- **rho**: Medium density, which affects the wave propagation speed. The default value is 1.
- **lambda**: First Lamé coefficient. The default value is 0.4.
- **mu**: Second Lamé coefficient. The default value is 0.15.
- **L**: Length of the calculation region. The default calculation region is $[0, L]$, and the default value is 10.
- **T**: Final calculation time. The default calculation time is $[0, T]$, and the default value is 1.

#### Boundary Conditions
Periodic Boundary
- **Mathematical expression**: $u(0, t) = u(L, t)$
- **Description**: The physical quantities on both sides of the boundary satisfy periodic continuity (such as $u(0,t)=u(L,t)$), similar to closing the space into a loop. It is commonly used in atmospheric circulation models (to simulate the closed boundary of global climate) or the calculation of crystal electron wave functions to eliminate artificial boundary interference.

#### Initial Conditions
Elastic Wave Equation Initial Condition
- **Mathematical expression**: $v(x, 0) = 0, \quad \sigma(x,0) = \exp(-(x - 5)^5)$
- **Description**: It sets the initial velocity of the elastic medium to 0 and the stress to a Gaussian distribution, simulating the initial state of an elastic wave excited by local stress, such as the initial condition of a seismic wave source or material percussion.

#### Discrete Format
##### Central Difference Scheme
- **Mathematical expression**: $\Delta u_{i} \approx  \frac{\Delta t}{(\Delta x)^2}(u_{i+1}^n + u_{i-1}^n - 2u_i^n) $
- **Description**: It approximates the spatial derivative with the difference of adjacent node values and is suitable for the uniform grid discretization of smooth physical fields.
- **Parameter description**:
    - **nx**: Number of spatial qubits, which determines the spatial discretization accuracy. The default value is 4.


### One - Dimensional Burgers' Equation
- **Mathematical expression**: $\frac{\partial \mathbf{u}}{\partial t} + u\frac{\partial \mathbf{u}}{\partial x} = \nu \frac{\partial^2u}{\partial x^2}$
- **Description**: It describes the wave behavior under the combined action of nonlinear convection and viscous diffusion. It is a basic model for simulating the formation of shock waves in fluid mechanics. The parameter $\nu$ represents the kinematic viscosity coefficient, which controls the intensity of the diffusion effect. When $\nu = 0$, the equation degenerates into the inviscid Burgers' equation, and discontinuous shock waves may appear in the solution. When $\nu>0$, the viscous effect makes the shock wave transition to a smooth traveling - wave solution.
- **Equation pre - processing**:
    Level set method: Take different level values $l$ within the expected value range and transform the nonlinear equation into a higher - dimensional linear Liouville equation.
    Define the level set function $\phi(t,x,p = u(t,x)) = 0$. For each level value $l$, the convection equation $\partial_t \phi + l \nabla_x \phi = 0$ can be solved, and the initial condition is $\phi(0,x,l)=\delta (l - u(0,x))$. The solution $u(t,x)$ of the original equation can be restored by $\frac{\int l \phi(t,x,l) dl}{\int \phi(t,x,l) dl}$.

- **Hamiltonian after Schrödingerization**: $H = l\hat{p}-\nu\hat{p}^2$ (Here, it is the central difference, and Schrödingerization is not required).

#### Parameter description
- **$\nu$**: Diffusion coefficient. The viscous diffusion makes the shock wave transition to a smooth traveling - wave solution. The default value is 0.
- **L**: Length of the calculation region. The default calculation region is $[0, L]$, and the default value is 2.
- **T**: Final calculation time. The default calculation time is $[0, T]$, and the default value is 0.2.

#### Boundary Conditions
##### Homogeneous Dirichlet Boundary
- **Mathematical expression**: $u(0, t) = g_1, u(L, t) = g_2$
- **Description**: It directly fixes the physical quantity at the boundary to a constant value (such as temperature or displacement). For example, both ends of a metal rod are maintained at a constant temperature of 0°C, or the displacement of the fixed end of a bridge support is always 0. It is used to simulate physical systems with definite boundary values.
- **Parameter description**:
    - **g1**: Constant value at the left boundary, fixed at 0.
    - **g2**: Constant value at the right boundary, fixed at 0.

##### Periodic Boundary
- **Mathematical expression**: $u(0, t) = u(L, t)$
- **Description**: The physical quantities on both sides of the boundary satisfy periodic continuity (such as $u(0,t)=u(L,t)$), similar to closing the space into a loop. It is commonly used in atmospheric circulation models (to simulate the closed boundary of global climate) or the calculation of crystal electron wave functions to eliminate artificial boundary interference.

#### Initial Conditions
##### Sine Function Initial Condition
- **Mathematical expression**: $u(x, 0) = b \sin(2\pi(x + c) / L)$
- **Description**: It sets the initial physical quantity distribution with a sine function and is suitable for simulating periodic initial disturbances, such as the initial waveform of string vibration or the periodic temperature distribution in heat conduction.
- **Parameter description**:
    - **b**: Amplitude of the sine function, fixed at 1.
    - **c**: Phase of the sine function, fixed at 0.

##### Discontinuous Function Initial Condition
- **Mathematical expression**: $u(x, 0) = b, \ x\in [0, L/2), \quad u(x, 0) = c, \ x\in [L/2, L]$
- **Description**: It uses piecewise constants to describe the initial discontinuous physical quantity and is commonly used to simulate the initial states with mutation interfaces such as shock waves and shock fronts, or the physical quantity mutation at the material interface.
- **Parameter description**:
    - **b**: Left - hand value of the discontinuous function, fixed at 0.
    - **c**: Right - hand value of the discontinuous function, fixed at 1.

##### Gaussian Initial Condition
- **Mathematical expression**: $u(x,0)=e^{-(x - L/2)^2}$
- **Description**: It can well represent the nonlinear effect (the gradient at the peak of the Gaussian is large, causing the front of the waveform to become steeper and possibly forming a local shock wave) and the viscous effect (the diffusion term will suppress the formation of shock singularities and make the waveform smoothly transition to a dissipative traveling wave).


#### Discrete Formats
##### Central Difference Scheme
- **Mathematical expression**: $\Delta u_{i} \approx - l\frac{\Delta t}{2 \Delta x} (u_{i+1}^{n} - u_{i-1}^{n})+\frac{\Delta t}{\Delta x^2}(u_{i+1}^{n} + u_{i-1}^{n}- 2 u_i^n)$ 
- **Description**: It approximates the spatial derivative with the first - and second - order differences of adjacent node values and is suitable for the uniform grid discretization of smooth physical fields.
- **Parameter description**:
    - **nx**: Number of spatial qubits, which determines the spatial discretization accuracy. The default value is 4.

##### Upwind Scheme
- **Mathematical expression**: $\Delta u_{i} \approx -l\frac{\Delta t}{\Delta x} (u_{i}^{n} - u_{i-1}^{n}) + \frac{\Delta t}{\Delta x^2}(u_{i+1}^{n} + u_{i-1}^{n}- 2 u_i^n), l < 0$
- **Description**: It selects the upstream node value to approximate the derivative according to the convection velocity direction, which can avoid numerical oscillations in convection problems. It is commonly used in the simulation of directional transport such as river pollutant diffusion and atmospheric convection.
- **Parameter description**:
    - **nx**: Number of spatial qubits, which determines the spatial discretization accuracy. The default value is 4.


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