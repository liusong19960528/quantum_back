import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "menu"
import "component"
import "common"

ApplicationWindow {
    id: appWnd
    visible: true
    width: Math.min(Screen.desktopAvailableWidth * 0.8, 1920)
    height: Math.min(Screen.desktopAvailableHeight * 0.8, 1080)
    minimumWidth: Math.min(Screen.desktopAvailableWidth * 0.7, 1920 * 0.7)
    minimumHeight: Math.min(Screen.desktopAvailableHeight * 0.7, 1080 * 0.7)
    title: LanguageManager.appTitle

    // 监听语言变化，更新标题
    Connections {
        target: LanguageManager
        function onLanguageChanged() {
            appWnd.title = LanguageManager.appTitle;
        }
    }

    property real scaleRatio: 1.0
    property real scaleW: 1.0
    property real scaleH: 1.0

    //背景
    Image {
        anchors.fill: parent
        source: "qrc:/image/background.png"
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: 0
        // 标题栏
        Header {
            id: headerItem
            Layout.fillWidth: true
            Layout.preferredHeight: 56
            midOperte: midOperte
        }
        Rectangle {
            id: topSplitLine
            Layout.fillWidth: true
            Layout.preferredHeight: 1
            color: "#FFF"
            opacity: 0.1
        }
        // 主页
        Item {
            Layout.fillWidth: true
            Layout.preferredHeight: appWnd.height - headerItem.height - 1
            SplitView {
                id: contentSplitr
                orientation: Qt.Horizontal
                anchors.fill: parent
                LeftParam {
                    id: leftParam
                    // Mac需要更大的默认宽度，Windows保持原始比例
                    implicitWidth: Qt.platform.os === "osx" ? Math.max(appWnd.width * 0.2, 180) : appWnd.width * 0.15
                    SplitView.maximumWidth: Qt.platform.os === "osx" ? appWnd.width * 0.35 : appWnd.width * 0.3
                    SplitView.minimumWidth: Qt.platform.os === "osx" ? Math.max(appWnd.width * 0.15, 160) : appWnd.width * 0.1
                }
                MidOperte {
                    id: midOperte
                    SplitView.minimumWidth: 400
                    SplitView.fillWidth: true
                    leftParam: leftParam  // 传递leftParam引用
                    rightPyCode: rightPyCode // 传递右侧代码区引用
                }
                RightPyCode {
                    id: rightPyCode
                    // Mac需要更大的默认宽度，Windows保持原始比例
                    implicitWidth: {
                        if (expandedTabId === "")
                            return 35;
                        return Qt.platform.os === "osx" ? Math.max(appWnd.width * 0.32, 260) : appWnd.width * 0.23;
                    }
                    SplitView.maximumWidth: expandedTabId !== "" ? (Qt.platform.os === "osx" ? appWnd.width * 0.45 : appWnd.width * 0.4) : 35
                    SplitView.minimumWidth: {
                        if (expandedTabId === "")
                            return 35;
                        return Qt.platform.os === "osx" ? Math.max(appWnd.width * 0.22, 240) : appWnd.width * 0.18;
                    }

                    // 绑定模板模式状态
                    isTemplateMode: leftParam ? leftParam.selctedTemplate : true

                    // 监听tab展开状态变化
                    onTabToggled: function (tabId, expanded) {
                        // SplitView 会自动重新布局，无需手动触发
                    }
                }
                handle: Rectangle {
                    implicitWidth: 6
                    color: "transparent"
                    Rectangle {
                        id: visualHandle
                        width: 1
                        height: parent.height
                        color: Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.1)
                        anchors.centerIn: parent
                        Behavior on width {
                            NumberAnimation {
                                duration: 150
                            }
                        }
                    }
                    HoverHandler {
                        acceptedDevices: PointerDevice.Mouse
                        cursorShape: Qt.SizeHorCursor
                        onHoveredChanged: {
                            if (hovered) {
                                visualHandle.color = Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.2);
                                visualHandle.width = 8;
                            } else {
                                visualHandle.color = Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.1);
                                visualHandle.width = 1;
                            }
                        }
                    }
                }
            }
        }
    }

    // 供Python端调用的语言设置接口
    function setLanguageByCode(languageCode) {
        LanguageManager.setLanguageByCode(languageCode);
    }

    // 供Python端调用的获取当前语言接口
    function getLanguageCode() {
        return LanguageManager.getLanguageCode();
    }

    Component.onCompleted: {
        backend.initParam();
        leftParam.globalDragPreview = globalDragPreview;
    }
    Rectangle {
        id: globalDragPreview
        width: 101
        height: 85
        radius: 6
        color: Qt.rgba(1, 1, 1, 0.1)
        border.color: Qt.rgba(1, 1, 1, 0.2)
        border.width: 1
        visible: false
        z: 10000

        property string componentType: ""
        property string componentName: ""
        property string componentIcon: ""
        property string shapeType: ""

        Image {
            width: parent.shapeType === "square" ? 65 : 101
            height: 65
            anchors.top: parent.top
            anchors.horizontalCenter: parent.horizontalCenter
            source: parent.componentIcon
            smooth: true
            antialiasing: true
            mipmap: true
        }

        Rectangle {
            width: parent.width
            height: 20
            bottomLeftRadius: 6
            bottomRightRadius: 6
            color: Qt.rgba(1, 1, 1, 0.1)
            anchors.bottom: parent.bottom
            Text {
                text: parent.parent.componentName
                color: "#FFF"
                anchors.centerIn: parent
                elide: Text.ElideRight
                width: parent.width
                horizontalAlignment: Text.AlignHCenter
                verticalAlignment: Text.AlignVCenter
                font {
                    family: LanguageManager.fontFamily
                    pixelSize: 12
                    weight: Font.Normal
                }
            }
        }
    }

    // 提示框
    Loader {
        id: messageBoxLoader
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: parent.top
        anchors.topMargin: Math.min(parent.height * 0.05, 30)
    }

    //槽函数
    Connections {
        target: backend
        function onShow_msg_info(msgType, msgInfo) {
            showMsg(msgType, msgInfo);
        }
        function onUpdate_parameters(paramInfo) {
            leftParam.setCurParamInfo(paramInfo);
        }
        function onTask_changed() {
            leftParam.updateParamInfoByTaskChanged();
        }
    }

    // 操作函数
    function showMsg(msgType, msgInfo) {
        messageBoxLoader.source = "menu/CustomMessageTip.qml";
        messageBoxLoader.item.showMessageInfo(msgType, msgInfo);
    }
}
