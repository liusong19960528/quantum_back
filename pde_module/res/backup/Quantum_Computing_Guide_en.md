# 1. Introduction: Quantum Computing -  A New Computing Paradigm Beyond Binary Logic

##  1.1. What is Quantum Computing?

**Quantum computing is a novel computational paradigm based on the principles of quantum mechanics. It utilizes non-classical properties such as superposition and entanglement to perform information processing in fundamentally new ways.**
Traditional computers are like digital switches—each bit can only be either 0 or 1 at any given moment. In contrast, quantum computers are more like dimmer switches, where each quantum bit (qubit) can exist in a superposition of both 0 and 1 simultaneously.
This property allows quantum systems to explore a computational state space that is exponentially larger than that of classical systems, thereby offering the potential for exponential parallelism in certain computational tasks.

* **Core Differences**:

  * Traditional Computer: Based on binary bits (0/1), processes information sequentially or with limited parallelism.

  * Quantum Computer: Based on quantum bits (qubits), processes information using superposition and interference mechanisms.

##  1.2. Evolution of Quantum Computing: From “a Few Qubits” to the Era of 100-Qubit Volume

The development of quantum computing can be seen as a gradual transition from prototype validation to engineered systems:

* **Early Stage (1990s - 2000s)**:

  * **Qubit Count:**&#x49;n the initial phase, only a very limited number of qubits could be controlled. For example, in 1998, IBM demonstrated a quantum computing prototype with just 2 qubits.

  * **Technical Challenges:**&#x54;his stage faced significant physical-level challenges. Qubits were extremely sensitive to environmental noise, leading to rapid decoherence and difficulty in maintaining quantum coherence. Additionally, quantum gate operations lacked sufficient precision, making it impossible to run meaningful quantum algorithms.

  * **Stage Characteristics:**&#x54;he primary goal was to demonstrate basic controllability and verify that the principles of quantum mechanics could be applied to information processing. This stage marked the transition from theoretical models to physical experimental systems.

* **Mid-term Breakthrough (2010s)**:

  * **Qubit Count:** In 2016, IBM launched a 5-qubit programmable quantum computer, while Google achieved high-fidelity control of 9 qubits.

  * **Technological Progress:** Physical platforms such as superconducting qubits and ion traps gradually matured. Improvements in system stability, qubit connectivity, and control precision enabled more practical experimentation. During this period, the concept of Quantum Volume was proposed as a comprehensive metric for evaluating a quantum processor's effective computational capacity.

    * **What is Quantum Volume?**
      Quantum Volume considers not only the number of qubits, but also gate fidelity, qubit connectivity, and circuit depth. It is similar to evaluating a car—not just by engine power, but by its overall performance, including handling and fuel efficiency.

  * **Stage Characteristics:**&# programmable validation, where processors could run small-scale algorithms and serve as testbeds for algorithm design and prototype research.

* **Recent Leap (2020s)**:

  * **Qubit Count:** In 2023, IBM introduced the 133-qubit “Heron” processor, and Origin Quantum released the 72-qubit “Wukong” chip. In late 2024, China launched the Zuchongzhi-3, a 105-qubit superconducting processor integrating 182 coupled qubits. The system successfully executed an 83-qubit, 32-layer random circuit sampling task. According to estimations, the fastest classical supercomputer would take over 6.4 billion years to simulate the same task—indicating a quantum speedup of approximately **10¹⁵ times** for this specific benchmark.

  * **Technological Progress:** Alongside increasing qubit counts, the overall fidelity, control parallelism, and circuit depth capabilities have steadily improved. Leading platforms can now support the execution of deeper and more complex quantum circuits.

  * **Stage Characteristics:** The field is entering a phase of **system-level optimization and early-stage practical exploration**. The research focus is shifting from isolated physical control to system architecture design, quantum workload scheduling, and noise-aware compilation techniques. Quantum computers are gradually evolving into engineered platforms with potential for solving specialized real-world problems.

##  1.3. Why is Quantum Computing important?

Quantum Computing can solve tasks that traditional computers cannot accomplish, such as:

