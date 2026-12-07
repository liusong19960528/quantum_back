import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import "../commonUI"
Item
{
    property bool curIsZh :true
    property string curMacCode:""
    anchors.fill:parent
    property bool isSuccess:true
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
            visible: false
            MouseArea
            {
                anchors.fill:parent
                hoverEnabled: true
                enabled: false
                cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                onClicked: 
                {                
                    diglog.close()
                    closeCurDiglog()                
                }
            }
        }
        Text
        {
            id:titelText
            font.pixelSize:16
            font.bold:true
            color: "#FFF"          
            font.family:"微软雅黑"
            anchors.horizontalCenter:parent.horizontalCenter
            anchors.bottom:parent.bottom
            anchors.bottomMargin:16 
            text: qsTr("software authorization")  // 软件授权                 
            horizontalAlignment: Text.AlignHCenter 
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
        anchors.top:splitRect.bottom
        anchors.left:parent.left
        anchors.right:parent.right
        anchors.bottom:parent.bottom
        spacing: 16
        leftPadding: 24
        rightPadding: 24
        topPadding: 16
        bottomPadding: 16
        Item
        {
            width: parent.width
            height: macInfoTitle.implicitHeight + 8 + macValueRect.height
            Text
            {
                id:macInfoTitle
                color: "#FFF"
                font.pixelSize:14        
                font.family:"微软雅黑"
                text: qsTr("mac code")
                anchors.left:parent.left
                anchors.top:parent.top
            }
            Text
            {
                color: Qt.rgba(255/255,255/255,255/255,0.4)
                font.pixelSize:14        
                font.family:"微软雅黑"
                text: qsTr("please copy the mac code to administrators")
                anchors.left:macInfoTitle.right
                anchors.leftMargin:16
                anchors.top:parent.top
            }
            Rectangle
            {        
                id:macValueRect                      
                anchors.top:macInfoTitle.bottom
                anchors.topMargin:8
                anchors.left:parent.left
                width: parent.width -48- 65 -8
                height: 38
                radius: 6
                color: Qt.rgba(255/255,255/255,255/255,0.07)
                Text
                {
                    id:macValueInput
                    anchors.left:parent.left
                    anchors.right:parent.right
                    anchors.leftMargin:10
                    anchors.rightMargin:10
                    elide: Qt.ElideRight
                    anchors.verticalCenter:parent.verticalCenter
                    font.family:"微软雅黑"
                    font.pixelSize:14
                    color: "#FFF"  
                    text: curMacCode                                                  
                }                                                   
            }
            Rectangle
            {
                width: 65
                height: 38
                anchors.left:macValueRect.right
                anchors.leftMargin: 8
                anchors.top:macInfoTitle.bottom
                anchors.topMargin:8
                radius: 6
                color: "transparent"
                border.color:Qt.rgba(255/255,255/255,255/255,0.3)
                Text
                {
                    font.family:"微软雅黑"
                    font.pixelSize:14
                    color: "#FFF" 
                    text: qsTr("copy")
                    anchors.centerIn:parent
                }
                MouseArea
                {
                    anchors.fill:parent
                    onClicked: 
                    {
                        OperateApi.copyToClip(curMacCode)
                        showMsg(0,qsTr("Successfully copied"))
                    }
                }
            }
        }
        Item
        {
            width: parent.width
            height: authorizationTitle.implicitHeight + 8 + authorizationRect.height
            Text
            {
                id:authorizationTitle
                font.family:"微软雅黑"
                font.pixelSize:14                               
                color: "#FFF"
                text: qsTr("Invitation code")
            }
            Rectangle
            {
                id:authorizationRect                               
                anchors.top:authorizationTitle.bottom
                anchors.topMargin:8
                width: parent.width -48
                height: 38
                radius: 6
                color: Qt.rgba(255/255,255/255,255/255,0.07)
                TextField
                {
                    id:authorizationInput
                    anchors.fill:parent
                    anchors.leftMargin:10
                    anchors.rightMargin:10
                    placeholderText: qsTr("Please enter the invitation code provided by the administrator")
                    placeholderTextColor: Qt.rgba(255/255,255/255,255/255,0.25)
                    font.family:"微软雅黑"
                    font.pixelSize:14
                    color: "#FFF"
                    background: Rectangle
                    {
                        color: "transparent"
                    }                                   
                }
                border.color:if(isSuccess) 
                {
                    return authorizationInput.activeFocus ? "#0057FF":"transparent"                                    
                }  
                else
                {
                    return "#FF4D4F" 
                }                                    
            } 
            Text
            {
                visible: !isSuccess
                anchors.top:authorizationRect.bottom
                anchors.topMargin:1
                color:"#FF4D4F"
                font.family:"微软雅黑"
                font.pixelSize:14  
                text: qsTr("Invitation code error, please contact the administrator")
            }                          
        }
        Item
        {
            height: 40
            width: parent.width
            Rectangle
            {
                width: 95
                height: 32
                color: checkMouse.containsMouse? "#1967FF" : "#0057FF"
                radius: 6
                anchors.right:parent.right 
                anchors.rightMargin:24+ 24
                anchors.bottom:parent.bottom
                Text
                {
                    font.family:"微软雅黑"
                    font.pixelSize:14                               
                    color: "#FFF"
                    text: qsTr("checking")
                    anchors.centerIn:parent
                }
                MouseArea
                {
                    id:checkMouse
                    anchors.fill:parent
                    hoverEnabled: true
                    onClicked: 
                    {
                        if(authorizationInput.text === "") 
                        {
                            showMsg(1,qsTr("Please input authorization code first"))
                            return
                        }
                        var infoList = OperateApi.judgeAuthorization(authorizationInput.text,curIsZh)
                        if(infoList.length !== 2) return
                        if(infoList[0])
                        {
                            isSuccess = true
                            diglog.close()
                            closeCurDiglog() 
                        }
                        else
                        {
                            isSuccess = false
                        }  
                    }
                }
            }
            Rectangle
            {
                width: 95
                height: 32
                color: exitAppMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1): "transparent"
                border.color: exitAppMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.46): Qt.rgba(255/255,255/255,255/255,0.36)
                radius: 6
                anchors.right:parent.right
                anchors.rightMargin: 95 + 16 + 24 + 24
                anchors.bottom:parent.bottom
                Text
                {
                    font.family:"微软雅黑"
                    font.pixelSize:14                               
                    color: "#FFF"
                    text: qsTr("exit")
                    anchors.centerIn:parent
                }
                MouseArea
                {
                    id:exitAppMouse
                    anchors.fill:parent
                    hoverEnabled: true
                    onClicked: 
                    {
                        OperateApi.exitApp()
                    }
                }
            }
        }
    }
}