# 1. 引言：量子计算——超越二进制逻辑的全新计算范式

##  1.1. 什么是量子计算？

量子计算基于量子力学原理，是一种利用叠加与纠缠等非经典性质来进行信息处理的全新计算方式。传统计算机就像“数字开关”，每个比特在任意时刻只能是0或1；而量子计算机更像是“调光旋钮”，每个量子比特（qubit）可以同时处于0和1的叠加态，这种性质使得量子系统在特定计算中能够探索远多于经典系统的状态空间，从而具备潜在的指数级并行计算能力。

* **核心差异**：

  * 传统计算机：基于二进制比特（0/1），依靠顺序或有限并行架构处理信息。

  * 量子计算机：基于量子比特（qubit），利用叠加和干涉机制处理信息。

##  1.2. 量子计算的演化：从“几个量子比特”到“百量子体积”

量子计算的发展历程可以视为一场从原型验证到工程化系统的逐步演进：

* **早期阶段（1990s-2000s）**：

  * **量子比特数量**：最初只能控制极少量的量子比特。例如，1998年IBM实现了一个包含2个量子比特的量子计算原型。

  * **技术挑战：**&#x8FD9;一阶段面临显著的物理层困难。量子比特对环境干扰高度敏感，容易发生退相干，保持量子态的稳定性极为困难；同时，量子门操作精度有限，量子算法尚无法运行。

  * **阶段特征：**&#x4E3B;要任务是实现基本可控性验证，确认量子力学原理可以应用于信息处理。该阶段标志着量子计算机从理论模型走向实验实体。

* **中期突破（2010s）**：

  * **量子比特数量**：2016年，IBM推出5比特的可编程量子计算机，谷歌实现了对9比特的高保真控制。

  * **技术进展**：以超导量子比特和离子阱为代表的物理平台逐步成熟，系统稳定性、连通性和控制精度显著提升。此阶段提出了**量子体积**（Quantum Volume）这一综合指标，用于评估一个量子处理器在实际问题中的有效计算能力。

    * **量子体积是什么？**
      量子体积不仅考虑量子比特的数量，还考虑量子门的精度、量子比特的连接性等因素。类似于评估一辆汽车性能时不仅要看发动机功率，还要综合操控性、油耗等综合性能。

  * **阶段特征：**&#x91CF;子计算进入可编程验证阶段，处理器可以运行小规模算法，成为算法测试与原型研究的平台。

* **近期飞跃（2020s）**：

  * **量子比特数量**：

    2023年，IBM推出了133量子比特的“Heron”处理器，本源量子发布了72量子比特的“悟空芯”。2024年底，中国发布105量子比特的“祖冲之三号”超导量子处理器，集成182个耦合量子比特。该系统完成了83比特、32层深度的随机线路采样任务，相比之下当前最强经典超算模拟同一任务预计需耗时超过64亿年，即计算速度再特定任务比最强超算快一千万亿倍。

  * **技术进展**：在比特数量提升的同时，系统的整体保真度、并行控制能力等持续优化，当前主流平台已能支持运行更深、更复杂的量子电路。

  * **阶段特征：**&#x8FDB;入系统级优化与预实用化阶段。研究重心开始从物理控制转向系统架构设计、任务调度策略、面向噪声的编译优化技术等，量子计算机正逐步迈向解决实际问题的工程平台。

##  1.3. 为什么量子计算重要？

量子计算不仅是一种全新的计算范式，更有潜力在传统计算难以胜任的任务中实现突破性加速，尤其体现在以下几个关键方向：

* **密码与信息安全**：目前广泛使用的RSA等公钥加密算法基于大整数分解等数学难题，传统计算机在合理时间内难以破解。但在理想的容错量子计算机上，Shor算法可在多项式时间内完成大整数分解，**从理论上威胁当前主流加密体系的安全性**。

* **药物开发**：量子计算可以直接模拟分子轨道与化学反应过程，规避经典计算对高维希尔伯特空间的指数级资源需求。在新药研发中，量子模拟有望用于**快速筛选候选分子结构**，显著提升抗癌药物、疫苗等的研发效率。

* **交通与物流**：在交通、物流、电网调度等场景中，量子算法（如QAOA）有望在指数规模的组合空间中**寻找近似最优解**，从而提升路径规划、供应链管理等系统的整体效率。

* **科学计算与工程**：在如矩阵对角化、线性系统求解、偏微分方程等核心计算任务中，量子算法（如HHL、量子变分方法）在理论上可实现对经典方法的多项式或指数级加速，为材料设计、气候建模、金融工程等领域提供新工具。

***

# 2. 量子计算基础

##  2.1. 量子比特（Qubit）

* **通俗解释**：
  传统比特像硬币的“正面”或“反面”，只能是0或1；量子比特像旋转的硬币，在停止前同时处于正反面的叠加态。

* **物理实现**：

  * **超导量子比特**（如IBM、谷歌）：

    * **原理**：利用超导材料在极低温（接近-273°C）下的电流环作为量子比特。

    * **优点**：易集成，适合大规模扩展；**缺点**：需复杂制冷设备。

  * **离子阱量子比特**（如霍尼韦尔）：

    * **原理**：用激光束缚带电原子（离子），通过离子振动状态编码量子信息。

    * **优点**：稳定性高；**缺点**：操作速度慢。

  * **光量子比特**（如中国“九章”）：

    * **原理**：利用光子的偏振或路径状态表示量子比特。

    * **优点**：抗干扰强，适合量子通信；**缺点**：难以存储信息。

##  2.2. 量子态

* **通俗解释**：
  量子态是量子系统的“状态描述”，就像天气预报中的“概率云”，告诉我们粒子可能的状态和位置。例如氢原子中的电子没有固定轨道，其量子态描述电子在核周围出现的概率分布。

* **数学表示**：

  * $\ket{0}$和$\ket{1}$ ：量子比特的基态，分别表示经典的0和1。

  * $\ket{+}$和$\ket{-}$ ：量子比特的叠加态。

  $$\ket{+} = \frac{1}{\sqrt{2}} (\ket{0} + \ket{1}), \quad \ket{-} = \frac{1}{\sqrt{2}} (\ket{0} - \ket{1})$$

  * 多量子比特的基态可以用张量积表示，例如 $\left| \psi\right\rangle = \left| 0 \right\rangle\otimes\left| 1 \right\rangle = \left| 01 \right\rangle$。

* **叠加态**：

  * 单量子比特的量子态可以表示为 $\left| \psi\right\rangle = \alpha\left| 0 \right\rangle + \beta\left| 1 \right\rangle$，其中$\ket{0}$和$\ket{1}$是基态，α 和 β 是复数，$|\alpha|^2$和$|\beta|^2$分别表示取基态$\ket{0}$和$\ket{1}$的概率。

  * 多量子比特的叠加态是基态的线性组合
  $$\left| \psi\right\rangle = \sum_{i=0}^{2^n-1} \alpha_{i} | i \rangle = \sum_{i_0,\cdots,i_{n-1}=0,1} \alpha_{i_0\cdots i_{n-1}} \ket{i_0}\cdots\ket{i_{n-1}}$$


