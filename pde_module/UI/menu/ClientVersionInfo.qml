import QtQuick
import QtQuick.Controls

Item
{
    anchors.fill:parent
    Rectangle
    {
        id:titleArea
        width: parent.width
        height: 56
        color: Qt.rgba(255/255,255/255,255/255,0.05)
        topLeftRadius:12
        topRightRadius:12
        Image
        {
            width: 24
            height: 24
            anchors.verticalCenter:parent.verticalCenter
            anchors.right:parent.right
            anchors.rightMargin:24
            source: "../../image/wndClose"
            MouseArea
            {
                anchors.fill:parent
                hoverEnabled: true
                cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                onClicked: 
                {                
                    diglog.close()
                    closeCurDiglog()                
                }
            }
        }                    
    }
    Rectangle
    {
        id:splitRect
        anchors.top:titleArea.bottom
        width: parent.width
        height: 1
        color: Qt.rgba(255/255,255/255,255/255,0.1)
    }
    Column
    {
        anchors.left:parent.left
        anchors.right:parent.right
        anchors.top:splitRect.bottom
        anchors.bottom:parent.bottom
        topPadding: 40
        bottomPadding: 50
        spacing: 8
        Image
        {
            width: 50
            height: 50
            anchors.horizontalCenter:parent.horizontalCenter
            antialiasing: true
            smooth: true
            source: "../../image/logo_temprary.png"
            mipmap: true
        }
        Item
        {
            id:spaceItem
            width: parent.width
            height: 1    
        }
        Text
        {
            id:clientTitleText
            font.pixelSize:14
            color: "#FFF"
            font.family:"微软雅黑"
            anchors.horizontalCenter:parent.horizontalCenter
            text:"UnitaryLab - "+qsTr("Quantum PDE solver") // 量子PDE求解器
        }
        Text
        {
            id:versionText
            font.pixelSize:14
            color: Qt.rgba(1,1,1,0.7)
            font.family:"微软雅黑"
            anchors.horizontalCenter:parent.horizontalCenter
            text:"v1.0.0 (20251011)"
        }
        Text
        {
            id:companyText
            font.pixelSize:12
            color: Qt.rgba(1,1,1,0.7)
            font.family:"微软雅黑"
            anchors.horizontalCenter:parent.horizontalCenter
            text:"UnitaryLab Quantum Technology Co., Ltd."
        }
    }
    Component.onCompleted: {
        versionText.text = OperateApi.getVersionInfo()
    }
}