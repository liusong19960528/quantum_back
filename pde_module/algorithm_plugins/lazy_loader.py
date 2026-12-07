import importlib
import sys
from pathlib import Path
from algorithm_plugins.base_plugin import AlgorithmPlugin

class LazyPluginProxy:
    def __init__(self, plugin_path: Path = None, module_name: str = None):
        # 在文件系统存在时可用 plugin_path；在 PyInstaller 等打包环境中使用 module_name
        self._plugin_path = plugin_path
        self._module_name = module_name or (plugin_path.stem if plugin_path else None)
        self._plugin_instance = None  # 延迟加载的插件实例
        self._module = None  # 缓存模块引用
        self._plugin_class = None  # 缓存插件类

    def _load_plugin(self):
        """加载或重新加载插件"""
        try:
            module_name = self._module_name or (self._plugin_path.stem if self._plugin_path else None)
            if not module_name:
                raise RuntimeError("未提供有效的插件模块名")
            # 在打包环境下依赖包父目录在 sys.path，保持包名导入
            full_module_name = f"algorithm_plugins.{module_name}"
            
            # 如果模块已存在于sys.modules中，先重新加载
            if full_module_name in sys.modules:
                print(f"重新加载插件模块: {full_module_name}")
                self._module = importlib.reload(sys.modules[full_module_name])
            else:
                print(f"首次加载插件模块: {full_module_name}")
                self._module = importlib.import_module(full_module_name)
            
            # 查找符合接口的类
            plugin_class = None
            for attr in dir(self._module):
                obj = getattr(self._module, attr)
                if isinstance(obj, type) and issubclass(obj, AlgorithmPlugin) and obj is not AlgorithmPlugin:
                    plugin_class = obj
                    break
            
            if plugin_class is None:
                raise RuntimeError(f"在模块 {module_name} 中未找到有效的插件类")
            
            self._plugin_class = plugin_class
            self._plugin_instance = plugin_class()
            print(f"插件 {module_name} 加载成功")
            
        except Exception as e:
            print(f"加载插件 {module_name} 失败: {e}")
            raise

    def reload(self):
        """重新加载插件"""
        print(f"开始重新加载插件: {self._plugin_path.stem}")
        self._plugin_instance = None
        self._plugin_class = None
        # 不清空 _module，让 _load_plugin 处理重载
        self._load_plugin()

    def __getattr__(self, name):
        if self._plugin_instance is None:
            self._load_plugin()
        return getattr(self._plugin_instance, name)