##  2.3. 量子逻辑门

在量子计算里，量子比特是信息的基本载体，而量子门就像是操控这些量子比特的神奇 “开关”，其数学表达形式为酉算子。通过不同量子门的操作，我们可以改变量子比特的状态，实现各种复杂的计算任务。任何作用于$n$量子比特的量子门可以分解为一些基础量子门的组合。下面为你详细介绍几种常见的量子门。

### 2.3.1. 单量子门

| 名称        | 符号 | 矩阵表示 | 描述                                  | 示例（输入→门→输出）                      |
| --------- | -- | ---- | ----------------------------------- | -------------------------------- |
| X门（NOT门）  | X  |  $$\begin{bmatrix} 0 & 1 \\ 1 & 0 \end{bmatrix}$$    | 将量子比特的状态从$\ket{0}$翻转为$\ket{1}$，或从$\ket{1}$翻转为$\ket{0}$。 | $$\ket{0} \to X \to \ket{1}, \ket{1} \to X \to \ket{0}$$    |
| Y门        | Y  |   $$\begin{bmatrix} 0 & -i \\ i & 0 \end{bmatrix}$$   | 在X和Z门之间进行旋转，改变量子比特的相位和幅度。           | $$\ket{0} \to Y \to i\ket{1}, \ket{1} \to Y \to -i\ket{0}$$ |
| Z门        | Z  |   $$\begin{bmatrix} 1 & 0 \\ 0 & -1 \end{bmatrix}$$   | 对量子比特的$\ket{1}$状态添加π的相位，保持$\ket{0}$状态不变。      | $$\ket{0} \to Z \to \ket{0}, \ket{1} \to Z \to -\ket{1}$$   |
| Hadamard门 | H  |   $$\frac{1}{\sqrt{2}} \begin{bmatrix} 1 & 1 \\ 1 & -1 \end{bmatrix}$$   | 将量子比特置于等概率的叠加态，是量子并行计算的基础。          |            $$\ket{0}\rightarrow H \rightarrow\frac{1}{\sqrt{2}} (\ket{0} + \ket{1}), \ket{1}\rightarrow H \rightarrow\frac{1}{\sqrt{2}} (\ket{0} - \ket{1})$$             |
| S门（相位门）   | S  |   $$\begin{bmatrix} 1 & 0 \\ 0 & i \end{bmatrix}$$   | 对量子比特的$\ket{1}$状态添加π/2的相位。               | $$\ket{1} \to S \to i\ket{1}$$                   |
| T门        | T  |   $$\begin{bmatrix} 1 & 0 \\ 0 & e^{i\pi/4} \end{bmatrix}$$   | 对量子比特的$\ket{1}$状态添加π/4的相位。               |      $$\ket{1}\rightarrow T \rightarrow e^{i\frac{\pi}{4}}\ket{1}$$              |
| RX(θ)门    | RX |   $$\begin{bmatrix} \cos(\theta/2) & -i\sin(\theta/2) \\ -i\sin(\theta/2) &\cos(\theta/2) \end{bmatrix}$$   | 绕X轴旋转θ角度。                           |              $$\ket{+} = \frac{1}{\sqrt{2}} (\ket{0} + \ket{1}) \rightarrow RX(\pi) \rightarrow \ket{-} = \frac{1}{\sqrt{2}} (\ket{0} - \ket{1})$$              |
| RY(θ)门    | RY |   $$\begin{bmatrix} \cos(\theta/2) & -\sin(\theta/2) \\\sin(\theta/2) &\cos(\theta/2) \end{bmatrix}$$   | 绕Y轴旋转θ角度。                           |             $$\ket{0}\rightarrow RY(\frac{\pi}{2}) \rightarrow\frac{1}{\sqrt{2}}(\ket{0} + \ket{1})$$              |
| RZ(θ)门    | RZ |   $$\begin{bmatrix} e^{-i\theta/2} & 0 \\ 0 & e^{i\theta/2} \end{bmatrix}$$   | 绕Z轴旋转θ角度。                           |        $$\ket{+} = \frac{1}{\sqrt{2}} (\ket{0} + \ket{1}) \rightarrow RZ(\pi) \rightarrow i\ket{+}$$               |

### 2.3.2. 双量子门

| 名称          | 符号   | 矩阵表示 | 描述                                             | 示例（输入→门→输出）                             |
| ----------- | ---- | ---- | ---------------------------------------------- | --------------------------------------- |
| 受控非门（CNOT门） | CNOT |   $$\begin{bmatrix} 1 & 0 & 0 & 0 \\ 0 & 1 & 0 & 0 \\ 0 & 0 & 0 & 1 \\ 0 & 0 & 1 & 0 \end{bmatrix}$$   | 若控制比特为$\ket{1}$，则翻转目标比特的状态；否则目标比特保持不变。              | $$\ket{10} \to CNOT \to \ket{11}, \ket{00} \to CNOT \to \ket{00}$$ |
| 受控Z门（CZ门）   | CZ   |   $$\begin{bmatrix} 1 & 0 & 0 & 0 \\ 0 & 1 & 0 & 0 \\ 0 & 0 & 1 & 0 \\ 0 & 0 & 0 & -1 \end{bmatrix}$$   | 若控制比特和目标比特均为$\ket{1}$，则目标比特的相位翻转。                   | $$\ket{10} \to CZ \to -\ket{11}, \ket{10} \to CZ \to \ket{10}$$    |
| SWAP门       | SWAP |   $$\begin{bmatrix} 1 & 0 & 0 & 0 \\ 0 & 0 & 1 & 0 \\ 0 & 1 & 0 & 0 \\ 0 & 0 & 0 & 1 \end{bmatrix}$$   | 交换两个量子比特的状态。                                   | $$\ket{10} \to SWAP \to \ket{01}, \ket{01} \to SWAP \to \ket{10}$$ |
| 控制旋转Z门      | CRz  |   $$\begin{bmatrix} 1 & 0 & 0 & 0 \\ 0 & 1 & 0 & 0 \\ 0 & 0 & e^{-i\theta/2} & 0 \\ 0 & 0 & 0 & e^{i\theta/2} \end{bmatrix}$$   | 若控制比特为$\ket{1}$，则对目标比特施加Rz旋转；若控制比特为$\ket{0}$，目标比特状态保持不变。 |        $$\ket{11}\rightarrow CRz(\theta) \rightarrow e^{i\theta} \ket{11}$$              |

### 2.3.3. 三量子门

