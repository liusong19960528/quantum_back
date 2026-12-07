import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs
import "."

Item {
    signal curValueChanged(string valueInfo)
    property string titleName: "--"
    property var comboxModel: []
    property string operateType: "textInput"
    property string operateIcon: "--"
    property string msgTip: ""
    property int titleSpacing: 8
    property string value: "--"
    property int valueHeight: 32
    property int titlePixelSize: 14
    property int titleFontWeight: Font.Normal
    property string regex: ""
    // 新增：文件对话框过滤器
    property var nameFilters: []
    ColumnLayout {
        anchors.fill: parent
        spacing: titleSpacing
        Item {
            Layout.fillHeight: true
        }
        RowLayout {
            Layout.fillWidth: true
            spacing: 4
            Text {
                text: titleName
                color: "#FFFFFF"
                font {
                    family: "微软雅黑"
                    pixelSize: titlePixelSize
                    weight: titleFontWeight
                }
            }
            // 提示图标（仅在有 msgTip 时显示）
            Image {
                id: tipIcon
                width: 14
                height: 14
                source: "qrc:/image/tips@2x.png"
                visible: msgTip !== ""
                Layout.alignment: Qt.AlignVCenter

                MouseArea {
                    id: tipMouseArea
                    anchors.fill: parent
                    hoverEnabled: true

                    ToolTip {
                        visible: tipMouseArea.containsMouse
                        text: msgTip
                        delay: 200
                        timeout: 5000
                        contentItem: Text {
                            text: msgTip
                            color: "#FFFFFF"
                            wrapMode: Text.WordWrap
                            font {
                                family: "微软雅黑"
                                pixelSize: 12
                            }
                        }
                        background: Rectangle {
                            color: Qt.rgba(0, 0, 0, 0.9)
                            border.color: Qt.rgba(1, 1, 1, 0.2)
                            radius: 4
                        }
                    }
                }
            }
            // 添加弹性空间，把图标推到文字右侧
            Item {
                Layout.fillWidth: true
            }
        }
        Loader {
            Layout.fillWidth: true
            height: valueHeight
            sourceComponent: operateType === "textInput" ? inputComponnet : operateType === "comboBox" ? comboBoxComponnet : operateType === "fileSelected" ? fileSelectedComponnet : displayComponent
        }
        Item {
            Layout.fillHeight: true
        }
    }
    Component {
        id: comboBoxComponnet
        Rectangle {
            id: comboxBtn
            anchors.fill: parent
            color: Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.1)
            radius: 6
            Text {
                id: comboxText
                color: "#FFFFFF"
                anchors.verticalCenter: parent.verticalCenter
                anchors.left: parent.left
                anchors.leftMargin: 16
                anchors.right: parent.right
                anchors.rightMargin: 16 + 16 + 10
                elide: Qt.ElideRight
                text: value
                font {
                    family: "微软雅黑"
                    pixelSize: 14
                    weight: Font.Normal
                }
                onTextChanged: {
                    curValueChanged(comboxText.text);
                }
            }
            Image {
                width: 14
                height: 14
                source: operateIcon
                anchors.verticalCenter: parent.verticalCenter
                anchors.right: parent.right
                anchors.rightMargin: 16
                rotation: 90
            }
            MouseArea {
                anchors.fill: parent
                onClicked: {
                    comboxMenu.open();
                }
            }
            CustomMenu {
                id: comboxMenu
                x: 0
                y: comboxBtn.height
                width: parent.width
                menuItemWidth: parent.width
                menuItemHeight: 36
                menuItemModel: comboxModel
                onItemClicked: (itemText, operateType) => {
                    // 不直接修改 value，避免破坏属性绑定
                    // 直接发出信号，让父组件更新绑定的属性，再通过绑定更新显示
                    curValueChanged(itemText);
                    comboxMenu.close();
                }
            }
        }
    }
    Component {
        id: inputComponnet
        Rectangle {
            property bool inputError: false
            anchors.fill: parent
            radius: 6
            color: Qt.rgba(1, 1, 1, 0.1)
            border.color: inputError ? "red" : "transparent"
            border.width: 1
            MouseArea {
                anchors.fill: parent
                cursorShape: Qt.IBeamCursor
                onPressed: {
                    input.forceActiveFocus();
                    mouse.accepted = false;
                }
            }
            TextInput {
                id: input
                text: value
                color: "#FFF"
                font {
                    family: "微软雅黑"
                    pixelSize: 14
                    weight: Font.Normal
                }
                anchors {
                    fill: parent
                    leftMargin: 16
                    rightMargin: 16
                }
                verticalAlignment: Text.AlignVCenter
                clip: true
                selectByMouse: true
                onTextChanged: {
                    if (regex) {
                        var re = new RegExp(regex);
                        if (re.test(input.text)) {
                            input.color = "#FFF";
                            inputError = false;
                        } else {
                            input.color = "red";
                            inputError = true;
                        }
                    }
                    curValueChanged(input.text);
                }
            }
            Text {
                text: msgTip
                visible: msgTip !== "" && inputError
                color: "red"
                font {
                    family: "微软雅黑"
                    pixelSize: 12
                    weight: Font.Normal
                }
                anchors.top: parent.bottom
                anchors.topMargin: 4
                anchors.left: parent.left
            }
        }
    }
    Component {
        id: fileSelectedComponnet
        Rectangle {
            anchors.fill: parent
            radius: 6
            color: Qt.rgba(1, 1, 1, 0.1)
            MouseArea {
                anchors.fill: parent
                cursorShape: Qt.IBeamCursor
                onPressed: {
                    input.forceActiveFocus();
                    mouse.accepted = false;
                }
            }
            TextField {
                id: input
                text: value
                color: "#FFF"
                placeholderText: value
                placeholderTextColor: Qt.rgba(1, 1, 1, 0.25)
                font {
                    family: "微软雅黑"
                    pixelSize: 14
                    weight: Font.Normal
                }
                anchors {
                    fill: parent
                    leftMargin: 16
                    rightMargin: 16 + 24 + 16
                }
                background: Item {}
                verticalAlignment: Text.AlignVCenter
                clip: true
                selectByMouse: true
                onTextChanged: {
                    curValueChanged(input.text);
                }
            }
            Rectangle {
                anchors.verticalCenter: parent.verticalCenter
                anchors.right: parent.right
                anchors.rightMargin: 16
                width: 24
                height: 24
                radius: 6
                color: fileSelectedMouse.containsMouse ? Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.1) : "transparent"
                Image {
                    anchors.fill: parent
                    source: operateIcon
                }
                MouseArea {
                    id: fileSelectedMouse
                    cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                    anchors.fill: parent
                    hoverEnabled: true
                    onClicked: {
                        folderDialog.open();
                    }
                }
            }
            FileDialog {
                id: folderDialog
                fileMode: FileDialog.OpenFile
                title: titleName
                // 新增：允许外部设置过滤器
                nameFilters: nameFilters.length > 0 ? nameFilters : ["*"]
                onAccepted: {
                    if (folderDialog.selectedFile) {
                        let path = folderDialog.selectedFile.toString();
                        if (Qt.platform.os === "windows") {
                            path = path.replace(/^file:\/\//, "");
                            if (path.startsWith("/")) {
                                path = path.substring(1);
                            }
                            path = path.replace(/\//g, "\\");
                        }
                        input.text = path;
                        curValueChanged(input.text);
                    }
                }
            }
        }
    }
    Component {
        id: displayComponent
        Rectangle {
            anchors.fill: parent
            radius: 6
            color: Qt.rgba(1, 1, 1, 0.05)
            border.color: Qt.rgba(1, 1, 1, 0.1)
            border.width: 1
            Text {
                text: value
                color: Qt.rgba(255, 255, 255, 0.6)
                font {
                    family: "微软雅黑"
                    pixelSize: 14
                    weight: Font.Normal
                }
                anchors {
                    fill: parent
                    leftMargin: 16
                    rightMargin: 16
                }
                verticalAlignment: Text.AlignVCenter
                horizontalAlignment: Text.AlignLeft
                elide: Text.ElideRight
            }
        }
    }
}
