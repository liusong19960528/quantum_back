import sys
from PySide6.QtWidgets import QApplication, QSplashScreen
from PySide6.QtGui import QImage, QPixmap, QPainter, QFont, QColor, QPainterPath
from PySide6.QtCore import QSize, Qt, QPoint

def create_smooth_rounded_pixmap(image_path: str, target_size: QSize, radius: int) -> QPixmap:
    """
    加载图片，缩放并居中，然后应用高质量的平滑圆角，并添加文字。
    这是解决所有问题的最终版本。

    :param image_path: 图片文件的路径。
    :param target_size: 最终期望的图片尺寸。
    :param radius: 圆角的半径。
    :return: 边缘平滑、带圆角和文字的 QPixmap 对象。
    """
    try:
        # 1. 准备“源素材”：创建一个包含居中图片和文字的【矩形】Pixmap
        source_pixmap = QPixmap(target_size)
        source_pixmap.fill(Qt.transparent) # 背景透明

        # 加载并缩放原始图片
        source_image = QImage(image_path)
        if source_image.isNull():
            print(f"错误: 无法加载图片文件: {image_path}")
            return QPixmap()
        scaled_image = source_image.scaled(target_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)

        # 计算居中坐标
        x = (target_size.width() - scaled_image.width()) / 2
        y = (target_size.height() - scaled_image.height()) / 2
        
        # 在“源素材”上进行所有内容的绘制（图片和文字）
        painter = QPainter(source_pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 绘制居中的图片
        painter.drawImage(QPoint(x, y), scaled_image)
        
        # 绘制文字
        font = QFont("微软雅黑", 14, QFont.Bold)
        painter.setFont(font)
        text = "程序正在加载，请稍后..."
        margin = 15
        text_rect = source_pixmap.rect().adjusted(margin, 0, -margin, -margin)
        
        # 用白色绘制文字，黑色阴影
        # painter.setPen(QColor(0, 0, 0, 100)) # 阴影
        # painter.drawText(text_rect.translated(1, 1), Qt.AlignRight | Qt.AlignBottom, text)
        painter.setPen(QColor(255, 255, 255)) # 主文字
        painter.drawText(text_rect, Qt.AlignRight | Qt.AlignBottom, text)
        
        painter.end()

        # 2. 准备“最终画布”：创建一个背景透明的、用于输出的最终图像
        final_image = QPixmap(target_size)
        final_image.fill(Qt.transparent)

        # 3. 使用 QPainterPath 实现高质量圆角裁剪
        final_painter = QPainter(final_image)
        final_painter.setRenderHint(QPainter.Antialiasing)

        # 定义一个平滑的圆角矩形路径
        path = QPainterPath()
        path.addRoundedRect(final_image.rect(), radius, radius)

        # 将该路径设置为剪切区域
        final_painter.setClipPath(path)

        # 将我们准备好的“源素材”绘制到“最终画布”上
        # 由于设置了剪切路径，只有圆角矩形内的部分会被绘制，且边缘平滑
        final_painter.drawPixmap(0, 0, source_pixmap)
        final_painter.end()

        return final_image

    except Exception as e:
        print(f"处理图片时发生错误: {e}")
        return QPixmap()
    
if __name__ == "__main__":
    app = QApplication(sys.argv)
    splash_pixmap = create_smooth_rounded_pixmap("init/loadingMainWindow.png",QSize(600,400), 20) 

    if splash_pixmap.isNull():
        print("警告: 加载图片失败，将使用纯色背景作为后备方案。")
        splash_pixmap = QPixmap(450, 300)
        splash_pixmap.fill(QColor("#2c3e50"))
        painter = QPainter(splash_pixmap)
        font = QFont()
        font.setPointSize(12)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor("#ecf0f1"))
        painter.drawText(splash_pixmap.rect(), Qt.AlignCenter, "程序正在加载，请稍后...")
        painter.end()

    splash = QSplashScreen(splash_pixmap)
    splash.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint)
    splash.setEnabled(False) 
    splash.show()
    app.processEvents()

    from OperateWidget import OperateWidget
    from PySide6.QtGui import QIcon
    import resources_rx 

    w = OperateWidget()
    screen = QApplication.primaryScreen()
    available_geometry = screen.availableGeometry()
    w.resize(
        int(available_geometry.width() * 0.8) if int(available_geometry.width() * 0.8) < 1920 else 1920,
        int(available_geometry.height() * 0.85)
    )
    w.setWindowIcon(QIcon(":/qml/image/logo.png"))
    w.show()
    splash.finish(w)

    sys.exit(app.exec())