| 名称               | 符号      | 矩阵表示 | 描述                                                       | 示例（输入→门→输出）                                       |
| ---------------- | ------- | ---- | -------------------------------------------------------- | ------------------------------------------------- |
| Toffoli门（CCNOT门） | Toffoli |   $$\begin{bmatrix} 1 & 0 & 0 & 0 & 0 & 0 & 0 & 0 \\ 0 & 1 & 0 & 0 & 0 & 0 & 0 & 0 \\ 0 & 0 & 1 & 0 & 0 & 0 & 0 & 0 \\ 0 & 0 & 0 & 1 & 0 & 0 & 0 & 0 \\ 0 & 0 & 0 & 0 & 1 & 0 & 0 & 0 \\ 0 & 0 & 0 & 0 & 0 & 1 & 0 & 0 \\ 0 & 0 & 0 & 0 & 0 & 0 & 0 & 1 \\ 0 & 0 & 0 & 0 & 0 & 0 & 1 & 0 \end{bmatrix}$$   | 若前两个控制比特均为$\ket{1}$，则翻转第三个目标比特的状态。                            | $$\ket{110} \to Toffoli \to \ket{111}, \ket{100} \to Toffoli \to \ket{100}$$ |
| Fredkin门（CSWAP门） | CSWAP   |   $$\begin{bmatrix} 1 & 0 & 0 & 0 & 0 & 0 & 0 & 0 \\ 0 & 1 & 0 & 0 & 0 & 0 & 0 & 0 \\ 0 & 0 & 1 & 0 & 0 & 0 & 0 & 0 \\ 0 & 0 & 0 & 1 & 0 & 0 & 0 & 0 \\ 0 & 0 & 0 & 0 & 1 & 0 & 0 & 0 \\ 0 & 0 & 0 & 0 & 0 & 0 & 1 & 0 \\ 0 & 0 & 0 & 0 & 0 & 1 & 0 & 0 \\ 0 & 0 & 0 & 0 & 0 & 0 & 0 & 1 \end{bmatrix}$$   | 如果控制比特是 $\ket{0}$，目标比特保持不变。如果控制比特是 $\ket{1}$，交换目标比特的状态（即 SWAP 目标比特）。 | $$\ket{110} \to CSWAP \to \ket{101}, \ket{001} \to CSWAP \to \ket{001}$$|


##  2.4. 量子测量与密度矩阵

###  2.4.1. 量子测量：从叠加态到确定态

* **坍缩现象**：
  测量会迫使量子态从叠加态“坍缩”到一个确定的状态（$\ket{0}$或$\ket{1}$）。就像旋转的硬币被拍停，量子比特的叠加态在测量时会“选择”一个确定的结果。测量结果的概率由量子态的幅度平方决定。如果量子态为：$|\psi\rangle = \alpha \ket{0} + \beta \ket{1}$，则测量到0的概率是 $|\alpha|^2$,测量到1的概率是 $|\beta|^2$。

* **观测量**：

  量子测量对应于物理实验中进行观测，用一个观测量表示。通常考虑投影测量，观测量$M$表示为：
  $$ M = \sum_{i}\lambda_iP_i, \quad P_i^2 = P_i, \quad P_iP_j = \delta_{ij}.$$
  其中$P_i$为投影算子，表示将量子态投影为第$i$个基态，此时会得到测量结果$\lambda_i$。

***

### 2.4.2. 密度矩阵

#### 2.4.2.1. 纯态与混合态

* **纯态**：可以用一个单一的量子态向量  $|\psi\rangle$ 描述。

* **混合态**：系统处于多个纯态的统计混合，无法用单一态向量描述。

#### 2.4.2.2. 密度矩阵

密度矩阵是描述量子系统状态的工具，适用于纯态和混合态。对于一个纯态 $|\psi\rangle$，其密度矩阵为：

$$\rho = |\psi\rangle\langle\psi|$$

对于混合态，密度矩阵为：

$$\rho = \sum_i p_i |\psi_i\rangle\langle\psi_i|$$

其中 $p_i$ 是系统处于态 $|\psi_i\rangle$ 的概率。

#### 2.4.2.3. 示例：纯态的密度矩阵推导

* 对于纯态 $|\psi\rangle = \frac{1}{\sqrt{2}}(\ket{0} + \ket{1})$，则：

$$\rho = |\psi\rangle\langle\psi| = \left(\frac{1}{\sqrt{2}}(\ket{0} + \ket{1})\right)\left(\frac{1}{\sqrt{2}}(\langle 0| + \langle 1|)\right)$$

展开后得到：

$$\rho = \frac{1}{2}(\ket{0}\langle 0| + \ket{0}\langle 1| + \ket{1}\langle 0| + \ket{1}\langle 1|)$$

用矩阵表示为：

$$\rho = \begin{bmatrix} \frac{1}{2} & \frac{1}{2} \\ \frac{1}{2} & \frac{1}{2} \end{bmatrix}$$



***

### 2.4.3. Bloch 球的几何意义

* **北极 (**$\ket{0}$**)**：表示量子态完全处于 $\ket{0}$。

* **南极 (**$\ket{1}$**)**：表示量子态完全处于 $\ket{1}$。

* **球面点**：表示量子态处于 $\ket{0}$ 和 $\ket{1}$ 的叠加态，例如 $\ket{+} = \frac{1}{\sqrt{2}}(\ket{0} + \ket{1})$。

* **球内点**：表示混合态，量子态不是纯态，而是多个纯态的统计混合。

#### 2.4.3.1. Bloch 球的参数化

一个单量子比特的纯态可以表示为：

$$|\psi\rangle = \cos\left(\frac{\theta}{2}\right)\ket{0} + e^{i\phi}\sin\left(\frac{\theta}{2}\right)\ket{1}$$

其中：

* $\theta$是量子态矢量与 z 轴之间的夹角，称为极角，取值范围为 $[0,\pi]$，表示量子态在 Bloch 球上的纬度。

* $\phi$是量子态矢量在 xy 平面上的投影与 x 轴之间的夹角，称为方位角，取值范围为$[0,2\pi)$，表示量子态在 Bloch 球上的经度。

#### 2.4.3.2. 示例

* **纯态**： $|\psi\rangle = \frac{1}{\sqrt{2}}(\ket{0} + \ket{1})$ 对应 Bloch 球上 *x* 轴方向的点， $\theta = \frac{\pi}{2}$， $\phi = 0$。

* **混合态**： $\rho = \begin{bmatrix} 0.6 & 0.2 \\ 0.2 & 0.4 \end{bmatrix}$对应 Bloch 球内的某一点。

![](images/diagram.png)



***

### 2.4.4. 量子态演化与退相干

**量子态演化**

量子门操作会改变量子态，从而改变其概率分布和密度矩阵。例如，Hadamard 门将$\ket{0}$变为  $\frac{1}{\sqrt{2}}(\ket{0} + \ket{1})$，其概率分布从P(0)=1, P(1)=0变为 P(0)=0.5, P(1)=0.5。

**退相干过程**

退相干是指量子系统与环境相互作用后失去相干性，密度矩阵的非对角元逐渐衰减。退相干会导致量子系统从纯态变为混合态。

**退相干的数学描述**：
假设初始态为纯态 $|\psi\rangle = \alpha\ket{0} + \beta\ket{1}$，其密度矩阵为：

