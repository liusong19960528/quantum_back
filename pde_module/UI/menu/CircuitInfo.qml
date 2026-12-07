import QtQuick
import QtQuick.Controls
import Qt5Compat.GraphicalEffects
import "../commonUI"
Item
{
    id:circuitResultItem
    signal closeWidget()
    property alias maskColor:maskItem.color
    property real scaleFactor: 100
    property string circuitImagePath:""   
    property bool isShowOperate:false    
    Rectangle
    {
        id:maskItem
        anchors.fill:parent
        color: Qt.rgba(0,0,0,0.9)           
    } 
    Timer
    {
        id:conutTimer
        interval:2000
        repeat:false
        onTriggered:
        {
            isShowOperate = false
        }
    }
    MouseArea
    {
        anchors.fill:parent
        hoverEnabled: true
        onPositionChanged: 
        {
            isShowOperate = true
            conutTimer.start()
        }
    }   

    Flickable {
        id: flickable
        width: Math.min(imageContainer.width ,parent.width)
        height: Math.min(imageContainer.height ,parent.height)
        anchors.centerIn:parent
        contentWidth: imageContainer.width 
        contentHeight: imageContainer.height 
        clip: true

        Item {
            id: imageContainer
            property real originalWidth: 0
            property real originalHeight: 0
            
            width: originalWidth > 0 ? originalWidth * (scaleFactor/100) : 0
            height: originalHeight > 0 ? originalHeight * (scaleFactor/100) : 0
            
            Image {
                id: image
                source: circuitImagePath
                anchors.fill: parent
                fillMode: Image.PreserveAspectFit
                asynchronous: true
                smooth: true
                antialiasing: true
                mipmap: true
                cache: false
                
                onStatusChanged: {
                    if (status === Image.Ready) {
                        if (imageContainer.originalWidth === 0) {
                            // 首次加载时记录原始尺寸
                            imageContainer.originalWidth = implicitWidth
                            imageContainer.originalHeight = implicitHeight
                        }
                    }
                }
                
                onScaleFactorChanged: {
                    if (imageContainer.originalWidth > 0) {
                        // 缩放时重新设置 sourceSize 来重新渲染 SVG
                        sourceSize.width = imageContainer.originalWidth * (scaleFactor/100)
                        sourceSize.height = imageContainer.originalHeight * (scaleFactor/100)
                    }
                }
                
                property real scaleFactor: circuitResultItem.scaleFactor
            }
        }
    }
    VerticalScrollBar
    {
        visible: isShowOperate && isShow
        anchors.right:parent.right
        anchors.rightMargin:2
        scrollView:flickable
        onEnteredBar:
        {
            conutTimer.stop()
        }
    }
    HorizontalScrollBar
    {
        visible: isShowOperate && isShow
        anchors.bottom:parent.bottom
        anchors.bottomMargin:2
        scrollView:flickable
        onEnteredBar:
        {
            conutTimer.stop()
        }
    }
    Rectangle
    {
        id:operateRect
        visible: isShowOperate
        width: 257
        height: 48
        radius: 8
        color: Qt.rgba(0,0,0,0.3)
        border.color:Qt.rgba(255/255,255/255,255/255,0.3)
        anchors.horizontalCenter:parent.horizontalCenter
        anchors.bottom:parent.bottom
        anchors.bottomMargin:16
        MouseArea
        {
            anchors.fill:parent
            hoverEnabled: true
            onEntered: 
            {
                conutTimer.stop()
            }
        }
        Row
        {
            anchors.fill:parent
            leftPadding: 26
            rightPadding: 26
            spacing: 12
            Rectangle
            {
                width: 28
                height: 28
                radius: 14
                anchors.verticalCenter:parent.verticalCenter               
                color: addMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                Image
                {
                    width: 14
                    height: 14
                    anchors.centerIn:parent
                    source: "../../image/add.png"
                }
                MouseArea
                {
                    id:addMouse
                    cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                    anchors.fill:parent
                    hoverEnabled: true
                    onClicked: 
                    {
                        scaleFactor += 10
                        if(scaleFactor >= 200)
                        {
                            scaleFactor = 200
                        }
                    }
                }
            }
            Text
            {
                width: 50
                height: 20
                color: "#FFF"
                font.family:"微软雅黑"
                font.pixelSize: 14
                horizontalAlignment:Text.AlignHCenter
                anchors.verticalCenter:parent.verticalCenter
                text:String(scaleFactor)+ "%" 
            }
            Rectangle
            {
                width: 28
                height: 28
                radius: 14
                anchors.verticalCenter:parent.verticalCenter              
                color: subMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                Image
                {
                    width: 14
                    height: 14
                    anchors.centerIn:parent
                    source: "../../image/sub.png"
                }
                MouseArea
                {
                    id:subMouse
                    cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                    anchors.fill:parent
                    hoverEnabled: true
                    onClicked: 
                    {
                        scaleFactor -= 10
                        if(scaleFactor <= 50)
                        {
                            scaleFactor = 50
                        }
                    }
                }
            }
            Item
            {
                width: 20
                height: 28
                anchors.verticalCenter:parent.verticalCenter
                Rectangle
                {
                    width: 1
                    height: 16
                    anchors.centerIn:parent
                    color: Qt.rgba(255/255,255/255,255/255,0.3)
                }
            }
            
            Rectangle
            {
                width: 28
                height: 28
                radius: 14
                anchors.verticalCenter:parent.verticalCenter               
                color: downloadMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                Image
                {
                    width: 14
                    height: 14
                    anchors.centerIn:parent
                    source: "../../image/downLoad.png"
                }
                MouseArea
                {
                    id:downloadMouse
                    cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                    anchors.fill:parent
                    hoverEnabled: true
                    onClicked: 
                    {
                        OperateApi.downLoadCircutInfo()
                    }
                }
            }
        }
    }
    Rectangle
    {
        width: 48
        height: 48
        radius: 24
        anchors.right:parent.right
        anchors.rightMargin:24
        anchors.top:parent.top
        anchors.topMargin:24
        visible: isShowOperate
        Image
        {
            width: 24
            height: 24
            anchors.centerIn:parent
            source: "../../image/wndClose.png"
        }
        color:closeScreenMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : Qt.rgba(0,0,0,0.3)
        border.color:Qt.rgba(255/255,255/255,255/255,0.3)
        MouseArea
        {
            id:closeScreenMouse
            hoverEnabled: true           
            anchors.fill:parent
            onEntered: 
            {
                conutTimer.stop()
            }
            onClicked: 
            {
                closeWidget()
            }
        }
    }
    
}