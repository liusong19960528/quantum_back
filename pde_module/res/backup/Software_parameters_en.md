# Help Document for Solving Differential Equations
This document outlines the parameters, boundary conditions, initial conditions, and discretization schemes for the various types of differential equations we solve. It concludes with an explanation of the Schrödingerization. For a detailed introduction to the Schrödingerization, please refer to [schrödingerization](https://randbatch.com/unitarylab/guide.html#id46)。


##  Heat Equation
- **Mathematical Expressions**：$\frac{\partial u}{\partial t} = a \frac{\partial^2 u}{\partial x^2} + f(x)$
- **Description**: This describes the conduction process of heat transfer from high-temperature regions to low-temperature regions within a medium, reflecting the diffusion mechanism governed by the thermal motion of molecules. The greater the diffusion coefficient $a$ , the faster the heat conduction. This model is applicable to scenarios such as temperature field calculations in metal heat treatment, building insulation design for walls, and thermal loss analysis in semiconductor chips. It can predict changes in temperature distribution within objects during heating or cooling processes.
- **Schrödingerized Hamiltonian**：$H = - a \hat{\eta} \otimes \hat{p}^2 \approx a D_{\eta} \otimes D^{\Delta}$($H_2=0$ after Schrödingerization, $U_2=0$ in Hamilton simulation)
###  Parameters Description：
- **a**：Diffusion coefficient, determines the heat diffusion speed. Requires a>0 , default value: 0.1
- **L**：Length of the computational domain, default domain: [0,L] , default value: 17
- **T**：Final computational time, default time interval: [0,T] , default value: 1
###  Boundary Condition
####  Constant Dirichlet Boundary
- **Mathematical Expressions**：$u(0, t) = g_1, u(L, t) = g_2$
- **Description**: Directly fixing boundary physical quantities as constant values (such as temperature and displacement), such as maintaining a constant temperature of 0 ℃ at both ends of a metal rod or a fixed displacement of 0 at the fixed end of a bridge support, is used to simulate physical systems with clear boundary values.   
- **Parameters Description**：
    - **g1**：Left boundary constant value, default value 0
    - **g2**：Right boundary constant value, default value 0

####  Periodic Boundary
- **Mathematical Expressions**：$u(0, t) = u(L, t)$
- **Description**：The physical quantities on both sides of the boundary satisfy periodic continuity (such as u (0, t)=u (L, t)), similar to closing the space into a loop. It is commonly used in atmospheric circulation models (simulating global climate closed boundaries) or crystal electron wave function calculations to eliminate man-made boundary interference.     
- **Source term function**: default $f (x)=b \sin (x) $, where b is the amplitude, default value 1
###  Initial Condition
####  Sine Function Initial Condition
- **Mathematical Expressions**：$u(x, 0) = b \sin(2\pi(x + c) / L)$
- **Description**：Set the initial physical quantity distribution with a sine function, suitable for simulating periodic initial disturbances, such as the initial waveform of string vibration or periodic temperature distribution in heat conduction.   
- **Parameters Description**：
    - **b**：Sin function amplitude, default value 1
    - **c**：Sin function phase, default value 0

####  Discontinuous Function Initial Condition
- **Mathematical Expressions**：$u(x, 0) = b, \ x\in [0, L/2), \quad u(x, 0) = c, \ x\in [L/2, L]$
- **Description**：Using piecewise constants to characterize initial discontinuous physical quantities, commonly used to simulate initial states with abrupt interfaces such as shock waves and shock waves, or sudden changes in physical quantities at material interfaces
- **Parameters Description**：
    - **b**：Left side value of piecewise constants function, default value 0
    - **c**：Right side value of piecewise constants function, default value 0

###  Discretization Schemes
Central Difference Scheme
- **Mathematical Expressions**：$\Delta u_{i} \approx \frac{\Delta t}{\Delta x^2} (u_{i+1}^{n} - 2u_{i}^{n} + u_{i-1}^{n})$
- **Description**：Using second-order difference approximation of spatial derivatives of adjacent node values, suitable for uniform mesh discretization of smooth physical fields, such as temperature gradient calculation in heat conduction problems.  
- **Parameters Description**：
    - **nx**：The number of spatial qubits determines the accuracy of spatial discretization, with a default value of 4





##  2D Heat Equation
- **Mathematical Expressions**：$\frac{\partial u}{\partial t} = a_1 \frac{\partial^2 u}{\partial x^2} + a_2 \frac{\partial^2 u}{\partial y^2}$
- **Description**:Extend heat conduction to a two-dimensional plane while considering the temperature gradient effects in the x and y directions, suitable for planar structures such as thin plates and integrated circuit boards. For example, analyzing the temperature field distribution of multiple heat sources on a circuit board to optimize heat dissipation design, or simulating the two-dimensional heat flow distribution of the earth's crust to study geothermal resources.  
- **Schrödingerized Hamiltonian**：$H = -\hat{\eta} \otimes \left( a_1 \hat{p}_x^2 + a_2 \hat{p}_y^2 \right) \approx D_{\eta} \otimes \left(a_1 (D^{\pm})^2 \otimes I + a_2 I \otimes (D^{\pm})^2 \right)$ ($H_2=0$ after Schrödingerization, $U_2=0$ in Hamilton simulation)

###  Parameters Description：
- **a**：Diffusion coefficient, default values of both x and y directions : 0.1
- **L**：Length of the computational domain, default domain: [0,L] , default value: 17
- **T**：Final computational time, default time interval: [0,T] , default value: 1

###  Boundary Condition
####  Constant Dirichlet Boundary
- **Mathematical Expressions**：$u(0, t) = g_1, u(L, t) = g_2$
- **Description**: Directly fixing boundary physical quantities as constant values (such as temperature and displacement), such as maintaining a constant temperature of 0 ℃ at both ends of a metal rod or a fixed displacement of 0 at the fixed end of a bridge support, is used to simulate physical systems with clear boundary values.   
- **Parameters Description**：
    - **g1**：Left boundary constant value, default value 0
    - **g2**：Right boundary constant value, default value 0

####  Periodic Boundary
- **Mathematical Expressions**：$u(0, t) = u(L, t)$
- **Description**：The physical quantities on both sides of the boundary satisfy periodic continuity (such as u (0, t)=u (L, t)), similar to closing the space into a loop. It is commonly used in atmospheric circulation models (simulating global climate closed boundaries) or crystal electron wave function calculations to eliminate man-made boundary interference.  

###  Initial Condition
#### 2D Sine Function Initial Condition
- **Mathematical Expressions**：$u(x, y, 0) = \sin(\pi x / L) \sin(\pi y / L)$
- **Description**：Set the initial physical quantity distribution with a sine function, suitable for simulating periodic initial disturbances, such as the initial waveform of string vibration or periodic temperature distribution in heat conduction.     

###  Discretization Schemes
Central Difference Scheme
- **Mathematical Expressions**：$\Delta u_{i} \approx \frac{\Delta t}{\Delta x^2} (u_{i+1}^{n} - 2u_{i}^{n} + u_{i-1}^{n})$
- **Description**：Using second-order difference approximation of spatial derivatives of adjacent node values, suitable for uniform mesh discretization of smooth physical fields, such as temperature gradient calculation in heat conduction problems.
- **Parameters Description**：
    - **nx**：The number of spatial qubits determines the accuracy of spatial discretization, with a default value of 4




##  Advection Equation
- **Mathematical Expressions**：$\frac{\partial u}{\partial t} = a \frac{\partial u}{\partial x}$
- **Description**: Describing the transport process of substances (such as pollutants and water vapor) with fluid motion, where the velocity $a $determines the direction and rate of physical quantity migration. In environmental science, it can simulate the diffusion path of river pollutants with water flow. In meteorology, it is used to analyze the transport of water vapor in the atmospheric troposphere. In petroleum engineering, it describes the flow pattern of crude oil in oil reservoirs. 
- **Schrödingerized Hamiltonian**：$H = -a \hat{p} \approx a \frac{D^{\pm}}{i}$(This is the central difference, which can perform Hamiltonian simulation directly. When using the upwind format, Schrödingerization is required).

###  Parameters Description  
- **a**: advective velocity, determines wave propagation velocity, upwind format is positively or negatively correlated with $a$, default value is 0.1
- **L**: Length of the computational domain, default domain: [0,L] , default value: 16

- **T**: Final computational time, default time interval: [0,T] , default value: 1


###  Boundary Condition
####  Constant Dirichlet Boundary
- **Description**: Directly fixing boundary physical quantities as constant values (such as temperature and displacement), such as maintaining a constant temperature of 0 ℃ at both ends of a metal rod or a fixed displacement of 0 at the fixed end of a bridge support, is used to simulate physical systems with clear boundary values.   
- **Parameters Description**：
    - **g1**：Left boundary constant value, default value 0
    - **g2**：Right boundary constant value, default value 0

####  Periodic Boundary
- **Mathematical Expressions**：$u(0, t) = u(L, t)$
- **Description**：The physical quantities on both sides of the boundary satisfy periodic continuity (such as u (0, t)=u (L, t)), similar to closing the space into a loop. It is commonly used in atmospheric circulation models (simulating global climate closed boundaries) or crystal electron wave function calculations to eliminate man-made boundary interference.  

###  Initial Condition
####  Sine Function Initial Condition
- **Mathematical Expressions**：$u(x, 0) = b \sin(2\pi(x + c) / L)$
- **Description**：Set the initial physical quantity distribution with a sine function, suitable for simulating periodic initial disturbances, such as the initial waveform of string vibration or periodic temperature distribution in heat conduction.   
- **Parameters Description**：
    - **b**：Sin function amplitude, default value 1
    - **c**：Sin function phase, default value 0

####  Discontinuous Function Initial Condition
- **Mathematical Expressions**：$u(x, 0) = b, \ x\in [0, L/2), \quad u(x, 0) = c, \ x\in [L/2, L]$
- **Description**：Using piecewise constants to characterize initial discontinuous physical quantities, commonly used to simulate initial states with abrupt interfaces such as shock waves and shock waves, or sudden changes in physical quantities at material interfaces
- **Parameters Description**：
    - **b**：Left side value of piecewise constants function, default value 0
    - **c**：Right side value of piecewise constants function, default value 1

###  Discretization Schemes
####  Central Difference Scheme
- **Mathematical Expressions**：$\Delta u_{i} \approx a\frac{\Delta t}{2 \Delta x} (u_{i+1}^{n} - u_{i-1}^{n})$
- **Description**：Using first-order difference approximation of spatial derivatives of adjacent node values, suitable for uniform mesh discretization of smooth physical fields, such as temperature gradient calculation in heat conduction problems.  
- **Parameters Description**：
    - **nx**：The number of spatial qubits determines the accuracy of spatial discretization, with a default value of 4


####  Upwind Scheme
- **Mathematical Expressions**：$\Delta u_{i} \approx a\frac{\Delta t}{\Delta x} (u_{i}^{n} - u_{i-1}^{n}), a > 0$
- **Description**: Selecting the upstream node value based on the direction of advective velocity to approximate derivative can avoid numerical oscillations in advective problems. It is commonly used in simulations of directional transport such as river pollutant diffusion and atmospheric advection.   
- **Parameters Description**：
    - **nx**：The number of spatial qubits determines the accuracy of spatial discretization, with a default value of 4






##  Black-Scholes Equation
- **Mathematical Expressions**：$\frac{\partial u}{\partial t} = a\left( r - \frac{\sigma^2}{2} \right) \frac{\partial u}{\partial x} + \frac{\sigma^2}{2} \frac{\partial^2 u}{\partial x^2} - ru$
- **Description**: A core model in the financial field that combines the risk-free rate $r$ and the volatility of the underlying asset $\sigma$ to describe the changes in option prices over time. Commonly used for pricing European options, hedging portfolio risks (such as stock option valuation), and capturing arbitrage opportunities between market prices and theoretical prices in quantitative trading.  
- **Equation Preprocessing**: Using homogeneous form for preprocessing, since the Boundary Condition is $u_N(t)=-K e^{-rt}$, we can introduce a new variable $\mathbf{v}$ that satisfies:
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
    then
    $$ \tilde{H}_1 = \ket{0}\bra{0} \otimes H_1 + X \otimes \ket{1}\bra{1}^{n} - \ket{1}\bra{1}\otimes rI, \quad \tilde{H}_{2} = \ket{0}\bra{0} \otimes H_2 + Y \otimes \ket{1}\bra{1}^{n} $$
- **Schrödingerized Hamiltonian**：
  $$H = \hat{\eta} \otimes (|0\rangle \langle 0| \otimes H_1 - |1\rangle \langle 1| \otimes rI + X \otimes |1\rangle \langle 1|^n) + I \otimes (|0\rangle \langle 0| \otimes H_2 + Y \otimes |1\rangle \langle 1|^n) $$

###  Parameters Description：
- **K**: Exercise price, determines the stock price at the time of exercise, default value is 30
- **r**: risk-free interest rate, annualized return on risk-free assets, default value of 0.02
- **Sigma**: volatility, standard deviation of stock price changes, default value of 0.3
- **L1**: Calculate the leftmost end of the region, default value np.log(1e-4)
- **L2**: Calculate the rightmost end of the calculation area, default value np.log (10 * K)
- **T**: Calculate the final time, default calculation time [0, T], default value 1

###  Boundary Condition：
BS-European Option Boundary
- **Mathematical Expressions**：$u(x, t) = -e^{x}, \ x \to -\infty, \quad u(x, t) = -Ke^{-rt}, \ x \to +\infty$
- **Description**：The limit of option value for extreme asset prices in financial models（$x\rightarrow -\infty$ for $u=-e^x$，$x\rightarrow +\infty$ for $u=-Ke^{-rt}$, used in European option pricing to handle boundary conditions when stock prices approach zero or infinity, ensuring pricing rationality.

###  Initial Condition
BS-European Option Initial Condition
- **Mathematical Expressions**：$u(x, 0) = \max(-K, -e^{x})$
- **Description** : Initial value of European options

###  Discretization Schemes
#### Central Difference Scheme
- **Mathematical Expressions**：$\Delta u_{i} \approx  \left( r - \frac{\sigma^2}{2} \right) \frac{\Delta t}{2 \Delta x}(u_{i+1}^n-u_{i-1}^n) + \frac{\sigma^2}{2} \frac{\Delta t}{(\Delta x)^2}(u_{i+1}^n+u_{i-1}^n-2u_i^n) - ru_i^n$
- **Description**：Use the first-order and second-order difference approximations of adjacent node values to approximate the first and second-order derivatives of space, suitable for uniform mesh discretization of smooth physical fields.   
- **Parameters Description**：
-* * nx * *: The number of spatial qubits determines the accuracy of spatial discretization, with a default value of 4


##  1D Elastic Wave Equation
- **Mathematical Expressions**：$\rho \frac{\partial^2 \mathbf{u}}{\partial t^2} = (\lambda + \mu) \nabla (\nabla \cdot \mathbf{u}) + \mu \nabla^2 \mathbf{u}$
- **Description**: Describing the propagation of mechanical waves (such as seismic waves and ultrasonic waves) in elastic media, the Lame coefficients $\lambda $, $\mu $, and the medium density $\rho$ jointly determine the wave velocity. In seismology, it is used to invert the internal structure of the Earth. In non-destructive testing, ultrasonic waves are used to detect cracks in metal components. In petroleum exploration, seismic wave data is used to locate underground oil and gas reservoirs.
- **Equation Preprocessing**：
    Velocity stress formula: Define the velocity and stress operators, which can transform the original equation into a first-order equation.  
    For one-dimensional cases, the elastic wave equation can be simplified as:
    $$ \rho \partial_{tt} u = (\lambda + 2\mu) \partial_{xx} u. $$
    Here define velocity $v = \partial_t u$ and stress $\sigma = (\lambda + 2\mu) \partial_x u$, then：
    $$ \rho \partial_{t} v = \partial_{x} \sigma, \quad \partial_{t} \sigma = (\lambda + 2\mu) \partial_{x} v. $$
    denote Longitudinal medium wave velocity as $c_p = \sqrt{\frac{\lambda+2\mu}{\rho}}$，and let $\tilde{\sigma} = \sigma / \sqrt{(\lambda + 2\mu) \rho}$，then
    $$ \partial_t v = c_p \partial_x \tilde{\sigma}, \quad \partial_t \tilde{\sigma} = c_p \partial_x v. $$
    At this point, the equation is transformed into a first-order system of equations, and Hamiltonian simulation can be performed without the need for Schrödingerization.

- **Schrödingerized Hamiltonian**：$H = -|0\rangle \langle 1| \otimes \hat{p} - |1\rangle \langle 0| \otimes \hat{p} \approx \ket{0}\bra{1} \otimes \frac{D^\pm}{i} + \ket{1}\bra{0} \otimes \frac{D^\pm}{i}$
###  Parameters Description：
- **$\rho$**：medium density, affecting wave propagation speed, default value 1
- **$\lambda$**：First Lame coefficient, default value 0.4
- **$\mu$**：Second Lame coefficient, default value 0.15
- **L**：Calculate the length of the calculation area, default calculation area [0, L], default value 10
- **T**：Calculate the final time, default calculation time [0, T], default value 1

###  Boundary Condition
Periodic Boundary
- **Mathematical Expressions**：$u(0, t) = u(L, t)$
- **Description**：The physical quantities on both sides of the boundary satisfy periodic continuity (such as u (0, t)=u (L, t)), similar to closing the space into a loop. It is commonly used in atmospheric circulation models (simulating global climate closed boundaries) or crystal electron wave function calculations to eliminate man-made boundary interference.

###  Initial Condition
Elastic Wave Equation Initial Condition
- **Mathematical Expressions**：$v(x, 0) = 0, \quad \sigma(x,0) = \exp(-(x-5)^5)$
- **Description**: Set the initial velocity of the elastic medium to 0 and the stress to Gaussian distribution, simulate the initial state of elastic waves excited by local stress, such as the initial condition of seismic wave sources or material impact.

###  Discretization Schemes
#### Central Difference Scheme
- **Mathematical Expressions**：$\Delta u_{i} \approx  \frac{\Delta t}{(\Delta x)^2}(u_{i+1}^n+u_{i-1}^n-2u_i^n) $
- **Description**: Using the difference between adjacent node values to approximate the spatial derivative, suitable for uniform mesh discretization of smooth physical fields.  
- **Parameters Description**：
    - **nx**：The number of spatial qubits determines the accuracy of spatial discretization, with a default value of 4



##  1D Burgers' equation
- **Mathematical Expressions**：$\frac{\partial \mathbf{u}}{\partial t} + u\frac{\partial \mathbf{u}}{\partial x} = \nu \frac{\partial^2u}{\partial x^2}$
- **Description**：Describing the wave behavior under the combined action of nonlinear convection and viscous diffusion, it is the fundamental model for simulating shock wave formation in fluid mechanics. The parameter $\nu$ represents the coefficient of motion viscosity, which controls the intensity of diffusion effects. When $\nu=0$, the equation degenerates into an inviscid Burgers equation, and discontinuous shock waves may appear in the solution; When $\nu>0$, the viscous effect causes the shock wave to transition into a smooth traveling wave solution.
- **Equation Preprocessing**：
Level set method: Take different levels of $l$ within the expected range and transform the nonlinear equation into a higher dimensional linear Louville equation. 
Define level set function $\phi(t,x,p=u(t,x))=0$。For every level $l$，we can solve advection function $\partial_t \phi + l \nabla_x \phi=0$，with initial condition $\phi(0,x,l)=\delta (l-u(0,x))$。The solution of origin equation $u(t,x)$ can be recovered by $\frac{\int l \phi(t,x,l) dl}{\int \phi(t,x,l) dl}$.

- **Schrödingerized Hamiltonian**：$H = l\hat{p}-\nu\hat{p}^2$(This is the central difference, which can perform Hamiltonian simulation directly. When using the upwind format, Schrödingerization is required)

###  Parameters Description
- **$\nu$**：Diffusion coefficient, viscous diffusion causes the shock wave to transition into a smooth traveling wave solution, with a default value of 0
- **L**: Length of the computational domain, default domain: [0,L] , default value: 6
- **T**: Final computational time, default time interval: [0,T] , default value: 0.6

###  Boundary Condition
####  Constant Dirichlet Boundary
- **Mathematical Expressions**：$u(0, t) = g_1, u(L, t) = g_2$
- **Description**: Directly fixing boundary physical quantities as constant values (such as temperature and displacement), such as maintaining a constant temperature of 0 ℃ at both ends of a metal rod or a fixed displacement of 0 at the fixed end of a bridge support, is used to simulate physical systems with clear boundary values.   
- **Parameters Description**：
    - **g1**：Left boundary constant value, default value 0
    - **g2**：Right boundary constant value, default value 0

####  Periodic Boundary
- **Mathematical Expressions**：$u(0, t) = u(L, t)$
- **Description**：The physical quantities on both sides of the boundary satisfy periodic continuity (such as u (0, t)=u (L, t)), similar to closing the space into a loop. It is commonly used in atmospheric circulation models (simulating global climate closed boundaries) or crystal electron wave function calculations to eliminate man-made boundary interference.  

###  Initial Condition
####  Sine Function Initial Condition
- **Mathematical Expressions**：$u(x, 0) = b \sin(2\pi(x + c) / L)$
- **Description**：Set the initial physical quantity distribution with a sine function, suitable for simulating periodic initial disturbances, such as the initial waveform of string vibration or periodic temperature distribution in heat conduction.   
- **Parameters Description**：
    - **b**：Sin function amplitude, default value 1
    - **c**：Sin function phase, default value 0

####  Discontinuous Function Initial Condition
- **Mathematical Expressions**：$u(x, 0) = b, \ x\in [0, L/2), \quad u(x, 0) = c, \ x\in [L/2, L]$
- **Description**：Using piecewise constants to characterize initial discontinuous physical quantities, commonly used to simulate initial states with abrupt interfaces such as shock waves and shock waves, or sudden changes in physical quantities at material interfaces
- **Parameters Description**：
    - **b**：Left side value of piecewise constants function, default value 0
    - **c**：Right side value of piecewise constants function, default value 1

####  Gaussian initial condition
- **Mathematical Expressions**：$u(x,0)=e^{-(x-L/2)^2}$
- **Description**：It can effectively exhibit nonlinear effects (the gradient at the Gaussian peak is large, causing the front of the waveform to become steeper and potentially forming local shock formations) and viscous effects (the diffusion term suppresses the formation of shock wave singularities, resulting in a smooth transition of the waveform into dissipative traveling waves)


###  Discretization Schemes
####  Central Difference Scheme
- **Mathematical Expressions**：$\Delta u_{i} \approx - l\frac{\Delta t}{2 \Delta x} (u_{i+1}^{n} - u_{i-1}^{n})+\frac{\Delta t}{\Delta x^2}(u_{i+1}^{n} + u_{i-1}^{n}- 2 u_i^n)$ 
- **Description**：Using first-order and second-order difference approximation of spatial derivatives of adjacent node values, suitable for uniform mesh discretization of smooth physical fields, such as temperature gradient calculation in heat conduction problems. 
- **Parameters Description**：
    - **nx**：The number of spatial qubits determines the accuracy of spatial discretization, with a default value of 4

####  Upwind Scheme
- **Mathematical Expressions**：$\Delta u_{i} \approx -l\frac{\Delta t}{\Delta x} (u_{i}^{n} - u_{i-1}^{n}) + \frac{\Delta t}{\Delta x^2}(u_{i+1}^{n} + u_{i-1}^{n}- 2 u_i^n), l < 0$
- **Description**: Selecting the upstream node value based on the direction of advective velocity to approximate derivative can avoid numerical oscillations in advective problems. It is commonly used in simulations of directional transport such as river pollutant diffusion and atmospheric advection.
- **Parameters Description**：
    - **nx**：The number of spatial qubits determines the accuracy of spatial discretization, with a default value of 4







## Schrödingerization
###  Schrödingerization+Classical Implementation
- **Mathematical Expressions**：$U = \exp(-iHt) = \exp(-i (\eta H_1 + H_2) t)$
- **Description**: Mapping classical partial differential equations to quantum Schr ö dinger equations, quantum simulation is achieved by truncating momentum space (R=4) and auxiliary qubits (na=5), suitable for classical approximate solutions of quantum heat conduction or quantum transport problems. After discretization, the evolutionary operator $\exp(-iHt)$ is directly obtained through **classical calculation**, for example, using the `scipy.linalg.expm` function.
- **Parameters Description**：
    - **R**：Truncation region, determines the maximum truncation value for p, default value 4
    - **na**：ancilla qubits number, determines the discrete precision of p, default value 5
    - **eps**：Simulation accuracy, determines the target accuracy of quantum circuits, default value 0.0001
    - **p**：Measurement point, determines the measurement point for p at the end of the line, default value 0
    - **order**：Initial Condition Smoothness, the better the smoothness, the higher the convergence, default value 1

###  Schrödingerization+Lie-Trotter
- **Mathematical Expressions**：$U \approx \left( \sum_{k=0}^{N_p-1} U_{1}^{k-N_p/2}\left( \frac{\tau}{R} \right) \otimes |k\rangle \langle k| \right) \left( U_{2}(\tau) \otimes \mathbf{I} \right)$
- **Description**: Using Lie Trotter decomposition to decompose complex Hamiltonian into commutative terms, combined with time step dt=0.05 stepwise evolution, it is suitable for numerical simulation of quantum multibody systems or time-dependent quantum systems. Improving time discretization accuracy can enhance final accuracy. Among them, $U_1 (t)=\exp (- iH_1t) $ and $U_2 (t)=\exp (- iH_2t)$ are Hamiltonian simulations of submatrixes, which can be applied to Hamiltonian simulations of differential operators.[HJLZ2024](https://doi.org/10.22331/q-2024-12-12-1563)
- **Parameters Description**：
    - **R**：Truncation region, determines the maximum truncation value for p, default value 4
    - **na**：ancilla qubits number, determines the discrete precision of p, default value 5
    - **eps**：Simulation accuracy, determines the target accuracy of quantum circuits, default value 0.0001
    - **p**：Measurement point, determines the measurement point for p at the end of the line, default value 0
    - **order**：Initial Condition Smoothness, the better the smoothness, the higher the convergence, default value 1
###  Schrödingerization+Block-encoding
- **Mathematical Expressions**：$U\approx e^{i\phi_{1}(2\widetilde{\Pi} - I)} U_H \prod_{j=1}^{(n-1)/2} \left( e^{i\phi_{2j}(2\Pi - I)} U_H^{\dagger} e^{i\phi_{2j+1}(2\widetilde{\Pi} - I)} U_H \right)$
- **Description**：Representing Hamiltonian through quantum block encoding technology, followed by quantum signal processing（[QSP](https://doi.org/10.22331/q-2019-07-12-163)）or quantum singular value transformation（[QSVT](https://doi.org/10.1145/3313276.3316366)）gets hamiltonian evolution operators.
- **Parameters Description**：
    - **R**：Truncation region, determines the maximum truncation value for p, default value 4
    - **na**：ancilla qubits number, determines the discrete precision of p, default value 5
    - **eps**：Simulation accuracy, determines the target accuracy of quantum circuits, default value 0.0001
    - **p**：Measurement point, determines the measurement point for p at the end of the line, default value 0
    - **order**：Initial Condition Smoothness, the better the smoothness, the higher the convergence, default value 1