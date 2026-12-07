import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs
//import Qt.labs.platform
import QtCore

//创建任务对话框
Dialog {
    id: dialog
    property alias titleInfo: lab.text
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
    width: 480
    height: 276
    padding: 0
    signal closeCurDialog
    signal saveDiglog(string dir)

    x: (parent ? (parent.width - width) / 2 : 0)
    y: (parent ? (parent.height - height) / 2 : 0)

    signal save(string taskName, string dir)
    FolderDialog {
        id: folderDialog
        title: "请选择文件夹"
        currentFolder: StandardPaths.standardLocations(StandardPaths.HomeLocation)[0]
        property string selectedFolderPath: ""
        onAccepted: {
            selectedFolderPath = folderDialog.selectedFolder.toString();
            // 统一移除 file:// 前缀，进行 URL 解码
            selectedFolderPath = selectedFolderPath.replace(/^file:\/\//, "");
            selectedFolderPath = decodeURIComponent(selectedFolderPath);
            // 平台化处理
            if (Qt.platform.os === "windows") {
                // Windows: 去掉可能残留的前导斜杠，例如 "/C:/Users/..."
                if (selectedFolderPath.startsWith("/")) {
                    selectedFolderPath = selectedFolderPath.substring(1);
                }
                // 将正斜杠换成反斜杠，展示为 C:\Users\...
                selectedFolderPath = selectedFolderPath.replace(/\//g, "\\");
            } else {
                // macOS/Linux: 确保是绝对路径
                if (!selectedFolderPath.startsWith("/")) {
                    selectedFolderPath = "/" + selectedFolderPath;
                }
            }

            saveField.text = selectedFolderPath;
            saveDiglog(selectedFolderPath);
        }
    }
    Rectangle {
        id: ba
        anchors.fill: parent
        //color: Qt.rgba(9, 12, 20, 0.6)
        color: "transparent"
        Image {
            anchors.fill: parent
            //anchors.margins: ba.border.width
            source: "qrc:/image/background.png"
            fillMode: Image.Pad
        }
        //color: Qt.rgba(9,12,20,0.6)

        Rectangle {
            anchors.fill: parent
            border.color: Qt.rgba(1, 1, 1, 0.3)
            border.width: 1
            color: Qt.rgba(9 / 255, 12 / 255, 20 / 255, 0.6)
            Column {
                width: parent.width
                // 标题栏
                Rectangle {
                    id: save
                    height: 56
                    width: parent.width
                    //color:"transparent"
                    topLeftRadius: 20
                    topRightRadius: 20
                    color: Qt.rgba(1, 1, 1, 0.05)
                    Label {
                        id: lab
                        text: "保存"
                        font.bold: true
                        color: "white"
                        font {
                            family: "PingFang SC"
                            pixelSize: 16
                        }
                        anchors.centerIn: parent
                    }

                    Image {
                        id: im
                        width: 16 * scaleW
                        height: 16 * scaleH
                        anchors {
                            right: parent.right
                            rightMargin: 30
                            verticalCenter: parent.verticalCenter
                        }
                        source: "qrc:/image/close.png"
                        fillMode: Image.Stretch
                    }
                    MouseArea {
                        anchors.fill: im
                        onClicked: {
                            dialog.close();
                            //closeCurDialog()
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
                    height: 220

                    Item {
                        anchors.fill: parent
                        //spacing: 16
                        //topPadding: 16
                        //leftPadding: 24
                        //rightPadding: 24
                        Label {
                            id: name
                            text: "任务名称"
                            color: "white"
                            font {
                                family: "PingFang SC"
                                pixelSize: 14
                            }
                            anchors {
                                left: parent.left
                                leftMargin: 24
                                top: parent.top
                                topMargin: 16
                            }
                        }
                        Label {
                            text: "*"
                            color: "red"
                            width: 7
                            height: 7
                            font {
                                family: "PingFang SC"
                                pixelSize: 14
                            }
                            anchors {
                                top: name.top
                                left: name.right
                            }
                        }

                        Rectangle {
                            id: inpu
                            width: 432
                            height: 32
                            radius: 6
                            color: Qt.rgba(1, 1, 1, 0.1)

                            anchors {
                                top: name.bottom
                                topMargin: 8
                                left: parent.left
                                leftMargin: 24
                            }
                            TextInput {
                                id: taskname
                                text: "1.0"
                                color: "white"
                                font {
                                    family: "PingFang SC"
                                    pixelSize: 14
                                }
                                clip: true
                                anchors {
                                    left: parent.left
                                    right: parent.right
                                    leftMargin: 16
                                    rightMargin: 10
                                    verticalCenter: parent.verticalCenter
                                    //bottomMargin:
                                }
                                //verticalAlignment: Text.AlignVCenter
                            }
                        }
                        Label {
                            id: sname
                            text: "保存位置"
                            color: "white"
                            font {
                                family: "PingFang SC"
                                pixelSize: 14
                            }
                            anchors {
                                left: parent.left
                                leftMargin: 24
                                top: inpu.bottom
                                topMargin: 16
                            }
                        }
                        Label {
                            text: "*"
                            color: "red"
                            width: 7
                            height: 7
                            font {
                                family: "PingFang SC"
                                pixelSize: 14
                            }
                            anchors {
                                top: sname.top
                                left: sname.right
                            }
                        }
                        Rectangle {
                            id: posi
                            width: 432
                            height: 32
                            radius: 6
                            color: Qt.rgba(1, 1, 1, 0.1)

                            anchors {
                                top: sname.bottom
                                topMargin: 8
                                left: parent.left
                                leftMargin: 24
                            }
                            TextField {
                                id: saveField
                                width: 384
                                leftPadding: 0
                                height: parent.height
                                placeholderText: "请输入保存位置"
                                placeholderTextColor: "#999999"
                                color: "white"
                                font {
                                    family: "PingFang SC"
                                    pixelSize: 14
                                }
                                background: Rectangle {
                                    color: "transparent"
                                }
                                anchors {
                                    left: parent.left
                                    leftMargin: 16
                                    verticalCenter: parent.verticalCenter
                                }
                                //horizontalAlignment: Text.AlignHCenter // 水平居中
                                verticalAlignment: Text.AlignVCenter   // 垂直居中
                            }

                            Image {
                                id: downArrow
                                source: "qrc:/image/fileOperate.png"
                                width: 24 * scaleRatio
                                height: 24 * scaleRatio
                                anchors {
                                    right: parent.right
                                    //topMargin: 10
                                    rightMargin: 17
                                    //top: parent.top
                                    verticalCenter: parent.verticalCenter
                                }
                                MouseArea {
                                    anchors.fill: parent
                                    onClicked: folderDialog.open()
                                }
                            }
                        }

                        Button {
                            id: saveButton
                            width: 65
                            height: 32
                            text: "保存"
                            flat: true
                            background: Rectangle {
                                color: saveButton.down ? "#0066cc" : "#0078d7"
                                radius: 6
                            }
                            anchors {
                                right: parent.right
                                top: posi.bottom
                                topMargin: 24
                                rightMargin: 24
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
                                if (taskname.text !== "") {
                                    //console.log(taskname.text,"  ", saveField.text)
                                    Qt.callLater(() => {
                                        dialog.save(taskname.text, saveField.text);  // 延迟发射信号
                                    });
                                    //saveDiglog("33333")//name.text.trim())
                                    dialog.close();
                                    //closeCurDiglog()

                                }
                            }
                        }

                        Button {
                            width: 65
                            height: 32
                            text: "取消"
                            onClicked: dialog.close()
                            flat: true
                            background: Rectangle {
                                border.color: Qt.rgba(1, 1, 1, 0.3)
                                border.width: 1
                                color: "transparent"
                                radius: 6
                            }
                            anchors {
                                right: saveButton.left
                                rightMargin: 16
                                verticalCenter: saveButton.verticalCenter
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
                        }
                    }
                }
            }
        }
    }
}
