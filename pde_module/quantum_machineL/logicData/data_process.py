import os
import subprocess
import shutil
import webbrowser
from PySide6.QtCore import QObject, Signal, QThread
import json
import time
from quantum_machineL.logicData.generate_code import (
    generate_files,
)


class CodeRunThread(QThread):
    """
    代码运行线程，用于在后台异步执行Python代码
    """

    # 定义信号，用于向主线程发送执行结果
    output_signal = Signal(int, str)  # 输出信号: (消息类型, 消息内容)

    def __init__(self, python_path, script_path, work_path):
        super().__init__()
        self.python_path = python_path
        self.script_path = script_path
        self.work_path = work_path
        self.process = None
        self._stop_flag = False

    def run(self):
        """线程主执行方法"""
        try:
            self.output_signal.emit(0, f"Starting code execution in background...")
            _write_log(
                f"[RUN] start code: {self.script_path} | work_dir={self.work_path}"
            )

            # 使用subprocess.Popen执行脚本（开启无缓冲输出）
            env = os.environ.copy()
            env["PYTHONUNBUFFERED"] = "1"
            # 强制 UTF-8 读取，避免部分字符输出失败
            env.setdefault("PYTHONIOENCODING", "utf-8")

            # 防止PyTorch和数值计算库的多线程冲突（打包环境中常见问题）
            env["OMP_NUM_THREADS"] = "1"
            env["MKL_NUM_THREADS"] = "1"
            env["OPENBLAS_NUM_THREADS"] = "1"
            env["NUMEXPR_NUM_THREADS"] = "1"
            env["VECLIB_MAXIMUM_THREADS"] = "1"
            env["KMP_DUPLICATE_LIB_OK"] = "TRUE"

            # 禁用 PyTorch 的分布式初始化，避免打包环境中的初始化卡住
            env["TORCH_DISTRIBUTED_INIT_BACKEND"] = "gloo"
            env["RANK"] = "0"
            env["WORLD_SIZE"] = "1"

            # 禁用 MKL 线程层的自动选择，使用串行版本
            env["MKL_THREADING_LAYER"] = "sequential"

            # 设置 matplotlib 使用非交互式后端，避免GUI初始化卡住
            env["MPLBACKEND"] = "Agg"

            # 判断是否需要添加 quantumAi 参数
            # 如果 python_path 的可执行文件名包含 pdeClient 或 main，则添加 quantumAi
            python_exe_name = os.path.basename(self.python_path).lower()
            # 移除扩展名进行比较
            python_exe_name_without_ext = os.path.splitext(python_exe_name)[0]

            if (
                "pdeclient" in python_exe_name_without_ext
                or "main" in python_exe_name_without_ext
                or "unitarylab" in python_exe_name_without_ext
            ):
                # 使用打包程序作为 Python 解释器，需要 quantumAi 参数
                cmd = [self.python_path, "quantumAi", "-u", self.script_path]
                _write_log(
                    f"[RUN] Using packaged app as Python interpreter: {python_exe_name}"
                )
            else:
                # 使用标准 Python 解释器，不需要 quantumAi 参数
                cmd = [self.python_path, "-u", self.script_path]
                _write_log(
                    f"[RUN] Using standard Python interpreter: {python_exe_name}"
                )

            # Windows 平台隐藏控制台窗口
            startupinfo = None
            creationflags = 0
            if os.name == "nt":
                try:
                    startupinfo = subprocess.STARTUPINFO()
                    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                    # CREATE_NO_WINDOW 确保不弹出黑色终端
                    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
                except Exception:
                    # 兼容性兜底：忽略隐藏失败，继续正常启动
                    startupinfo = None
                    creationflags = 0

            self.process = subprocess.Popen(
                cmd,
                stdin=subprocess.DEVNULL,  # 明确关闭stdin，防止子进程尝试读取stdin卡住
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,  # 文本模式
                encoding="utf-8",  # 强制按UTF-8解码子进程输出
                errors="replace",  # 遇到非法字节用替代符避免异常
                cwd=self.work_path,  # 设置工作目录
                bufsize=1,  # 行缓冲
                env=env,
                startupinfo=startupinfo,
                creationflags=creationflags,
            )

            # 实时读取输出
            while True:
                if self._stop_flag:
                    if self.process:
                        self.process.terminate()
                    break

                line = self.process.stdout.readline()
                if line == "":
                    # 仅当进程已结束且收到 EOF 时退出
                    if self.process.poll() is not None:
                        break
                    else:
                        continue

                line = line.rstrip("\r\n")
                if line:  # 只发送非空行
                    self.output_signal.emit(0, line)
                    _write_log(f"[OUT] {line}")

            # 等待进程结束
            if self.process and not self._stop_flag:
                return_code = self.process.wait()

                # 根据返回码发送完成消息
                if return_code == 0:
                    self.output_signal.emit(
                        0, f"Code execution completed, exit code: {return_code}"
                    )
                    _write_log(f"[RUN] finished ok code={return_code}")
                else:
                    self.output_signal.emit(
                        2, f"Code execution failed, exit code: {return_code}"
                    )
                    _write_log(f"[RUN] finished fail code={return_code}")

            if self.process:
                self.process.stdout.close()

        except FileNotFoundError as e:
            self.output_signal.emit(
                2, f"Python interpreter not found: {self.python_path}"
            )
            _write_log(f"[ERR] Python not found: {self.python_path}")
        except Exception as e:
            self.output_signal.emit(2, f"Error running code: {str(e)}")
            _write_log(f"[ERR] run exception: {str(e)}")

    def stop(self):
        """停止代码执行"""
        self._stop_flag = True
        if self.process:
            try:
                self.process.terminate()
            except:
                pass


