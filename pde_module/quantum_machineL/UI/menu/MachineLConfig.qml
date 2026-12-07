import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtCore
import "../common"

Item {
    anchors.fill: parent
    property bool isDefaultEnv: true
    property bool isWorning: false
    // 当前解析后的解释器绝对路径（用于展示）
    property string resolvedPythonPath: ""
    // 当前选中的配置项索引
    property int selectedConfigIndex: 0

    ListModel {
        id: configItemModel
        ListElement {
            itemName: "Python 解释器"
            itemIndex: "python_environment"
            using: true
        }
        ListElement {
            itemName: "语言切换"
            itemIndex: "language_switch"
            using: false
        }
    }

    // 监听语言变化，更新配置项名称
    Connections {
        target: LanguageManager
        function onLanguageChanged() {
            updateConfigItemNames();
        }
    }

    // 更新配置项名称
    function updateConfigItemNames() {
        configItemModel.setProperty(0, "itemName", LanguageManager.pythonInterpreter);
        configItemModel.setProperty(1, "itemName", LanguageManager.languageSwitch);
    }

    FileDialog {
        id: pythonPathFile
        title: "请选择python解释器"
        currentFolder: StandardPaths.standardLocations(StandardPaths.HomeLocation)[0]
        nameFilters: ["Python Executables (python python* python3 python3.* *.exe)", "All Files (*)"]
        fileMode: FileDialog.ExistingFile
        onAccepted: {
            isWorning = false;
            // 使用标准方法将 file:// URL 转换为本地路径
            var localPath = "";
            if (pythonPathFile.selectedFile) {
                var fileUrl = pythonPathFile.selectedFile.toString();

                // 移除 file:// 前缀并处理 URL 编码
                if (fileUrl.startsWith("file:///")) {
                    // file:///G:/path (Windows) 或 file:///home/user (Unix)
                    // 跳过 "file:///" 共8个字符
                    localPath = decodeURIComponent(fileUrl.substring(8));

                    // Unix 路径不是盘符开头，需要补上前导 /
                    if (!localPath.match(/^[A-Za-z]:/)) {
                        localPath = "/" + localPath;
                    }
                } else if (fileUrl.startsWith("file://")) {
                    // 处理 file:// (2个斜杠) 的情况
                    localPath = decodeURIComponent(fileUrl.substring(7));
                } else {
                    localPath = fileUrl;
                }

                // Windows: 统一扩展名为小写 .exe；Unix-like: 保持原样
                if (localPath.match(/\.exe$/i)) {
                    localPath = localPath.replace(/\.exe$/i, ".exe");
                }

            }
            pythonPathValueInput.text = localPath;
        }
    }
    // 标题
    Rectangle {
        id: titleArea
        width: parent.width
        height: 56
        color: Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.05)
        topLeftRadius: 12
        topRightRadius: 12
        Image {
            width: 24
            height: 24
            anchors.verticalCenter: parent.verticalCenter
            anchors.right: parent.right
            anchors.rightMargin: 24
            source: "qrc:/image/close.png"
            MouseArea {
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                onClicked: {
                    closeCurDialog();
                }
            }
        }
        Text {
            id: titelText
            font.pixelSize: 16
            font.bold: true
            color: "#FFF"
            font.family: "微软雅黑"
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottom: parent.bottom
            anchors.bottomMargin: 16
            text: LanguageManager.settingsText
            horizontalAlignment: Text.AlignHCenter
        }
    }
    ListView {
        id: leftItemView
        anchors.left: parent.left
        anchors.leftMargin: 4
        anchors.right: horSplitLine.left
        anchors.rightMargin: 10
        anchors.top: titleArea.bottom
        anchors.topMargin: 18
        anchors.bottom: bottomSplitLine.top
        anchors.bottomMargin: 4
        clip: true
        model: configItemModel
        spacing: 8
        delegate: Rectangle {
            required property int index
            required property var model
            width: leftItemView.width
            height: 36
            radius: 6
            color: (selectedConfigIndex === index) || perConfigItemMouse.containsMouse ? Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.1) : "transparent"
            Text {
                font.pixelSize: 14
                font.family: LanguageManager.fontFamily
                anchors.centerIn: parent
                text: model.itemName
                color: "#FFF"
            }
            MouseArea {
                id: perConfigItemMouse
                anchors.fill: parent
                hoverEnabled: true
                onClicked: {
                    selectedConfigIndex = index;
                    for (var i = 0; i < configItemModel.count; i++) {
                        configItemModel.setProperty(i, "using", i === index);
                    }
                }
            }
        }
    }
    // 水平分割线
    Rectangle {
        id: horSplitLine
        width: 1
        anchors.top: titleArea.bottom
        anchors.bottom: bottomSplitLine.top
        anchors.left: parent.left
        anchors.leftMargin: 210
        color: Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.1)
    }
    Item {
        id: configInfoItem
        anchors.left: horSplitLine.right
        anchors.right: parent.right
        anchors.bottom: bottomSplitLine.top
        anchors.top: titleArea.bottom

        // Python解释器配置
        Item {
            id: pythonEnvConfig
            anchors.fill: parent
            visible: selectedConfigIndex === 0

            Rectangle {
                width: 2
                height: 16
                anchors.left: parent.left
                anchors.top: parent.top
                color: "#0057FF"
                anchors.topMargin: 28
                anchors.leftMargin: 24
            }
            Text {
                id: pythonItemTitle
                font.family: LanguageManager.fontFamily
                font.pixelSize: 14
                font.bold: true
                color: "#FFF"
                anchors.top: parent.top
                anchors.topMargin: 26
                anchors.left: parent.left
                anchors.leftMargin: 10 + 24
                text: LanguageManager.pythonInterpreter
            }
            Column {
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.top: pythonItemTitle.bottom
                anchors.bottom: parent.bottom
                spacing: 10
                topPadding: 10
                Item {
                    width: parent.width * 0.9
                    height: 30
                    Image {
                        width: 14
                        height: 14
                        source: isDefaultEnv ? "qrc:/image/selected.png" : "qrc:/image/unSelected.png"
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.left: parent.left
                        anchors.leftMargin: 24
                    }
                    Text {
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.left: parent.left
                        anchors.leftMargin: 24 + 14 + 10
                        text: LanguageManager.builtInPythonEnv
                        font.family: LanguageManager.fontFamily
                        font.pixelSize: 14
                        color: "#FFF"
                    }
                    MouseArea {
                        anchors.fill: parent
                        onClicked: {
                            if (isDefaultEnv)
                                return;
                            isDefaultEnv = !isDefaultEnv;
                        }
                    }
                }
                Item {
                    width: parent.width * 0.9
                    height: 30
                    Image {
                        width: 14
                        height: 14
                        source: !isDefaultEnv ? "qrc:/image/selected.png" : "qrc:/image/unSelected.png"
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.left: parent.left
                        anchors.leftMargin: 24
                    }
                    Text {
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.left: parent.left
                        anchors.leftMargin: 24 + 14 + 10
                        text: LanguageManager.useFollowingInterpreter
                        font.family: LanguageManager.fontFamily
                        font.pixelSize: 14
                        color: "#FFF"
                    }
                    MouseArea {
                        anchors.fill: parent
                        onClicked: {
                            if (!isDefaultEnv)
                                return;
                            isDefaultEnv = !isDefaultEnv;
                        }
                    }
                    Rectangle {
                        id: pythonPathRect
                        anchors.top: parent.bottom
                        anchors.topMargin: 8
                        anchors.left: parent.left
                        anchors.leftMargin: 24 + 14 + 10
                        anchors.right: parent.right
                        width: parent.width
                        height: 38
                        radius: 6
                        color: Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.07)

                        MouseArea {
                            anchors.fill: parent
                            cursorShape: Qt.IBeamCursor
                            onPressed: {
                                pythonPathValueInput.forceActiveFocus();
                                mouse.accepted = false;
                            }
                        }

                        TextField {
                            id: pythonPathValueInput
                            anchors.fill: parent
                            anchors.leftMargin: 10
                            anchors.rightMargin: 34
                            placeholderText: LanguageManager.pleaseInput
                            placeholderTextColor: Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.25)
                            font.family: LanguageManager.fontFamily
                            font.pixelSize: 14
                            color: "#FFF"
                            background: Rectangle {
                                color: "transparent"
                            }
                            onTextEdited: {
                                isWorning = false;
                            }
                        }
                        Rectangle {
                            width: 24
                            height: 24
                            anchors.verticalCenter: parent.verticalCenter
                            anchors.right: parent.right
                            anchors.rightMargin: 10
                            radius: 4
                            color: openFileMouse.containsMouse ? Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.1) : "transparent"
                            Image {
                                width: 24
                                height: 24
                                source: "qrc:/image/openFile.png"
                            }
                            MouseArea {
                                id: openFileMouse
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                                onClicked: {
                                    pythonPathFile.open();
                                }
                            }
                        }

                        border.color: if (!isWorning) {
                            return pythonPathValueInput.activeFocus ? "#0057FF" : "transparent";
                        } else {
                            return "#FF4D4F";
                        }
                    }
                    Text {
                        visible: isWorning
                        anchors.top: pythonPathRect.bottom
                        anchors.topMargin: 1
                        anchors.left: pythonPathRect.left
                        color: "#FF4D4F"
                        font.family: LanguageManager.fontFamily
                        font.pixelSize: 12
                        text: LanguageManager.cannotRecognizeInterpreter
                    }
                }
            }
        }

        // 语言切换配置
        Item {
            id: languageConfig
            anchors.fill: parent
            visible: selectedConfigIndex === 1

            Rectangle {
                width: 2
                height: 16
                anchors.left: parent.left
                anchors.top: parent.top
                color: "#0057FF"
                anchors.topMargin: 28
                anchors.leftMargin: 24
            }
            Text {
                id: languageItemTitle
                font.family: LanguageManager.fontFamily
                font.pixelSize: 14
                font.bold: true
                color: "#FFF"
                anchors.top: parent.top
                anchors.topMargin: 26
                anchors.left: parent.left
                anchors.leftMargin: 10 + 24
                text: LanguageManager.languageSwitch
            }
            Column {
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.top: languageItemTitle.bottom
                anchors.bottom: parent.bottom
                spacing: 10
                topPadding: 10

                Item {
                    width: parent.width * 0.9
                    height: 30
                    Image {
                        width: 14
                        height: 14
                        source: LanguageManager.currentLanguage === 0 ? "qrc:/image/selected.png" : "qrc:/image/unSelected.png"
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.left: parent.left
                        anchors.leftMargin: 24
                    }
                    Text {
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.left: parent.left
                        anchors.leftMargin: 24 + 14 + 10
                        text: "中文"
                        font.family: LanguageManager.fontFamily
                        font.pixelSize: 14
                        color: "#FFF"
                    }
                    MouseArea {
                        anchors.fill: parent
                        onClicked: {
                            if (LanguageManager.currentLanguage === 0)
                                return;
                            LanguageManager.setLanguage(0);
                        }
                    }
                }

                Item {
                    width: parent.width * 0.9
                    height: 30
                    Image {
                        width: 14
                        height: 14
                        source: LanguageManager.currentLanguage === 1 ? "qrc:/image/selected.png" : "qrc:/image/unSelected.png"
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.left: parent.left
                        anchors.leftMargin: 24
                    }
                    Text {
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.left: parent.left
                        anchors.leftMargin: 24 + 14 + 10
                        text: "English"
                        font.family: LanguageManager.fontFamily
                        font.pixelSize: 14
                        color: "#FFF"
                    }
                    MouseArea {
                        anchors.fill: parent
                        onClicked: {
                            if (LanguageManager.currentLanguage === 1)
                                return;
                            LanguageManager.setLanguage(1);
                        }
                    }
                }

                Item {
                    width: parent.width * 0.9
                    height: 30
                    Image {
                        width: 14
                        height: 14
                        source: LanguageManager.currentLanguage === 2 ? "qrc:/image/selected.png" : "qrc:/image/unSelected.png"
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.left: parent.left
                        anchors.leftMargin: 24
                    }
                    Text {
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.left: parent.left
                        anchors.leftMargin: 24 + 14 + 10
                        text: "Français"
                        font.family: LanguageManager.fontFamily
                        font.pixelSize: 14
                        color: "#FFF"
                    }
                    MouseArea {
                        anchors.fill: parent
                        onClicked: {
                            if (LanguageManager.currentLanguage === 2)
                                return;
                            LanguageManager.setLanguage(2);
                        }
                    }
                }
            }
        }
    }
    // 操作按钮分割线
    Rectangle {
        id: bottomSplitLine
        width: parent.width
        height: 1
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 80
        color: Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.1)
    }
    Row {
        width: parent.width
        anchors.top: bottomSplitLine.bottom
        anchors.bottom: parent.bottom
        rightPadding: 24
        layoutDirection: Qt.RightToLeft
        spacing: 16
        Rectangle {
            width: 65
            height: 32
            color: "#0057FF"
            anchors.verticalCenter: parent.verticalCenter
            radius: 6
            Text {
                font.pixelSize: 14
                font.family: LanguageManager.fontFamily
                anchors.centerIn: parent
                text: LanguageManager.confirm
                color: "#FFF"
            }
            MouseArea {
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                onClicked: {
                    // 验证路径是否包含 python（支持 python, python3, python3.11 等）
                    var pathText = pythonPathValueInput.text.toLowerCase();
                    if (!isDefaultEnv && pathText.indexOf("python") === -1) {
                        isWorning = true;
                        return;
                    }
                    // Windows: 统一扩展名为小写 .exe；Unix-like: 保持原样
                    var finalPath = pythonPathValueInput.text ? pythonPathValueInput.text.replace(/\.exe$/i, ".exe") : "";
                    backend.set_python_env_info(isDefaultEnv, isDefaultEnv ? "" : finalPath);
                    closeCurDialog();
                }
            }
        }
        Rectangle {
            width: 65
            height: 32
            color: "transparent"
            anchors.verticalCenter: parent.verticalCenter
            radius: 6
            Text {
                font.pixelSize: 14
                font.family: LanguageManager.fontFamily
                anchors.centerIn: parent
                color: "#FFF"
                text: LanguageManager.cancel
            }
            border.color: Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.36)
            MouseArea {
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                onClicked: {
                    closeCurDialog();
                }
            }
        }
    }

    // 初始化：打开设置时，查询后端并正确显示当前解释器路径
    Component.onCompleted: {
        // 初始化配置项名称（语言支持）
        updateConfigItemNames();

        try {
            if (typeof backend !== 'undefined' && typeof backend.get_python_env_info === 'function') {
                var info = backend.get_python_env_info();
                // info: { isDefaultEnv: bool, path: str }
                // 自动选中当前实际正在使用的解释器来源
                // 若后端标记为默认环境，选中"内置"；否则选中"使用以下解释器"
                isDefaultEnv = info && info.isDefaultEnv === true;
                resolvedPythonPath = info && info.path ? info.path : "";
                // 默认环境：路径仍显示（需求1）
                // 自定义环境：保持输入框中始终为绝对路径（需求2/3）
                // Windows: 统一 .exe 为小写；Unix-like: 保持原样
                var displayPath = resolvedPythonPath;
                if (displayPath && displayPath.match(/\.exe$/i)) {
                    displayPath = displayPath.replace(/\.exe$/i, ".exe");
                }
                pythonPathValueInput.text = displayPath || "";
            }
        } catch (e) {
        }
    }
}