* **Breaking Complex Passwords**: RSA encryption algorithm may be easily broken by quantum algorithms (such as Shor's algorithm).

* **Accelerate drug development**: Simulate molecular structures and quickly filter effective drugs (such as anti-cancer drugs).

* **Optimize Transportation and Logistics**: Find the optimal solution among millions of routes, saving time and energy.

* **Accelerating Scientific Computing and Engineering Applications**: Achieving exponential acceleration in linear algebra and partial differential equation solving problems.

***

#  2. Foundations of Quantum Computing

##  2.1. Qubit

* **Popular Explanation**: Traditional bits are like the "heads" or "tails" of a coin, being only 0 or 1; qubits are like a spinning coin, existing in a superposition of both heads and tails before it stops.

* **Physical Implementation**:

  * **Superconducting qubits** (e.g., IBM, Google):

    * **Principle**: Utilize the current loop of superconducting materials at extremely low temperatures (close to -273°C) as qubits.

    * **Advantages**: Easy to integrate, suitable for large-scale expansion;**Disadvantages**: Requires complex refrigeration equipment.

  * **Ion Trap Qubit**(e.g., Honeywell):

    * **Principle**: Use lasers to trap charged atoms (ions), and encode quantum information through the vibrational states of the ions.

    * **Advantages**: High stability;**Disadvantages**: Slow operating speed.

  * **Photonic qubits** (e.g., China's "Jiuzhang"):

    * **Principle**: Represent qubits using the polarization or path state of photons.

    * **Advantages**: Strong anti-interference, suitable for quantum communication;**Disadvantages**: Difficult to store information.

##  2.2. Quantum state

* **Popular explanation**:
  Quantum state is the "state description" of a quantum system, just like the "probability cloud" in weather forecasting, which tells us the possible states and positions of particles. For example, the electron in a hydrogen atom does not have a fixed orbit, and its quantum state describes the probability distribution of the electron's appearance around the nucleus.

* **Mathematical Representation**:

  * $\ket{0}$and$\ket{1}$: The ground states of qubits, representing classical 0 and 1 respectively.

  * $\ket{+}$and$\ket{-}$: Superposition states of qubits.

  $$\ket{+} = \frac{1}{\sqrt{2}} (\ket{0} + \ket{1}), \quad \ket{-} = \frac{1}{\sqrt{2}} (\ket{0} - \ket{1})$$

  * The ground state of multiple qubits can be represented by tensor products, for example $\left| \psi\right\rangle = \left| 0 \right\rangle\otimes\left| 1 \right\rangle = \left| 01 \right\rangle$.

* **Superposition State**:

  * The quantum state of a single qubit can be expressed as $\left| \psi\right\rangle = \alpha\left| 0 \right\rangle + \beta\left| 1 \right\rangle$, where $\ket{0}$ and $\ket{1}$ are the ground states, and α and β are complex numbers. $|\alpha|^2$ and $|\beta|^2$ represent the probability of the state being $\ket{0}$ and $\ket{1}$ repectively.

  * The superposition state of multiple qubits is a linear combination of the ground states 
  $$\left| \psi\right\rangle = \sum_{i=0}^{2^n-1} \alpha_{i} | i \rangle = \sum_{i_0,\cdots,i_{n-1}=0,1} \alpha_{i_0\cdots i_{n-1}} \ket{i_0}\cdots\ket{i_{n-1}}$$


##  2.3. Quantum Logic Gates

In Quantum Computing, qubits are the basic carriers of information, and quantum gates are like magical "switches" that manipulate these qubits , whose mathematical representation is a unitary operator . Through the operations of different quantum gates, we can change the state of qubits and achieve various complex computational tasks . Any quantum gate acting on $n$ qubits can be decomposed into a combination of some basic quantum gates . The following details several common quantum gates for you

### 2.3.1. Single-qubit gate

| Name                | Symbol | Matrix representation | Description                                                                                                   | Example (Input → Gate → Output)  |
| ------------------- | ------ | --------------------- | ------------------------------------------------------------------------------------------------------------- | -------------------------------- |
| X Gate (NOT Gate)   | X      |      $$\begin{bmatrix} 0 & 1 \\ 1 & 0 \end{bmatrix}$$           | Flip the state of the qubit from $\ket{0}$ to $\ket{1}$, or from $\ket{1}$ to $\ket{0}$.                                          | $$\ket{0} \to X \to \ket{1}, \ket{1} \to X \to \ket{0}$$    |
| Y Gate              | Y      |       $$\begin{bmatrix} 0 & -i \\ i & 0 \end{bmatrix}$$       | Rotate between the X and Z gates to change the phase and amplitude of the qubit.                              | $$\ket{0} \to Y \to i\ket{1}, \ket{1} \to Y \to -i\ket{0}$$ |
| Z Gate              | Z      |        $$\begin{bmatrix} 1 & 0 \\ 0 & -1 \end{bmatrix}$$       | Add a phase of π to the $\ket{1}$ state of the qubit while keeping the $\ket{0}$ state unchanged.                       | $$\ket{0} \to Z \to \ket{0}, \ket{1} \to Z \to -\ket{1}$$   |
| Hadamard gate       | H      |        $$\frac{1}{\sqrt{2}} \begin{bmatrix} 1 & 1 \\ 1 & -1 \end{bmatrix}$$        | Placing qubits in equally probabilistic superposition states is the foundation of quantum parallel computing. | $$\ket{0}\rightarrow H \rightarrow\frac{1}{\sqrt{2}} (\ket{0} + \ket{1}), \ket{1}\rightarrow H \rightarrow\frac{1}{\sqrt{2}} (\ket{0} - \ket{1})$$          |
| S gate (phase gate) | S      |       $$\begin{bmatrix} 1 & 0 \\ 0 & i \end{bmatrix}$$       | Add a π/2 phase to the \| 1 state of the qubit.                                                               | $$\ket{1} \to S \to i\ket{1}$$                   |
| T gate              | T      |       $$\begin{bmatrix} 1 & 0 \\ 0 & e^{i\pi/4} \end{bmatrix}$$         | Add a π/4 phase to the \| 1 state of the qubit.                                                               |         $$\ket{1}\rightarrow T \rightarrow e^{i\frac{\pi}{4}}\ket{1}$$                  |
| RX (θ)              | RX     |       $$\begin{bmatrix} \cos(\theta/2) & -i\sin(\theta/2) \\ -i\sin(\theta/2) &\cos(\theta/2) \end{bmatrix}$$         | Rotate θ angle around the X axis.                                                                             |           $$\ket{+} = \frac{1}{\sqrt{2}} (\ket{0} + \ket{1}) \rightarrow RX(\pi) \rightarrow \ket{-} = \frac{1}{\sqrt{2}} (\ket{0} - \ket{1})$$             |
| RY (θ)              | RY     |        $$\begin{bmatrix} \cos(\theta/2) & -\sin(\theta/2) \\\sin(\theta/2) &\cos(\theta/2) \end{bmatrix}$$          | Rotate θ angle around the Y-axis.                                                                             |           $$\ket{0}\rightarrow RY(\frac{\pi}{2}) \rightarrow\frac{1}{\sqrt{2}}(\ket{0} + \ket{1})$$               |
| RZ (θ)Ω             | RZ     |        $$\begin{bmatrix} e^{-i\theta/2} & 0 \\ 0 & e^{i\theta/2} \end{bmatrix}$$        | Rotate θ angle around the Z axis.                                                                             |        $$\ket{+} = \frac{1}{\sqrt{2}} (\ket{0} + \ket{1}) \rightarrow RZ(\pi) \rightarrow i\ket{+}$$             |

### 2.3.2. Two-qubit quantum gate

| Name                        | Symbol | Matrix representation | Description                                                                                                                                             | Example (Input → Gate → Output)          |
| --------------------------- | ------ | --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------- |
| Controlled NOT gate         | CNOT   |       $$\begin{bmatrix} 1 & 0 & 0 & 0 \\ 0 & 1 & 0 & 0 \\ 0 & 0 & 0 & 1 \\ 0 & 0 & 1 & 0 \end{bmatrix}$$        | If the control bit is \| 1, the state of the target bit is reversed; otherwise, the target bit remains unchanged.                                       | $$\ket{10} \to CNOT \to \ket{11}, \ket{00} \to CNOT \to \ket{00}$$ |
| Controlled Z Gate (CZ Gate) | CZ     |        $$\begin{bmatrix} 1 & 0 & 0 & 0 \\ 0 & 1 & 0 & 0 \\ 0 & 0 & 1 & 0 \\ 0 & 0 & 0 & -1 \end{bmatrix}$$        | If both the control bit and the target bit are \| 1%, the phase of the target bit is reversed.                                                          | $$\ket{10} \to CZ \to -\ket{11}, \ket{10} \to CZ \to \ket{10}$$ |
| SWAP door                   | SWAP   |         $$\begin{bmatrix} 1 & 0 & 0 & 0 \\ 0 & 0 & 1 & 0 \\ 0 & 1 & 0 & 0 \\ 0 & 0 & 0 & 1 \end{bmatrix}$$          | Exchange the states of two qubits.                                                                                                                      | $$\ket{10} \to SWAP \to \ket{01}, \ket{01} \to SWAP \to \ket{10}$$ |
| Controlled Rotation Z Gate  | CRz    |         $$\begin{bmatrix} 1 & 0 & 0 & 0 \\ 0 & 1 & 0 & 0 \\ 0 & 0 & e^{-i\theta/2} & 0 \\ 0 & 0 & 0 & e^{i\theta/2} \end{bmatrix}$$      | If the control qubit is $\ket{1}$, apply an Rz rotation to the target qubit; if the control qubit is $\ket{0}$, the state of the target qubit remains unchanged.  |        $$\ket{11}\rightarrow CRz(\theta) \rightarrow e^{i\theta} \ket{11}$$                |

### 2.3.3. Three-Qubit Gate

| Name                      | Symbol  | Matrix representation | Description                                                                                                                                                      | Example (Input → Gate → Output)                   |
| ------------------------- | ------- | --------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------- |
| Toffoli gate (CCNOT gate) | Toffoli |       $$\begin{bmatrix} 1 & 0 & 0 & 0 & 0 & 0 & 0 & 0 \\ 0 & 1 & 0 & 0 & 0 & 0 & 0 & 0 \\ 0 & 0 & 1 & 0 & 0 & 0 & 0 & 0 \\ 0 & 0 & 0 & 1 & 0 & 0 & 0 & 0 \\ 0 & 0 & 0 & 0 & 1 & 0 & 0 & 0 \\ 0 & 0 & 0 & 0 & 0 & 1 & 0 & 0 \\ 0 & 0 & 0 & 0 & 0 & 0 & 0 & 1 \\ 0 & 0 & 0 & 0 & 0 & 0 & 1 & 0 \end{bmatrix}$$         | If the first two control qubits are both $\ket{1}$, then flip the state of the third target qubit.                                                                    | $$\ket{110} \to Toffoli \to \ket{111}, \ket{100} \to Toffoli \to \ket{100}$$ |
| Fredkin gate (CSWAP gate) | CSWAP   |        $$\begin{bmatrix} 1 & 0 & 0 & 0 & 0 & 0 & 0 & 0 \\ 0 & 1 & 0 & 0 & 0 & 0 & 0 & 0 \\ 0 & 0 & 1 & 0 & 0 & 0 & 0 & 0 \\ 0 & 0 & 0 & 1 & 0 & 0 & 0 & 0 \\ 0 & 0 & 0 & 0 & 1 & 0 & 0 & 0 \\ 0 & 0 & 0 & 0 & 0 & 0 & 1 & 0 \\ 0 & 0 & 0 & 0 & 0 & 1 & 0 & 0 \\ 0 & 0 & 0 & 0 & 0 & 0 & 0 & 1 \end{bmatrix}$$         | If the control qubit is $\ket{0}$, the target qubit remains unchanged. If the control qubit is $\ket{1}$, swap the state of the target qubit (i.e., SWAP the target qubit).  | $$\ket{110} \to CSWAP \to \ket{101}, \ket{001} \to CSWAP \to \ket{001}$$ |

##  2.4. Quantum Measurement and Density Matrix

###  2.4.1. Quantum Measurement: From Superposition State to Definite State

* **Collapse phenomenon**:
  Measurement forces the quantum state to "collapse" from a superposition state to a definite state ($\ket{0}$ or $\ket{1}$). Just as a spinning coin is stopped by a pat, the superposition state of a qubit will "choose" a definite outcome when measured. The probability of a measurement outcome is determined by the square of the amplitude of the quantum state. If the quantum state is: $|\psi\rangle = \alpha \ket{0} + \beta \ket{1}$, the probability of measuring 0 is $|\alpha|^2$, and the probability of measuring 1 is $|\beta|^2$.

* **Observed Quantity**:

  Quantum measurement corresponds to making observations in physical experiments and is usually represented by an observable quantity.

  * **Mathematical Representation**:

    Usually, projective measurements are considered, and the observable $M$ is expressed as:
  $$ M = \sum_{i}\lambda_iP_i, \quad P_i^2 = P_i, \quad P_iP_j = \delta_{ij}.$$
  where $P_i$ is the projection operator, which represents projecting the quantum state onto the$i$th basis state, and at this time, the measurement result $\lambda_i$ will be obtained.

***

### 2.4.2. Density Matrix

#### 2.4.2.1. Pure State and Mixed State

* **Pure State**: Can be described by a single quantum state vector $|\psi\rangle$.

* **Mixed State**: The system is in a statistical mixture of multiple pure states and cannot be described by a single state vector.

#### 2.4.2.2. Density Matrix

The density matrix is a tool for describing the state of a quantum system, applicable to both pure and mixed states. For a pure state $|\psi\rangle$, its density matrix is:

$$\rho = |\psi\rangle\langle\psi|$$

For a mixed state, the density matrix is:

$$\rho = \sum_i p_i |\psi_i\rangle\langle\psi_i|$$

where $p_i$ is the probability of the system being in state $|\psi_i\rangle$.

#### 2.4.2.3. Example: Derivation of the Density Matrix of a Pure State

* For pure states $|\psi\rangle = \frac{1}{\sqrt{2}}(\ket{0} + \ket{1})$, then:

$$\rho = |\psi\rangle\langle\psi| = \left(\frac{1}{\sqrt{2}}(\ket{0} + \ket{1})\right)\left(\frac{1}{\sqrt{2}}(\langle 0| + \langle 1|)\right)$$

After expansion, we obtain:

$$\rho = \frac{1}{2}(\ket{0}\langle 0| + \ket{0}\langle 1| + \ket{1}\langle 0| + \ket{1}\langle 1|)$$

Represented by a matrix as:

$$\rho = \begin{bmatrix} \frac{1}{2} & \frac{1}{2} \\ \frac{1}{2} & \frac{1}{2} \end{bmatrix}$$



***

### 2.4.3. Geometric Significance of the Bloch Sphere

* **North Pole (**$\ket{0}$**)**: Indicates that the quantum state is completely in $\ket{0}$.

* **South Pole (**$\ket{1}$**)**: Indicates that the quantum state is completely in $\ket{1}$.

* **Spherical Point**: Represents the quantum state in a superposition state of $\ket{0}$ and $\ket{1}$, for example $\ket{+} = \frac{1}{\sqrt{2}}(\ket{0} + \ket{1})$.

* **Points inside the sphere**: represent mixed states, where the quantum state is not a pure state but a statistical mixture of multiple pure states.

#### 2.4.3.1. Parameterization of the Bloch Sphere

The pure state of a single qubit can be expressed as:

$$|\psi\rangle = \cos\left(\frac{\theta}{2}\right)\ket{0} + e^{i\phi}\sin\left(\frac{\theta}{2}\right)\ket{1}$$

Where:

* $\theta$ is the angle between the quantum state vector and the z-axis, called the polar angle, with a range of $[0,\pi]$,  representing the latitude of the quantum state on the Bloch sphere.

* $\phi$  is the angle between the projection of the quantum state vector on the x-y plane and the x-axis, called the azimuthal angle, with a range of $[0,2\pi)$, representing the longitude of the quantum state on the Bloch sphere.

#### 2.4.3.2. Example

* **Pure state**: $|\psi\rangle = \frac{1}{\sqrt{2}}(\ket{0} + \ket{1})$ corresponds to the point on the*x*axis direction of the Bloch sphere, $\theta = \frac{\pi}{2}$, $\phi = 0$.

* **Mixed state**: $\rho = \begin{bmatrix} 0.6 & 0.2 \\ 0.2 & 0.4 \end{bmatrix}$ corresponds to a point inside the Bloch sphere.

![](images/diagram.png)



***

### 2.4.4. Quantum State Evolution and Decoherence

**Quantum state evolution**

Quantum gate operations change the quantum state, thereby altering its probability distribution and density matrix. For example, the Hadamard gate transforms $\ket{0}$ into $\frac{1}{\sqrt{2}}(\ket{0} + \ket{1})$, with its probability distribution changing from P(0)=1, P(1)=0 to P(0)=0.5, P(1)=0.5.

**decoherence process**

Decoherence refers to the loss of coherence of a quantum system after interacting with its environment, where the off-diagonal elements of the density matrix gradually decay. Decoherence causes the quantum system to change from a pure state to a mixed state.

**Mathematical Description of Decoherence**:
Suppose the initial state is a pure state $|\psi\rangle = \alpha\ket{0} + \beta\ket{1}$, and its density matrix is:

$$\rho = \begin{bmatrix} |\alpha|^2 & \alpha\beta^* \\ \alpha^*\beta & |\beta|^2 \end{bmatrix}$$

During the decoherence process, the off - diagonal elements $\alpha\beta^*$ and $\alpha^*\beta$ gradually decay, and finally the density matrix becomes:

$$\rho = \begin{bmatrix} |\alpha|^2 & 0 \\ 0 & |\beta|^2 \end{bmatrix}$$

This indicates that the system degenerates from a pure state to a classical mixed state.

***

#  3. Schrödingerization: The "Universal Key" of Quantum Simulation

**Introduction:** Schrödingerization is a method that uses quantum simulation to solve linear partial differential equations (PDEs). This method transforms PDEs into Hamiltonian systems, enabling them to be efficiently solved through Quantum Computing. We first introduce the basic concepts of quantum mechanics, especially the physical meaning of the Schrödinger equation.

## 3.1. Schrödinger Equation

### 3.1.1. Wave Function and Quantum State

* **Popular Explanation**:
  The wave function is the "probability cloud" of a quantum system, describing the possible positions and states of particles. For example the electron in a hydrogen atom does not have a fixed orbit, and its wave function shows the probability of the electron appearing around the nucleus.

* **Mathematical Form**:

  * **Time-dependent Schrödinger equation**:

  $$  i\hbar \frac{\partial}{\partial t} |\psi\rangle = \hat{H} |\psi\rangle$$

  * $\hat{H}$ is the Hamiltonian, which determines how the system evolves (similar to how Newton's laws govern the motion of objects).

  * **Stationary Schrödinger Equation**:

  $$\hat{H} |\psi\rangle = E |\psi\rangle$$

  * Used to calculate the stable energy of quantum systems (such as atomic energy levels).

### 3.1.2. Quantum Measurement and Uncertainty

* **Measurement Collapse**: Measurement destroys the quantum superposition state. For example, measuring a qubit in the state $\ket{+}$ results in a random outcome of 0 or 1.

* **Heisenberg Uncertainty Principle**:

  * It is impossible to simultaneously know precisely the position and velocity of a particle.

  * **Mathematical Expression**: $\Delta x \Delta p \geq \frac{\hbar}{2}$

##   3.2. Basic Introduction to Schrödingerization Method

**Authors:** Shi Jin, Nana Liu, Yue Yu

###  3.2.1. Introduction: Transformation from the Heat Equation to the Schrödinger Equation

* The evolution operator of the Schrödinger equation $U$ is (assuming $\hbar=1$)

$$\ket{\psi} = U \ket{\psi_0} = e^{-i\hat{H}t} \ket{\psi_0}, \quad U^\dagger U = I.$$

Since the Hamiltonian$\hat{H}$is a Hermitian operator ($\hat{H}^\dagger = \hat{H}$),$U=e^{-i\hat{H}t}$is a unitary operator.

* The heat equation describes the diffusion behavior of the temperature field, and its mathematical expression is as follows:

$$\partial_t u - \Delta u = 0, \quad u(0, x) = u_0(x)$$

The original equation cannot be directly solved on a Quantum Computer because its time evolution operator is not a unitary matrix,  To make it applicable to Quantum Computing, we introduce a new variable $p$, and define a new function:

$$v(t, x, p) = e^{-p}u(t, x), \quad p > 0$$

After the transformation, the equation becomes:

$$\partial_t v + \partial_p \Delta_x v = 0.$$

Perform a Fourier transform on the spatial variables, yielding:

$$\partial_t \hat{v} - |\xi|^2 \partial_p \hat{v} = 0,$$

where $\xi$ denotes the Fourier dual variable corresponding to $x$. This is a convection equation that propagates to the left in the $p$direction. In the right half $p>0$, the solution of the equation is only related to the initial values in the right half. Therefore, we can arbitrarily set $p<0$ the initial values introduced in the $v(0,x,p)$ part, for example $v(0,x,p) = e^{-|p|} u(0,x), \quad p < 0.$

By applying the Fourier transform with respect to the variable $p$, we obtain:

$$\partial_t \hat{v} - i \eta \Delta_x \hat{v} = 0,$$

where $\eta$ denotes the Fourier dual variable corresponding to $p$. So far, we have obtained an equation in Schrödinger form, whose evolution operator is $U=e^{i\hat{H}t}, \hat{H} = \eta \Delta_x.$

###  3.2.2. Schrödingerization Method for Linear Differential Equations (qubits)

* In linear ordinary differential equation systems , consider the common form:

$$\frac{du}{dt} = Au(t),$$

where$A$ is a matrix. To adapt to Quantum Computing, we split $A$ into Hermitian and anti- Hermitian parts:

$$A = H_1 + iH_2, \quad H_1 = \frac{A + A^\dagger}{2}, \quad H_2 = \frac{A - A^\dagger}{2i}.$$

Then through distortion phase transformation

$$v(t,x,p) = e^{-p} u(t,x), \quad p>0,$$

$$\partial_t v = -H_1 \partial_p v + i H_2 v,$$

and Fourier Transform,

$$\hat{v}(t, x, \eta) = \mathcal{F}_p \{ v(t, x, p) \} = \int_{-\infty}^{\infty} v(t, x, p) e^{i \eta p} dp,$$

$$\partial_t \hat{v} = i\eta H_1 \hat{v} + i H_2 \hat{v} \triangleq i \hat{H} \hat{v},$$

Convert this ODE into a Hamiltonian system, with the evolution operator being $U = e^{i\hat{H}t}, \hat{H} = \eta H_1 + H_2.$  enabling direct simulation via a Quantum Computer.

* Discretize the variable $p$ into a grid, and the computational domain $\Omega$ and grid size $\Delta p$ are defined as follows

$$\Omega = [-\pi R, \pi R], \quad \Delta p = \frac{2\pi R}{N_p}, \quad N_p = 2^{n_p}.$$

The initial value after introducing variable $p$ is defined as

$$v(0,x,p) = g(p) u(0,x), \quad g(p) = \left\{ \begin{aligned} &f(p), \quad p \leq 0, \\ &e^{-p}, \quad p > 0, \end{aligned} \right.$$

where $f(0)=1, f(p) \in L^2((-\infty,0))$. $g(p)$ can be chosen under two conditions: it will rapidly decay as $p$ tends to $-\infty$and has better smoothness. For example, one may choose

$$g(p) = \left\{ \begin{aligned}
 &e^{p}, \quad p \in (-\infty, -1), \\
 &\mathcal{P}_{2k+1}, \quad p \in [-1, 0], \\
 &e^{-p}, \quad p \in (0, + \infty),
 \end{aligned} \right.$$

where $\mathcal{P}_{2k+1}$ is a Hermite interpolation and satisfies

$$\begin{aligned}
\left( \partial_{p^{k^\prime}} \mathcal{P}_{2k+1}(p) \right)|_{p=0} &= \left( \partial_{p^{k^\prime}} e^{-p} \right)|{p=0} = (-1)^{k^\prime}, \\ \left( \partial_{p^{k^\prime}} \mathcal{P}_{2k+1}(p) \right)|_{p=-1} &= \left( \partial_{p^{k^\prime}} e^{p} \right)|_{p=-1} = e^{-1}. 
\end{aligned}$$

Here $0 \leq k^\prime \leq k$ is an integer. The initial value after discretization is

$$\mathbf{v}(0) = \mathbf{g} \otimes \mathbf{u}(0) := [g(p_0),\cdots,g(p_{M-1})]^T \otimes \mathbf{u}(0).
$$

The discretized equation is transformed into

$$\frac{d}{dt} \hat{\mathbf{v}}_{DV} = i(D \otimes H_1 + I_{N_p} \otimes H_2) \hat{\mathbf{v}}_{DV} = i H_{DV} \hat{\mathbf{v}}_{DV}.$$

The original equation is transformed into a Hamiltonian simulation problem, with the evolution operator being $U_{DV}=e^{iH_{DV}t}$.

* For linear partial differential equations, we can first discretize them in space to obtain ordinary differential equations. When the equations have different boundary conditions or source terms, we obtain the following non-homogeneous ordinary differential equations

$$\frac{du}{dt} = Au(t) + b.$$

Introduce a new variable

$$w \equiv \mathbf{1}, \quad \tilde{u} = [u; w], \quad \tilde{A} = [A, B], \quad B = \text{diag}(b),$$

The original equation is transformed into

$$\frac{d\tilde{u}}{dt} = \tilde{A} \tilde{u}(t).$$

Then, use the above-mentioned Schrödingerization method to perform quantum simulation.

###  3.2.3. Complexity Discussion

* **Advantages of Quantum Computing in PDE Solving**

  * **Exponential Acceleration**: Compared to classical computing, the computational complexity of quantum algorithms can be reduced to**logarithmic level**.

  * **Hamiltonian Simulation Method**: Utilize**Trotter-Suzuki Splitting Method**or**Quantum Singular Value Transformation (QSVT)**and**Quantum Fourier Transform**for time evolution calculations.

* **Complexity Estimation:**
  Assuming **the goal is to compute the time evolution of the PDE**, the complexity estimation is as follows:

$$\mathcal{O}\left( \frac{\left\| \mathbf{u}(0) \right\|}{\left\| \mathbf{u}(t) \right\|} s \left\|A\right\|_{\max} |t|  \delta^{-\frac{3}{2(k+1)}} \right)$$

###  3.2.4. Schrödingerization Method for Continuous Variables (qumodes)

The Schrödingerization method naturally applies to the case of continuous variables. Qumodes correspond to qubits, where the solution $u(t,x)$ is encoded as a continuous-variable quantum state

$$\ket{u(t)} \propto \int u(t,x) \ket{x},$$

where$\ket{x}, x \in \mathbb{R}^d$is an orthonormal basis in an infinite-dimensional Hilbert Space. When$x$represents the position of the wave function$u(x,t)$, the corresponding operator is$\hat{x}$, and the conjugate operator is the momentum operator$\hat{p}$, satisfying

$$\hat{x}\ket{x}=x\ket{x}, \quad \hat{p}=-i \partial/ \partial x, \quad [\hat{x}, \hat{p}]=i I$$

where$I$ is the identity operator. At this time, for example, the evolution operator of the heat equation$\exp(-At)$ can be encoded as the following unitary operator:

$$U_{CV}(t)=\exp(-i\hat{p}^2\otimes \hat{\eta}t),$$

At this point $\hat{\eta}$ can be chosen as any single-mode operator, for example $\hat{\eta}=\hat{x}$. In this case, there is no need to discretize any variables in the system. This method directly deals with the continuous nature of partial differential equations and does not rely on the details of discretization schemes, thus enabling more accurate simulation of partial differential equations.

When solving partial differential equations previously, after discretizing the differential operator $A$, it can be represented by a finite-dimensional matrix. In the absence of a discretization scheme, the continuous nature of the differential operator can be retained, and at this time $A=H_1+iH_2$ acts on qumodes rather than qubits, where $H_1, H_2$ is a Hermitian operator that also acts on qumodes. At this point, $\exp(-At)$ can be embedded into the following unitary operator:

$$U_{CV}(t)=\exp(-i(H_1 \otimes \hat{\eta}+H_2 \otimes I)t).$$

In the case of continuous variables, there is no direct analog of sparse access or block access methods to handle infinite-dimensional operators $A$ (whose norms are infinite), so digital quantum simulation algorithms cannot be directly applied. In this case, it is more appropriate to consider **analog quantum simulation**, i.e., constructing quantum gates through operators that naturally implement appropriate unitary operations, rather than using primitive gates. For example, if one can access $U_1(t)=\exp(-iH_1 \otimes \hat{\eta}t)$ and $U_2(t)=\exp(-i H_2 \otimes It)$, and $[H_1, H_2]=0$, then only $U_1(t)U_2(t)$ needs to be implemented. This situation applies when $H_1$ and $H_2$ both act only on $\hat{x}$ (e.g., ODE problems) or only on $\hat{p}$ (e.g., homogeneous partial differential equation problems with only constant coefficients). More complex cases can be analyzed on a case-by-case basis according to specific problems.

***

##  3.3. Quantum Algorithm for the Semiclassical Schrödinger Equation

**Authors:** Shi Jin, Xiantao Li, Nana Liu

In the semi-classical regime, due to $\hbar$ being small, there are significant multi-scale phenomena in the system, and traditional numerical methods require extremely fine grids to capture the characteristics of rapid oscillations. The following details how to use quantum algorithms to solve the Schrödinger equation in this scenario.

###  3.3.1. The semi-classical form of the Schrödinger equation

* In the semi-classical region, the Schrödinger equation is written as:

$$i\frac{\partial}{\partial t} |\psi(t)\rangle = H |\psi(t)\rangle, \quad H = -\frac{\hbar^2}{2}\Delta + \hbar^{-1} V(x)$$

###  3.3.2. Spatial Discretization and Pseudo-Spectral Method

* **Spatial Discretization:**

   Let the spatial domain be $[0,L]$, and the uniform grid be:

  $$\Delta x = \frac{L}{M}, \quad x_j = j \Delta x, \quad j = 0, 1, \dots, M-1$$

* **Pseudo-spectral method:**

   Solving spatial derivatives using Fourier series expansion, the Laplace operator can be efficiently computed through Fast Fourier Transform (FFT).

###  3.3.3. Time Evolution: Strang Splitting Method

* **Strang splitting step**

   To solve the time evolution problem, the splitting method is used to decompose the overall evolution operator into kinetic and potential energy parts. Its approximate formula is:

$$|\psi_{n+1}\rangle \approx U_K\left(\frac{\Delta t}{2}\right) U_V(\Delta t) U_K\left(\frac{\Delta t}{2}\right) |\psi_n\rangle$$

* **Potential Energy Operator:**

$$U_V(\Delta t) = \exp\left(-i\frac{\Delta t}{\hbar}V(x)\right)$$

* **Kinetic energy operator:**

$$U_K(\Delta t) = \exp\left(i\frac{\Delta t \hbar \Delta}{2}\right)$$

###  3.3.4. Complexity Estimation and Resource Analysis

When the solution has $\ell$ -order continuous derivatives, the quantum gate complexity is estimated as:

$$O\Big((\varepsilon \hbar)^{-1/2} \, \operatorname{polylog}\big((\varepsilon \hbar)^{-3/(2\ell)}\hbar^{-1-1/\ell}\big)\Big)$$

Furthermore, if only physical observables are considered, the time step can be chosen independently of $\hbar$, further reducing the overall complexity.

***

##  3.4. Quantum Algorithms for Nonlinear Partial Differential Equations

**Authors:** Shi Jin, Nana Liu

For nonlinear partial differential equations, traditional methods often require approximate linearization, which may introduce significant errors. This scheme uses the level set method to accurately map the nonlinear PDE to a linear PDE, and then combines the Schrödingerization method to implement quantum simulation, thereby preserving the nonlinear characteristics of the original problem.

###  3.4.1. Level Set Method Mapping

* **Mapping Principle:**
  Using the level set method, the solution of the nonlinear PDE is represented as an implicit surface, thereby transforming the nonlinear problem into a linear one without the need for low-order approximation.

* **Hamilton-Jacobi equation:**

$$\partial_t u + H(\nabla u, x) = 0,$$

Define  the level set function $\phi(t,x,p)$ as follows :

$$\phi(t,x,p=u(t,x)) = 0,$$

$\phi$ satisfies the following **linear Liouville equation**:

$$\partial_t \phi  + \nabla_p H \cdot \nabla_x \phi - \nabla_x H \cdot \nabla_p \phi = 0.$$

* **Nonlinear scalar first-order hyperbolic equation:**

$$\partial_t u + F(u) \cdot \nabla_x u + Q(x, u) = 0$$

Define the level set function $\phi(t,x,p)$ as follows:

$$\phi(t,x,p=u(t,x)) = 0,$$

satisfies $\phi$ the following equation:

$$\partial_t \phi  + F(p) \cdot \nabla_x \phi - Q(x,p) \partial_p \phi = 0.$$

* **Schrödingerization:** Introduce the mapped linear PDE using auxiliary variables and transform it into the Schrödinger equation .

###  3.4.2. Quantum Algorithm Construction and Complexity Analysis

* **Quantum Algorithm:** Construct quantum algorithms on the transformed Schrödinger system to achieve efficient computation of physical observables.

* **Complexity Advantage:**
  It is proven that when the initial data volume $M$is large, the consumption of quantum resources (number of gates, qubits) is independent of $M$, and even exponential acceleration can be achieved.

##  3.5. Quantum dynamics simulation with artificial boundary conditions

**Authors:** Shi Jin, Nana Liu, Xiantao Li, Yue Yu

When simulating quantum dynamics problems in practice, to prevent system information leakage, it is necessary to introduce artificial boundary conditions (ABC) within a finite computational domain. However, ABC will disrupt the unitarity of the system, making it difficult to directly apply traditional quantum simulation methods. This scheme converts non-unitary evolution into the form of the Schrödinger equation through the Schrödingerization method, thereby restoring unitarity.

###  3.5.1. Mathematical Modeling

Suppose the quantum wave function $\psi(x,t)$ satisfies the following Schrödinger equation:

$$i\frac{\partial \psi}{\partial t} = H\psi$$

where the Hamiltonian operator$H$ includes**kinetic and potential energy terms**:

$$H = -\frac{1}{2} \Delta + V(x)$$

If the computational domain is $[0,L]$, at the boundary $x=L$, set artificial boundary conditions:

$$\psi(L, t) = \alpha \psi(L-\Delta x, t) + \beta \frac{\partial \psi}{\partial x} \Big|_{x = L}$$

Where:

* $\alpha$ and $\beta$ are adjustment parameters used to simulate the boundary conditions of an open system.

* **Schrödingerization:** Introduce the mapped linear PDE using auxiliary variables and transform it into the Schrödinger equation.

###  3.5.2. Numerical Verification  and Complexity Analysis

* **Complexity Analysis:**

The complexity of Hamiltonian simulation is

$$\mathcal{O}\left( s \left\|H\right\|_{\max,1} \frac{\log(s\left\| H \right\|_{\max,1}/\varepsilon)}{\log\log(s\left\| H \right\|_{\max,1}/\varepsilon)} \right), \quad \left\|H\right\|_{\max,1} = \int_0^T \left\|H\right\|_{\max}(t) dt.$$

* **Numerical Verification:**&#xA;Through simulation experiments, it is verified that this method can maintain system stability and achieve high solution accuracy when dealing with artificial boundary conditions.

##  3.6. Quantum Simulation of Discrete Linear Dynamical Systems and Iterative Methods

**Authors:** Shi Jin, Nana Liu

Discrete Linear Dynamical Systems and Iterative Methods are widely used in numerical computation and engineering applications. Classical iterative methods usually require multiple matrix operations, resulting in high computational costs, while Quantum Computing, through Schrödingerization technology, can effectively simulate the continuous limit of discrete systems and be applied to solving linear equations and eigenvalue estimation problems.

###  3.6.1. Continuation of Iterative Methods

* **Continuous ODE representation:**
  For example,the iterative method for general linear problems can be expressed as

$$y_{k+1} = G y_{k} + g, \quad y_{k+1} - y_{k} = (G-I) y_{k} + g$$

can be written in continuous-time form:

$$\frac{dy(t)}{dt} = (G-I) y + g$$

* **Schrödingerization:** Introduce auxiliary variables into the transformed ordinary differential equation and further transform it into the Schrödinger equation.

###  3.6.2. Quantum Simulation and Complexity Analysis

* **Quantum Algorithm Implementation:**
  Utilize continuous-time quantum simulation technology to replace the matrix multiplication process in classical iteration, achieving more efficient iterative solutions.

* **Complexity Discussion:** Analyzed the advantages of the algorithm in terms of iterative convergence and quantum resources, and demonstrated that it can achieve lower complexity than classical methods in certain problems.

##  3.7. Quantum Algorithm for Multiscale Partial Differential Equations

**Authors:** Junpeng Hu, Shi Jin, Lei Zhang

Multiscale Partial Differential Equations (PDEs) are widely used in physics, engineering, and other scientific fields. These equations pose significant challenges for numerical solutions due to their inclusion of multiple spatiotemporal scales. Classical methods require the use of extremely fine grids and time steps to accommodate the multiscale nature, but this leads to high computational costs, especially in high-dimensional problems. Quantum Computing provides a new solution for multiscale PDEs, which can significantly reduce computational complexity in certain cases.

### 3.7.1. Multiscale Elliptic Equation

Elliptic multi-scale PDEs mainly appear in fields such as conduction problems and seepage problems in composite materials. We consider the following second-order elliptic equation:

$$-\nabla \cdot (A(x) \nabla u(x)) = f(x), \quad x \in D, \quad u(x) = 0, \quad x \in \partial D.$$

where the coefficient matrix $A(x)$has high oscillation and may have multiple scales.

* **Two-scale homogenization model**

For the two-scale case, assume that the coefficient matrix has the following structure:

$$A(x) := A(x, x/\varepsilon),$$

where $\varepsilon$ is the small-scale parameter. Using the homogenization method, we can construct the homogenized equation, whose solution $u_0(x)$ approximates the solution of the original equation:

$$\left\{\begin{aligned} &-\text{div}_{y} A(x,y) \left( \nabla_x u_0(x) + \nabla_y u_1(x,y) \right) = 0, \\ &-\text{div}_{x} \left[ \int_{Y} A(x,y) \left( \nabla_x u_0(x) + \nabla_y u_1(x,y) \right) \mathrm{d} y \right] = f(x), \\ &u_1 \text{ is } Y\text{-periodic in } y.  
    \end{aligned}\right.$$

* **Multiscale Homogenization Model**

$$    \left\{ \begin{aligned}
    &-\text{div}_{y_m} A\left( \nabla_x u_0(x) + \sum_{j=1}^m \nabla_{y_j} u_j \right) = 0, \\  
    &-\text{div}_{y_{k}} \left[ \int_{Y_{k+1}}\cdots\int_{Y_{m}}  A\left( \nabla_x u_0(x) + \sum_{j=1}^m \nabla_{y_j} u_j \right)\mathrm{d} y_{k+1}\cdots\mathrm{d} y_{m} \right] = 0, \quad 1\leq k \leq m-1,\\  
    &-\text{div}_{x} \left[ \int_{Y_{1}}\cdots\int_{Y_{m}}  A\left( \nabla_x u_0(x) + \sum_{j=1}^m \nabla_{y_j} u_j \right)\mathrm{d} y_{1}\cdots\mathrm{d} y_{m} \right] = f,\\  
    &u_k \text{ is $Y$-periodic with respect to } y_k.
    \end{aligned}\right.$$

* **Schrödingerization:** First approximate the linear algebraic system using ordinary differential equations, then introduce auxiliary variables, and convert it into a Schrödinger equation.

### 3.7.2. Multiscale Parabolic Equation and Wave Equation

Consider the following multi-scale heat conduction equation:

$$\frac{\partial u}{\partial t} - \nabla \cdot (A(x/\varepsilon) \nabla u) = f(x, t),$$

where $A(x/\varepsilon)$has the characteristic of rapid oscillation.

* **Two-scale homogenization model**

$$     \left\{ \begin{aligned}
    &-\text{div}_{y} A(y)\left( \nabla_x u_0(x,t) + \nabla_y u_1(x,y,t) \right) = 0, \\
    &\frac{\partial u_0(x,t)}{\partial t}  -\text{div}_{x} \left[ \int_{Y}  A(y)\left( \nabla_x u_0(x,t) + \nabla_y u_1(x,y,t) \right)\mathrm{d} y \right] = f(x,t), \\
    &u_1 \text{ is $Y$-periodic with respect to $y$},
    \end{aligned}\right.
 $$

* **Schrödingerization:**&#x46;irst, perform time discretization on the equations of the finite element method, then convert them into ordinary differential equations and apply the Schrödingerization method

* **Wave Equation**: First, transform it into a first-order equation, and then handle it in the same way as the parabolic equation

### 3.7.3. Computational Complexity Analysis

* The computational complexity of classical numerical methods is usually $O(N^d)$, where $N$ is the number of grid points, $d$ is the dimension.

* The computational complexity of the Quantum Computing method can be reduced to: $O(\text{polylog}(N))$.

##  3.8. Quantum Simulation of Maxwell's Equations

**Authors:** Shi Jin, Nana Liu, Chuwen Ma

Maxwell's equations describe the spatio-temporal evolution of electromagnetic fields. Traditional numerical methods (such as the Yee algorithm) can well preserve physical properties during the discretization process, but in Quantum Computing, they need to be converted into the form of the Schrödinger equation to adapt to the quantum simulation framework.

###  3.8.1. Basic Forms of Maxwell's Equations

* **Formula:**

$$\begin{aligned}
\frac{\partial \mathbf{D}}{\partial t} - \nabla \times \mathbf{H} &= -\mathbf{J},\\[1mm]
\frac{\partial \mathbf{B}}{\partial t} + \nabla \times \mathbf{E} &= 0,\\[1mm]
\nabla \cdot \mathbf{B} &= 0,\\[1mm]
\nabla \cdot \mathbf{D} &= \rho.
\end{aligned}$$

###  3.8.2. Handling boundary conditions and interface problems

* **Introduction to Boundary Conditions:** Physical boundary conditions (such as perfect conductors and impedance boundaries) require that the electric and magnetic fields satisfy specific constraints. In traditional numerical methods, these conditions are maintained through specific discretization schemes, but they need to be appropriately transformed in quantum simulations.

* **Unitary Transformation and Auxiliary Variables:** By introducing auxiliary variables and unitary transformation, non-homogeneous boundary conditions are transformed into homogeneous conditions.

###  3.8.3. Schrödingerization Transformation and Numerical Implementation

* **Conversion Steps:**
  Use the twisted phase transformation to convert the Maxwell equations into a high-dimensional Schrödinger system, and then combine the Trotter splitting method and Fourier transform to achieve time evolution.

* **Numerical Verification:** 
  The effectiveness of this method in maintaining magnetic field divergence-free and energy conservation was verified through numerical experiments, while the requirements for quantum gate complexity and qubit resources were also discussed.

***

##  3.9. More Application Cases

This method is not only applicable to the heat equation and the convection equation, but can also be applied to more complex mathematical models, such as:

* Black-Scholes Equation (Financial Marekt Modeling)

* Fokker-Planck Equation (Stochastic Process)

* Linear Boltzmann Equation (Particle Transport)

* Vlasov-Fokker-Planck Equation (Plasma Dynamics)

* Hamilton-Jacobi Equation (Nonlinear Dynamical System)

***

#  4. Numerical Calculation

## 4.1. Algorithm Simulation Example

### 4.1.1. Grover's Algorithm

* **Function**: Quickly search for a target in an unordered database (e.g., find a specific entry from 1 million data entries).

* **Traditional method**: On average, 500,000 queries are required;**Grover's algorithm**: Only about 1,000 queries are needed.

* **Python Code** (Qiskit Implementation):
  ```
  from qiskit import QuantumCircuit, Aer, execute
  # Construct a Grover circuit (2 qubits)
  qc = QuantumCircuit(2)
  qc.h([0,1])        # Apply the H gate to create a superposition state
  qc.cz(0,1)         # Apply the CZ gate to mark the target state
  qc.h([0,1])        # Apply the H gate again # Simulate the run and output the results
  simulator = Aer.get_backend('statevector_simulator')
  result = execute(qc, simulator).result()
  print(result.get_statevector())  # Output the probability distribution of quantum states
  ```

### 4.1.2. QAOA Algorithm:

* **Function**: Used to solve combinatorial optimization problems, such as the Traveling Salesman Problem (TSP).

* **Principle**: Find the optimal solution by alternately applying Hamiltonian simulation and mixing operations.

* Python code (implemented in Qiskit):
  ```
  from qiskit import Aer, execute
  from qiskit.circuit.library import QAOAAnsatz
  from qiskit.algorithms.optimizers import COBYLA
  from qiskit.opflow import PauliSumOp
  from qiskit.algorithms import QAOA

  # Define the problem Hamiltonian
  hamiltonian = PauliSumOp.from_list([("ZZ", 1), ("IZ", 0.5), ("ZI", 0.5)]) # Build a QAOA circuit
  qaoa = QAOA(optimizer=COBYLA(), reps=2, quantum_instance=Aer.get_backend('statevector_simulator'))
  result = qaoa.compute_minimum_eigenvalue(hamiltonian)
  print(result.eigenvalue)  # Output the minimum eigenvalue
  ```

### 4.1.3. VQE Algorithm: A Powerful Tool for Quantum Chemistry Simulation

* **Function**: Efficiently solve the ground state energy of molecular Hamiltonian using a Quantum Computer, used for calculating the ground state energy of molecules, and widely applied in quantum chemistry and materials science.

* **Traditional Approach**: Classical computers require exponential time to compute the ground-state energy of complex molecules.

* **Python Code (Qiskit Implementation)**:
  ```
  from qiskit import Aer, execute
  from qiskit.aqua.algorithms import VQE
  from qiskit.aqua.components.optimizers import COBYLA
  from qiskit.chemistry.drivers import PySCFDriver
  from qiskit.chemistry.core import Hamiltonian, QubitMappingType
  # Define the molecule (take the hydrogen molecule as an example)
  driver = PySCFDriver(atom='H .0 .0 .0; H .0 .0 0.735', unit='ANGSTROM')
  qmolecule = driver.run()# Construct the Hamiltonian
  core = Hamiltonian(qubit_mapping=QubitMappingType.PARITY)
  qubit_op, _ = core.run(qmolecule)# Set up the VQE algorithm
  optimizer = COBYLA(maxiter=100)
  vqe = VQE(qubit_op, optimizer, quantum_instance=Aer.get_backend('statevector_simulator'))# Run VQE and output the results
  result = vqe.run()
  print('Ground state energy:', result['eigenvalue'])
  ```

### 4.1.4. Shor's Algorithm: The "Quantum Weapon" for Breaking RSA Encryption

* **Function**: Quantum Computers can perform factorization in polynomial time, which is used for large number prime factorization and poses a threat to traditional encryption algorithms (such as RSA).

* **Traditional Approach**: Classical computers take hundreds of years to factorize a large number.

* **Python Code (Qiskit Implementation)**:
  ```
  from qiskit import Aer, execute
  from qiskit.aqua.algorithms import Shor
  from qiskit.aqua import QuantumInstance
  # Set up the Shor's algorithm (taking the factorization of 15 as an example)
  N = 15 # The number to be factored
  shor = Shor(N) # Run the Shor algorithm
  backend = Aer.get_backend('qasm_simulator')
  quantum_instance = QuantumInstance(backend, shots=1024)
  result = shor.run(quantum_instance)
  print('The result of prime factorization:', result['factors'])
  ```

***

### 4.1.5. Deutsch-Jozsa Algorithm: The "Introductory Algorithm" of Quantum Computing

* **Function**: A Quantum Computer can determine whether a function is a "constant function" or a "balanced function" with just one query.

* **Traditional Method**: A classical computer requires multiple queries to determine.

* **Python Code (Qiskit Implementation)**:
  ```
  from qiskit import QuantumCircuit, Aer, execute
  # Build the Deutsch - Jozsa circuit (2 qubits)
  qc = QuantumCircuit(2, 1)
  qc.x(1)           # Initialize the target qubit to |1⟩
  qc.h([0,1])       # Apply the Hadamard gate to create a superposition state. Assume that the function f(x) is a balanced function (for example, f(0)=0, f(1)=1)
  qc.cx(0,1)        # Implement f(x) using the CNOT gate
  qc.h(0)           # Apply the H gate again
  qc.measure(0, 0)  # Simulate the measurement results, run the simulation, and output the results
  simulator = Aer.get_backend('qasm_simulator')
  result = execute(qc, simulator, shots=1024).result()
  counts = result.get_counts()
  print('measurement results:', counts)
  ```

### 4.1.6. HHL Algorithm: Solving Quantum Linear Systems of Equations

* **Function**$A\vec{x}=\vec{b}$

* **Key Steps**:

  1\. Quantum Phase Estimation

  2\. Controlled Rotation

  3\. Inverse Phase Estimation

* **Mathematical Representation**: $\sum_j \beta_j \lambda_j^{-1} \ket{u_j}$

### 4.1.7. Quantum Fourier Transform (QFT)

* **Function**: Quantum version of the Discrete Fourier Transform

* **Mathematical Principles:**$\frac{1}{\sqrt{N}}\sum_{y=0}^{N-1} e^{2\pi i xy/N}\ket{y}$

* **Python Code (Qiskit Implementation)**:
  ```
  from qiskit.circuit.library import QFT
  qc = QuantumCircuit(3)
  qc.append(QFT(num_qubits=3), [0,1,2])
  ```

### 4.1.8. Quantum Singular Value Transformation (QSVT)

* **Function**: General Quantum Algorithm Framework (including HHL, Grover, etc. as special cases)

* **Mathematical Core:**$\sum_j f(\sigma_j)\ket{\psi_j}\bra{\phi_j}$

* Application Scenarios:

  * Matrix Inversion (HHL)

  * Hamiltonian Simulation

  * Signal Processing

###  4.1.9. Quantum Circuit Design: Building "Quantum Lego"~~

* ~~**Basic Structure**: ~~

  * ~~**Qubit lines**: Horizontally arranged, representing the evolution path of qubits.~~

  * ~~**Quantum Gates**: Add operations (such as H gate, CNOT gate) on the line.~~

  * ~~**Measurement operation**: The final step converts the quantum state into a classical bit (0/1).~~

* ~~**Example Circuit: Quantum Adder**~~

  * ~~**Function**: Calculate the sum of two qubits (e.g., ∣10⟩→$\ket{1}$∣10⟩→$\ket{1}$, with the carry stored in the third qubit).~~

  * ~~**Circuit Diagram**: ~~

  * ~~**Optimization Techniques**: Merge adjacent single gates to reduce the impact of noise.~~

* ~~**Example Circuit: Quantum Fourier Transform (QFT)**~~

  * ~~**Function**: Converting quantum states from the time domain to the frequency domain is a core component of many quantum algorithms.~~

  * ~~**Circuit Diagram**: ~~

##  4.2. 4.1.1 Quantum Machine Learning: The "Quantum Acceleration" of AI~~

* ~~**Quantum Support Vector Machine (QSVM)**: ~~

  * ~~**Principle**: Utilize the quantum function to process high-dimensional data.~~

  * ~~**Application**: Financial Fraud Detection (rapid identification of abnormal transactions). ~~

* ~~**Quantum Neural Networks (QNN)**: ~~

  * ~~**Principle**: Encode data using quantum states and construct network layers with quantum gates.~~

  * ~~**Example**: Google demonstrated image classification using the Sycamore quantum processor, with a speed far exceeding that of classical computers. ~~

* ~~**Quantum Machine Learning Case: Quantum Classifier**: ~~

  * ~~**Function: Use quantum circuits to classify data.**~~

  * ~~**Pseudocode:**~~

***

# 5. Quantum Computing Glossary

| Terms |	Definitions and examples |
| ----- | ------------------------ |
| Quantum decoherence |	Quantum systems lose their superposition state due to environmental interference. For example, superconducting qubits decohere rapidly at room temperature.|
| Quantum error correction |	Protect quantum information through redundant encoding. For example, the Surface Code can correct bit - flip errors.|
| Quantum advantage |	Quantum computers outperform classical computers in specific tasks. For example, Google achieved the random circuit sampling task in 2019, which usually means that the computational complexity is exponentially lower than that of classical algorithms.|
| Quantum teleportation |	Using entangled states to transmit quantum information does not require the physical transmission of particles (short - distance transmission has been achieved in experiments).|
| Quantum volume |	Indicators for measuring the performance of quantum computers include the number of qubits, gate accuracy, etc. (IBM's quantum volume has reached 128).|
| Hamiltonian simulation |	Given the Hamiltonian H, implement the unitary operator exp(-iHt).|
| Block coding |	Given the operator A, find the unitary operator U such that a part of it can approximate A, so that it can be implemented on a quantum computer.|

***

#  6. Recommended Learning Resources

##  6.1. Introductory Books and Documents

* **Open Course on Quantum Computing** (Li Tiefu): A Chinese introductory book covering basic theories and algorithms.

* **Qiskit Official Tutorial** (IBM): Step-by-step guide to quantum programming, including an online emulator ([link](https://qiskit.org/)).

##  6.2. Tools and Platforms

* **IBM Quantum Experience**: Free access to the real Quantum Computer ( [link ](https://quantum-computing.ibm.com/)).

* **Google Cirq**: An open-source framework that supports complex circuit design ([link](https://cirq.readthedocs.io/)).

* **PennyLane**: Quantum Machine Learning library, compatible with PyTorch ([link](https://pennylane.ai/)).

##  6.3. Online Courses and Community

* **Coursera "Introduction to Quantum Computing"** (University of St Andrews): Learn quantum programming from scratch ([Link](https://www.coursera.org/)).

* **Quantum Computing Open Source Community** (GitHub): Participate in open source projects such as Qiskit, Cirq (search for "Quantum Computing").

***

#  7. Summary: Quantum Computing - The Future Is Here

Quantum Computing is moving from the laboratory to reality, with its core principles (superposition, entanglement) and tools (Qiskit, quantum hardware) opening the door to a new world for developers. Through this guide, you can:

1. **Understanding the Basics**: From coin rotation to twin sensing, master the essence of qubits.

2. **Hands-on Practice**: Write quantum algorithms and design quantum circuits using Python.

3. **Explore Applications**: Experience "Quantum Advantage" in fields such as Machine Learning and Cryptography.

**Next Action**:

* Visit IBM Quantum Experience and run your first quantum program.

* Join the Quantum Open Source Community and explore cutting-edge technologies with developers worldwide.

# 8. References

* [Shi Jin, Nana Liu, Yue Yu.(2022).Quantum simulation of partial differential equations via Schrodingerization: technical details](https://arxiv.org/abs/2212.14703)

* [IBM Quantum. (2023). *What is quantum computing?* ](https://www.ibm.com/quantum-computing/what-is-quantum-computing/)

* [Shi Jin, Nana Liu, Chuwen Ma.(2023).Quantum simulation of Maxwell's equations via Schrödingersation](https://arxiv.org/abs/2308.08408)

* [Junpeng Hu, Shi Jin, Lei Zhang.(2023).Quantum Algorithms for Multiscale Partial Differential Equations](https://arxiv.org/abs/2304.06902)

* [Shi Jin, Nana Liu.(2023).Quantum simulation of discrete linear dynamical systems and simple iterative methods in linear algebra via Schrodingerization](https://arxiv.org/abs/2304.02865)

* [Shi Jin, Nana Liu, Xiantao Li, Yue Yu.(2023).Quantum Simulation for Quantum Dynamics with Artificial Boundary Conditions](https://arxiv.org/abs/2304.00667)

* [Shi Jin, Nana Liu.(2022).Quantum algorithms for computing observables of nonlinear partial di erential  equations](https://arxiv.org/pdf/2202.07834)

* [Shi Jin, Xiantao Li, Nana Liu, Yue Yu.(2023).Quantum Simulation for Partial Differential Equations with Physical Boundary or Interface Conditions](https://arxiv.org/abs/2305.02710)

* [Shi Jin, Nana Liu, Yue Yu.(2023).Quantum simulation of partial differential equations: Applications and detailed analysis](https://ins.sjtu.edu.cn/people/shijin/PS/PRA-JLY.pdf)

* [Shi Jin, Xiantao Li, Nana Liu.(2022).On quantum algorithms for the Schrödinger equation in the semi-classical regime](https://arxiv.org/pdf/2112.13279v2)