class MainDataProcess(QObject):
    signal_calc_info_text = Signal(int, str)
    signal_circuit_image_updated = Signal(
        str
    )  # 电路图片更新信号  # 控制台计算信息 int：消息类型 0 info 1 warning 2 error ,str:消息文本
    signal_generate_code_text = Signal(int, str, str)
    signal_template_parameters = Signal(str)  # str:模板参数 默认数据
    signal_custom_parameters = Signal(str)  # str:自定义参数 默认数据

    def __init__(self):
        super().__init__()
        self.current_run_thread = None  # 当前运行的线程
        self.is_default_env = True
        self.python_path = ""
        self.help_doc_url = (
            "https://randbatch.com/unitarylab/Qutanum_Machine_Learning.html"
        )
        # 加载持久化设置（如上次选择的 Python 解释器）
        try:
            self._load_settings()
        except Exception:
            # 忽略加载失败，保持默认值
            pass

    def get_template_Data(self):
        # 将模板网络的默认数据emit给前端
        self.signal_template_parameters.emit(
            json.dumps(TemplateData.get_json_data(), ensure_ascii=False, indent=4)
        )

    def set_python_env_info(self, is_default_env, python_path):
        self.is_default_env = is_default_env
        self.python_path = python_path
        # 保存选择到本地，应用重启后保持
        try:
            self._save_settings()
        except Exception:
            pass

    def get_customData(self):
        # 将自定义网络的默认数据emit给前端
        self.signal_custom_parameters.emit(
            json.dumps(CustomData.get_json_data(), ensure_ascii=False, indent=4)
        )

    def open_help_doc(self):
        webbrowser.open(self.help_doc_url)

    def generate_code_with_path(self, json_str, task_path):
        # 传入json和任务路径，生成代码并保存到对应的子文件夹
        try:
            config_json = json.loads(json_str)
            _write_log(f"[GEN] start generate files, task_path={task_path}")

            # 新机制：按类型批量生成模板文件
            files = generate_files(config_json)

            # 根据类型确定子文件夹
            code_type = config_json.get("type", "")
            if code_type == "custom":
                subfolder = "custom"
            elif code_type == "qDeepOnet":
                subfolder = "qdeeponet"
            else:
                self.signal_generate_code_text.emit(
                    2, f"Unknown code type: {code_type}", ""
                )
                return

            # 创建目标文件夹
            target_dir = os.path.join(task_path, subfolder)
            os.makedirs(target_dir, exist_ok=True)
            _ensure_log_dir()
            _write_log(f"[GEN] target_dir ready: {target_dir}")

            # 保存所有生成的代码文件
            code_file_path_list = []
            primary_filename = files[0]["filename"] if files else ""
            primary_file_path = ""
            for item in files:
                fp = os.path.join(target_dir, item["filename"])
                try:
                    with open(fp, "w", encoding="utf-8") as f:
                        f.write(item["code"])
                    code_file_path_list.append(fp)
                    if item["filename"] == primary_filename:
                        primary_file_path = fp
                except PermissionError as pe:
                    error_msg = f"Cannot write to file {fp}.\nmacOS system restriction: Please add this application to Full Disk Access in System Preferences > Security & Privacy.\nOr save the task to another location in the user's home directory."
                    _write_log(f"[ERR] Permission denied: {fp}")
                    raise PermissionError(error_msg) from pe
                except OSError as oe:
                    if oe.errno == 1:  # Operation not permitted
                        error_msg = f"Cannot access file {fp}.\nmacOS system restriction: Please grant this application access permission in System Settings > Privacy & Security > Files and Folders."
                        _write_log(f"[ERR] Operation not permitted: {fp}")
                        raise OSError(error_msg) from oe
                    else:
                        raise
            _write_log(f"[GEN] files saved: {', '.join(code_file_path_list)}")

            # 保存配置信息到JSON文件（与 custom.json 对齐的结构）
            parameters_to_save = {
                "type": code_type,
                "params": config_json.get(
                    "params", [] if code_type == "custom" else {}
                ),
            }

            # 代码文件列表：自定义模式还应包含同目录下的 config.py 与 generate_params.py
            if code_type == "custom":
                code_file_path_list.append(os.path.join(target_dir, "config.py"))
                code_file_path_list.append(
                    os.path.join(target_dir, "generate_params.py")
                )

            # 直接使用首字母大写的公式类型（从前端接收）
            formula_type = config_json.get("formula_type", "Burgers")

            config_data = {
                "parameters": parameters_to_save,
                "code_file_path_list": code_file_path_list,
                "timestamp": (
                    os.path.getmtime(primary_file_path)
                    if primary_file_path and os.path.exists(primary_file_path)
                    else None
                ),
                "formula_type": formula_type,  # 保存首字母大写格式的公式类型
            }

            config_file = os.path.join(target_dir, "task_config.json")
            with open(config_file, "w", encoding="utf-8") as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)
            _write_log(f"[GEN] task_config saved: {config_file}")

            # 复制必要的数据文件
            if code_type == "qDeepOnet":
                try:
                    # 获取具体的模型类型（从配置参数中获取）
                    params = config_json.get("params", {})
                    model_type = config_json.get(
                        "formula_type", "default"
                    )  # 从根级别获取formula_type（首字母大写格式）

                    # 源文件路径
                    source_dir = os.path.join(os.path.dirname(__file__), "..", "res")
                    coeff_source = os.path.join(source_dir, "coefficients.npz")
                    weights_source = os.path.join(source_dir, "weights.npz")
                    dataset_source = os.path.join(source_dir, "dataset.py")

                    # 目标文件路径
                    coeff_target = os.path.join(target_dir, "coefficients.npz")
                    weights_target = os.path.join(target_dir, "weights.npz")
                    dataset_target = os.path.join(target_dir, "dataset.py")

                    # 复制基础文件
                    if os.path.exists(coeff_source):
                        shutil.copy2(coeff_source, coeff_target)
                        print(f"Copied coefficients.npz to {coeff_target}")
                        _write_log(f"[COPY] coefficients -> {coeff_target}")

                    if os.path.exists(weights_source):
                        shutil.copy2(weights_source, weights_target)
                        print(f"Copied weights.npz to {weights_target}")
                        _write_log(f"[COPY] weights -> {weights_target}")

                    if os.path.exists(dataset_source):
                        shutil.copy2(dataset_source, dataset_target)
                        print(f"Copied dataset.py to {dataset_target}")
                        _write_log(f"[COPY] dataset.py -> {dataset_target}")

                    # display.py 现在通过模板生成系统自动生成，不需要手动复制

                    # 不再复制数据集目录；数据与检查点固定从项目根目录的 data/ 与 checkpoints/ 读取
                    print(
                        f"Template mode: reading from project root data/ and checkpoints/, not copying data directory"
                    )

                except Exception as e:
                    print(f"Error copying data files: {str(e)}")
                    # 不中断代码生成流程，只记录错误

            elif code_type == "custom":
                try:
                    # 对于自定义类型，复制必要的配置文件
                    source_dir = os.path.join(os.path.dirname(__file__), "..", "res")
                    generate_params_source = os.path.join(
                        source_dir, "generate_params.py"
                    )
                    config_source = os.path.join(source_dir, "config.py")

                    # 目标文件路径
                    generate_params_target = os.path.join(
                        target_dir, "generate_params.py"
                    )
                    config_target = os.path.join(target_dir, "config.py")

                    # 复制文件
                    if os.path.exists(generate_params_source):
                        shutil.copy2(generate_params_source, generate_params_target)
                        print(f"Copied generate_params.py to {generate_params_target}")

                    if os.path.exists(config_source):
                        shutil.copy2(config_source, config_target)
                        print(f"Copied config.py to {config_target}")

                except Exception as e:
                    print(f"Error copying configuration files: {str(e)}")
                    # 不中断代码生成流程，只记录错误

            # 添加配置保存成功的日志信息
            print(f"Configuration file saved to: {config_file}")
            print(f"Code files saved: {', '.join(code_file_path_list)}")
            _write_log("[GEN] generate success")

            # 发送成功信号，包含主文件内容和文件名（用于UI预览）
            primary_code = files[0]["code"] if files else ""
            self.signal_generate_code_text.emit(0, primary_code, primary_filename)

        except Exception as e:
            self.signal_generate_code_text.emit(
                2, f"Error generating code: {str(e)}", ""
            )
            _write_log(f"[ERR] generate exception: {str(e)}")

    def generate_dataset_code(self, params, task_path, callback_signal):
        """
        生成数据集生成代码

        Args:
            params: 数据集参数字典
            task_path: 任务路径
            callback_signal: 回调信号（用于发送生成结果）
        """
        try:
            _write_log(f"[GEN_DATASET] start, task_path={task_path}")

            # 读取模板文件
            template_path = os.path.join(
                os.path.dirname(__file__), "..", "res", "generate_data_template.py"
            )

            if not os.path.exists(template_path):
                error_msg = f"Template file not found: {template_path}"
                _write_log(f"[ERR] {error_msg}")
                callback_signal.emit(2, error_msg, "error.txt")
                return

            with open(template_path, "r", encoding="utf-8") as f:
                template_content = f.read()

            # 获取公式类型（首字母大写格式）并转换为模板中使用的格式（小写）
            formula_type = params.get("formula_type", "Burgers")
            # 映射首字母大写的公式类型到模板中的equation值（小写）
            formula_type_map = {
                "Burgers": "burgers",
                "Heat": "heat",
                "Advection": "advection",
            }
            equation_value = formula_type_map.get(formula_type, "burgers")

            # 准备参数替换
            replacements = {
                "{num_train}": str(params.get("num_train", 1000)),
                "{num_test}": str(params.get("num_test", 1000)),
                "{num_points}": str(params.get("num_points", 100)),
                "{train_sample_num}": str(params.get("train_sample_num", 10)),
                "{test_sample_num}": str(params.get("test_sample_num", 100)),
                "{length_scale}": str(params.get("length_scale", 0.2)),
                "{a}": str(params.get("a", 0.025)),
            }

            # 替换模板中的 equation = "burgers" 为选中的公式类型
            # 使用更精确的替换，避免影响其他地方的 "burgers"
            equation_pattern = 'equation = "burgers"'
            equation_replacement = f'equation = "{equation_value}"'

            # 替换模板参数
            generated_code = template_content
            # 先替换 equation
            generated_code = generated_code.replace(
                equation_pattern, equation_replacement
            )
            # 再替换其他参数
            for placeholder, value in replacements.items():
                generated_code = generated_code.replace(placeholder, value)

            # 保存生成的代码
            target_dir = os.path.join(task_path, "qdeeponet")
            os.makedirs(target_dir, exist_ok=True)

            output_filename = "generate_data.py"
            output_path = os.path.join(target_dir, output_filename)

            with open(output_path, "w", encoding="utf-8") as f:
                f.write(generated_code)

            _write_log(f"[GEN_DATASET] saved to {output_path}")

            # 发送成功信号
            callback_signal.emit(0, generated_code, output_filename)

        except Exception as e:
            error_msg = f"Failed to generate dataset code: {str(e)}"
            _write_log(f"[ERR] {error_msg}")
            callback_signal.emit(2, error_msg, "error.txt")

    def run_code_with_file_name(self, task_root_path, work_path, script_filename):
        """
        运行指定路径和文件名的代码（异步执行）

        Args:
            task_root_path: 任务根目录路径
            work_path: 代码文件所在的工作路径
            script_filename: 要执行的Python脚本文件名
        """
        # 如果有正在运行的线程，先停止它
        if self.current_run_thread and self.current_run_thread.isRunning():
            self.signal_calc_info_text.emit(1, "Stopping previous task...")
            self.current_run_thread.stop()
            self.current_run_thread.wait()  # 等待线程结束

        # 构建完整的脚本路径
        script_path = os.path.join(work_path, script_filename)

        # 检查脚本文件是否存在
        if not os.path.exists(script_path):
            self.signal_calc_info_text.emit(2, f"Script file not found: {script_path}")
            return

        # 获取Python环境路径
        if self.is_default_env:
            import sys

            # 默认使用当前 Python 解释器
            python_path = sys.executable

            # 检测是否为 PyInstaller 打包环境
            is_frozen = getattr(sys, "frozen", False)
            if is_frozen:
                # 获取打包目录
                bundle_dir = os.path.dirname(sys.executable)
                # 在打包目录查找 python.exe
                for name in ["python.exe", "python3.exe", "python"]:
                    candidate = os.path.join(bundle_dir, name)
                    if os.path.exists(candidate):
                        python_path = candidate
                        break

        else:
            python_path = self.python_path

        if not python_path:
            self.signal_calc_info_text.emit(2, "Python interpreter not found")
            return

        # 发送准备运行的信息
        self.signal_calc_info_text.emit(0, f"Preparing to run: {script_filename}")
        self.signal_calc_info_text.emit(0, f"Working directory: {work_path}")
        self.signal_calc_info_text.emit(0, f"Python path: {python_path}")

        # 创建并启动运行线程
        self.current_run_thread = CodeRunThread(python_path, script_path, work_path)

        # 连接线程的输出信号到主对象的信号
        self.current_run_thread.output_signal.connect(self.signal_calc_info_text.emit)

        # 当线程完成时清理
        self.current_run_thread.finished.connect(self._on_run_thread_finished)

        # 启动线程
        self.current_run_thread.start()

        # 立即返回，不阻塞UI线程
        self.signal_calc_info_text.emit(0, "Code started running in background...")

    def _on_run_thread_finished(self):
        """线程完成时的清理方法"""
        if self.current_run_thread:
            # 检查代码是否成功运行，如果成功则检查circuit.png
            if hasattr(self.current_run_thread, "work_path"):
                circuit_path = os.path.join(
                    self.current_run_thread.work_path, "circuit.png"
                )
                if os.path.exists(circuit_path):
                    # 发出图片更新信号
                    self.signal_circuit_image_updated.emit(circuit_path)
                    self.signal_calc_info_text.emit(
                        0, f"Circuit diagram generated: {circuit_path}"
                    )

            self.current_run_thread.deleteLater()
            self.current_run_thread = None

    def stop_current_run(self):
        """停止当前正在运行的代码"""
        if self.current_run_thread and self.current_run_thread.isRunning():
            self.signal_calc_info_text.emit(1, "Stopping code execution...")
            self.current_run_thread.stop()
            self.current_run_thread.wait()
            self.signal_calc_info_text.emit(0, "Code execution stopped")

    def get_python_files_in_task(self, task_path, subfolder=""):
        # 获取任务文件夹中指定子文件夹的Python文件列表
        try:
            if subfolder:
                search_path = os.path.join(task_path, subfolder)
            else:
                search_path = task_path

            if not os.path.exists(search_path):
                return []

            python_files = []
            for file in os.listdir(search_path):
                if file.endswith(".py"):
                    full_path = os.path.join(search_path, file)
                    python_files.append(
                        {"name": file, "path": full_path, "subfolder": subfolder}
                    )

            return python_files
        except Exception as e:
            print(f"Error getting python files: {str(e)}")
            return []

    def get_all_files_in_task(self, task_path, include_subdirs=True):
        # 获取任务文件夹中的所有文件和文件夹列表
        try:
            if not os.path.exists(task_path):
                return []

            all_items = []

            # 定义文件类型映射
            file_type_map = {
                ".py": "Python",
                ".json": "JSON",
                ".pt": "PyTorch Model",
                ".pth": "PyTorch Model",
                ".npz": "NumPy Archive",
                ".npy": "NumPy Array",
                ".txt": "Text",
                ".md": "Markdown",
                ".yaml": "YAML",
                ".yml": "YAML",
                ".png": "Image",
                ".jpg": "Image",
                ".jpeg": "Image",
                ".pdf": "PDF",
                ".csv": "CSV",
                ".log": "Log",
            }

            def get_file_size(file_path):
                try:
                    size = os.path.getsize(file_path)
                    if size < 1024:
                        return f"{size} B"
                    elif size < 1024 * 1024:
                        return f"{size / 1024:.1f} KB"
                    elif size < 1024 * 1024 * 1024:
                        return f"{size / (1024 * 1024):.1f} MB"
                    else:
                        return f"{size / (1024 * 1024 * 1024):.1f} GB"
                except:
                    return "Unknown"

            def get_file_type(filename):
                _, ext = os.path.splitext(filename.lower())
                return file_type_map.get(ext, "Unknown")

            def get_directory_size(dir_path):
                # 计算目录下所有文件的总大小
                # 由于性能原因暂不实现
                return ""

            def scan_directory(dir_path, relative_path=""):
                try:
                    items = os.listdir(dir_path)
                    # 分别处理文件夹和文件，文件夹优先
                    folders = []
                    files = []

                    for item in items:
                        item_path = os.path.join(dir_path, item)
                        relative_item_path = (
                            os.path.join(relative_path, item) if relative_path else item
                        )

                        # 跳过隐藏项目
                        if item.startswith("."):
                            continue

                        if os.path.isdir(item_path):
                            # 跳过常见的无关目录
                            if item in ["__pycache__", "node_modules", ".git"]:
                                continue
                            folders.append((item, item_path, relative_item_path))
                        elif os.path.isfile(item_path):
                            # 跳过临时文件
                            if not item.endswith("~"):
                                files.append((item, item_path, relative_item_path))

                    # 先添加文件夹
                    for item, item_path, relative_item_path in sorted(folders):
                        try:
                            stat = os.stat(item_path)
                            from datetime import datetime

                            modified_time = datetime.fromtimestamp(
                                stat.st_mtime
                            ).strftime("%Y-%m-%d %H:%M")

                            all_items.append(
                                {
                                    "fileName": relative_item_path,
                                    "fileSize": "",  # 文件夹大小计算较耗时，暂时留空
                                    "fileType": "Directory",
                                    "lastModified": modified_time,
                                    "fullPath": item_path,
                                    "isDirectory": True,
                                }
                            )

                            # 递归处理子目录
                            if include_subdirs:
                                scan_directory(item_path, relative_item_path)

                        except Exception as e:
                            print(f"Error processing directory {item_path}: {e}")

                    # 再添加文件
                    for item, item_path, relative_item_path in sorted(files):
                        try:
                            stat = os.stat(item_path)
                            from datetime import datetime

                            modified_time = datetime.fromtimestamp(
                                stat.st_mtime
                            ).strftime("%Y-%m-%d %H:%M")

                            all_items.append(
                                {
                                    "fileName": relative_item_path,
                                    "fileSize": get_file_size(item_path),
                                    "fileType": get_file_type(item),
                                    "lastModified": modified_time,
                                    "fullPath": item_path,
                                    "isDirectory": False,
                                }
                            )
                        except Exception as e:
                            print(f"Error processing file {item_path}: {e}")

                except Exception as e:
                    print(f"Error scanning directory {dir_path}: {e}")

            scan_directory(task_path)

            return all_items

        except Exception as e:
            print(f"Error getting all files in task: {str(e)}")
            return []

    def read_file_content(self, file_path):
        # 读取文件内容
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            return f"读取文件失败: {str(e)}"

    def load_task_config(self, task_path, subfolder):
        # 加载任务配置
        try:
            config_file = os.path.join(task_path, subfolder, "task_config.json")
            if os.path.exists(config_file):
                with open(config_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            return None
        except Exception as e:
            print(f"Failed to load task configuration: {str(e)}")
            return None

    # region 设置持久化
    def _settings_file_path(self):
        """返回持久化设置文件路径（用户主目录下的隐藏文件）。"""
        try:
            home = os.path.expanduser("~")
        except Exception:
            home = os.getcwd()
        return os.path.join(home, ".quantum_machineL_settings.json")

    def _load_settings(self):
        """加载用户设置，初始化解释器选择。"""
        path = self._settings_file_path()
        if not os.path.exists(path):
            return
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        env = data.get("python_env", {}) if isinstance(data, dict) else {}
        is_default = env.get("is_default_env")
        py_path = env.get("python_path")
        if isinstance(is_default, bool):
            self.is_default_env = is_default
        if isinstance(py_path, str):
            self.python_path = py_path

    def _save_settings(self):
        """保存用户设置，记录解释器选择。"""
        path = self._settings_file_path()
        # 尽量保留文件中其他潜在设置
        data = {}
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f) or {}
            except Exception:
                data = {}
        data["python_env"] = {
            "is_default_env": bool(self.is_default_env),
            "python_path": self.python_path or "",
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    # endregion


class TemplateData:
    __template_json_data = {
        "type": "qDeepOnet",
        # 清空所有后端固定默认值，默认展示交由前端按公式类型处理
        "params": {},
    }

    @classmethod
    def get_json_data(cls):
        return cls.__template_json_data


class CustomData:
    __custom_json_data = {"type": "custom", "params": []}

    @classmethod
    def get_json_data(cls):
        return cls.__custom_json_data


g_instance = MainDataProcess()


# region 日志工具
def _project_root():
    try:
        base = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    except Exception:
        base = os.getcwd()
    return base


def _log_dir():
    return os.path.join(_project_root(), "log")


def _ensure_log_dir():
    try:
        os.makedirs(_log_dir(), exist_ok=True)
    except Exception:
        pass


def _log_file_path():
    import datetime

    day = datetime.datetime.now().strftime("%Y-%m-%d")
    return os.path.join(_log_dir(), f"{day}.log")


def _write_log(message: str):
    try:
        _ensure_log_dir()
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        with open(_log_file_path(), "a", encoding="utf-8") as f:
            f.write(f"[{ts}] {message}\n")
    except Exception:
        # 日志失败不应影响主流程
        pass


# endregion
