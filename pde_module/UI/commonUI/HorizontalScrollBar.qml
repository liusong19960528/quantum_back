import QtQuick
import QtQuick.Controls

Rectangle 
{
    id: customHorizontalScrollBar
    signal enteredBar()
    property var scrollView: Flickable{}                         //  滚动区域
    property var barHeight:8                                      //  滚动条宽度
    property var barRadius:4                                     //  滚动条圆角
    property var barColor: Qt.rgba(255/255,255/255,255/255,0.2)  //  滚动条颜色
    property var barBack:"transparent"                           //  滚动区域背景颜色
    property bool isShow:scrollView.width < scrollView.contentWidth
    height: barHeight
    width: scrollView.width  
    color:  barBack
    radius: barRadius
    visible: scrollView.width < scrollView.contentWidth

    // 滑块
    Rectangle {
        id: handle
        width: Math.max(20, scrollView.width * (scrollView.width / scrollView.contentWidth))
        height: parent.height
        color:barColor
        radius: barRadius

        // 绑定位置到内容滚动比例
        x: (scrollView.contentX / (scrollView.contentWidth - scrollView.width)) * (scrollView.width - width)

        // 拖动滑块滚动内容
        MouseArea {
            id: handleArea
            anchors.fill: parent
            drag.target: handle
            drag.axis: Drag.XAxis
            drag.minimumX: 0
            drag.maximumX: scrollView.width - handle.width
            hoverEnabled: true
            onEntered: 
            {
                enteredBar()
            }
            onPositionChanged: {
                if (drag.active) {
                    scrollView.contentX = (handle.x / (scrollView.width - handle.width)) * (scrollView.contentWidth - scrollView.width)
                }
            }
        }
    }
}