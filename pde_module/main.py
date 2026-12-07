import sys
import os
import atexit
import multiprocessing

from PySide6.QtWidgets import QApplication, QSplashScreen
from PySide6.QtGui import QPainter, QPainterPath, QColor, QPixmap, QFont
from PySide6.QtCore import Qt, QRectF


def get_resource_path(relative_path):
    """获取打包后的资源绝对路径"""
    if hasattr(sys, "_MEIPASS"):
        base_path = sys._MEIPASS  # 临时解压目录
    else:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class RoundedSplashScreen(QSplashScreen):
    def __init__(self, pixmap, radius=20):
        super().__init__()
        self.background_pixmap = pixmap
        self.corner_radius = radius
        self.setAttribute(Qt.WA_TranslucentBackground)
        if sys.platform == "linux":
            self.setWindowFlags(
                Qt.WindowStaysOnTopHint | Qt.SplashScreen | Qt.BypassWindowManagerHint
            )
        else:
            self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint)
        self.setFixedSize(640, 400)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        painter.setBrush(QColor(Qt.transparent))
        painter.setPen(Qt.NoPen)
        path = QPainterPath()
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        path.addRoundedRect(rect, self.corner_radius, self.corner_radius)
        painter.setClipPath(path)
        painter.drawPixmap(self.rect(), self.background_pixmap)

        font = QFont("微软雅黑", 12)
        painter.setFont(font)
        text = self.tr("Loading, please wait...")
        margin = 15
        text_rect = self.rect().adjusted(46, 0, margin, -60)

        painter.setPen(QColor(255, 255, 255))
        painter.drawText(text_rect, Qt.AlignLeft | Qt.AlignBottom, text)
        return super().paintEvent(event)

    def center_on_screen(self):
        screen = QApplication.primaryScreen().availableGeometry()
        window_geo = self.frameGeometry()
        window_geo.moveCenter(screen.center())
        self.move(window_geo.topLeft())

    def showEvent(self, event):
        super().showEvent(event)
        self.center_on_screen()


if __name__ == "__main__":

    multiprocessing.freeze_support()
    try:
        multiprocessing.set_start_method("spawn")
    except RuntimeError:
        pass

    # 当作为 Python 解释器使用时（quantumAi 模式）
    if "quantumAi" in sys.argv:
        print("main.py quantumAi mode - acting as Python interpreter")

        # 找到 quantumAi 参数的位置
        quantum_ai_index = sys.argv.index("quantumAi")

        # 提取实际的 Python 脚本路径和参数
        # 格式: main.exe quantumAi -u script.py [script_args...]
        script_args = sys.argv[quantum_ai_index + 1 :]

        # 过滤掉 Python 解释器的参数（如 -u）
        script_path = None
        filtered_args = []
        skip_next = False

        for i, arg in enumerate(script_args):
            if skip_next:
                skip_next = False
                continue

            if arg.startswith("-"):
                # 跳过 Python 解释器的标志参数
                if arg in ["-u", "-B", "-O", "-OO", "-s", "-S", "-v", "-W"]:
                    continue
                elif arg in ["-c", "-m"]:
                    # 这些参数后面会跟一个值，也需要跳过
                    skip_next = True
                    continue
            else:
                # 第一个非参数项应该是脚本路径
                if script_path is None:
                    script_path = arg
                else:
                    filtered_args.append(arg)

        if script_path and os.path.exists(script_path):
            # 修改 sys.argv，使脚本看到正确的参数
            sys.argv = [script_path] + filtered_args

            # 修改工作目录为脚本所在目录
            script_dir = os.path.dirname(os.path.abspath(script_path))
            original_dir = os.getcwd()
            os.chdir(script_dir)

            # 将脚本目录添加到 Python 路径
            if script_dir not in sys.path:
                sys.path.insert(0, script_dir)

            # 设置环境变量，防止 PyTorch 和数值计算库的多线程冲突
            os.environ["OMP_NUM_THREADS"] = "1"
            os.environ["MKL_NUM_THREADS"] = "1"
            os.environ["OPENBLAS_NUM_THREADS"] = "1"
            os.environ["NUMEXPR_NUM_THREADS"] = "1"
            os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
            os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
            os.environ["MKL_THREADING_LAYER"] = "sequential"

            # 设置 matplotlib 使用非交互式后端，避免GUI初始化卡住
            os.environ["MPLBACKEND"] = "Agg"

            print(f"Executing script: {script_path}")
            print(f"Working directory: {script_dir}")
            print(f"Script arguments: {filtered_args}")

            try:
                # 使用 runpy 模块执行脚本（推荐方式）
                import runpy

                runpy.run_path(script_path, run_name="__main__")
            except Exception as e:
                print(f"Error executing script: {e}", file=sys.stderr)
                import traceback

                traceback.print_exc()
                sys.exit(1)

            # 脚本执行完成，正常退出
            sys.exit(0)
        else:
            print(
                f"Error: Script not found or not specified: {script_path}",
                file=sys.stderr,
            )
            print(
                f"Usage: {sys.argv[0]} quantumAi [-u] <script.py> [script_args...]",
                file=sys.stderr,
            )
            sys.exit(1)
    else:
        app = QApplication(sys.argv)
        # 必须在加载任何 QML 之前设置样式
        from PySide6.QtQuickControls2 import QQuickStyle

        QQuickStyle.setStyle("Fusion")

        pixmap = QPixmap(get_resource_path("init/loadingWidget.png"))

        splash = RoundedSplashScreen(pixmap, radius=20)
        splash.show()

        QApplication.processEvents()

        from OperateWidget import OperateWidget
        from PySide6.QtGui import QIcon
        import resources_rx
        from quantum_machineL.logicData.data_process import g_instance

        w = OperateWidget()
        atexit.register(OperateWidget.cleanPluginInfo)
        # 确保程序退出时停止后台运行的脚本
        app.aboutToQuit.connect(g_instance.stop_current_run)
        screen = QApplication.primaryScreen()
        available_geometry = screen.availableGeometry()
        screen_geometry = screen.geometry()

        is_small_resolution = (
            screen_geometry.width() < 1920 or screen_geometry.height() < 1080
        )

        w.setWindowIcon(QIcon(":/qml/image/logo_temprary.png"))

        if is_small_resolution:
            w.resize(available_geometry.width(), available_geometry.height())
            w.show()
            w.showMaximized()
            # 同步窗口状态到QML，确保isWindMax与实际状态一致
            QApplication.processEvents()  # 确保窗口状态更新完成
            w.syncWindowStateToQml()
        else:
            resize_width = (
                int(available_geometry.width() * 0.8)
                if int(available_geometry.width() * 0.8) < 1920
                else 1920
            )
            resize_height = (
                int(available_geometry.height() * 0.85)
                if int(available_geometry.height() * 0.85) < 1080
                else 1080
            )
            w.resize(resize_width, resize_height)
            w.show()

        splash.finish(w)

        from updater_manager import init_updater_on_startup

        updater_manager = init_updater_on_startup()
        sys.exit(app.exec())
