import QtQuick
import QtQuick.Controls
import Qt5Compat.GraphicalEffects
import "../commonUI"
Item
{
    id:calcResultItem
    signal closeWidget()
    property alias maskColor:maskItem.color
    property real scaleFactor: 100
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
        propagateComposedEvents: false
        onPositionChanged: 
        {
            isShowOperate = true
            conutTimer.start()
        }
    }   

    Flickable {
        id: flickable
        width: Math.min(imageCol.implicitWidth ,parent.width)
        height: Math.min(imageCol.implicitHeight ,parent.height)
        anchors.centerIn:parent
        contentWidth: imageCol.implicitWidth 
        contentHeight: imageCol.implicitHeight 
        clip: true
        Column
        {
            id:imageCol
            spacing: 10
            Repeater
            {
                model: resulIamgeModel
                delegate: Item {
                    id: imageContainer
                    property real displayScale: Screen.devicePixelRatio > 1 ? Screen.devicePixelRatio / 1.3 : 1
                    property bool isGif: {
                        var src = imageSource.toString().toLowerCase()
                        return src.endsWith('.gif')
                    }
                    width: {
                        if (imageLoader.item) {
                            var sourceWidth = imageLoader.item.sourceSize ? imageLoader.item.sourceSize.width : 
                                            (imageLoader.item.implicitWidth > 0 ? imageLoader.item.implicitWidth : 800)
                            return sourceWidth * (scaleFactor/150) / displayScale
                        }
                        return 800 * (scaleFactor/150) / displayScale
                    }
                    height: {
                        if (imageLoader.item) {
                            var sourceHeight = imageLoader.item.sourceSize ? imageLoader.item.sourceSize.height : 
                                             (imageLoader.item.implicitHeight > 0 ? imageLoader.item.implicitHeight : 600)
                            return sourceHeight * (scaleFactor/150) / displayScale
                        }
                        return 600 * (scaleFactor/150) / displayScale
                    }
                    
                    Loader {
                        id: imageLoader
                        anchors.fill: parent
                        sourceComponent: imageContainer.isGif ? animatedImageComponent : staticImageComponent
                    }
                    
                    Component {
                        id: staticImageComponent
                        Image {
                            source: imageSource
                            fillMode: Image.PreserveAspectFit
                            asynchronous: true
                            mipmap: false
                            cache: true
                        }
                    }
                    
                    Component {
                        id: animatedImageComponent
                        AnimatedImage {
                            source: imageSource
                            fillMode: Image.PreserveAspectFit
                            asynchronous: true
                            cache: false
                            playing: true
                            paused: false
                        }
                    }
                }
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