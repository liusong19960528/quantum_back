import os, sys
from PySide6.QtQuickControls2 import QQuickStyle
from PySide6.QtGui import QGuiApplication, QIcon
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtCore import QObject, Signal, Slot
from quantum_machineL.app import style_rx

# 优先使用软件渲染，避免 OpenGL 驱动崩溃
os.environ["QT_QUICK_BACKEND"] = "software"
os.environ["QSG_RHI_BACKEND"] = "software"
os.environ["LIBGL_ALWAYS_SOFTWARE"] = "1"

# 确保 Qt 资源已注册（有些打包场景下需要显式调用）
try:
    if hasattr(style_rx, "qInitResources"):
        style_rx.qInitResources()
except Exception:
    pass
from quantum_machineL.logicData.logic_process import BackendData


class QuantumMLPlugin(QObject):
    """量子机器学习界面插件类

    用作其他项目中的界面插件，提供简单的API来显示和控制界面
    """

    # 信号定义
    windowClosed = Signal()  # 窗口关闭信号
    windowShown = Signal()  # 窗口显示信号

    def __init__(self, parent=None):
        super().__init__(parent)
        self.app = None
        self.engine = None
        self.logic_data = None
        self.root_object = None
        self._is_initialized = False
        self._is_visible = False

    def initialize(self, app_name="QuantumML_Plugin"):
        """初始化插件

        Args:
            app_name (str): 应用程序名称

        Returns:
            bool: 初始化是否成功
        """
        if self._is_initialized:
            return True

        try:
            # 检查是否已存在QGuiApplication实例
            existing_app = QGuiApplication.instance()
            if existing_app is not None:
                self.app = existing_app
            else:
                # 如果没有现有应用程序，创建一个最小化的应用程序实例
                self.app = QGuiApplication([app_name])
                # 设置应用图标
                QGuiApplication.setWindowIcon(QIcon(":/image/icon-app@2x.png"))

            # 设置应用程序信息（用于QSettings）
            self.app.setOrganizationName("QuantumML")
            self.app.setOrganizationDomain("quantumml.org")
            self.app.setApplicationName(app_name)

            # 必须在创建QML引擎之前设置样式
            QQuickStyle.setStyle("Fusion")

            # 创建QML引擎
            self.engine = QQmlApplicationEngine()

            # 创建后端数据对象
            self.logic_data = BackendData()
            self.engine.rootContext().setContextProperty("backend", self.logic_data)

            # 加载QML文件（使用 qrc alias）
            self.engine.load("qrc:/UI/main.qml")

            # 获取根对象
            root_objects = self.engine.rootObjects()
            if root_objects:
                self.root_object = root_objects[0]
                # 连接窗口关闭信号
                if hasattr(self.root_object, "closing"):
                    self.root_object.closing.connect(self._on_window_closing)
                self._is_initialized = True
                return True
            else:
                print("错误：无法加载QML界面")
                return False

        except Exception as e:
            print(f"初始化插件时出错: {e}")
            return False

    def show(self):
        """显示界面

        Returns:
            bool: 是否成功显示
        """
        if not self._is_initialized:
            if not self.initialize():
                return False

        if self.root_object:
            try:
                self.root_object.show()
                self.root_object.raise_()
                self.root_object.requestActivate()
                self._is_visible = True
                self.windowShown.emit()
                return True
            except Exception as e:
                print(f"显示界面时出错: {e}")
                return False
        return False

    def hide(self):
        """隐藏界面

        Returns:
            bool: 是否成功隐藏
        """
        if self.root_object and self._is_visible:
            try:
                self.root_object.hide()
                self._is_visible = False
                return True
            except Exception as e:
                print(f"隐藏界面时出错: {e}")
                return False
        return False

    def close(self):
        """关闭界面

        Returns:
            bool: 是否成功关闭
        """
        if self.root_object:
            try:
                self.root_object.close()
                self._is_visible = False
                return True
            except Exception as e:
                print(f"关闭界面时出错: {e}")
                return False
        return False

    def is_visible(self):
        """检查界面是否可见

        Returns:
            bool: 界面是否可见
        """
        if self.root_object:
            try:
                return self.root_object.visible
            except:
                return self._is_visible
        return False

    def is_initialized(self):
        """检查插件是否已初始化

        Returns:
            bool: 是否已初始化
        """
        return self._is_initialized

    def get_backend_data(self):
        """获取后端数据对象

        Returns:
            BackendData: 后端数据对象
        """
        return self.logic_data

    def get_root_object(self):
        """获取QML根对象

        Returns:
            QObject: QML根对象
        """
        return self.root_object

    def set_language(self, language_code):
        """设置界面语言

        Args:
            language_code (str): 语言代码，"zh_CN" 为中文，"en_US" 为英文

        Returns:
            bool: 是否设置成功
        """
        if not self._is_initialized or not self.root_object:
            print("警告：界面未初始化，无法设置语言")
            return False

        try:
            # 调用QML中的setLanguageByCode方法
            self.root_object.setLanguageByCode(language_code)
            print(f"语言已设置为: {language_code}")
            return True
        except Exception as e:
            print(f"设置语言时出错: {e}")
            return False

    def get_language(self):
        """获取当前界面语言

        Returns:
            str: 当前语言代码，"zh_CN" 或 "en_US"，失败返回None
        """
        if not self._is_initialized or not self.root_object:
            return None

        try:
            # 调用QML中的getLanguageCode方法
            return self.root_object.getLanguageCode()
        except Exception as e:
            print(f"获取语言时出错: {e}")
            return None

    @Slot()
    def _on_window_closing(self):
        """窗口关闭事件处理"""
        self._is_visible = False
        self.windowClosed.emit()

    def cleanup(self):
        """清理资源"""
        if self.root_object:
            self.root_object = None
        if self.engine:
            self.engine = None
        self.logic_data = None
        self._is_initialized = False
        self._is_visible = False


