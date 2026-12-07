import QtQuick
import QtQuick.Controls
import "../commonUI"
Item
{
    property string tempTitleText:"--"
    property string tempValueText:"--"
    property string tempValueColor:"#FFF"
    property string tempValueError:""
    height: titleText.height
    Text
    {
        id:titleText
        font.family:"微软雅黑"
        font.pixelSize:14
        color: Qt.rgba(255/255,255/255,255/255,0.7);
        text: tempTitleText
        anchors.left:parent.left
        width: parent.width * 0.4
    }
    Text
    {
        id:valueText
        font.family:"微软雅黑"
        font.pixelSize:14
        color: tempValueColor
        text: tempValueText
        anchors.left:titleText.right
        anchors.leftMargin:10
    }
    Image
    {
        visible: tempValueError !== ""
        width: 14
        height: 14
        anchors.left:valueText.right
        anchors.leftMargin:8
        anchors.verticalCenter:parent.verticalCenter
        source: "../../image/worningChecked.png"
        mipmap: true
        MouseArea
        {
            anchors.fill:parent
            hoverEnabled: true
            ToolTip
            {
                y:-tipInfo.height -10
                x: parent.width*0.5 -tipInfo.width*0.5
                visible:parent.containsMouse
                delay: 500
                timeout: 4000
                background: CustomToolTip
                {          
                    id:tipInfo                                                       
                    text: tempValueError                                  
                    arrowPosition: 2  // 3: 左
                    arrowOffset: 0
                    arrowSize:6
                    borderColor:Qt.rgba(1,1,1,0.07)
                    backgroundColor: Qt.rgba(0,0,0)
                    textColor: "#FFF"
                }
            }  
        }
    }
}