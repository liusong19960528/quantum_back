import QtQuick
import QtQuick.Controls

Rectangle {
    id: customVerticalScrollBar
    property var scrollView: Flickable {}                         //  滚动区域
    property var barWidth: 8                                      //  滚动条宽度
    property var barRadius: 4                                     //  滚动条圆角
    property var barColor: Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.2)  //  滚动条颜色
    property var barBack: "transparent"                           //  滚动区域背景颜色
    property bool isShow: scrollView.height < scrollView.contentHeight

    // 添加自动隐藏相关属性
    property bool autoHide: true                                  //  是否启用自动隐藏
    property bool hoverOnScrollArea: false                        //  鼠标是否在滚动区域
    property bool hoverOnBar: false                              //  鼠标是否在滚动条上

    width: barWidth
    height: scrollView.height
    color: barBack
    radius: barRadius
    anchors.top: scrollView.top
    visible: scrollView.height < scrollView.contentHeight

    // 滚动条透明度控制
    opacity: autoHide ? (hoverOnScrollArea || hoverOnBar ? 1.0 : 0.0) : 1.0

    // 透明度动画
    Behavior on opacity {
        NumberAnimation {
            duration: 200
            easing.type: Easing.OutQuad
        }
    }

    // 监听滚动区域的鼠标事件
    Connections {
        target: scrollView
        function onContentYChanged() {
            // 滚动时短暂显示滚动条
            if (autoHide) {
                showTimer.restart();
            }
        }
    }

    // 短暂显示计时器
    Timer {
        id: showTimer
        interval: 1000
        running: false
        onTriggered: {
            // 计时器结束后，如果鼠标不在滚动区域，则隐藏滚动条
            if (!hoverOnScrollArea && !hoverOnBar)
            // 透明度会通过绑定自动更新
            {}
        }
    }

    // 滚动条区域鼠标检测
    MouseArea {
        id: barHoverArea
        anchors.fill: parent
        hoverEnabled: true
        acceptedButtons: Qt.NoButton
        onEntered: customVerticalScrollBar.hoverOnBar = true
        onExited: customVerticalScrollBar.hoverOnBar = false
    }

    // 滑块
    Rectangle {
        id: handle
        width: parent.width
        height: Math.max(20, scrollView.height * (scrollView.height / scrollView.contentHeight))
        color: barColor
        radius: barRadius

        // 绑定位置到内容滚动比例
        y: scrollView.contentHeight > scrollView.height ? (scrollView.contentY / (scrollView.contentHeight - scrollView.height)) * (scrollView.height - height) : 0

        // 拖动滑块滚动内容（仅在悬停滚动条时允许拖动）
        MouseArea {
            id: handleArea
            anchors.fill: parent
            drag.target: customVerticalScrollBar.hoverOnBar ? handle : null
            drag.axis: Drag.YAxis
            drag.minimumY: 0
            drag.maximumY: scrollView.height - handle.height

            onPositionChanged: {
                if (drag.active && scrollView.contentHeight > scrollView.height) {
                    scrollView.contentY = (handle.y / (scrollView.height - handle.height)) * (scrollView.contentHeight - scrollView.height);
                }
            }
        }
    }
}