# 全局插件实例（单例模式）
_plugin_instance = None


def get_plugin_instance():
    """获取插件单例实例

    Returns:
        QuantumMLPlugin: 插件实例
    """
    global _plugin_instance
    if _plugin_instance is None:
        _plugin_instance = QuantumMLPlugin()
    return _plugin_instance


def show_quantum_ml_ui(app_name="QuantumML_Plugin"):
    """显示量子机器学习界面（便捷函数）

    Args:
        app_name (str): 应用程序名称

    Returns:
        QuantumMLPlugin: 插件实例
    """
    plugin = get_plugin_instance()
    if not plugin.is_initialized():
        plugin.initialize(app_name)
    plugin.show()
    return plugin


def hide_quantum_ml_ui():
    """隐藏量子机器学习界面（便捷函数）

    Returns:
        bool: 是否成功隐藏
    """
    plugin = get_plugin_instance()
    return plugin.hide()


def close_quantum_ml_ui():
    """关闭量子机器学习界面（便捷函数）

    Returns:
        bool: 是否成功关闭
    """
    plugin = get_plugin_instance()
    return plugin.close()


def is_quantum_ml_ui_visible():
    """检查量子机器学习界面是否可见（便捷函数）

    Returns:
        bool: 界面是否可见
    """
    plugin = get_plugin_instance()
    return plugin.is_visible()


def set_language(language_code):
    """设置量子机器学习界面语言（便捷函数）

    Args:
        language_code (str): 语言代码，"zh_CN" 为中文，"en_US" 为英文

    Returns:
        bool: 是否设置成功
    """
    plugin = get_plugin_instance()
    return plugin.set_language(language_code)


def get_language():
    """获取量子机器学习界面当前语言（便捷函数）

    Returns:
        str: 当前语言代码，"zh_CN" 或 "en_US"
    """
    plugin = get_plugin_instance()
    return plugin.get_language()


# 向后兼容的类和函数
class Main(QuantumMLPlugin):
    """向后兼容的Main类"""

    def __init__(self):
        super().__init__()

    def initialize(self, argv=None):
        """向后兼容的初始化方法"""
        app_name = argv[0] if argv and len(argv) > 0 else "QuantumML"
        return super().initialize(app_name)

    def load_qml(self, qml_path="qrc:/../UI/main.qml"):
        """向后兼容的QML加载方法"""
        return self.is_initialized()

    def run(self):
        """向后兼容的运行方法"""
        if self.app and hasattr(self.app, "exec"):
            return self.app.exec()
        return -1

    def start(self, argv=None):
        """向后兼容的启动方法"""
        if self.initialize(argv):
            self.show()
            return 0
        return -1


def start_app(argv=None):
    """向后兼容的启动函数"""
    main = Main()
    return main.start(argv)


if __name__ == "__main__":
    # 直接运行时的行为
    plugin = show_quantum_ml_ui("QuantumML_Standalone")

    # 如果有QGuiApplication实例，运行事件循环
    app = QGuiApplication.instance()
    if app:
        sys.exit(app.exec())
    else:
        print("警告：没有找到QGuiApplication实例")
