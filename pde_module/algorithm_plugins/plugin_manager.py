import sys
from pathlib import Path
from algorithm_plugins.lazy_loader import LazyPluginProxy
from algorithm_plugins.plugin_watcher import PluginHotReloader
import importlib
import pkgutil

class PluginManager:
    _instance = None  # 单例实例
    
    def __new__(cls, plugin_dir="algorithm_plugins"):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
        
    def __init__(self, plugin_dir="algorithm_plugins"):
        if hasattr(self, '_initialized'):
            return
        self._initialized = True
        
        # 在开发环境与 PyInstaller 打包环境下都能正确解析插件目录
        # 首选当前包目录；若打包后存在 `_internal/algorithm_plugins` 或 `_MEIPASS/algorithm_plugins`，则使用之
        candidates = []
        # 可执行文件旁 _internal 目录 - 优先（用户可放置自定义插件）
        try:
            exe_dir = Path(sys.executable).parent
            candidates.append(exe_dir / '_internal' / 'algorithm_plugins')
        except Exception:
            pass
        # 工作目录旁 _internal 目录（调试场景）
        candidates.append(Path.cwd() / '_internal' / 'algorithm_plugins')
        # PyInstaller 临时解包目录
        base_meipass = getattr(sys, '_MEIPASS', None)
        if base_meipass:
            candidates.append(Path(base_meipass) / 'algorithm_plugins')
        # 当前包目录（内置的管理器与示例插件）
        try:
            candidates.append(Path(__file__).parent.resolve())
        except Exception:
            pass

        self.plugin_dir = next((p for p in candidates if p and p.exists() and p.is_dir()), candidates[0])

        # 确保包的父目录在 sys.path 中，这样 `import algorithm_plugins.xxx` 才能生效
        parent_dir = self.plugin_dir.parent if self.plugin_dir else None
        if parent_dir and str(parent_dir) not in sys.path:
            sys.path.append(str(parent_dir))

        self.plugins = {}  # 格式: {插件名: LazyPluginProxy实例}
        self._init_plugins()
        # 启动文件监控，传入自身实例以便回调
        # 仅在存在真实文件系统目录时才启用热重载（PyInstaller 打包下包内容在归档内）
        try:
            if self.plugin_dir.exists() and self.plugin_dir.is_dir():
                self.hot_reloader = PluginHotReloader(str(self.plugin_dir), self)
                self.hot_reloader.start()
            else:
                self.hot_reloader = None
        except Exception:
            self.hot_reloader = None

    def _init_plugins(self):
        """初始化所有插件。兼容文件系统与 PyInstaller 归档环境。"""
        excluded = {'__init__', 'base_plugin', 'lazy_loader', 'plugin_manager', 'plugin_watcher'}

        # 优先使用包扫描（适用于被打包归档的环境）
        # 1) 包扫描（若存在）
        try:
            package = importlib.import_module('algorithm_plugins')
            for _, name, ispkg in pkgutil.iter_modules(package.__path__):
                if name.startswith('_') or name in excluded or ispkg:
                    continue
                if name in self.plugins:
                    continue
                try:
                    proxy = LazyPluginProxy(module_name=name)
                    proxy._load_plugin()
                    self.plugins[name] = proxy
                    print(f"发现插件: {name}")
                except Exception as e:
                    print(f"跳过无效插件模块 {name}: {e}")
        except Exception as e:
            print(f"包扫描 algorithm_plugins 失败: {e}")

        # 2) 文件系统扫描（支持可执行旁 _internal/algorithm_plugins）
        if self.plugin_dir and self.plugin_dir.exists():
            for py_file in self.plugin_dir.glob("*.py"):
                plugin_name = py_file.stem.split('.')[0]
                if plugin_name.startswith('_') or plugin_name in excluded:
                    continue
                if plugin_name in self.plugins:
                    continue
                try:
                    proxy = LazyPluginProxy(py_file)
                    proxy._load_plugin()
                    self.plugins[plugin_name] = proxy
                    print(f"发现插件: {plugin_name}")
                except Exception as e2:
                    print(f"跳过无效插件文件 {plugin_name}: {e2}")

    def reload_plugin(self, plugin_name: str):
        """重新加载指定插件"""
        if plugin_name in self.plugins:
            try:
                print(f"开始重载插件: {plugin_name}")
                self.plugins[plugin_name].reload()
                print(f"插件 {plugin_name} 重载成功")
            except Exception as e:
                print(f"重载插件 {plugin_name} 失败: {e}")
        else:
            print(f"插件 {plugin_name} 不存在")
    
    def reload_all_plugins(self):
        """重新加载所有插件"""
        for plugin_name in list(self.plugins.keys()):
            self.reload_plugin(plugin_name)
    
    def add_plugin(self, plugin_path: Path):
        """添加新插件"""
        plugin_name = plugin_path.stem.split('.')[0]
        self.plugins[plugin_name] = LazyPluginProxy(plugin_path)
        print(f"添加新插件: {plugin_name}")
    
    def remove_plugin(self, plugin_name: str):
        """移除插件"""
        if plugin_name in self.plugins:
            del self.plugins[plugin_name]
            print(f"移除插件: {plugin_name}")
    
    def list_plugins(self):
        """列出所有可用插件"""
        return list(self.plugins.keys())

    def run_plugin(self, name: str, calcInfoList, **kwargs):
        """运行指定插件"""
        if name not in self.plugins:
            raise ValueError(f"插件 {name} 不存在。可用插件: {list(self.plugins.keys())}")
        return self.plugins[name].execute(calcInfoList, **kwargs)