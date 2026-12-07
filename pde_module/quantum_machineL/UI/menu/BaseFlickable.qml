import QtQuick
import QtQuick.Controls

Flickable {
    property int scrollBarSize: 6
    property color scrollBarColor: "#707070"
    property color scrollBarPressedColor: "#505050"
    property color scrollBarDefaultColor: Qt.rgba(1, 1, 1, 0.3)
    ScrollBar.vertical: ScrollBar {
        id: vbar
        policy: ScrollBar.AsNeeded
        width: 10
        background: null
        contentItem: Rectangle {
            visible: parent.size < 1.0 && parent.policy !== ScrollBar.AlwaysOff
            color: vbar.pressed ? scrollBarPressedColor : (vbar.hovered ? scrollBarColor : scrollBarDefaultColor)
            radius: width / 2
        }
    }

    ScrollBar.horizontal: ScrollBar {
        id: hbar
        policy: ScrollBar.AsNeeded
        height: 10
        orientation: Qt.Horizontal
        background: null
        contentItem: Rectangle {
            visible: parent.size < 1.0 && parent.policy !== ScrollBar.AlwaysOff
            color: hbar.pressed ? scrollBarPressedColor : (hbar.hovered ? scrollBarColor : scrollBarDefaultColor)
            radius: height / 2
        }
    }
}