$$\rho = \begin{bmatrix} |\alpha|^2 & \alpha\beta^* \\ \alpha^*\beta & |\beta|^2 \end{bmatrix}$$

在退相干过程中，非对角元 $\alpha\beta^*$ 和 $\alpha^*\beta$ 逐渐衰减，最终密度矩阵变为：

$$\rho = \begin{bmatrix} |\alpha|^2 & 0 \\ 0 & |\beta|^2 \end{bmatrix}$$

这表示系统从纯态退化为经典混合态。

***

# 3. 薛定谔化：量子模拟的“万能钥匙”

**简介：**&#x859B;定谔化（Schrödingerization）是一种利用量子模拟求解线性偏微分方程（PDE）的方法。该方法将PDE转换为哈密顿系统，使其可以通过量子计算高效求解。我们先介绍量子力学的基础概念，特别是薛定谔方程的物理意义。

## 3.1. 薛定谔方程

### 3.1.1. 波函数与量子态

* **通俗解释**：
  波函数是量子系统的“概率云”，描述粒子可能的位置和状态。例如氢原子中的电子没有固定轨道，其波函数显示电子在核周围出现的概率。

* **数学形式**：

  * **时间依赖的薛定谔方程**：

  $$  i\hbar \frac{\partial}{\partial t} |\psi\rangle = \hat{H} |\psi\rangle$$

  * $\hat{H}$ 是哈密顿量，决定系统如何演化（类似牛顿定律支配物体运动）。

  * **定态薛定谔方程**：

  $$\hat{H} |\psi\rangle = E |\psi\rangle$$

  * 用于计算量子系统的稳定能量（如原子能级）。

### 3.1.2. 量子测量与不确定性

* **测量坍缩**：
  测量会破坏量子叠加态，例如测量处于$\ket{+}$的量子比特，结果随机为0或1。

* **海森堡不确定性原理**：

  * 无法同时精确知道粒子的位置和速度。

  * **数学表达**：$\Delta x \Delta p \geq \frac{\hbar}{2}$

##  3.2. 薛定谔化方法基础介绍

**作者：** Shi Jin, Nana Liu, Yue Yu

###  3.2.1. 引入：热方程到薛定谔方程的转化

* 薛定谔化方程的演化算子$U$为（假设$\hbar=1$）

$$\ket{\psi} = U \ket{\psi_0} = e^{-i\hat{H}t} \ket{\psi_0}, \quad U^\dagger U = I.$$

由于哈密顿量$\hat{H}$是厄密特算子（$\hat{H}^\dagger = \hat{H}$），$U=e^{-i\hat{H}t}$为酉算子。

* 热方程描述了温度场的扩散行为，其数学表达如下：

$$\partial_t u - \Delta u = 0, \quad u(0, x) = u_0(x)$$

原始方程无法直接在量子计算机上求解，因为其时间演化算子不是酉矩阵，为了让它适用于量子计算，我们引入一个新的变量$p$，定义新的函数：

$$v(t, x, p) = e^{-p}u(t, x), \quad p > 0$$

经过变换，方程变为：

$$\partial_t v + \partial_p \Delta_x v = 0.$$

对空间变量进行傅里叶变换，得到：

$$\partial_t \hat{v} - |\xi|^2 \partial_p \hat{v} = 0,$$

其中$\xi$是$x$对应的傅里叶变量。这是一个在$p$方向向左传播的对流方程，在右半部分$p>0$，方程的解只与右半部分的初值有关，因此我们可以任意设定 $p<0$部分引入的初值$v(0,x,p)$，例如$v(0,x,p) = e^{-|p|} u(0,x), \quad p < 0.$

对变量$p$应用傅里叶变换，得到：

$$\partial_t \hat{v} - i \eta \Delta_x \hat{v} = 0,$$

其中$\eta$为$p$对应的傅里叶变量。至此，我们得到了一个薛定谔形式的方程，其演化算子为$U=e^{i\hat{H}t}, \hat{H} = \eta \Delta_x.$

###  3.2.2. 线性微分方程的薛定谔化方法（qubits）

* 在线性常微分方程系统中，考虑常见的形式：

$$\frac{du}{dt} = Au(t)$$

其中$A$是一个矩阵。为了适应量子计算，我们将$A$拆分为厄密部分和反厄密部分：

$$A = H_1 + iH_2, \quad H_1 = \frac{A + A^\dagger}{2}, \quad H_2 = \frac{A - A^\dagger}{2i}.$$

然后通过扭曲相位变换

$$v(t,x,p) = e^{-p} u(t,x), \quad p>0,$$

$$\partial_t v = -H_1 \partial_p v + i H_2 v,$$

和傅里叶变换，

$$\hat{v}(t, x, \eta) = \mathcal{F}_p \{ v(t, x, p) \} = \int_{-\infty}^{\infty} v(t, x, p) e^{i \eta p} dp,$$

$$\partial_t \hat{v} = i\eta H_1 \hat{v} + i H_2 \hat{v} \triangleq i \hat{H} \hat{v},$$

将该ODE转换为哈密顿系统，演化算子为 $U = e^{i\hat{H}t}, \hat{H} = \eta H_1 + H_2.$ 使其能够通过量子计算机直接模拟。

* 将变量$p$进行网格离散，计算区域$\Omega$与网格大小$\Delta p$定义如下

$$\Omega = [-\pi R, \pi R], \quad \Delta p = \frac{2\pi R}{N_p}, \quad N_p = 2^{n_p}.$$

引入变量$p$后的初值定义为

