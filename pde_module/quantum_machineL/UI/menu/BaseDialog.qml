import QtQuick
import QtQuick.Controls
import Qt5Compat.GraphicalEffects

Dialog {
    id: baseDiglogItem
    // 基础信号交互
    signal closeCurDialog
    signal save(string taskName, string dir)
    // 常用基础数据设置
    property color maskColor: Qt.rgba(0, 0, 0, 0.75)
    property bool isShowMask: true
    property alias dialogWidth: baseDiglogItem.width
    property alias dialogHeight: baseDiglogItem.height
    property alias parentWnd: baseDiglogItem.parent

    anchors.centerIn: parent
    modal: isShowMask
    dim: isShowMask
    Overlay.modal: Rectangle {
        id: maskItem
        color: maskColor
        MouseArea {
            anchors.fill: parent
            hoverEnabled: true
        }
    }
    closePolicy: Popup.NoAutoClose
    width: 800
    height: 600
    padding: 0

    background: Rectangle {
        Image {
            id: img
            anchors.fill: parent
            anchors.leftMargin: 1
            anchors.rightMargin: 1
            anchors.topMargin: 1
            anchors.bottomMargin: 1
            fillMode: Image.PreserveAspectCrop
            visible: false
            source: "qrc:/image/background.png"
        }
        Rectangle {
            id: imageMask
            anchors.fill: parent
            anchors.leftMargin: 1
            anchors.rightMargin: 1
            anchors.topMargin: 1
            anchors.bottomMargin: 1
            radius: 12
            visible: false
        }
        OpacityMask {
            anchors.fill: parent
            anchors.leftMargin: 1
            anchors.rightMargin: 1
            anchors.topMargin: 1
            anchors.bottomMargin: 1
            source: img
            maskSource: imageMask
        }
        color: "transparent"
        radius: 12
        border.color: Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.3)
        Rectangle {
            anchors.fill: parent
            anchors.leftMargin: 1
            anchors.rightMargin: 1
            anchors.topMargin: 1
            anchors.bottomMargin: 1
            color: Qt.rgba(9 / 255, 12 / 255, 20 / 255, 0.7)
            radius: 12
        }
    }

    contentItem: Item {
        id: dialogContent
    }

    function createPythonEnvironment() {
        let component = Qt.createComponent("qrc:/UI/menu/MachineLConfig.qml");
        if (component.status === Component.Ready) {
            const configItem = component.createObject(dialogContent, {});
        }
    }
}
