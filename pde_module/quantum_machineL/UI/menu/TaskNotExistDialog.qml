import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs
import QtCore

//任务不存在确认对话框
Dialog {
    id: dialog
    property string taskName: ""
    property string taskPath: ""
    property var midOperateRef: null

    modal: true
    dim: true
    Overlay.modal: Rectangle {
        //强制拦截所有外部点击
        color: "#80000000"
        MouseArea {
            anchors.fill: parent
            hoverEnabled: true
            acceptedButtons: Qt.AllButtons
            onPressed: {} // 拦截点击但不做任何操作
        }
    }
    closePolicy: Popup.NoAutoClose //禁用点击遮罩关闭
    standardButtons: Dialog.NoButton
    width: 420
    height: 200
    padding: 0

    signal recreateTask

    x: (parent ? (parent.width - width) / 2 : 0)
    y: midOperateRef ? (56 + (midOperateRef.height - height) / 2) : (parent ? (parent.height - height) / 2 : 0)

    Rectangle {
        id: ba
        anchors.fill: parent
        color: "transparent"
        Image {
            anchors.fill: parent
            source: "qrc:/image/background.png"
            fillMode: Image.Pad
        }

        Rectangle {
            anchors.fill: parent
            border.color: Qt.rgba(1, 1, 1, 0.3)
            border.width: 1
            color: Qt.rgba(9 / 255, 12 / 255, 20 / 255, 0.6)

            Column {
                width: parent.width
                // 标题栏
                Rectangle {
                    id: titleBar
                    height: 56
                    width: parent.width
                    topLeftRadius: 20
                    topRightRadius: 20
                    color: Qt.rgba(1, 1, 1, 0.05)

                    Label {
                        text: "任务不存在"
                        font.bold: true
                        color: "white"
                        font {
                            family: "PingFang SC"
                            pixelSize: 16
                        }
                        anchors.centerIn: parent
                    }

                    Image {
                        id: closeImg
                        width: 16
                        height: 16
                        anchors {
                            right: parent.right
                            rightMargin: 30
                            verticalCenter: parent.verticalCenter
                        }
                        source: "qrc:/image/close.png"
                        fillMode: Image.Stretch
                    }
                    MouseArea {
                        anchors.fill: closeImg
                        onClicked: {
                            dialog.close();
                        }
                    }

                    Rectangle {
                        anchors.bottom: parent.bottom
                        width: parent.width
                        height: 1
                        color: Qt.rgba(1, 1, 1, 0.1)
                    }
                }

                Item {
                    width: parent.width
                    height: 144

                    Label {
                        id: messageText
                        text: "该任务不存在，是否要重新创建？"
                        color: "white"
                        font {
                            family: "PingFang SC"
                            pixelSize: 14
                        }
                        wrapMode: Text.WordWrap
                        horizontalAlignment: Text.AlignHCenter
                        anchors {
                            top: parent.top
                            topMargin: 30
                            left: parent.left
                            right: parent.right
                            leftMargin: 24
                            rightMargin: 24
                        }
                    }

                    Button {
                        id: confirmButton
                        width: 65
                        height: 32
                        text: "确定"
                        flat: true
                        background: Rectangle {
                            color: confirmButton.down ? "#0066cc" : "#0078d7"
                            radius: 6
                        }
                        anchors {
                            right: parent.right
                            bottom: parent.bottom
                            rightMargin: 24
                            bottomMargin: 24
                        }
                        contentItem: Text {
                            text: parent.text
                            color: "white"
                            font {
                                family: "PingFang SC"
                                pixelSize: 14
                            }
                            horizontalAlignment: Text.AlignHCenter
                            verticalAlignment: Text.AlignVCenter
                        }
                        onClicked: {
                            dialog.recreateTask();
                            dialog.close();
                        }
                    }

                    Button {
                        width: 65
                        height: 32
                        text: "取消"
                        flat: true
                        background: Rectangle {
                            border.color: Qt.rgba(1, 1, 1, 0.3)
                            border.width: 1
                            color: "transparent"
                            radius: 6
                        }
                        anchors {
                            right: confirmButton.left
                            rightMargin: 16
                            verticalCenter: confirmButton.verticalCenter
                        }
                        contentItem: Text {
                            text: parent.text
                            color: "white"
                            font {
                                family: "PingFang SC"
                                pixelSize: 14
                            }
                            horizontalAlignment: Text.AlignHCenter
                            verticalAlignment: Text.AlignVCenter
                        }
                        onClicked: {
                            dialog.close();
                        }
                    }
                }
            }
        }
    }
}
