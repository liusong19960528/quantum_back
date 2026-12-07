/*
模板网络画布组件 - 包含公式区域和画布
*/
import QtQuick
import QtQuick.Controls
import QtQuick.Window

Item {
    id: templateCanvas

    // 引用左侧参数栏
    property var leftParam: null

    // 画布内容区域
    Rectangle {
        id: templateContent
        anchors.fill: parent
        color: Qt.rgba(0, 0, 0, 0.6)

        // 公式区域 - 位于上方
        Rectangle {
            id: formulaArea
            anchors {
                top: parent.top
                topMargin: 12
                left: parent.left
                right: parent.right
                leftMargin: 20
                rightMargin: 20
            }
            height: 170
            color: Qt.rgba(255, 255, 255, 0.05)
            radius: 8

            // 公式图片显示
            Image {
                id: formulaImage
                anchors.fill: parent
                anchors.margins: 12
                fillMode: Image.PreserveAspectFit
                smooth: true
                cache: false

                Text {
                    id: formulaPlaceholder
                    text: ""
                    color: "#FFFFFF"
                    font {
                        family: "微软雅黑"
                        pixelSize: 16
                    }
                    anchors.centerIn: parent
                    opacity: 0.5
                    visible: formulaImage.status !== Image.Ready || formulaImage.source === ""
                }

                // 双击打开公式图片
                MouseArea {
                    anchors.fill: parent
                    acceptedButtons: Qt.LeftButton
                    cursorShape: formulaImage.source !== "" && !formulaImage.source.toString().startsWith("qrc:/") ? Qt.PointingHandCursor : Qt.ArrowCursor

                    onDoubleClicked: {
                        // 只对本地文件生效，不对资源文件（qrc）生效
                        var sourceStr = formulaImage.source.toString();
                        if (sourceStr !== "" && !sourceStr.startsWith("qrc:/")) {
                            openImageFile(formulaImage.source);
                        }
                    }
                }
            }
        }

        // 区域划分 - SplitView包含画布和控制台
        SplitView {
            id: templateSplitView
            orientation: Qt.Vertical
            anchors {
                top: formulaArea.bottom
                topMargin: 12
                left: parent.left
                right: parent.right
                bottom: parent.bottom
            }

            // 中间画布
            Rectangle {
                id: canvasArea
                color: Qt.rgba(0, 0, 0, 0.05)
                implicitHeight: parent.height * 0.5
                SplitView.maximumHeight: parent.height * 0.618
                SplitView.minimumHeight: parent.height * 0.382
                SplitView.fillWidth: true

                // 图片显示区域，支持水平滚动
                ScrollView {
                    id: imageScrollView
                    anchors.fill: parent
                    anchors.margins: 10
                    contentWidth: circuitImage.paintedWidth
                    contentHeight: imageScrollView.height

                    // 只启用水平滚动条
                    ScrollBar.horizontal.policy: ScrollBar.AsNeeded
                    ScrollBar.vertical.policy: ScrollBar.AlwaysOff

                    // 电路图片显示
                    Image {
                        id: circuitImage
                        source: ""
                        fillMode: Image.PreserveAspectFit
                        smooth: true
                        cache: true
                        mipmap: true

                        // 设置图片高度适应容器，宽度按比例调整
                        height: Math.round(imageScrollView.height)
                        width: Math.round(circuitImage.implicitWidth > 0 ? (circuitImage.implicitHeight > 0 ? (height * circuitImage.implicitWidth / circuitImage.implicitHeight) : circuitImage.implicitWidth) : 0)

                        // 请求以物理像素为单位的源尺寸，减少缩放模糊
                        sourceSize: Qt.size(Math.max(1, Math.round(width * Screen.devicePixelRatio)), Math.max(1, Math.round(height * Screen.devicePixelRatio)))

                        // 当图片加载失败或没有图片时显示的占位文本
                        Text {
                            id: placeholderText
                            text: ""
                            color: "#FFFFFF"
                            font {
                                family: "微软雅黑"
                                pixelSize: 18
                            }
                            anchors.centerIn: parent
                            opacity: 0.4
                            horizontalAlignment: Text.AlignHCenter
                            visible: circuitImage.status !== Image.Ready || circuitImage.source === ""
                        }

                        onStatusChanged: {
                            if (status === Image.Error) {
                            } else if (status === Image.Ready) {
                            }
                        }

                        // 双击打开图片文件
                        MouseArea {
                            anchors.fill: parent
                            acceptedButtons: Qt.LeftButton
                            cursorShape: circuitImage.source !== "" ? Qt.PointingHandCursor : Qt.ArrowCursor

                            onDoubleClicked: {
                                if (circuitImage.source !== "") {
                                    openImageFile(circuitImage.source);
                                }
                            }
                        }
                    }
                }
            }

            // 下方控制台（使用与自定义模块一致的高度比例）
            ConsolePanel {
                id: consolePanel
                implicitHeight: parent.height * 0.382
                SplitView.maximumHeight: parent.height * 0.618
                SplitView.minimumHeight: parent.height * 0.382
                SplitView.fillWidth: true
                isTemplate: true
            }

            // 分割线
            handle: Rectangle {
                implicitHeight: 6
                color: "transparent"
                Rectangle {
                    id: visualHandle
                    height: 1
                    width: parent.width
                    color: Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.1)
                    anchors.centerIn: parent
                    Behavior on height {
                        NumberAnimation {
                            duration: 150
                        }
                    }
                }
                HoverHandler {
                    acceptedDevices: PointerDevice.Mouse
                    cursorShape: Qt.SizeVerCursor
                    onHoveredChanged: {
                        if (hovered) {
                            visualHandle.color = Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.2);
                            visualHandle.height = 8;
                        } else {
                            visualHandle.color = Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.1);
                            visualHandle.height = 1;
                        }
                    }
                }
            }
        }
    }

    // 公开方法：清空控制台
    function clearConsole() {
        if (consolePanel) {
            consolePanel.clearConsole();
        }
    }

    // 公开方法：更新电路图片
    function updateCircuitImage(imagePath) {
        if (circuitImage) {
            // 强制刷新图片
            circuitImage.source = "";
            circuitImage.source = "file:///" + imagePath;
        }
    }

    // 公开方法：更新公式图片（使用资源路径或文件路径）
    function updateFormulaImage(imagePath) {
        if (formulaImage) {
            formulaImage.source = "";
            formulaImage.source = imagePath; // 支持 qrc:/ 或 file:/// 路径
        }
    }

    // 公开方法：清空公式图片
    function clearFormulaImage() {
        if (formulaImage) {
            formulaImage.source = "";
        }
    }

    // 公开方法：清空电路图片
    function clearCircuitImage() {
        if (circuitImage) {
            circuitImage.source = "";
        }
    }

    // 打开图片文件（跨平台支持 Windows/Linux/macOS）
    function openImageFile(imageUrl) {
        if (!imageUrl || imageUrl === "") {
            return;
        }

        // 将 QML URL 转换为本地文件路径
        var filePath = imageUrl.toString();

        // 先解码 URL 编码（将 %5C 等转换回原字符）
        filePath = decodeURIComponent(filePath);

        // 检测操作系统
        var isWindows = Qt.platform.os === "windows";
        var isMac = Qt.platform.os === "osx" || Qt.platform.os === "macos";
        var isLinux = Qt.platform.os === "linux";

        // 处理 file:/// 协议
        if (filePath.startsWith("file:///")) {
            if (isWindows) {
                // Windows: file:///C:/path -> C:/path
                filePath = filePath.substring(8);
            } else {
                // Linux/macOS: file:///path -> /path
                filePath = filePath.substring(7);
            }
        } else if (filePath.startsWith("file://")) {
            filePath = filePath.substring(7);
        }

        // Windows 特殊处理：将正斜杠转换为反斜杠
        if (isWindows) {
            filePath = filePath.replace(/\//g, "\\");
        }
        // Linux/macOS 保持正斜杠，不需要额外处理


        // 调用后端打开文件
        if (typeof backend !== 'undefined' && backend) {
            try {
                backend.open_file_with_default_app(filePath);
            } catch (error) {
                console.error("打开图片文件失败:", error);
            }
        } else {
            console.error("后端接口不可用");
        }
    }
}
