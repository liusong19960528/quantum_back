import QtQuick
import QtQuick.Controls
import Qt5Compat.GraphicalEffects
import "../menu"
Item
{
    id:customDialog
    signal closeCurDiglog()
    property bool isMask:true
    property bool isBackgroundImage:true
    property alias maskColor:maskItem.color

    Rectangle
    {
        id:maskItem
        visible: isMask
        anchors.fill:parent
        color: Qt.rgba(0,0,0,0.65)
        MouseArea
        {
            anchors.fill:parent
            onClicked: 
            {                
                diglog.close()
                closeCurDiglog()                
            }
        }
    } 
  
    Dialog
    {
        id:diglog
        parent: customDialog
        anchors.centerIn:parent
        modal: false
        width: 720
        height: 660
        closePolicy:Popup.NoAutoClose
        padding: 0
        // 自定义背景
        background: Rectangle {
            Image
            {
                id:img
                anchors.fill:parent  
                anchors.leftMargin:1
                anchors.rightMargin:1
                anchors.topMargin:1
                anchors.bottomMargin:1                                 
                fillMode: Image.PreserveAspectCrop
                visible: false
                source: "../image/backGround.png"
            }
            Rectangle {
                id: imageMask
                anchors.fill: parent
                anchors.leftMargin:1
                anchors.rightMargin:1
                anchors.topMargin:1
                anchors.bottomMargin:1
                radius: 12
                visible: false  // 遮罩图形隐藏
                
            }
            OpacityMask {
                anchors.fill: parent
                anchors.leftMargin:1
                anchors.rightMargin:1
                anchors.topMargin:1
                anchors.bottomMargin:1
                source: img
                maskSource: imageMask 
            }
            color: "transparent"
            radius: 12
            border.color: Qt.rgba(255/255,255/255,255/255,0.3)
            Rectangle
            {
                anchors.fill:parent
                anchors.leftMargin:1
                anchors.rightMargin:1
                anchors.topMargin:1
                anchors.bottomMargin:1
                color: Qt.rgba(9/255,12/255,20/255,0.7)
                radius: 12
            }                        
        }  
        contentItem:CalcInfo
            {
                id:calcItem
            } 
    }   
    function openDioalog(jsonInfo)
    {       
        diglog.open()
        // 自定义属性调用
        calcItem.setCurOptionListInfo(jsonInfo)
    }
}