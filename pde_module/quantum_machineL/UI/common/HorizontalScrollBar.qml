import QtQuick
import QtQuick.Controls

Rectangle {
    id: customHorizontalScrollBar
    property var scrollView: Flickable {}                         //  滚动区域
    property var barHeight: 8                                      //  滚动条高度
    property var barRadius: 4                                     //  滚动条圆角
    property var barColor: Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.2)  //  滚动条颜色
    property var barBack: "transparent"                           //  滚动区域背景颜色
    property bool isShow: scrollView.width < scrollView.contentWidth

    // 添加自动隐藏相关属性
    property bool autoHide: true                                  //  是否启用自动隐藏
    property bool hoverOnScrollArea: false                        //  鼠标是否在滚动区域
    property bool hoverOnBar: false                              //  鼠标是否在滚动条上

    height: barHeight
    width: scrollView.width
    color: barBack
    radius: barRadius
    visible: scrollView.width < scrollView.contentWidth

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
        function onContentXChanged() {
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
        onEntered: customHorizontalScrollBar.hoverOnBar = true
        onExited: customHorizontalScrollBar.hoverOnBar = false
    }

    // 滑块
    Rectangle {
        id: handle
        width: Math.max(20, scrollView.width * (scrollView.width / scrollView.contentWidth))
        height: parent.height
        color: barColor
        radius: barRadius

        // 绑定位置到内容滚动比例
        x: scrollView.contentWidth > scrollView.width ? (scrollView.contentX / (scrollView.contentWidth - scrollView.width)) * (scrollView.width - width) : 0

        // 拖动滑块滚动内容（仅在悬停滚动条时允许拖动）
        MouseArea {
            id: handleArea
            anchors.fill: parent
            drag.target: customHorizontalScrollBar.hoverOnBar ? handle : null
            drag.axis: Drag.XAxis
            drag.minimumX: 0
            drag.maximumX: scrollView.width - handle.width

            onPositionChanged: {
                if (drag.active && scrollView.contentWidth > scrollView.width) {
                    scrollView.contentX = (handle.x / (scrollView.width - handle.width)) * (scrollView.contentWidth - scrollView.width);
                }
            }
        }
    }
}