$$v(0,x,p) = g(p) u(0,x), \quad g(p) = \left\{ \begin{aligned} &f(p), \quad p \leq 0, \\ &e^{-p}, \quad p > 0. \end{aligned} \right.$$

其中$f(0)=1, f(p) \in L^2((-\infty,0))$。选择 $g(p)$时需要满足两个条件：在$p$趋于$-\infty$时快速下降，同时具有较好的光滑性。例如，我们可以选择

$$g(p) = \left\{ \begin{aligned}
 &e^{p}, \quad p \in (-\infty, -1), \\
 &\mathcal{P}_{2k+1}, \quad p \in [-1, 0], \\
 &e^{-p}, \quad p \in (0, + \infty),
 \end{aligned} \right.$$

其中$\mathcal{P}_{2k+1}$ 是哈密顿插值函数，满足

$$\begin{aligned}
\left( \partial_{p^{k^\prime}} \mathcal{P}_{2k+1}(p) \right)|_{p=0} &= \left( \partial_{p^{k^\prime}} e^{-p} \right)|{p=0} = (-1)^{k^\prime}, \\ \left( \partial_{p^{k^\prime}} \mathcal{P}_{2k+1}(p) \right)|_{p=-1} &= \left( \partial_{p^{k^\prime}} e^{p} \right)|_{p=-1} = e^{-1}. 
\end{aligned}$$

$0 \leq k^\prime \leq k$ 是整数。离散后的初值为

$$\mathbf{v}(0) = \mathbf{g} \otimes \mathbf{u}(0) := [g(p_0),\cdots,g(p_{M-1})]^T \otimes \mathbf{u}(0).
$$

离散后的方程化为

$$\frac{d}{dt} \hat{\mathbf{v}}_{DV} = i(D \otimes H_1 + I_{N_p} \otimes H_2) \hat{\mathbf{v}}_{DV} = i H_{DV} \hat{\mathbf{v}}_{DV}.$$

原方程转化为哈密顿模拟问题，演化算子为$U_{DV}=e^{iH_{DV}t}$。

* 对于线性偏微分方程，可以先将其进行空间离散后得到常微分方程。当方程带有不同边界条件或者源项时，我们得到如下非齐次常微分方程

$$\frac{du}{dt} = Au(t) + b.$$

引入新变量

$$w \equiv \mathbf{1}, \quad \tilde{u} = [u; w], \quad \tilde{A} = [A, B], \quad B = \text{diag}(b),$$

原方程化为

$$\frac{d\tilde{u}}{dt} = \tilde{A} \tilde{u}(t).$$

之后利用上述薛定谔化方法进行量子模拟。

###  3.2.3. 复杂度讨论

* **量子计算在 PDE 求解中的优势**

  * **指数级加速**：相比于经典计算，量子算法的计算复杂度可以降低到 **对数级别**。

  * **哈密顿模拟方法**：利用 **Trotter-Suzuki 分裂法**或**量子奇异值变换(QSVT)** 和 **量子傅里叶变换** 进行时间演化计算。

* **复杂度估计：**
  假设 **目标是计算 PDE 的时间演化**，那么复杂度的估计如下：

$$\mathcal{O}\left( \frac{\left\| \mathbf{u}(0) \right\|}{\left\| \mathbf{u}(t) \right\|} s \left\|A\right\|_{\max} |t|  \delta^{-\frac{3}{2(k+1)}} \right)$$

###  3.2.4. 连续变量的薛定谔化方法（qumodes）

薛定谔化方法自然适用于连续变量情形。qumodes 对应于 qubits，此时，解 $u(t,x)$被编码为连续变量量子态

$$\ket{u(t)} \propto \int u(t,x) \ket{x},$$

其中$\ket{x}, x \in \mathbb{R}^d$是无限维希尔伯特空间中的正交基。当$x$代表波函数$u(x,t)$的位置时，相应的算符为$\hat{x}$，共轭算符是动量算符$\hat{p}$，满足

$$\hat{x}\ket{x}=x\ket{x}, \quad \hat{p}=-i \partial/ \partial x, \quad [\hat{x}, \hat{p}]=i I$$

其中$I$是单位算符。此时，例如热方程的演化算子$\exp(-At)$可以编码为以下酉算子：

$$U_{CV}(t)=\exp(-i\hat{p}^2\otimes \hat{\eta}t),$$

此时$\hat{\eta}$可以选择为任意单模算符，例如$\hat{\eta}=\hat{x}$。在这种情况下，无需对系统中的任何变量进行离散化。这种方法直接处理偏微分方程的连续特性，不依赖于离散化方案的细节，因此能够更精确地模拟偏微分方程。

在之前求解偏微分方程时，对微分算符$A$离散化后，可以用有限维矩阵表示。而在没有离散化方案的情况下，可以保留微分算符的连续特性，此时$A=H_1+iH_2$作用于qumodes而非qubits，其中$H_1, H_2$是同样作用于qumodes的厄米算符。此时，$\exp(-At)$可以嵌入到以下酉算符中：

$$U_{CV}(t)=\exp(-i(H_1 \otimes \hat{\eta}+H_2 \otimes I)t).$$

在连续变量的情况下，没有直接类似稀疏访问或块访问的方法来处理无限维算符$A$（其范数为无限），因此无法直接应用数字量子模拟算法。在这种情况下，更适合考虑**模拟量子模拟**，即通过自然实现适当酉操作的算符来构建量子门，而不是使用原始门。例如，如果能够访问$U_1(t)=\exp(-iH_1 \otimes \hat{\eta}t)$和$U_2(t)=\exp(-i H_2 \otimes It)$，并且$[H_1, H_2]=0$，则只需实现$U_1(t)U_2(t)$。这种情况适用于$H_1$和$H_2$都只作用于$\hat{x}$（例如ODE问题）或只作用于$\hat{p}$（例如仅含常系数齐次偏微分方程问题）。更复杂的情况可以根据具体问题逐一分析。

***

## 3.3. 半经典薛定谔方程的量子算法

**作者：** Shi Jin, Xiantao Li, Nana Liu

在半经典区域中，由于 $\hbar$ 较小，系统中存在显著的多尺度现象，传统数值方法需要极细的网格来捕捉快速振荡的特征。下面详细描述在这种情形下如何利用量子算法求解薛定谔方程。

###  3.3.1. 薛定谔方程的半经典形式

* 在半经典区，薛定谔方程写为：

$$i\frac{\partial}{\partial t} |\psi(t)\rangle = H |\psi(t)\rangle, \quad H = -\frac{\hbar^2}{2}\Delta + \hbar^{-1} V(x)$$

###  3.3.2. 空间离散与伪谱方法

* **空间离散化：**

    设空间域为 $[0,L]$，网格划分为：

$$\Delta x = \frac{L}{M}, \quad x_j = j \Delta x, \quad j = 0, 1, \dots, M-1$$

* **伪谱方法：**

    利用傅里叶级数展开求解空间导数，通过快速傅里叶变换（FFT）可高效计算 Laplace 算子。

###  3.3.3. 时间演化：Strang 分裂方法

* **Strang 分裂步骤**

    为解决时间演化问题，采用分裂方法将整体演化算符分解为动能和势能部分。其近似公式为：

$$|\psi_{n+1}\rangle \approx U_K\left(\frac{\Delta t}{2}\right) U_V(\Delta t) U_K\left(\frac{\Delta t}{2}\right) |\psi_n\rangle$$

* **势能算符：**

$$U_V(\Delta t) = \exp\left(-i\frac{\Delta t}{\hbar}V(x)\right)$$

* **动能算符：**

$$U_K(\Delta t) = \exp\left(i\frac{\Delta t \hbar \Delta}{2}\right)$$

###  3.3.4. 复杂度估计与资源分析

当解具有 $\ell$阶连续导数时，量子门复杂度估计为：

$$O\Big((\varepsilon \hbar)^{-1/2} \, \operatorname{polylog}\big((\varepsilon \hbar)^{-3/(2\ell)}\hbar^{-1-1/\ell}\big)\Big)$$

此外，若只关注物理观测量，则时间步长可独立于 $\hbar$选择，进一步降低整体复杂度。

***

## 3.4. 非线性偏微分方程的量子算法

**作者：** Shi Jin, Nana Liu

针对非线性偏微分方程，传统方法往往需要进行近似线性化，而这种方法可能会引入较大误差。该方案利用 level set 方法，将非线性 PDE 精确映射为线性 PDE，再结合薛定谔化方法实现量子模拟，从而保留原问题的非线性特性。

###  3.4.1. Level Set 方法映射

* **映射原理：**
  利用 level set 方法，将非线性 PDE 的解表示为隐式曲面，进而将非线性问题转换为线性问题，无需进行低阶近似。

* **哈密顿雅可比方程：**

  $$\partial_t u + H(\nabla u, x) = 0,$$

  定义 level set 函数 $\phi(t,x,p)$如下：

  $$\phi(t,x,p=u(t,x)) = 0,$$

  则$\phi$满足下面的**线性刘维尔方程**：

  $$\partial_t \phi  + \nabla_p H \cdot \nabla_x \phi - \nabla_x H \cdot \nabla_p \phi = 0.$$

* **非线性标量一阶双曲方程：**

  $$\partial_t u + F(u) \cdot \nabla_x u + Q(x, u) = 0$$

  定义 level set 函数 $\phi(t,x,p)$如下：

  $$\phi(t,x,p=u(t,x)) = 0,$$

  则$\phi$满足下面的方程：

  $$\partial_t \phi  + F(p) \cdot \nabla_x \phi - Q(x,p) \partial_p \phi = 0.$$

* **薛定谔化：**&#x5C06;映射后的线性 PDE 利用辅助变量引入，并转换为薛定谔方程。

###  3.4.2. 量子算法构建与复杂度分析

* **量子算法：**
  在转换后的薛定谔系统上构建量子算法，实现物理观测量的高效计算。

* **复杂度优势：**
  证明当初始数据量 $M$较大时，量子资源（门数、量子比特）消耗与 $M$无关，甚至可获得指数级加速。

## 3.5. 含人工边界条件的量子动力学模拟

**作者：** Shi Jin, Nana Liu, Xiantao Li, Yue Yu

在实际模拟量子动力学问题时，为防止系统信息泄漏，需要在有限计算域内引入人工边界条件（ABC）。但 ABC 会破坏系统酉性，使得传统量子模拟方法难以直接应用。本方案通过薛定谔化方法，将非酉演化转换为薛定谔方程形式，从而恢复酉性。

###  3.5.1. 数学建模

假设量子波函数 $\psi(x,t)$ 满足以下薛定谔方程：

$$i\frac{\partial \psi}{\partial t} = H\psi$$

其中，哈密顿算符$H$ 包含 **动能项和势能项**：

$$H = -\frac{1}{2} \Delta + V(x)$$

如果计算区域为$[0,L]$，在边界 $x=L$处，设置人工边界条件：

$$\psi(L, t) = \alpha \psi(L-\Delta x, t) + \beta \frac{\partial \psi}{\partial x} \Big|_{x = L}$$

其中：

* $\alpha$ 和 $\beta$ 是调节参数，用于模拟开放系统的边界条件。

* **薛定谔化：**&#x5C06;映射后的线性 PDE 利用辅助变量引入，并转换为薛定谔方程。

###  3.5.2. 数值验证与复杂度分析

* **复杂度分析：**

哈密顿模拟的复杂度为

$$\mathcal{O}\left( s \left\|H\right\|_{\max,1} \frac{\log(s\left\| H \right\|_{\max,1}/\varepsilon)}{\log\log(s\left\| H \right\|_{\max,1}/\varepsilon)} \right), \quad \left\|H\right\|_{\max,1} = \int_0^T \left\|H\right\|_{\max}(t) dt.$$

* **数值验证：**
  通过仿真实验验证，证明该方法在处理人工边界条件时能保持系统稳定且求解精度较高。

## 3.6. 离散线性动力系统及迭代方法的量子模拟

**作者：** Shi Jin, Nana Liu

离散线性动力系统（Discrete Linear Dynamical Systems）和迭代方法（Iterative Methods）在数值计算和工程应用中广泛使用。经典迭代方法通常需要多次矩阵运算，计算成本较高，而量子计算通过薛定谔化（Schrödingerization）技术，可以有效地模拟离散系统的连续极限，并应用于线性方程组求解和特征值估计问题。

###  3.6.1. 迭代方法的连续化

* **连续 ODE 表示：**
  例如，一般线性问题的迭代方法可以表示为

$$y_{k+1} = G y_{k} + g, \quad y_{k+1} - y_{k} = (G-I) y_{k} + g$$

可以写成连续时间形式：

$$\frac{dy(t)}{dt} = (G-I) y + g$$

* **薛定谔化：**&#x5728;转换后的常微分方程中引入辅助变量，并进一步转换为薛定谔方程。

###  3.6.2. 量子模拟与复杂度分析

* **量子算法实现：**
  利用连续时间量子模拟技术替代经典迭代中的矩阵乘法过程，实现更高效的迭代求解。

* **复杂度讨论：**
  分析了算法在迭代收敛及量子资源方面的优势，证明在某些问题中能获得比经典方法更低的复杂度。

## 3.7. 多尺度偏微分方程的量子算法

**作者：** Junpeng Hu, Shi Jin, Lei Zhang

多尺度偏微分方程（Multiscale Partial Differential Equations，PDEs）广泛应用于物理、工程和其他科学领域。这些方程由于包含多个时空尺度，导致数值求解面临极大的挑战。经典方法需要使用极小的网格和时间步长，以满足多尺度特性，但这会导致计算成本过高，尤其在高维问题上更是如此。量子计算为多尺度 PDE 提供了一种新的求解方案，可以在某些情况下显著降低计算复杂度。

### 3.7.1. 多尺度椭圆方程

椭圆型多尺度 PDE 主要出现在复合材料的传导问题、渗流问题等领域。我们考虑如下的二阶椭圆方程：

$$-\nabla \cdot (A(x) \nabla u(x)) = f(x), \quad x \in D, \quad u(x) = 0, \quad x \in \partial D.$$

其中，系数矩阵 $A(x)$具有高度振荡性，可能存在多个尺度。

* **二尺度均匀化模型**

对于双尺度情况，假设系数矩阵具有如下结构：

$$A(x) := A(x, x/\varepsilon),$$

其中 $\varepsilon$为小尺度参数。利用均匀化方法，我们可以构造均匀化方程，其解 $u_0(x)$近似于原方程的解：

$$\left\{\begin{aligned} &-\text{div}_{y} A(x,y) \left( \nabla_x u_0(x) + \nabla_y u_1(x,y) \right) = 0, \\ &-\text{div}_{x} \left[ \int_{Y} A(x,y) \left( \nabla_x u_0(x) + \nabla_y u_1(x,y) \right) \mathrm{d} y \right] = f(x), \\ &u_1 \text{ is } Y\text{-periodic in } y.  
    \end{aligned}\right.$$

* **多尺度均匀化模型**

$$    \left\{ \begin{aligned}
    &-\text{div}_{y_m} A\left( \nabla_x u_0(x) + \sum_{j=1}^m \nabla_{y_j} u_j \right) = 0, \\  
    &-\text{div}_{y_{k}} \left[ \int_{Y_{k+1}}\cdots\int_{Y_{m}}  A\left( \nabla_x u_0(x) + \sum_{j=1}^m \nabla_{y_j} u_j \right)\mathrm{d} y_{k+1}\cdots\mathrm{d} y_{m} \right] = 0, \quad 1\leq k \leq m-1,\\  
    &-\text{div}_{x} \left[ \int_{Y_{1}}\cdots\int_{Y_{m}}  A\left( \nabla_x u_0(x) + \sum_{j=1}^m \nabla_{y_j} u_j \right)\mathrm{d} y_{1}\cdots\mathrm{d} y_{m} \right] = f,\\  
    &u_k \text{ is $Y$-periodic with respect to } y_k.
    \end{aligned}\right.$$

* **薛定谔化：**&#x5C06;该线性代数系统首先用常微分方程近似，之后引入辅助变量，并转换为薛定谔方程。

### 3.7.2. 多尺度抛物方程与波动方程

考虑以下多尺度热传导方程：

$$\frac{\partial u}{\partial t} - \nabla \cdot (A(x/\varepsilon) \nabla u) = f(x, t),$$

其中 $A(x/\varepsilon)$具有快速振荡特性。

* **二尺度均匀化模型**

$$     \left\{ \begin{aligned}
    &-\text{div}_{y} A(y)\left( \nabla_x u_0(x,t) + \nabla_y u_1(x,y,t) \right) = 0, \\
    &\frac{\partial u_0(x,t)}{\partial t}  -\text{div}_{x} \left[ \int_{Y}  A(y)\left( \nabla_x u_0(x,t) + \nabla_y u_1(x,y,t) \right)\mathrm{d} y \right] = f(x,t), \\
    &u_1 \text{ is $Y$-periodic with respect to $y$},
    \end{aligned}\right.
 $$

* **薛定谔化：**&#x5BF9;有限元方法方程首先进行时间离散，之后转换为常微分方程并应用薛定谔话方法

* **波动方程**：首先转化为一阶方程，之后与抛物方程相同处理

### 3.7.3. 计算复杂度分析

* 经典数值方法的计算复杂度通常为 $O(N^d)$, 其中$N$为网格点数，$d$为维数。

* 量子计算方法的计算复杂度可降低为： $O(\text{polylog}(N))$.

## 3.8. Maxwell 方程的量子模拟

**作者：** Shi Jin, Nana Liu, Chuwen Ma

Maxwell 方程描述电磁场的时空演化，传统数值方法（如 Yee 算法）在离散化过程中能较好保持物理性质，但在量子计算中需要转换为薛定谔方程形式以适应量子模拟框架。

###  3.8.1. Maxwell 方程的基本形式

* **公式：**

$$\begin{aligned}
\frac{\partial \mathbf{D}}{\partial t} - \nabla \times \mathbf{H} &= -\mathbf{J},\\[1mm]
\frac{\partial \mathbf{B}}{\partial t} + \nabla \times \mathbf{E} &= 0,\\[1mm]
\nabla \cdot \mathbf{B} &= 0,\\[1mm]
\nabla \cdot \mathbf{D} &= \rho.
\end{aligned}$$

###  3.8.2. 处理边界条件与界面问题

* **边界条件介绍：**
  物理边界条件（如完美导体、阻抗边界）要求电场和磁场满足特定的限制条件。传统数值方法中，这些条件通过特定的离散方案得到保持，但在量子模拟中需要进行适当转换。

* **单位化转换与辅助变量：**
  通过引入辅助变量和单位化转换，将非齐次边界条件转化为齐次条件。

###  3.8.3. 薛定谔化转换与数值实现

* **转换步骤：**
  利用扭曲相位变换将 Maxwell 方程转换为高维薛定谔系统，再结合 Trotter 分裂方法和傅里叶变换，实现时间演化。

* **数值验证：**
  通过数值实验验证了该方法在保持磁场无散度和能量守恒上的有效性，同时讨论了量子门复杂度和量子比特资源的要求。

***

## 3.9. 更多应用案例

这种方法不仅适用于热方程和对流方程，还可以应用于更复杂的数学模型，如：

* Black-Scholes 方程（金融市场建模）

* Fokker-Planck 方程（随机过程）

* 线性 Boltzmann 方程（粒子输运）

* Vlasov-Fokker-Planck 方程（等离子体动力学）

* Hamilton-Jacobi 方程（非线性动力学系统）

***

# 4. 数值计算

## 4.1. 算法模拟实例：

### 4.1.1. Grover算法：

* **功能**：在无序数据库中快速搜索目标（如从100万条数据中找到特定条目）。

* **传统方法**：平均需50万次查询；**Grover算法**：仅需约1000次。

* **Python代码（Qiskit实现）**：
  ```
  from qiskit import QuantumCircuit, Aer, execute
  # 构建Grover电路（2量子比特）
  qc = QuantumCircuit(2)
  qc.h([0,1])        # 应用H门创建叠加态
  qc.cz(0,1)         # 应用CZ门标记目标状态
  qc.h([0,1])        # 再次应用H门# 模拟运行并输出结果
  simulator = Aer.get_backend('statevector_simulator')
  result = execute(qc, simulator).result()
  print(result.get_statevector())  # 输出量子态概率分布
  ```

### 4.1.2. QAOA算法:

* **功能**：用于解决组合优化问题，如旅行商问题（TSP）。

* **原理**：通过交替应用哈密顿量模拟和混合操作来寻找最优解。

* **Python代码（Qiskit实现）**：
  ```
  from qiskit import Aer, execute
  from qiskit.circuit.library import QAOAAnsatz
  from qiskit.algorithms.optimizers import COBYLA
  from qiskit.opflow import PauliSumOp
  from qiskit.algorithms import QAOA

  定义问题哈密顿量
  hamiltonian = PauliSumOp.from_list([("ZZ", 1), ("IZ", 0.5), ("ZI", 0.5)])构建QAOA电路
  qaoa = QAOA(optimizer=COBYLA(), reps=2, quantum_instance=Aer.get_backend('statevector_simulator'))
  result = qaoa.compute_minimum_eigenvalue(hamiltonian)
  print(result.eigenvalue)  输出最小特征值
  ```

### 4.1.3. VQE算法：量子化学模拟的利器

* **功能**：利用量子计算机高效求解分子哈密顿量的基态能量，用于计算分子基态能量，广泛应用于量子化学和材料科学。

* **传统方法**：经典计算机需指数级时间计算复杂分子的基态能量。

* **Python代码（Qiskit实现）**：
  ```
  from qiskit import Aer, execute
  from qiskit.aqua.algorithms import VQE
  from qiskit.aqua.components.optimizers import COBYLA
  from qiskit.chemistry.drivers import PySCFDriver
  from qiskit.chemistry.core import Hamiltonian, QubitMappingType
  # 定义分子（以氢分子为例）
  driver = PySCFDriver(atom='H .0 .0 .0; H .0 .0 0.735', unit='ANGSTROM')
  qmolecule = driver.run()# 构建哈密顿量
  core = Hamiltonian(qubit_mapping=QubitMappingType.PARITY)
  qubit_op, _ = core.run(qmolecule)# 设置VQE算法
  optimizer = COBYLA(maxiter=100)
  vqe = VQE(qubit_op, optimizer, quantum_instance=Aer.get_backend('statevector_simulator'))# 运行VQE并输出结果
  result = vqe.run()print('基态能量:', result['eigenvalue'])
  ```

### 4.1.4. Shor算法：破解RSA加密的“量子武器”

* **功能**：量子计算机可在多项式时间内完成分解，用于大数质因数分解，威胁传统加密算法（如RSA）。

* **传统方法**：经典计算机分解一个大数需数百年。

* **Python代码（Qiskit实现）**：
  ```
  from qiskit import Aer, execute
  from qiskit.aqua.algorithms import Shor
  from qiskit.aqua import QuantumInstance
  设置Shor算法（以分解15为例）
  N = 15  要分解的数
  shor = Shor(N)运行Shor算法
  backend = Aer.get_backend('qasm_simulator')
  quantum_instance = QuantumInstance(backend, shots=1024)
  result = shor.run(quantum_instance)print('质因数分解结果:', result['factors'])
  ```

***

### 4.1.5. Deutsch-Jozsa算法：量子计算的“入门算法”

* **功能**：量子计算机仅需一次查询即可确定，判断一个函数是“常函数”还是“平衡函数”。

* **传统方法**：经典计算机需多次查询才能确定。

* **Python代码（Qiskit实现）**：
  ```
  from qiskit import QuantumCircuit, Aer, execute
  构建Deutsch-Jozsa电路（2量子比特）
  qc = QuantumCircuit(2, 1)
  qc.x(1)           初始化目标比特为|1⟩
  qc.h([0,1])       应用H门创建叠加态假设函数f(x)是平衡函数（例如f(0)=0, f(1)=1）
  qc.cx(0,1)        应用CNOT门实现f(x)
  qc.h(0)           再次应用H门
  qc.measure(0, 0)  测量结果模拟运行并输出结果
  simulator = Aer.get_backend('qasm_simulator')
  result = execute(qc, simulator, shots=1024).result()
  counts = result.get_counts()
  print('测量结果:', counts)
  ```

### 4.1.6. HHL算法：量子线性方程组求解

* **功能**：求解线性方程组 $A\vec{x}=\vec{b}$的量子算法。

* **关键步骤**：

  1\. 量子相位估计

  2\. 受控旋转

  3\. 逆相位估计

* **数学表示**： $\sum_j \beta_j \lambda_j^{-1} \ket{u_j}$

### 4.1.7. 量子傅里叶变换（QFT）

* **功能**：量子版本的离散傅里叶变换

* **数学原理​：**$\frac{1}{\sqrt{N}}\sum_{y=0}^{N-1} e^{2\pi i xy/N}\ket{y}$

* **Python代码（Qiskit实现）**：
  ```
  from qiskit.circuit.library import QFT
  qc = QuantumCircuit(3)
  qc.append(QFT(num_qubits=3), [0,1,2])
  ```

### 4.1.8. 量子奇异值变换（QSVT）

* **功能**：通用量子算法框架（包含HHL、Grover等作为特例）

* **数学核心​：**$\sum_j f(\sigma_j)\ket{\psi_j}\bra{\phi_j}$

* 应用场景：

  * 矩阵求逆（HHL）

  * 哈密顿量模拟

  * 信号处理

### 4.1.9. . 量子电路设计：构建“量子乐高”~~

* ~~**基本结构**：~~

  * ~~**量子比特线**：横向排列，表示量子比特的演化路径。~~

  * ~~**量子门**：在线上添加操作（如H门、CNOT门）。~~

  * ~~**测量操作**：最后一步将量子态转换为经典比特（0/1）。~~

* ~~**示例电路：量子加法器**~~

  * ~~**功能**：计算两个量子比特的和（如 ∣10⟩→$\ket{1}$∣10⟩→$\ket{1}$，进位存储在第三个比特）。~~

  * ~~**电路图**：~~

  * ~~**优化技巧**：合并相邻单门，减少噪声影响。~~

* ~~**示例电路：量子傅里叶变换（QFT）**~~

  * ~~**功能**：将量子态从时域转换到频域，是许多量子算法的核心组件。~~

  * ~~**电路图**：~~

## 4.2. 4.1.1 . 量子机器学习：AI的“量子加速”~~

* ~~**量子支持向量机（QSVM）**：~~

  * ~~**原理**：利用量子核函数处理高维数据。~~

  * ~~**应用**：金融欺诈检测（快速识别异常交易）。~~

* ~~**量子神经网络（QNN）**：~~

  * ~~**原理**：用量子态编码数据，量子门构建网络层。~~

  * ~~**实例**：谷歌用Sycamore量子处理器演示图像分类，速度远超经典计算机。~~

* ~~**量子机器学习案例：量子分类器**：~~

  * ~~**功能：使用量子电路对数据进行分类。**~~

  * ~~**伪代码：**~~

***

# 5. 量子计算术语表

  | 术语	| 定义与例子 |
  | ----- | --------- |
  | 量子退相干	| 量子系统因环境干扰失去叠加态，例如超导量子比特在常温下迅速退相干。|
  | 量子纠错 |	通过冗余编码保护量子信息，如表面码（Surface Code）可纠正比特翻转错误。|
  | 量子优势 |	量子计算机在特定任务上超越经典计算机，如谷歌2019年实现随机电路采样任务，通常指计算复杂度指数级低于经典算法。|
  | 量子隐形传态 |	利用纠缠态传输量子信息，无需物理传输粒子（实验已实现短距离传输）。|
  | 量子体积 |	衡量量子计算机性能的指标，包含比特数、门精度等（IBM量子体积已达128）。|
  | 哈密顿模拟	| 给定哈密顿量H，实现酉算子 exp(-iHt)。|
  | 块编码	| 给定算子A，找到酉算子U使得其中一部分可近似A，从而可以用量子计算机实现。|

# 6. 推荐学习资源

##  6.1. 入门书籍与文档

* **《量子计算公开课》**（李铁夫）：中文入门书，涵盖基础理论与算法。

* **Qiskit官方教程**（IBM）：手把手教量子编程，含在线模拟器（[链接](https://qiskit.org/)）。

##  6.2. 工具与平台

* **IBM Quantum Experience**：免费访问真实量子计算机（[链接](https://quantum-computing.ibm.com/)）。

* **Google Cirq**：开源框架，支持复杂电路设计（[链接](https://cirq.readthedocs.io/)）。

* **PennyLane**：量子机器学习库，兼容PyTorch（[链接](https://pennylane.ai/)）。

##  6.3. 在线课程与社区

* **Coursera《量子计算入门》**（圣安德鲁斯大学）：从零开始学量子编程（[链接](https://www.coursera.org/)）。

* **量子计算开源社区**（GitHub）：参与开源项目，如Qiskit、Cirq（搜索“Quantum Computing”）。

***

# 7. 参考文献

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



