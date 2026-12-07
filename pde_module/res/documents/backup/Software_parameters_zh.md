# 微分方程求解帮助文档

此文档对我们求解的各类微分方程的参数、边值条件、初始条件、离散格式进行说明，最后说明使用的薛定谔化方法。关于薛定谔化方法的详细介绍请见[schrödingerization](https://randbatch.com/unitarylab/Quantum_Computing_Guide.html#basic-introduction-to-schrodingerization-method)。

## 方程类型

###  热方程（Heat Equation）
- **数学表达式**：$\frac{\partial u}{\partial t} = a \frac{\partial^2 u}{\partial x^2} + f(x)$
- **描述**: 描述热量在介质中由高温向低温的传导过程，体现能量通过分子热运动的扩散规律。扩散系数$a$越大，热量传导越快，适用于金属热处理中温度场计算、建筑墙体保温设计、半导体芯片热损耗分析等场景，可预测物体在加热或冷却过程中的温度分布变化。
- **薛定谔化后哈密顿量**：$H = - a \hat{\eta} \otimes \hat{p}^2 \approx a D_{\eta} \otimes D^{\Delta}$（薛定谔化后的$H_2=0$, 哈密顿模拟中$U_2=0$）
####  参数说明：
- **a**：扩散系数，决定热量扩散速度，要求a > 0，默认值0.1
- **L**：计算区域长度，默认计算区域[0, L]，默认值17
- **T**：计算最终时间，默认计算时间[0, T]，默认值1
- **f**: 源项，常数（中级用户）或自定义函数（高级用户），它决定了热源的分布，默认值0

####  边界条件
#####  齐次迪利克雷边界（Homogeneous Dirichlet Boundary）
- **数学表达式**：$u(0, t) = g_1, u(L, t) = g_2$
- **描述**：直接固定边界物理量为常数值（如温度、位移），例如金属棒两端维持0℃恒温，或桥梁支座固定端位移始终为0，用于模拟具有明确边界值的物理系统。  
- **参数说明**：
    - **g1**：左边界常数值，固定为0
    - **g2**：右边界常数值，固定为0

#####  周期边界（Periodic Boundary）
- **数学表达式**：$u(0, t) = u(L, t)$
- **描述**：边界两侧物理量满足周期性连续（如u(0,t)=u(L,t)），类似将空间闭合为环，常用于大气环流模型（模拟全球气候闭合边界）或晶体电子波函数计算，消除人为边界干扰。  

####  初始条件
#####  Sine 函数初值（Sine Function Initial Condition）
- **数学表达式**：$u(x, 0) = b \sin(2\pi(x + c) / L)$
- **描述**：以正弦函数设定初始物理量分布，适用于模拟周期性初始扰动，如弦振动初始波形或热传导中周期性温度分布。  
- **参数说明**：
    - **b**：正弦函数振幅，固定为1
    - **c**：正弦函数相位，固定为0

#####  间断函数初值（Discontinuous Function Initial Condition）
- **数学表达式**：$u(x, 0) = b, \ x\in [0, L/2), \quad u(x, 0) = c, \ x\in [L/2, L]$
- **描述**：用分段常数刻画初始不连续物理量，常用于模拟冲击波、激波等具有突变界面的初始状态，或材料分界面的物理量突变。  
- **参数说明**：
    - **b**：间断函数左侧值，固定为0
    - **c**：间断函数右侧值，固定为1

#### 离散格式
中心差分法（Central Difference Scheme）
- **数学表达式**：$\Delta u_{i} \approx \frac{\Delta t}{\Delta x^2} (u_{i+1}^{n} - 2u_{i}^{n} + u_{i-1}^{n})$
- **描述**：用相邻节点值的二阶差分近似空间导数，适用于光滑物理场的均匀网格离散，如热传导问题中的温度梯度计算。  
- **参数说明**：
    - **nx**：空间量子比特数，决定空间离散化精度，默认值4


###  2D热方程（2D Heat Equation）
- **数学表达式**：$\frac{\partial u}{\partial t} = a_1 \frac{\partial^2 u}{\partial x^2} + a_2 \frac{\partial^2 u}{\partial y^2}$
- **描述**: 将热传导扩展至二维平面，同时考虑x和y方向的温度梯度影响，适用于薄板、集成电路板等平面结构。例如，分析电路板多热源的温度场分布以优化散热设计，或模拟地壳二维热流分布研究地热资源。  
- **薛定谔化后哈密顿量**：$H = -\hat{\eta} \otimes \left( a_1 \hat{p}_x^2 + a_2 \hat{p}_y^2 \right) \approx D_{\eta} \otimes \left(a_1 (D^{\pm})^2 \otimes I + a_2 I \otimes (D^{\pm})^2 \right)$ （薛定谔化后的$H_2=0$, 哈密顿模拟中$U_2=0$）

####  参数说明：
- **a**：扩散系数，x和y方向默认值均为0.1
- **L**：计算区域长度，默认计算区域[0, L]，默认值17
- **T**：计算最终时间，默认计算时间[0, T]，默认值1

####  边界条件
#####  齐次迪利克雷边界（Homogeneous Dirichlet Boundary）
- **数学表达式**：$u(0, t) = g_1, u(L, t) = g_2$
- **描述**：直接固定边界物理量为常数值（如温度、位移），例如金属棒两端维持0℃恒温，或桥梁支座固定端位移始终为0，用于模拟具有明确边界值的物理系统。  
- **参数说明**：
    - **g1**：左边界常数值，固定为0
    - **g2**：右边界常数值，固定为0

#####  周期边界（Periodic Boundary）
- **数学表达式**：$u(0, t) = u(L, t)$
- **描述**：边界两侧物理量满足周期性连续（如u(0,t)=u(L,t)），类似将空间闭合为环，常用于大气环流模型（模拟全球气候闭合边界）或晶体电子波函数计算，消除人为边界干扰。  

####  初始条件
##### 2D Sine 函数初值（2D Sine Function Initial Condition）
- **数学表达式**：$u(x, y, 0) = \sin(\pi x / L) \sin(\pi y / L)$
- **描述**：以正弦函数设定初始物理量分布，适用于模拟周期性初始扰动，如弦振动初始波形或热传导中周期性温度分布。  

#### 离散格式
##### 中心差分法（Central Difference Scheme）
- **数学表达式**：$\Delta u_{i} \approx \frac{\Delta t}{\Delta x^2} (u_{i+1}^{n} - 2u_{i}^{n} + u_{i-1}^{n})$
- **描述**：用相邻节点值的二阶差分近似空间导数，适用于光滑物理场的均匀网格离散，如热传导问题中的温度梯度计算。  
- **参数说明**：
    - **nx**：空间量子比特数，决定空间离散化精度，默认值4


###  对流方程（Advection Equation）
- **数学表达式**：$\frac{\partial u}{\partial t} = a \frac{\partial u}{\partial x}$
- **描述**: 刻画物质（如污染物、水汽）随流体运动的传输过程，速度$a$决定物理量的迁移方向与速率。在环境科学中可模拟河流污染物随水流扩散路径，气象学中用于分析大气对流层中水汽的传输，石油工程中描述油藏内原油的流动规律。  
- **薛定谔化后哈密顿量**：$H = -a \hat{p} \approx a \frac{D^{\pm}}{i}$（此处为中心差分，可直接进行哈密顿模拟。当使用迎风格式时，需要使用薛定谔化）。

####  参数说明
- **a**：对流速度，决定波传播速度，迎风格式与a正负相关，默认值0.1
- **L**：计算区域长度，默认计算区域[0, L]，默认值16
- **T**：计算最终时间，默认计算时间[0, T]，默认值1

####  边界条件
#####  齐次迪利克雷边界（Homogeneous Dirichlet Boundary）
- **数学表达式**：$u(0, t) = g_1, u(L, t) = g_2$
- **描述**：直接固定边界物理量为常数值（如温度、位移），例如金属棒两端维持0℃恒温，或桥梁支座固定端位移始终为0，用于模拟具有明确边界值的物理系统。  
- **参数说明**：
    - **g1**：左边界常数值，固定为0
    - **g2**：右边界常数值，固定为0

#####  周期边界（Periodic Boundary）
- **数学表达式**：$u(0, t) = u(L, t)$
- **描述**：边界两侧物理量满足周期性连续（如u(0,t)=u(L,t)），类似将空间闭合为环，常用于大气环流模型（模拟全球气候闭合边界）或晶体电子波函数计算，消除人为边界干扰。  

####  初始条件
#####  Sine 函数初值（Sine Function Initial Condition）
- **数学表达式**：$u(x, 0) = b \sin(2\pi(x + c) / L)$
- **描述**：以正弦函数设定初始物理量分布，适用于模拟周期性初始扰动，如弦振动初始波形或热传导中周期性温度分布。  
- **参数说明**：
    - **b**：正弦函数振幅，固定为1
    - **c**：正弦函数相位，固定为0

#####  间断函数初值（Discontinuous Function Initial Condition）
- **数学表达式**：$u(x, 0) = b, \ x\in [0, L/2), \quad u(x, 0) = c, \ x\in [L/2, L]$
- **描述**：用分段常数刻画初始不连续物理量，常用于模拟冲击波、激波等具有突变界面的初始状态，或材料分界面的物理量突变。  
- **参数说明**：
    - **b**：间断函数左侧值，固定为0
    - **c**：间断函数右侧值，固定为1

####  离散格式
#####  中心差分法（Central Difference Scheme）
- **数学表达式**：$\Delta u_{i} \approx a\frac{\Delta t}{2 \Delta x} (u_{i+1}^{n} - u_{i-1}^{n})$
- **描述**：用相邻节点值的一阶差分近似空间导数，适用于光滑物理场的均匀网格离散。  
- **参数说明**：
    - **nx**：空间量子比特数，决定空间离散化精度，默认值4

#####  迎风格式（Upwind Scheme）
- **数学表达式**：$\Delta u_{i} \approx a\frac{\Delta t}{\Delta x} (u_{i}^{n} - u_{i-1}^{n}), a > 0$
- **描述**：根据对流速度方向选取上游节点值近似导数，可避免对流问题中数值振荡，常用于河流污染物扩散、大气对流等带方向性传输的模拟。  
- **参数说明**：
    - **nx**：空间量子比特数，决定空间离散化精度，默认值4


###  Black-Scholes方程
- **数学表达式**：$\frac{\partial u}{\partial t} = a\left( r - \frac{\sigma^2}{2} \right) \frac{\partial u}{\partial x} + \frac{\sigma^2}{2} \frac{\partial^2 u}{\partial x^2} - ru$
- **描述**：金融领域核心模型，结合无风险利率$r$和标的资产波动率$\sigma$，描述期权价格随时间的变化。常用于欧式期权定价、投资组合风险对冲（如股票期权估值），以及量化交易中捕捉市场价格与理论价格的套利机会。  
- **方程预处理**: 利用齐次化形式进行预处理，由于边界条件为$u_N(t)=-K e^{-rt}$，我们可以引入一个新的变量$\mathbf{v}$，满足：

  $$ \mathbf{v}_t = -r \mathbf{v}, \quad \mathbf{v}_0 = \left[0;\cdots;0; -K \left( \frac{r - \frac{\sigma^2}{2}}{2h} + \frac{\sigma^2}{2h^2} \right)\right] $$

    则原方程转化为

    $$ \frac{d\mathbf{u}}{dt} = \mathbf{A} \mathbf{u} + \mathbf{e}_N \mathbf{e}_N^T \mathbf{v}, \quad \mathbf{A} = a\left( r - \frac{\sigma^2}{2} \right) D^\pm + \frac{\sigma^2}{2} D^\Delta - rI $$

    $$ d \begin{bmatrix}
        \mathbf{u} \\ \mathbf{v}
    \end{bmatrix} / dt= \begin{bmatrix}
        \mathbf{A} & \mathbf{e}_N \mathbf{e}_N^T \\
        \mathbf{0} & -r \mathbf{I}
    \end{bmatrix} \begin{bmatrix}
        \mathbf{u} \\ \mathbf{v}
    \end{bmatrix}  \triangleq (\tilde{H}_1 + i\tilde{H}_2) \tilde{\mathbf{u}}$$

    令

    $$ H_1 = \frac{\mathbf{A} + \mathbf{A}^\dagger}{2}, \quad H_2 = \frac{\mathbf{A} - \mathbf{A}^\dagger}{2i} $$

    则有

    $$ \tilde{H}_1 = \ket{0}\bra{0} \otimes H_1 + X \otimes \ket{1}\bra{1}^{n} - \ket{1}\bra{1}\otimes rI, \quad \tilde{H}_{2} = \ket{0}\bra{0} \otimes H_2 + Y \otimes \ket{1}\bra{1}^{n} $$

- **薛定谔化后哈密顿量**：

  $$H = \hat{\eta} \otimes (|0\rangle \langle 0| \otimes H_1 - |1\rangle \langle 1| \otimes rI + X \otimes |1\rangle \langle 1|^n) + I \otimes (|0\rangle \langle 0| \otimes H_2 + Y \otimes |1\rangle \langle 1|^n) $$

####  参数说明：
- **K**：行权价格，决定行使权利时股票价格，默认值30
- **r**：无风险利率，无风险资产年化收益率，默认值0.02
- **sigma**：波动率，股票价格变动标准差，默认值0.3
- **L1**：计算区域最左端，默认值np.log(1e-4)
- **L2**：计算区域最右端，默认值np.log(10 * K)
- **T**：计算最终时间，默认计算时间[0, T]，默认值1

####  边界条件：
BS-欧式期权边界（BS-European Option Boundary）
- **数学表达式**：$u(x, t) = -e^{x}, \ x \to -\infty, \quad u(x, t) = -Ke^{-rt}, \ x \to +\infty$
- **描述**：金融模型中标的资产价格极端情况下的期权价值极限（$x\rightarrow -\infty$时$u=-e^x$，$x\rightarrow +\infty$时$u=-Ke^{-rt}$），用于欧式期权定价中处理股价趋近于零或无穷大时的边界条件，确保定价合理性。

####  初始条件
BS-欧式期权初值（BS-European Option Initial Condition）
- **数学表达式**：$u(x, 0) = \max(-K, -e^{x})$
- **描述**: 欧式期权初值

####  离散格式
##### 中心差分法（Central Difference Scheme）
- **数学表达式**：$\Delta u_{i} \approx  \left( r - \frac{\sigma^2}{2} \right) \frac{\Delta t}{2 \Delta x}(u_{i+1}^n-u_{i-1}^n) + \frac{\sigma^2}{2} \frac{\Delta t}{(\Delta x)^2}(u_{i+1}^n+u_{i-1}^n-2u_i^n) - ru_i^n$
- **描述**：用相邻节点值的一阶和二阶差分近似空间一阶、二阶导数，适用于光滑物理场的均匀网格离散。  
- **参数说明**：
    - **nx**：空间量子比特数，决定空间离散化精度，默认值4


###  一维弹性波方程（Elastic Wave Equation）
- **数学表达式**：$\rho \frac{\partial^2 \mathbf{u}}{\partial t^2} = (\lambda + \mu) \nabla (\nabla \cdot \mathbf{u}) + \mu \nabla^2 \mathbf{u}$
- **描述**：描述弹性介质中机械波（如地震波、超声波）的传播，拉梅系数$\lambda$、$\mu$与介质密度$\rho$共同决定波速。在地震学中用于反演地球内部结构，无损检测中通过超声波探测金属构件裂纹，石油勘探中利用地震波数据定位地下油气藏。
- **方程预处理**：
    速度-应力公式：定义速度和应力算子，可以将原始方程转化为一阶方程。
    对于一维情况，弹性波方程可简化为：
    $$ \rho \partial_{tt} u = (\lambda + 2\mu) \partial_{xx} u. $$
    此时定义速度 $v = \partial_t u$ 和应力 $\sigma = (\lambda + 2\mu) \partial_x u$ 可得：

    $$ \rho \partial_{t} v = \partial_{x} \sigma, \quad \partial_{t} \sigma = (\lambda + 2\mu) \partial_{x} v. $$

    记纵向介质波速 $c_p = \sqrt{\frac{\lambda+2\mu}{\rho}}$，并令 $\tilde{\sigma} = \sigma / \sqrt{(\lambda + 2\mu) \rho}$，则有

    $$ \partial_t v = c_p \partial_x \tilde{\sigma}, \quad \partial_t \tilde{\sigma} = c_p \partial_x v. $$
    
    此时方程转化为一阶方程组，且无需薛定谔化即可进行哈密顿模拟。

- **薛定谔化后哈密顿量**：$H = -|0\rangle \langle 1| \otimes \hat{p} - |1\rangle \langle 0| \otimes \hat{p} \approx \ket{0}\bra{1} \otimes \frac{D^\pm}{i} + \ket{1}\bra{0} \otimes \frac{D^\pm}{i}$
####  参数说明：
- **rho**：介质密度，影响波传播速度，默认值1
- **lambda**：第一拉梅系数，默认值0.4
- **mu**：第二拉梅系数，默认值0.15
- **L**：计算区域长度，默认计算区域[0, L]，默认值10
- **T**：计算最终时间，默认计算时间[0, T]，默认值1

####  边界条件
周期边界（Periodic Boundary）
- **数学表达式**：$u(0, t) = u(L, t)$
- **描述**：边界两侧物理量满足周期性连续（如u(0,t)=u(L,t)），类似将空间闭合为环，常用于大气环流模型（模拟全球气候闭合边界）或晶体电子波函数计算，消除人为边界干扰。

####  初始条件
弹性波方程初值（Elastic Wave Equation Initial Condition）
- **数学表达式**：$v(x, 0) = 0, \quad \sigma(x,0) = \exp(-(x-5)^5)$
- **描述**：设定弹性介质初始速度为0、应力为高斯分布，模拟局部应力激发的弹性波初始状态，如地震波源或材料敲击初始条件。

####  离散格式
##### 中心差分法（Central Difference Scheme）
- **数学表达式**：$\Delta u_{i} \approx  \frac{\Delta t}{(\Delta x)^2}(u_{i+1}^n+u_{i-1}^n-2u_i^n) $
- **描述**：用相邻节点值的差分近似空间导数，适用于光滑物理场的均匀网格离散。  
- **参数说明**：
    - **nx**：空间量子比特数，决定空间离散化精度，默认值4


###  一维Burgers方程(Burgers' equation)
- **数学表达式**：$\frac{\partial \mathbf{u}}{\partial t} + u\frac{\partial \mathbf{u}}{\partial x} = \nu \frac{\partial^2u}{\partial x^2}$
- **描述**：描述非线性对流与粘性扩散共同作用下的波动行为，是流体力学中模拟激波（Shock Wave）形成的基础模型。参数$\nu$表示运动粘性系数，控制扩散效应强度。当$\nu=0$ 时，方程退化为无粘Burgers方程，解中可能出现不连续的激波；当$\nu >0$ 时，粘性效应使激波过渡为平滑的行波解。
- **方程预处理**：
水平集方法（Level set method）: 在预期值域范围内取不同水平值$l$，将非线性方程转化为更高维的线性刘维尔（Louville）方程。  
定义水平集函数$\phi(t,x,p=u(t,x))=0$。对于每个水平值$l$，可求解对流方程$\partial_t \phi + l \nabla_x \phi=0$，初值条件为$\phi(0,x,l)=\delta (l-u(0,x))$。原方程解$u(t,x)$可以由$\frac{\int l \phi(t,x,l) dl}{\int \phi(t,x,l) dl}$还原。

- **薛定谔化后哈密顿量**：$H = l\hat{p}-\nu\hat{p}^2$（此处为中心差分，无需使用薛定谔化）

####  参数说明
- **$\nu$**：扩散系数，粘性扩散使激波过渡为平滑的行波解，默认值0
- **L**：计算区域长度，默认计算区域[0, L]，默认值2
- **T**：计算最终时间，默认计算时间[0, T]，默认值0.2

####  边界条件
#####  齐次迪利克雷边界（Homogeneous Dirichlet Boundary）
- **数学表达式**：$u(0, t) = g_1, u(L, t) = g_2$
- **描述**：直接固定边界物理量为常数值（如温度、位移），例如金属棒两端维持0℃恒温，或桥梁支座固定端位移始终为0，用于模拟具有明确边界值的物理系统。  
- **参数说明**：
    - **g1**：左边界常数值，固定为0
    - **g2**：右边界常数值，固定为0

#####  周期边界（Periodic Boundary）
- **数学表达式**：$u(0, t) = u(L, t)$
- **描述**：边界两侧物理量满足周期性连续（如u(0,t)=u(L,t)），类似将空间闭合为环，常用于大气环流模型（模拟全球气候闭合边界）或晶体电子波函数计算，消除人为边界干扰。  

####  初始条件
#####  Sine 函数初值（Sine Function Initial Condition）
- **数学表达式**：$u(x, 0) = b \sin(2\pi(x + c) / L)$
- **描述**：以正弦函数设定初始物理量分布，适用于模拟周期性初始扰动，如弦振动初始波形或热传导中周期性温度分布。  
- **参数说明**：
    - **b**：正弦函数振幅，固定为1
    - **c**：正弦函数相位，固定为0

#####  间断函数初值（Discontinuous Function Initial Condition）
- **数学表达式**：$u(x, 0) = b, \ x\in [0, L/2), \quad u(x, 0) = c, \ x\in [L/2, L]$
- **描述**：用分段常数刻画初始不连续物理量，常用于模拟冲击波、激波等具有突变界面的初始状态，或材料分界面的物理量突变。  
- **参数说明**：
    - **b**：间断函数左侧值，固定为0
    - **c**：间断函数右侧值，固定为1

#####  高斯初值（Gaussian initial condition）
- **数学表达式**：$u(x,0)=e^{-(x-L/2)^2}$
- **描述**：能较好表现非线性效应（高斯峰顶处的梯度较大，导致波形前部变陡，可能形成局部激波（Shock Formation））和粘性效应 （扩散项会抑制激波奇点的形成，使波形平滑过渡为耗散行波）


####  离散格式
#####  中心差分法（Central Difference Scheme）
- **数学表达式**：$\Delta u_{i} \approx - l\frac{\Delta t}{2 \Delta x} (u_{i+1}^{n} - u_{i-1}^{n})+\frac{\Delta t}{\Delta x^2}(u_{i+1}^{n} + u_{i-1}^{n}- 2 u_i^n)$ 
- **描述**：用相邻节点值的一阶、二阶差分近似空间导数，适用于光滑物理场的均匀网格离散。  
- **参数说明**：
    - **nx**：空间量子比特数，决定空间离散化精度，默认值4

#####  迎风格式（Upwind Scheme）
- **数学表达式**：$\Delta u_{i} \approx -l\frac{\Delta t}{\Delta x} (u_{i}^{n} - u_{i-1}^{n}) + \frac{\Delta t}{\Delta x^2}(u_{i+1}^{n} + u_{i-1}^{n}- 2 u_i^n), l < 0$
- **描述**：根据对流速度方向选取上游节点值近似导数，可避免对流问题中数值振荡，常用于河流污染物扩散、大气对流等带方向性传输的模拟。  
- **参数说明**：
    - **nx**：空间量子比特数，决定空间离散化精度，默认值4


## 边界条件

### 齐次迪利克雷边界（Homogeneous Dirichlet Boundary）
- **数学表达式**：$u(0, t) = g_1, u(L, t) = g_2$
- **描述**：直接固定边界物理量为常数值（如温度、位移），例如金属棒两端维持0℃恒温，或桥梁支座固定端位移始终为0，用于模拟具有明确边界值的物理系统。  
- **目前支持方程**：热方程，对流方程，Burgers方程
- **参数说明**：
    - **g1**：左边界常数值，固定为0
    - **g2**：右边界常数值，固定为0

### 恒定迪利克雷边界（Constant Dirichlet Boundary）
- **数学表达式**：$u(0, t) = g_1, u(L, t) = g_2$
- **描述**：直接固定边界物理量为常数值（如温度、位移），例如金属棒两端维持0℃恒温，或桥梁支座固定端位移始终为0，用于模拟具有明确边界值的物理系统。  
- **目前支持方程**：添加中，即将支持
- **参数说明**：
    - **g1**：左边界常数值，默认值0
    - **g2**：右边界常数值，默认值0

### 周期边界（Periodic Boundary）
- **数学表达式**：$u(0, t) = u(L, t)$
- **目前支持方程**：热方程，对流方程，弹性波方程，Burgers方程
- **描述**：边界两侧物理量满足周期性连续（如u(0,t)=u(L,t)），类似将空间闭合为环，常用于大气环流模型（模拟全球气候闭合边界）或晶体电子波函数计算，消除人为边界干扰。  


### 恒定诺依曼边界（Constant Neumann Boundary）
- **数学表达式**：$\frac{\partial u}{\partial x}(0, t) = g_1, \frac{\partial u}{\partial x}(L, t) = g_2$
- **描述**：指定边界上物理量的梯度为常数（如热流密度、应力），例如绝热边界热流密度为0（温度梯度为0），或声波在刚性壁面法向速度为0，适用于描述边界处的能量/动量传输约束。 
- **目前支持方程**：添加中，即将支持
- **参数说明**：
    - **g1**：左边界导数值，默认值0
    - **g2**：右边界导数值，默认值0

### BS-欧式期权边界（BS-European Option Boundary）
- **数学表达式**：$u(x, t) = -e^{x}, \ x \to -\infty, \quad u(x, t) = -Ke^{-rt}, \ x \to +\infty$
- **目前支持方程**：Black-Scholes方程
- **描述**：金融模型中标的资产价格极端情况下的期权价值极限（x→-∞时u=-e^x，x→+∞时u=-Ke^(-rt)），用于欧式期权定价中处理股价趋近于零或无穷大时的边界条件，确保定价合理性。  
 

### 非齐次迪利克雷边界（Nonhomogeneous Dirichlet Boundary）
- **数学表达式**：$u(0, t) = g_1(t), u(L, t) = g_2(t)$
- **描述**：边界物理量随时间动态变化（如u(0,t)=b sin(t)），例如发动机气缸壁温度按正弦规律周期性变化，或交变电场中导体边界电势波动，适用于模拟时变边界场景。
- **目前支持方程**：添加中，即将支持
- **参数说明**：
    - **g1(t)**：左边界非齐次函数，$g_1(t) = b \sin(t)$，b默认值1
    - **g2(t)**：右边界非齐次函数，$g_2(t) = c \sin(t)$，c默认值1

## 初值条件

### sine 函数初值（Sine Function Initial Condition）
- **数学表达式**：$u(x, 0) = b \sin(2\pi(x + c) / L)$
- **描述**：以正弦函数设定初始物理量分布，适用于模拟周期性初始扰动，如弦振动初始波形或热传导中周期性温度分布。  
- **目前支持方程**：热方程，对流方程，Burgers方程
- **参数说明**：
    - **b**：正弦函数振幅，默认值1
    - **c**：正弦函数相位，默认值0
    - **当前固定参数，即将支持自定义参数**

### 间断函数初值（Discontinuous Function Initial Condition）
- **数学表达式**：$u(x, 0) = b, \ x\in [0, L/2), \quad u(x, 0) = c, \ x\in [L/2, L]$
- **描述**：用分段常数刻画初始不连续物理量，常用于模拟冲击波、激波等具有突变界面的初始状态，或材料分界面的物理量突变。  
- **目前支持方程**：热方程，对流方程，Burgers方程
- **参数说明**：
    - **b**：间断函数左侧值，默认值0
    - **c**：间断函数右侧值，默认值1
    - **当前固定参数，即将支持自定义参数**

### BS-欧式期权初值（BS-European Option Initial Condition）
- **数学表达式**：$u(x, 0) = \max(-K, -e^{x})$
- **描述**: 欧式期权初值
- **目前支持方程**：Black-Scholes方程

### 弹性波方程初值（Elastic Wave Equation Initial Condition）
- **数学表达式**：$v(x, 0) = 0, \quad \sigma(x,0) = \exp(-(x-5)^5)$
- **描述**：设定弹性介质初始速度为0、应力为高斯分布，模拟局部应力激发的弹性波初始状态，如地震波源或材料敲击初始条件。  
- **目前支持方程**：弹性波方程

### 自定义初始函数（Custom Initial Function）
- **数学表达式**：$u(x, 0) = u_0(x)$
- **目前支持方程**: 添加中，即将支持
- **参数说明**：
    - **u0(x)**：自定义初始条件函数，$u_0(x) = c \sin(x)$，c默认值1

### 自定义初始量子态（Custom Initial Quantum State）
- **数学表达式**：$u(0) = \left\| \psi \right\rangle$
- **目前支持方程**: 添加中，即将支持
- **参数说明**：
    - **ψ**：初始量子态，$\left\| \psi \right\rangle = c * \left| 00000001 \right\rangle$，c默认值1

## 离散格式

### 中心差分法（Central Difference Scheme）
- **数学表达式**：$\Delta u_{i} \approx \frac{\Delta t}{\Delta x^2} (u_{i+1}^{n} - 2u_{i}^{n} + u_{i-1}^{n})$
- **描述**：用相邻节点值的二阶差分近似空间导数，适用于光滑物理场的均匀网格离散，如热传导问题中的温度梯度计算。  
- **目前支持方程**: 热方程，对流方程，Black-Scholes方程，弹性波方程，Burgers方程
- **参数说明**：
    - **nx**：空间量子比特数，决定空间离散化精度，默认值4

### 迎风格式（Upwind Scheme）
- **数学表达式**：$\Delta u_{i} \approx \frac{\Delta t}{\Delta x} (u_{i}^{n} - u_{i-1}^{n}), a > 0$
- **描述**：根据对流速度方向选取上游节点值近似导数，可避免对流问题中数值振荡，常用于河流污染物扩散、大气对流等带方向性传输的模拟。  
- **目前支持方程**: 对流方程，Burgers方程
- **参数说明**：
    - **nx**：空间量子比特数，决定空间离散化精度，默认值4


## 薛定谔化方法
### 薛定谔化+经典实现（Schrodingerization+Classical Implementation）
- **数学表达式**：$U = \exp(-iHt) = \exp(-i (\eta H_1 + H_2) t)$
- **描述**：将经典偏微分方程映射为量子薛定谔方程，通过截断动量空间（R=4）和辅助量子比特（na=5）实现量子模拟，适用于量子热传导或量子输运问题的经典近似求解。离散后通过**经典计算**直接得出演化算子$\exp(-iHt)$，例如使用`scipy.linalg.expm`函数。
- **目前支持方程**: 热方程，对流方程，Black-Scholes方程，弹性波方程，Burgers方程
- **参数说明**：
    - **R**：截断区域，决定对p的最大截断值，默认值4
    - **na**：辅助量子比特数，决定p的离散精度，默认值5
    - **eps**：模拟精度，决定量子线路目标精度，默认值0.0001
    - **p**：测量点，决定线路末尾对p的测量点，默认值0
    - **order**：初始条件光滑性，光滑性越好收敛性越高，默认值1

### 薛定谔化+Lie-Trotter（Schrodingerization+Lie-Trotter）
- **数学表达式**：$U \approx \left( \sum_{k=0}^{N_p-1} U_{1}^{k-N_p/2}\left( \frac{\tau}{R} \right) \otimes |k\rangle \langle k| \right) \left( U_{2}(\tau) \otimes \mathbf{I} \right)$
- **描述**：利用Lie-Trotter分解将复杂哈密顿量拆分为可交换项，结合时间步长dt=0.05分步演化，适用于量子多体系统或含时量子系统的数值模拟，提高时间离散精度可提高最终精度。其中$U_1(t)=\exp(-iH_1t)$和$U_2(t)=\exp(-iH_2t)$分别为子矩阵的哈密顿模拟，可适用差分算子的哈密顿模拟。[HJLZ2024](https://doi.org/10.22331/q-2024-12-12-1563)
- **目前支持方程**: 热方程，对流方程，Black-Scholes方程，弹性波方程，Burgers方程
- **参数说明**：
    - **R**：截断区域，决定对p的最大截断值，默认值4
    - **na**：辅助量子比特数，决定p的离散精度，默认值5
    - **eps**：模拟精度，决定量子线路目标精度，默认值0.0001
    - **p**：测量点，决定线路末尾对p的测量点，默认值0
    - **dt**：时间步长，决定时间离散化精度，默认值0.05
    - **order**：初始条件光滑性，光滑性越好收敛性越高，默认值1

### 薛定谔化+Block-encoding（Schrodingerization+Block-encoding）
- **数学表达式**：$U\approx e^{i\phi_{1}(2\widetilde{\Pi} - I)} U_H \prod_{j=1}^{(n-1)/2} \left( e^{i\phi_{2j}(2\Pi - I)} U_H^{\dagger} e^{i\phi_{2j+1}(2\widetilde{\Pi} - I)} U_H \right)$
- **描述**：通过量子块编码技术表示哈密顿量，之后使用量子信号处理（[QSP](https://doi.org/10.22331/q-2019-07-12-163)）或量子奇异值变换（[QSVT](https://doi.org/10.1145/3313276.3316366)）得到哈密顿演化算子。
- **目前支持方程**: 热方程（无源项）
- **参数说明**：
    - **R**：截断区域，决定对p的最大截断值，默认值4
    - **na**：辅助量子比特数，决定p的离散精度，默认值5
    - **eps**：模拟精度，决定量子线路目标精度，默认值0.0001
    - **p**：测量点，决定线路末尾对p的测量点，默认值0
    - **order**：初始条件光滑性，光滑性越好收敛性越高，默认值1