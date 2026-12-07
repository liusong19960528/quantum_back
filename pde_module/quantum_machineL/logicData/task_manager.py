import os
import json
from urllib.parse import urlparse, unquote
from PySide6.QtCore import QObject, Signal


class TaskItem(QObject):
    """
    任务项类，表示一个量子机器学习任务
    """

    def __init__(self, name, path, parent=None):
        """
        初始化任务项

        Args:
            name: 任务名称
            path: 任务根目录路径
            parent: 父对象
        """
        super().__init__(parent)
        self._name = name
        self._path = path

    def name(self):
        """获取任务名称"""
        return self._name

    def set_name(self, new_name):
        """设置任务名称"""
        self._name = new_name

    def path(self):
        """获取任务路径"""
        return self._path

    def task_directory(self):
        """获取任务完整目录路径，返回规范化的本地文件系统路径"""
        # 使用TaskManager的to_local_path方法确保路径格式正确
        normalized_path = TaskManager.to_local_path(self._path)
        return os.path.join(normalized_path, self._name)

    def exists(self):
        """检查任务目录是否存在"""
        return os.path.exists(self.task_directory())

    def __eq__(self, other):
        """比较两个任务项是否相等"""
        if not isinstance(other, TaskItem):
            return False
        return self._name == other._name and self._path == other._path

    def to_dict(self):
        """将任务项转换为字典格式"""
        return {"name": self._name, "path": self._path}


