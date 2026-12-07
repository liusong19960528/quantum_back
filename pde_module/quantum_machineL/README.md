## QuantumML 量子机器学习平台

### 环境安装 (Environment Installation)

在开始使用软件前，请按照以下步骤配置所需的 Python 环境。

#### 1. 创建 Conda 环境

首先，使用 Conda 创建一个 Python 3.11 的虚拟环境，并激活该环境。

```bash
# 创建环境（请将 <your_env_name> 替换为您自定义的环境名称）
conda create -n <your_env_name> python=3.11.11

# 激活环境
conda activate <your_env_name>
```

#### 2. 安装 Python 依赖

在激活的环境中，依次执行以下 `pip` 命令来安装所需的库。

**安装 PyTorch, Torchvision 和 Torchaudio (cu118 版本):**

```bash
pip install torch==2.5.1 torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

**安装 PennyLane:**

```bash
pip install pennylane==0.40.0 autoray==0.7.1
```

**安装 Matplotlib:**

```bash
pip install matplotlib==3.10.3
```

**安装 qiskit:**

```bash
pip install qiskit qiskit-aer pylatexenc
```

**安装 PySide6 (UI框架):**

```bash
pip install PySide6
```

#### 3. 运行软件

环境配置完成后，在项目根目录运行：

```bash
python quantum_machineL/main.py
```

-----

## 开发者指南：单文件 pyd 打包

### 概述

- 目标：将 `UI`、`app`、`res` 一起打包进单个 `QuantumML.cp310-win_amd64.pyd`，与 `test.py` 同目录即可运行。
- 已完成代码改动：
  - `assets/style.qrc`：为 UI 文件添加 alias（如 `UI/main.qml`）。
  - `main.py`：从 `qrc:/UI/main.qml` 加载，并显式调用 `style_rx.qInitResources()` 确保 Qt 资源注册成功。

### 环境要求

- Python 3.10（Windows x64）
- 依赖：PySide6、Nuitka、orderedset、zstandard
- 可选：使用项目内的 `quantum_release\python.exe` 来构建与运行

### 打包步骤（CMD）

1) 进入项目根目录

```
cd G:\QML\quantum-machineL
```

2) 重新生成 Qt 资源（任选其一）

```
windows: pyside6-rcc.exe .\quantum_machineL\assets\style.qrc -o .\quantum_machineL\app\style_rx.py  
linux&mac: pyside6-rcc ./quantum_machineL/assets/style.qrc -o ./quantum_machineL/app/style_rx.py
```

3) 安装/更新构建依赖

```
python -m pip install -U nuitka orderedset zstandard
```

4) 临时改名为模块名并构建（模块名需与 pyd 一致）

```
copy /Y main.py QuantumML.py && python -m nuitka --module QuantumML.py ^
  --enable-plugin=pyside6 ^
  --include-package=app ^
  --include-package=logicData ^
  --include-data-dir=res=res && del /Q QuantumML.py
```

5) 产物

- 生成 `QuantumML.cp310-win_amd64.pyd`

### 分发与运行

- 仅需将以下文件放入同一空文件夹：
  - `QuantumML.cp310-win_amd64.pyd`
  - `test.py`
- 运行：

```
python test.py
```

### Linux 打包

一行版（拷贝->构建->清理）

```
cd /QML/quantum-machineL && pyside6-rcc ./assets/style.qrc -o ./app/style_rx.py && python3 -m pip install -U nuitka orderedset zstandard && cp -f main.py QuantumML.py && python3 -m nuitka --module QuantumML.py --enable-plugin=pyside6 --include-package=app --include-package=logicData --include-data-dir=res=res && rm -f QuantumML.py
```

### 常见问题排查

- “QQmlApplicationEngine failed to load component / qrc:/UI/main.qml: No such file or directory”
  - 确认已执行资源编译，且 `main.py` 使用 `self.engine.load("qrc:/UI/main.qml")`
  - 重新构建 `.pyd`，不要复用旧产物
- “No module named 'PySide6'”
  - 运行环境需安装 PySide6，或使用 `quantum_release\python.exe` 启动
- 如需 Qt 插件（一般不需要）：

```
--include-qt-plugins=qml --include-qt-plugins=styles
```

### API 快速示例

```python
import QuantumML

plugin = QuantumML.get_plugin_instance()
if not plugin.is_initialized():
    plugin.initialize("TestApp")
plugin.show()
```

### 变更记录

- `assets/style.qrc`：为所有 UI 文件添加 alias（如 `UI/main.qml`）
- `main.py`：显式注册资源 `style_rx.qInitResources()`；加载路径改为 `qrc:/UI/main.qml`
