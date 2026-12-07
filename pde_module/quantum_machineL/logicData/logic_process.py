import json
import os
import shutil
from PySide6.QtCore import QObject, Signal, Slot
from PySide6.QtQuick import QQuickTextDocument
from PySide6.QtGui import QGuiApplication
from .data_process import g_instance
from .task_manager import g_task_manager, TaskManager
from quantum_machineL.app.python_highlighter import (
    highlight_python_code_to_html,
    PythonSyntaxHighlighter,
)


class BackendData(QObject):
    """
    后端数据处理类，作为QML与Python后端的桥梁
    """

    show_msg_info = Signal(int, str)  # 消息提示信号
    update_parameters = Signal(str)  # 参数更新信号
    ask_open_existing_task = Signal(str, str)  # 询问是否打开已存在任务的信号
    code_generated = Signal(int, str, str)  # 代码生成完成信号
    dataset_code_generated = Signal(int, str, str)  # 数据集代码生成完成信号
    task_changed = Signal()  # 任务切换信号
    load_task_data = Signal(str)  # 加载任务数据信号
    signal_calc_info_text = Signal(int, str)  # 控制台计算信息信号
    clear_console = Signal()  # 清空控制台信号
    open_task_info = Signal(str, str)  # 打开任务信息信号
    circuit_image_updated = Signal(str)  # 电路图片更新信号

    def __init__(self):
        super().__init__()
        # 保持对高亮器的引用，防止被GC回收
        self._python_syntax_highlighter = None

        # 初始化信号连接
        self.initConnect()

    def initConnect(self):
        """初始化信号连接"""
        g_instance.signal_template_parameters.connect(self.update_parameters)
        g_instance.signal_custom_parameters.connect(self.update_parameters)
        # 连接代码生成信号
        g_instance.signal_generate_code_text.connect(self.code_generated)
        # 连接控制台输出信号
        g_instance.signal_calc_info_text.connect(self.signal_calc_info_text)
        # 连接电路图片更新信号
        g_instance.signal_circuit_image_updated.connect(self.circuit_image_updated)
        # 连接任务管理器的消息信号
        g_task_manager.msg_info.connect(self.show_msg_info)
        # 连接任务管理器的询问信号
        g_task_manager.ask_open_existing_task.connect(self.ask_open_existing_task)
        # 连接任务切换信号
        g_task_manager.tasks_changed.connect(self.on_task_changed)
        # 连接任务管理器的打开任务信号
        g_task_manager.open_task_info.connect(self.open_task_info)

    # region  qml界面更新接口
    def post_msg_info(self, msgType, msgInfo):
        """发送消息提示"""
        self.show_msg_info.emit(msgType, msgInfo)

    def on_task_changed(self):
        """任务切换处理"""
        # 切换任务时，停止之前正在运行的代码
        g_instance.stop_current_run()
        self.task_changed.emit()
        # 任务切换时清空控制台
        self.clear_console.emit()

    def load_task_config_by_mode(self, is_template_mode):
        """根据模式加载任务配置"""
        current_task = g_task_manager.current_task()
        if current_task:
            task_path = current_task.task_directory()
            subfolder = "qdeeponet" if is_template_mode else "custom"
            config = g_instance.load_task_config(task_path, subfolder)
            if config:
                # 加载任务配置
                self.load_task_data.emit(json.dumps(config, ensure_ascii=False))

                # 模板模式下根据配置中的 picture 字段来更新画布
                if is_template_mode:
                    picture_name = config.get("picture", "circuit.png")
                    circuit_path = os.path.join(task_path, subfolder, picture_name)
                    if os.path.exists(circuit_path):
                        self.circuit_image_updated.emit(circuit_path)
                    else:
                        # 配置存在但找不到图片，清空画布
                        self.circuit_image_updated.emit("")
            else:
                # 没有找到配置，加载默认参数并清空画布与控制台
                if is_template_mode:
                    g_instance.get_template_Data()
                else:
                    g_instance.get_customData()
                self.load_task_data.emit("")
                if is_template_mode:
                    self.circuit_image_updated.emit("")
                self.clear_console.emit()

    # 提供给qml调用的外部接口

    @Slot()
    def initParam(self):
        """初始化参数"""
        g_instance.get_template_Data()
        g_instance.get_customData()

    @Slot(str)
    def generate_code_with_path(self, jsonStr):
        """
        生成代码并保存到当前任务路径

        Args:
            jsonStr: 传入的需要生成代码的参数（JSON字符串）
        """
        current_task = g_task_manager.current_task()
        if current_task:
            task_path = current_task.task_directory()
            g_instance.generate_code_with_path(jsonStr, task_path)
        else:
            self.show_msg_info.emit(2, "没有当前任务，无法保存代码")

    @Slot(str)
    def generate_dataset_code(self, params_json):
        """
        生成数据集代码

        Args:
            params_json: 数据集参数的JSON字符串
        """
        try:
            current_task = g_task_manager.current_task()
            if not current_task:
                self.show_msg_info.emit(2, "没有当前任务，无法生成数据集代码")
                return

            task_path = current_task.task_directory()
            params = json.loads(params_json)

            # 调用data_process生成数据集代码
            g_instance.generate_dataset_code(
                params, task_path, self.dataset_code_generated
            )

        except Exception as e:
            error_msg = f"生成数据集代码失败: {str(e)}"
            self.show_msg_info.emit(2, error_msg)
            self.dataset_code_generated.emit(1, error_msg, "error.txt")

    @Slot(str, str)
    def run_code_with_file_name(self, task_name, file_name):
        """
        根据任务名和文件名运行代码

        Args:
            task_name: 任务名称
            file_name: 要运行的Python文件名
        """
        # 立即清空控制台
        self.clear_console.emit()

        # 获取当前任务
        current_task = g_task_manager.current_task()
        if not current_task:
            self.show_msg_info.emit(2, "没有选中的任务")
            return

        task_directory = current_task.task_directory()

        subfolders = ["custom", "qdeeponet"]

        found = False
        for subfolder in subfolders:
            potential_path = os.path.join(task_directory, subfolder, file_name)
            if os.path.exists(potential_path):
                work_path = os.path.join(task_directory, subfolder)
                found = True
                break

        if not found:
            self.show_msg_info.emit(2, f"找不到文件: {file_name}")
            return

        # 检查工作路径是否存在
        if not os.path.exists(work_path):
            self.show_msg_info.emit(2, f"工作路径不存在: {work_path}")
            return

        # 调用实际的运行方法（异步的）
        g_instance.run_code_with_file_name(task_directory, work_path, file_name)

    @Slot()
    def stop_current_run(self):
        """
        停止当前正在运行的代码
        """
        g_instance.stop_current_run()

    @Slot(result="QVariantMap")
    def get_python_env_info(self):
        """
        获取当前Python解释器环境信息（是否默认环境与解析后的绝对路径）

        Returns:
            QVariantMap: { isDefaultEnv: bool, path: str, source: str }
        """
        try:
            is_default = getattr(g_instance, "is_default_env", True)
            raw_path = getattr(g_instance, "python_path", "")

            # 推断任务根目录，用于解析默认解释器路径
            task_root = ""
            current_task = g_task_manager.current_task()
            if current_task:
                task_root = current_task.task_directory()
            else:
                task_root = os.getcwd()

            resolved_path = ""
            source = "default" if is_default else "custom"

            if is_default:
                # 与运行时保持一致的解析顺序
                candidates = [
                    os.path.join(task_root, "quantum_release", "python.exe"),
                    "python",
                    "python3",
                    os.path.join(os.getcwd(), "quantum_release", "python.exe"),
                ]

                # 将可执行名解析为绝对路径
                import shutil as _shutil

                for c in candidates:
                    if c in ["python", "python3"]:
                        which = _shutil.which(c)
                        if which:
                            resolved_path = which
                            break
                    else:
                        if os.path.exists(c):
                            resolved_path = os.path.abspath(c)
                            break
            else:
                # 自定义环境，直接返回保存的路径（转为绝对路径）
                if raw_path:
                    resolved_path = os.path.abspath(raw_path)

            return {"isDefaultEnv": is_default, "path": resolved_path, "source": source}
        except Exception as e:
            print(f"get_python_env_info error: {e}")
            return {"isDefaultEnv": True, "path": "", "source": "default"}

    # region 任务管理相关接口
    @Slot(str, str)
    def create_task(self, name, path):
        """
        创建新任务

        Args:
            name: 任务名称
            path: 任务保存路径
        """
        g_task_manager.create_new_task(name, path)

    @Slot(result="QVariantList")
    def get_current_session_tasks(self):
        """
        获取当前会话中的任务列表

        Returns:
            QVariantList: 当前会话任务列表，每个元素包含name和path字段
        """
        return g_task_manager.get_current_session_tasks()

    @Slot(result="QVariantList")
    def get_recent_tasks_list(self):
        """
        获取最近打开的任务列表

        Returns:
            QVariantList: 最近任务列表，每个元素包含name和path字段
        """
        return g_task_manager.get_recent_tasks_list()

    @Slot(result=str)
    def get_current_task_name(self):
        """
        获取当前任务名称

        Returns:
            str: 当前任务名称，如果没有当前任务返回空字符串
        """
        task = g_task_manager.current_task()
        return task.name() if task else ""

    @Slot(int)
    def set_current_task_index(self, index):
        """
        设置当前任务索引

        Args:
            index: 任务在列表中的索引
        """
        g_task_manager.set_current_task_index(index)

    @Slot(int)
    def close_task(self, index):
        """
        关闭任务

        Args:
            index: 要关闭的任务在列表中的索引
        """
        g_task_manager.close_task(index)

    @Slot(str, str, result=bool)
    def check_task_exists(self, name, path):
        """
        检查任务文件夹是否存在

        Args:
            name: 任务名称
            path: 任务路径

        Returns:
            bool: 任务文件夹是否存在
        """
        import os

        # 规范化传入路径，支持 file:/// URL
        local_path = g_task_manager.to_local_path(path)
        task_dir = os.path.join(local_path, name)
        return os.path.exists(task_dir)

    @Slot(str, str)
    def open_existing_task(self, name, path):
        """
        打开已存在的任务

        Args:
            name: 任务名称
            path: 任务路径
        """
        g_task_manager.open_existing_task(name, path)

    @Slot(str, result=bool)
    def rename_current_task(self, new_name):
        """
        重命名当前任务

        Args:
            new_name: 新的任务名称

        Returns:
            bool: 是否重命名成功
        """
        return g_task_manager.rename_task(new_name)

    @Slot(str, result="QVariantList")
    def get_python_files_in_subfolder(self, subfolder):
        """
        获取当前任务指定子文件夹中的Python文件列表

        Args:
            subfolder: 子文件夹名称 ('custom', 'qdeeponet' 等)

        Returns:
            QVariantList: Python文件信息列表
        """
        current_task = g_task_manager.current_task()
        if current_task:
            task_path = current_task.task_directory()
            return g_instance.get_python_files_in_task(task_path, subfolder)
        return []

    @Slot(result="QVariantList")
    def get_current_task_files(self):
        """
        获取当前任务目录下的所有文件列表

        Returns:
            QVariantList: 文件信息列表，包含文件名、大小、类型、修改时间等
        """
        current_task = g_task_manager.current_task()
        if current_task:
            task_path = current_task.task_directory()
            return g_instance.get_all_files_in_task(task_path)
        return []

    @Slot(str, result=str)
    def read_file_content(self, file_path):
        """
        读取指定文件的内容

        Args:
            file_path: 文件完整路径

        Returns:
            str: 文件内容
        """
        # 规范化路径，避免传入 file:/// URL
        local_path = g_task_manager.to_local_path(file_path)
        return g_instance.read_file_content(local_path)

    @Slot(str, result=str)
    def get_highlighted_code(self, code_text):
        """
        获取Python代码的语法高亮HTML

        Args:
            code_text: Python源代码

        Returns:
            str: HTML格式的高亮代码
        """
        try:
            return highlight_python_code_to_html(code_text)
        except Exception as e:
            print(f"语法高亮错误: {e}")
            return code_text  # 出错时返回原始代码

    @Slot("QVariant", result=bool)
    def attach_python_highlighter(self, text_document_variant):
        """
        将Python语法高亮器附加到QML文本编辑控件的文档上。

        传入 QML 侧的 `TextArea.textDocument` 或 `TextEdit.textDocument` 属性值。

        Returns:
            bool: 是否附加成功
        """
        try:
            qtext_document = None

            # 直接是 QQuickTextDocument 的情况
            if isinstance(text_document_variant, QQuickTextDocument):
                qtext_document = text_document_variant.textDocument()
            else:
                # 可能是 QML 对象，尝试获取其 textDocument 属性
                try:
                    doc_wrapper = getattr(text_document_variant, "textDocument", None)
                    if isinstance(doc_wrapper, QQuickTextDocument):
                        qtext_document = doc_wrapper.textDocument()
                except Exception:
                    pass

            if qtext_document is None:
                return False

            # 创建并附加高亮器
            self._python_syntax_highlighter = PythonSyntaxHighlighter(qtext_document)
            return True
        except Exception as e:
            print(f"attach_python_highlighter error: {e}")
            return False

    @Slot(str, str, str, result=bool)
    def save_code_to_file(self, file_name, content, subfolder):
        """
        将文本内容保存为当前任务下子文件夹中的指定文件。

        Args:
            file_name: 文件名（例如 xxx.py）
            content: 要写入的文本内容
            subfolder: 子文件夹名称（如 'custom' 或 'qdeeponet'），为空则保存到任务根

        Returns:
            bool: 是否保存成功
        """
        try:
            current_task = g_task_manager.current_task()
            if not current_task:
                self.show_msg_info.emit(2, "没有选中的任务，无法保存")
                return False

            task_dir = current_task.task_directory()
            target_dir = os.path.join(task_dir, subfolder) if subfolder else task_dir
            try:
                os.makedirs(target_dir, exist_ok=True)
            except Exception:
                pass

            file_path = os.path.join(target_dir, file_name)
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content if content is not None else "")

            self.show_msg_info.emit(0, f"已保存: {file_path}")
            return True
        except Exception as e:
            self.show_msg_info.emit(2, f"保存失败: {str(e)}")
            return False

    @Slot(bool)
    def load_task_config_by_mode_slot(self, is_template_mode):
        """
        根据模式加载任务配置（Slot方法）

        Args:
            is_template_mode: 是否为模板模式
        """
        self.load_task_config_by_mode(is_template_mode)

    @Slot(str, str, result=bool)
    def save_folder_as(self, source_folder, destination_folder):
        try:
            # 规范化 file:/// URL
            source_folder = g_task_manager.to_local_path(source_folder)
            destination_folder = g_task_manager.to_local_path(destination_folder)
            if not os.path.exists(source_folder):
                self.post_msg_info(2, f"源文件夹不存在: {source_folder}")
                return False

            if not os.path.isdir(source_folder):
                self.post_msg_info(2, f"源路径不是文件夹: {source_folder}")
                return False

            folder_name = os.path.basename(source_folder)

            full_destination = os.path.join(destination_folder, folder_name)

            if os.path.exists(full_destination):
                counter = 1
                base_name = folder_name
                while os.path.exists(full_destination):
                    folder_name = f"{base_name}_副本{counter}"
                    full_destination = os.path.join(destination_folder, folder_name)
                    counter += 1
            shutil.copytree(source_folder, full_destination)

            self.post_msg_info(1, f"文件夹已成功保存到: {full_destination}")
            return True
        except PermissionError as e:
            self.post_msg_info(2, f"权限错误: {str(e)}")
            return False
        except shutil.Error as e:
            self.post_msg_info(2, f"拷贝错误: {str(e)}")
            return False
        except Exception as e:
            self.post_msg_info(2, f"未知错误: {str(e)}")
            return False

    @Slot(result=str)
    def get_current_task_folder(self):
        """
        获取当前任务的文件夹路径

        Returns:
            str: 当前任务文件夹路径，如果没有当前任务则返回空字符串
        """
        try:
            current_task = g_task_manager.current_task()
            if current_task:
                return current_task.task_directory()
            else:
                return ""
        except Exception as e:
            print(f"获取当前任务文件夹出错: {str(e)}")
            return ""

    @Slot(bool, str)
    def set_python_env_info(self, is_default_env, python_path):
        """
        设置Python环境信息

        Args:
            is_default_env: 是否使用默认Python解释器
            python_path: 自定义Python解释器路径
        """
        g_instance.set_python_env_info(is_default_env, python_path)

    @Slot()
    def open_help_doc(self):
        """
        打开帮助文档
        """
        g_instance.open_help_doc()

    # endregion

    def _detect_task_subfolder(self, task_path):
        """检测任务使用的子文件夹（模板/自定义）"""
        # 检查两个可能的配置文件
        config_paths = [
            ("qdeeponet", os.path.join(task_path, "qdeeponet", "task_config.json")),
            ("custom", os.path.join(task_path, "custom", "task_config.json")),
        ]

        # 查找最近修改的配置文件
        latest_config = None
        latest_time = 0
        latest_subfolder = "qdeeponet"  # 默认值

        for subfolder, config_path in config_paths:
            if os.path.exists(config_path):
                try:
                    mtime = os.path.getmtime(config_path)
                    if mtime > latest_time:
                        latest_time = mtime
                        latest_config = config_path
                        latest_subfolder = subfolder
                        print(f"找到配置文件: {config_path} (修改时间: {mtime})")
                except Exception as e:
                    print(f"读取配置文件时间失败: {e}")

        # 如果找到配置文件，读取其中的type字段
        if latest_config:
            try:
                with open(latest_config, "r", encoding="utf-8") as f:
                    config_data = json.load(f)

                # 获取type字段，从parameters中读取（与data_process.py保存结构一致）
                parameters = config_data.get("parameters", {})
                code_type = parameters.get("type", "") if isinstance(parameters, dict) else ""
                print(f"配置文件中的type: {code_type}")

                if code_type == "custom":
                    return "custom"
                elif code_type == "qDeepOnet":
                    return "qdeeponet"
                else:
                    print(f"未知的code_type: {code_type}，使用默认值")

            except Exception as e:
                print(f"读取配置文件失败: {e}")

        # 兜底逻辑：检查特征文件
        if os.path.exists(os.path.join(task_path, "qdeeponet", "qDeepONet_pl.py")):
            print("通过特征文件检测到qdeeponet")
            return "qdeeponet"
        elif os.path.exists(os.path.join(task_path, "custom", "dynamic_quantum_nn.py")):
            print("通过特征文件检测到custom")
            return "custom"

        print("使用默认子文件夹: qdeeponet")
        return "qdeeponet"

    # region 结果图片管理
    @Slot(str, result=list)
    def get_result_images(self, task_name):
        """获取指定任务的结果图片列表"""
        try:
            if not task_name:
                return []

            # 构建结果文件夹路径
            current_task = g_task_manager.current_task()
            if not current_task:
                print(f"没有找到当前任务")
                return []

            task_path = current_task.task_directory()
            if not task_path:
                print(f"任务路径为空")
                return []

            # 1) 检测当前任务使用的网络类型（模板/自定义）
            subfolder = self._detect_task_subfolder(task_path)
            print(f"检测到任务使用的子文件夹: {subfolder}")

            # 2) 构建结果目录路径: task_path/<subfolder>/result
            # 确保使用规范化的本地路径
            normalized_task_path = TaskManager.to_local_path(task_path)
            result_dir = os.path.join(normalized_task_path, subfolder, "result")
            if not os.path.exists(result_dir):
                print(f"结果目录不存在（可能尚未运行过训练或推理）: {result_dir}")
                return []

            # 获取所有图片文件
            image_extensions = [".png", ".jpg", ".jpeg", ".gif", ".bmp", ".svg"]
            image_files = []

            print(f"扫描结果文件夹: {result_dir}")
            all_files = os.listdir(result_dir)
            print(f"找到 {len(all_files)} 个文件: {all_files}")

            for file_name in all_files:
                file_path = os.path.join(result_dir, file_name)
                if os.path.isfile(file_path):
                    _, ext = os.path.splitext(file_name.lower())
                    print(f"检查文件: {file_name}, 扩展名: {ext}")
                    if ext in image_extensions:
                        image_files.append(file_path)
                        print(f"✓ 添加图片: {file_name}")
                    else:
                        print(f"✗ 跳过非图片文件: {file_name}")

            print(f"最终找到 {len(image_files)} 张图片")

            # 按修改时间排序，新的在前
            image_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)

            return image_files

        except Exception as e:
            print(f"获取结果图片失败: {e}")
            return []

    @Slot(str)
    def open_file_with_default_app(self, file_path):
        """使用默认应用程序打开文件"""
        try:
            local_path = g_task_manager.to_local_path(file_path)
            if os.path.exists(local_path):
                import subprocess
                import platform

                if platform.system() == "Windows":
                    os.startfile(local_path)
                elif platform.system() == "Darwin":  # macOS
                    subprocess.run(["open", local_path])
                else:  # Linux
                    subprocess.run(["xdg-open", local_path])
            else:
                print(f"文件不存在: {local_path}")
        except Exception as e:
            print(f"打开文件失败: {e}")

    # endregion

    # region 剪贴板
    @Slot(str)
    def copy_to_clipboard(self, text):
        """将文本复制到系统剪贴板"""
        try:
            clipboard = QGuiApplication.clipboard()
            if clipboard is not None and text is not None:
                clipboard.setText(text)
        except Exception as e:
            print(f"复制到剪贴板失败: {e}")

    # endregion


# endregion
