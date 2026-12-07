## UnitaryLab PDE Module 项目说明

### 1. 项目概述
本工程是基于 PySide6 + QML 的桌面客户端，用于量子 PDE（偏微分方程）相关的可视化配置、公式渲染、结果展示与云平台计算对接。核心特性：
- 界面使用 QML 构建，Python 侧通过 `QQuickWidget` 嵌入
- 参数配置与翻译切换，支持中/英/法
- LaTeX 公式渲染与电路图展示
- 云平台（天衍/国盾）作业提交与结果可视化
- 插件化算法（.pyd）热更新加载
- 授权验证机制

### 2. 目录结构（关键路径）
- `main.py`: 应用入口，显示启动页并加载主窗口
- `OperateWidget.py`: 主窗口逻辑，与 QML 交互、信号连接、翻译加载、授权、云平台调用等
- `UI/`: 主界面与通用 QML 组件，`UI/main.qml` 为主视图
- `algorithm_plugins/`: 算法插件体系
  - `base_plugin.py`: 插件抽象接口
  - `lazy_loader.py`: 延迟加载 .pyd 插件
  - `plugin_manager.py`: 插件管理与运行
  - `plugin_watcher.py`: 文件变更监听（watchdog）
- `authorization/`: 授权相关逻辑
  - `mur/`: DES 加解密、机器码/用户码/注册码的生成与校验
  - `mur_license_api.py`: 对外授权管理器封装 `LicenseManager`
- `quantumCloudCalc/`: 云平台接入
  - `TianyanPlatformInfo.py`、`GuodunPlatformInfo.py`: 平台查询/提交/结果处理
  - `styleInfo.py`: 量子电路绘图风格
- `res/`: 默认参数与翻译文本（`setup-*.json`、`translation.json`）
- `translations/`: Qt 翻译 `.ts` 源文件
- `init/`: 启动图片和云平台初始配置（如 `cloudIni.json`）
- `resources.qrc` 与 `resources_rx.py`: 资源文件定义与编译后的 Python 资源
- `testAlgorithm/`: 示例/测试脚本
- `windowsPackage/`、`macPackage/`: 平台打包脚本与说明

### 3. 运行环境与依赖
- 建议 Python 3.10+
- 安装依赖：
  - 首选：`requirment/requirements.txt`（固定版本）
  - 备选：根目录 `requirements.txt`（较宽松）

安装步骤（参考 `README.md`）：
1) 激活虚拟环境
2) 进入 `requirment` 目录安装依赖：
```bash
pip install -r requirment/requirements.txt
```
3) 生成翻译（任选一种 lrelease）：
```bash
# 若装有 Qt: 使用 lrelease
lrelease translations/pdeClient_en_US.ts -qm translations/pdeClient_en_US.qm
lrelease translations/pdeClient_zh_CN.ts -qm translations/pdeClient_zh_CN.qm
lrelease translations/pdeClient_fr_FR.ts -qm translations/pdeClient_fr_FR.qm

# 若无 Qt: 使用 pyside6-lrelease
pyside6-lrelease translations/pdeClient_en_US.ts -qm translations/pdeClient_en_US.qm
pyside6-lrelease translations/pdeClient_zh_CN.ts -qm translations/pdeClient_zh_CN.qm
pyside6-lrelease translations/pdeClient_fr_FR.ts -qm translations/pdeClient_fr_FR.qm
```
4) 运行：
```bash
python main.py
```

### 4. 界面与交互
- Python 端通过 `QQuickWidget` 加载 `qrc:/qml/UI/main.qml`，并将 `OperateApi` 暴露为 QML 上下文对象
- QML 调用 Python：在 `OperateWidget.py` 以 `@Slot` 装饰器暴露方法（如参数切换、计算、下载等）
- Python 更新 QML：通过 `QMetaObject.invokeMethod` 或直接调用根对象方法
  - PySide6 正确用法示例：
    ```python
    QMetaObject.invokeMethod(root, "updateLatexRenderInfo", filePath, optionType, errorInfo)
    ```

### 5. 功能模块
- 参数配置：`res/setup-*.json`，运行时会复制/读取到用户配置目录（随平台不同）
- 翻译切换：`OperateWidget.switchLanguageInfo` 调整 `.qm` 文件并更新标题
- 公式渲染：`LatexRender.FormulaRenderer` 异步渲染，完成后更新界面
- 云计算：
  - 天衍：`TianyanPlatformInfo.PlatformInfo` 查询设备、提交作业、轮询结果
  - 国盾：`GuodunPlatformInfo.PlatformInfo` 同上
  - 产出电路图、结果图，并通过信号回传到 UI
- 插件算法：在 `algorithm_plugins/` 放置符合 `AlgorithmPlugin` 接口的 `.pyd`，将被自动发现与延迟加载
- 授权机制：
  - `LicenseManager` 解析邀请码（格式：`user_code:register_code`），校验有效期并回写状态到界面

### 6. 开发与扩展指南
- 新增 QML 交互：在 `OperateWidget.py` 增加 `@Slot` 方法，并在 `UI/main.qml` 调用 `OperateApi.xxx()`
- 新增算法插件：实现 `AlgorithmPlugin.execute`，编译为 `.pyd` 投放到 `algorithm_plugins/`
- 新增语言：在 `translations/` 新增 `.ts`，翻译后生成 `.qm` 并在界面提供切换项

### 7. 打包与发布（摘要）
- 资源加载：运行时通过 `:/qml/...`、`:/ts/...` 等 qrc 路径加载资源；`resources_rx.py` 已包含资源编译结果
- Windows：参考 `windowsPackage/main.spec` 与 `windowsPackage/README.md` 使用 PyInstaller 打包
- macOS：参考 `macPackage/main.spec`
- Linux/UOS（示例）：
  - 使用 PyInstaller 生成可执行文件,整合后的打包脚本：
    ```bash
    ./package.sh
    ```
  - 或将可执行文件、依赖 `lib/`、图标与 `.desktop` 安装器，封装为一键脚本（示例逻辑：复制到 `~/.unitarylab`，写入 `~/.local/share/applications/UnitaryLab.desktop` 并赋权）。

### 8. 常见问题（FAQ）
- QML 调用报错：“invokeMethod 的重载与提供的参数不匹配”
  - 解决：PySide6 中无需 `Q_ARG`，直接传位置参数，例如：
    ```python
    QMetaObject.invokeMethod(root, "updateCalcInfoText", textType, tsCalcInfo)
    ```
- 翻译未生效：确认 `.qm` 文件已生成且路径为 `:/ts/translations/`，并在切换语言后更新窗口标题
- 资源找不到：确保运行目录或打包环境能正确访问 `resources_rx.py` 中编译的 qrc 资源

### 9. 关键外部依赖（节选）
- PySide6 6.8.x、Qiskit 2.x、Matplotlib、NumPy、SciPy、watchdog、pyDes、requests、torch（用于扩展）

### 10. 运行步骤速记
```bash
pip install -r requirment/requirements.txt
pyside6-lrelease translations/pdeClient_en_US.ts -qm translations/pdeClient_en_US.qm
pyside6-lrelease translations/pdeClient_zh_CN.ts -qm translations/pdeClient_zh_CN.qm
pyside6-lrelease translations/pdeClient_fr_FR.ts -qm translations/pdeClient_fr_FR.qm
python main.py
```


