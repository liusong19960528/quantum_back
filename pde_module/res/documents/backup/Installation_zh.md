# 软件安装与使用指南

## 下载
- Mac (Silicon) 下载：[链接](https://randbatch.com:8443/source/download/pde_client_package/mac/UnitaryLab.zip) [备用链接](https://sjtueducn-my.sharepoint.com/:u:/g/personal/hjp3268_sjtu_edu_cn/EcBkLiXLScBFvGxHBJByQlMBSMMWuuSuJrwRdTBeu9naEg?e=Y9Uf1n)
- Windows 下载：[链接](https://randbatch.com:8443/source/download/pde_client_package/windows/pdeClientSetup_1.0.0.exe) [备用链接](https://sjtueducn-my.sharepoint.com/:u:/g/personal/hjp3268_sjtu_edu_cn/EcBBFOQhEe1Lg5hlaqiQHw0BnVmvHi6lUB1GANjJ1W-Iqw?e=FAjctR)

## 安装
### Windows
- 运行下载的 .exe 文件。
- 如果出现用户账户控制 (UAC) 提示，请点击“是”。
- 按照安装向导进行操作（默认路径：C:\Program Files\[pdeClient]）。
- 可选：勾选“创建桌面快捷方式”。
- 点击“安装”并等待安装完成。

### MacOS
- 解压 .zip 文件。
- 将 .app 应用程序拖到“应用程序”文件夹中。
- 如果被阻止：
    - 转到“系统设置”→“隐私与安全性”→“允许”。

## 激活
⚠️ 首次启动时需要激活。
- 从弹出窗口中复制您的设备 ID。
- 发送电子邮件至：hjp3268@sjtu.edu.cn，主题为：pdeClient 激活请求。
- 您将在 24 小时内收到激活码。
- 粘贴激活码以解锁全部功能。

## 基本使用
### 界面操作
- 语言切换：
    - 在右上角选择中文/英文/法文。
- 方程与参数：
    - 对于每种类型的方程，默认参数（边界条件、初始条件、离散化方案）会自动加载，详情请参阅 [参数参考](https://randbatch.com/unitarylab/PARAMETER_REFERENCE.html)。
    - 中央面板显示方程公式和 [薛定谔化](https://randbatch.com/unitarylab/Quantum_Computing_Guide.html#basic-introduction-to-schrodingerization-method) 哈密顿量。
    - 支持的实现方式：
      - 经典方法
      - Lie-Trotter 方法
      - 块编码（目前仅适用于热方程）
    - 参数控制：
      - 切换参数：切换中级/高级用户选项（目前仅适用于热方程的自定义源项）。
      - 保存参数：导出当前配置。
      - 上传参数：加载预设文件。
- 计算与结果：
  - 点击“本地计算”（日志将显示在控制台中；点击“停止”可中止计算）。
  - 计算完成后：右侧面板将显示完整量子态分量和最终时刻解图像。
  - 使用右上角的“下载”按钮导出数据/图像。
  - 控制台将显示生成的量子电路。
- 帮助系统：
  - 参数旁边的“?”按钮：悬停以显示工具提示。
  - 点击“?”按钮打开文档。

## 卸载
- Windows
    - 控制面板 → 程序 → 卸载。
- MacOS
    - 将应用程序拖到“废纸篓”→ 清空废纸篓。