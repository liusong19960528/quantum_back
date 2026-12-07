import QtQuick
import QtQuick.Controls
import Qt5Compat.GraphicalEffects
Item
{
    id:messageTipItem
    // 消息类型
    enum SelfMsgType {
        SELF_SUCCESS = 0, 
        SELF_WORNING = 1,
        SELF_ERROR = 2
    }
    property int timeout: 3000                                     // 显示时间
    property string messageInfo:""                                 // 需要展示得消息
    property int minWidth:150                                      // 消息展示最小宽度
    property int minHeight:40                                      // 消息展示得高度
    property var messageType:CustomMessageTip.SELF_SUCCESS         // 消息类型
    property var shadowColor:Qt.rgba(0,0,0,0.5)                  // 阴影颜色
    width: messageRect.width
    height: messageRect.height
    Rectangle
    {
        id:messageRect
        color:"#3D424B" 
        border.color:Qt.rgba(255/255,255/255,255/255,0.15) 
        radius: 4
        width: Math.max(messageText.implicitWidth + 50, minWidth)
        height: minHeight
        opacity: 1.0  // 初始完全不透明
        Row
        {
            anchors.fill:parent
            leftPadding: 10
            rightPadding: 10
            spacing: 10
            Image
            {
                width: 22
                height: 22 
                anchors.verticalCenter:parent.verticalCenter
                source:  switch(messageType) 
                    {
                        case CustomMessageTip.SELF_SUCCESS: {return "../../image/success.png";}
                        case CustomMessageTip.SELF_WORNING: {return "../../image/worning.png";}
                        case CustomMessageTip.SELF_ERROR: {return "../../image/error.png";}
                    }         
            } 
            Text
            {
                id: messageText
                font.family:"微软雅黑"
                font.pixelSize:14
                color: "#FFF"  
                horizontalAlignment:Text.AlignHCenter
                anchors.verticalCenter:parent.verticalCenter              
                text: messageInfo
            } 
        }
        layer.enabled: true  // 启用分层
        layer.effect: DropShadow {                    
                    horizontalOffset: 5
                    verticalOffset: 5
                    radius: 12
                    samples: 16
                    color: shadowColor
        }
        MouseArea
        {
            anchors.fill:parent
            hoverEnabled: true
            onEntered: 
            {
                disappearAnimation.pause()
            }
            onExited: 
            {
                disappearAnimation.resume() 
            }
        }
                    
    }  
    // 透明度动画
    NumberAnimation {
        id:disappearAnimation
        running: false
        target: messageRect
        property: "opacity"
        from: 1.0
        to: 0.0
        duration: timeout
        easing.type:Easing.InQuint
        onFinished: 
        {
            messageTipItem.visible = false
        }
    }
       
    function showMessageInfo(type, info)
    {
        messageInfo = info 
        messageType = type
        messageTipItem.visible = true
        if(disappearAnimation.running)
        {
            disappearAnimation.stop()
        }
        disappearAnimation.start()
    }
}