class TaskManager(QObject):
    """
    任务管理器类，负责管理量子机器学习任务

    信号:
        tasks_changed: 任务列表发生变化时发出
        msg_info: 消息提示信号 (类型, 消息内容)
    """

    tasks_changed = Signal()
    msg_info = Signal(
        int, str
    )  # int: 消息类型 (0: 信息, 1: 警告, 2: 错误), str: 消息内容
    ask_open_existing_task = Signal(str, str)  # str: 任务名称, str: 任务路径
    open_task_info = Signal(str, str)  # str: 任务名称, str: 任务路径

    def __init__(self):
        """初始化任务管理器"""
        super().__init__()
        self._tasks = []
        self._recent_tasks = []  # 最近任务列表（独立于当前会话任务）
        self._current_task_index = -1
        self._recent_file = os.path.join(os.path.dirname(__file__), "recent_tasks.json")

        # 加载最近任务列表
        self._load_recent_tasks()

    @staticmethod
    def to_local_path(path_str: str) -> str:
        """
        将可能的 file:// URL 规范化为本地文件系统路径；否则原样返回。
        同时解码百分号编码并去除多余分隔符。
        """
        if not isinstance(path_str, str) or len(path_str) == 0:
            return path_str

        if path_str.startswith("file://"):
            parsed = urlparse(path_str)
            raw_path = unquote(parsed.path or "")
            # 处理 Windows UNC 与盘符
            if os.name == "nt":
                # UNC: file://server/share/path -> \\server\share\path
                if parsed.netloc:
                    netloc = parsed.netloc.replace("/", "\\")
                    p = raw_path.replace("/", "\\")
                    if p.startswith("\\"):
                        p = p.lstrip("\\")
                    sep = "\\" if p else ""
                    return "\\\\" + netloc + sep + p
                # 盘符路径：/C:/Users/... -> C:/Users/...
                if len(raw_path) >= 3 and raw_path[0] == "/" and raw_path[2] == ":":
                    raw_path = raw_path[1:]
                return raw_path.replace("/", "\\")
            else:
                # POSIX: 直接使用 path（确保有前导斜杠）
                return raw_path if raw_path.startswith("/") else "/" + raw_path

        return path_str

    def _load_recent_tasks(self):
        """从文件加载最近任务列表"""
        self._recent_tasks = []
        if os.path.exists(self._recent_file):
            try:
                with open(self._recent_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for item in data[:10]:  # 最多加载10个
                        # 验证任务路径是否仍然存在
                        local_path = self.to_local_path(item.get("path", ""))
                        task_dir = os.path.join(local_path, item["name"])
                        if os.path.exists(task_dir):
                            self._recent_tasks.append(
                                {"name": item["name"], "path": local_path}
                            )
            except Exception as e:
                self.msg_info.emit(2, f"加载最近任务失败: {e}")
                self._recent_tasks = []

    def _save_recent_tasks(self):
        """保存最近任务列表到文件"""
        try:
            with open(self._recent_file, "w", encoding="utf-8") as f:
                json.dump(self._recent_tasks, f, ensure_ascii=False, indent=2)
        except Exception as e:
            self.msg_info.emit(2, f"保存最近任务失败: {e}")

    def _add_to_recent_tasks(self, name, path):
        """添加任务到最近任务列表"""
        normalized_path = self.to_local_path(path)
        task_info = {"name": name, "path": normalized_path}

        # 如果任务已存在，先移除
        self._recent_tasks = [
            t
            for t in self._recent_tasks
            if not (t["name"] == name and t["path"] == path)
        ]

        # 添加到列表开头
        self._recent_tasks.insert(0, task_info)

        # 保持最多10个
        self._recent_tasks = self._recent_tasks[:10]

        # 保存到文件
        self._save_recent_tasks()

    def create_new_task(self, name, path):
        """
        创建新任务

        Args:
            name: 任务名称
            path: 任务根目录路径
        """
        # 验证输入参数
        if not name or not name.strip():
            self.msg_info.emit(2, "任务名称不能为空")
            return

        normalized_path = self.to_local_path(
            path.strip() if isinstance(path, str) else path
        )
        if not normalized_path or not os.path.exists(normalized_path):
            self.msg_info.emit(2, "指定的路径不存在")
            return

        # 检查任务名称是否已存在
        new_task = TaskItem(name.strip(), normalized_path, self)
        if any(t == new_task for t in self._tasks):
            self.msg_info.emit(1, f"任务 '{name}' 已存在")
            return

        # 检查任务目录是否已存在
        task_dir = new_task.task_directory()
        if os.path.exists(task_dir):
            # 发出询问信号，让前端决定是否打开已存在的任务
            self.ask_open_existing_task.emit(name.strip(), normalized_path)
            return

        try:
            # 创建任务目录
            os.makedirs(task_dir, exist_ok=True)

            # 添加到任务列表
            self._tasks.append(new_task)
            self._current_task_index = len(self._tasks) - 1

            # 添加到最近任务列表
            self._add_to_recent_tasks(name, normalized_path)

            # 发出信号
            self.tasks_changed.emit()

            self.msg_info.emit(0, f"成功创建任务 '{name}'")

        except Exception as e:
            self.msg_info.emit(2, f"创建任务失败: {e}")

    def get_current_session_tasks(self):
        """
        获取当前会话中的任务列表，返回字典格式的数据供QML使用

        Returns:
            list: 当前会话任务字典列表
        """
        return [t.to_dict() for t in self._tasks]

    def get_recent_tasks_list(self):
        """
        获取最近打开的任务列表

        Returns:
            list: 最近任务字典列表
        """
        return self._recent_tasks.copy()

    def close_task(self, index):
        """
        关闭任务

        Args:
            index: 任务索引
        """
        if 0 <= index < len(self._tasks):
            task = self._tasks[index]

            # 从列表中移除
            self._tasks.pop(index)

            # 调整当前任务索引
            if self._current_task_index >= len(self._tasks):
                self._current_task_index = len(self._tasks) - 1
            elif self._current_task_index == index:
                # 如果删除的是当前任务，切换到其他任务或初始状态
                if len(self._tasks) > 0:
                    self._current_task_index = 0  # 切换到第一个任务
                else:
                    self._current_task_index = -1  # 没有任务了，回到初始状态

            # 发出信号
            self.tasks_changed.emit()

            self.msg_info.emit(0, f"已关闭任务 '{task.name()}'")
        else:
            self.msg_info.emit(2, "无效的任务索引")

    def set_current_task_index(self, index):
        """
        设置当前任务索引

        Args:
            index: 任务索引
        """
        if 0 <= index < len(self._tasks):
            self._current_task_index = index
            self.tasks_changed.emit()  # 添加任务切换信号
            # self.msg_info.emit(0, f"已切换到任务 '{task.name()}'")
        else:
            self.msg_info.emit(2, "无效的任务索引")

    def current_task(self):
        """
        获取当前任务

        Returns:
            TaskItem: 当前任务，如果没有返回None
        """
        if 0 <= self._current_task_index < len(self._tasks):
            return self._tasks[self._current_task_index]
        return None

    def open_existing_task(self, name, path):
        """
        打开已存在的任务

        Args:
            name: 任务名称
            path: 任务根目录路径
        """
        # 检查任务是否已经在列表中
        new_task = TaskItem(name, path, self)
        for i, task in enumerate(self._tasks):
            if task == new_task:
                # 任务已在列表中，直接切换到该任务
                self._current_task_index = i
                # 添加到最近任务列表
                self._add_to_recent_tasks(name, path)
                self.tasks_changed.emit()
                self.open_task_info.emit(name, path)
                self.msg_info.emit(0, f"已打开任务 '{name}'")
                return

        # 任务不在列表中，添加到列表
        self._tasks.append(new_task)
        self._current_task_index = len(self._tasks) - 1
        # 添加到最近任务列表
        self._add_to_recent_tasks(name, path)
        self.tasks_changed.emit()
        self.open_task_info.emit(name, path)
        self.msg_info.emit(0, f"已打开任务 '{name}'")

    def rename_task(self, new_name):
        """
        重命名当前任务

        Args:
            new_name: 新的任务名称

        Returns:
            bool: 是否重命名成功
        """
        # 检查是否有当前任务
        current_task = self.current_task()
        if not current_task:
            self.msg_info.emit(2, "没有当前活动的任务")
            return False

        # 验证新名称
        if not new_name or not new_name.strip():
            self.msg_info.emit(2, "任务名称不能为空")
            return False

        new_name = new_name.strip()

        # 检查新名称是否与当前名称相同
        if new_name == current_task.name():
            return True  # 没有改变，直接返回成功

        # 检查同一路径下是否已有同名任务文件夹
        current_path = current_task.path()
        new_task_dir = os.path.join(current_path, new_name)
        if os.path.exists(new_task_dir):
            self.msg_info.emit(2, f"任务文件夹 '{new_name}' 已存在")
            return False

        # 检查任务列表中是否已有同名任务
        for task in self._tasks:
            if task.name() == new_name and task.path() == current_path:
                self.msg_info.emit(2, f"任务 '{new_name}' 已存在")
                return False

        try:
            # 重命名文件夹
            old_task_dir = current_task.task_directory()
            if os.path.exists(old_task_dir):
                os.rename(old_task_dir, new_task_dir)

            # 更新任务名称
            current_task.set_name(new_name)

            # 发出任务变化信号
            self.tasks_changed.emit()

            self.msg_info.emit(0, f"任务重命名为 '{new_name}' 成功")
            return True

        except Exception as e:
            self.msg_info.emit(2, f"重命名任务失败: {e}")
            return False

    def __del__(self):
        """析构函数"""
        try:
            self._tasks.clear()
        except:
            pass


# 全局单例实例
g_task_manager = TaskManager()
