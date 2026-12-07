import QtQuick
import QtQuick.Controls

Rectangle 
{
    id: customVerticalScrollBar
    signal enteredBar()
    property var scrollView: Flickable{}                         //  滚动区域
    property var barWidth:8                                      //  滚动条宽度
    property var barRadius:4                                     //  滚动条圆角
    property var barColor: Qt.rgba(255/255,255/255,255/255,0.2)  //  滚动条颜色
    property var barBack:"transparent"                           //  滚动区域背景颜色
    property bool isShow:scrollView.height < scrollView.contentHeight
    width: barWidth
    height: scrollView.height  
    color:  barBack
    radius: barRadius
    anchors.top:scrollView.top
    visible: scrollView.height < scrollView.contentHeight

    // 滑块
    Rectangle {
        id: handle
        width: parent.width
        height: Math.max(20, scrollView.height * (scrollView.height / scrollView.contentHeight))
        color:barColor
        radius: barRadius

        // 绑定位置到内容滚动比例
        y: (scrollView.contentY / (scrollView.contentHeight - scrollView.height)) * (scrollView.height - height)

        // 拖动滑块滚动内容
        MouseArea {
            id: handleArea
            anchors.fill: parent
            drag.target: handle
            drag.axis: Drag.YAxis
            drag.minimumY: 0
            drag.maximumY: scrollView.height - handle.height
            hoverEnabled: true
            onEntered: 
            {
                enteredBar()
            }
            onPositionChanged: {
                if (drag.active) {
                    scrollView.contentY = (handle.y / (scrollView.height - handle.height)) * (scrollView.contentHeight - scrollView.height)
                }
            }
        }
    }
}