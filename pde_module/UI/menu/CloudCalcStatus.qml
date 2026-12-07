import QtQuick
import QtQuick.Controls
Item
{
    id:calcStatusItem
    signal closeCurResultWidget()
    property real realValue: 0
    property alias maskColor:maskItem.color
    property int curStep:1
    property bool isShowBtn:false
    ListModel
    {
        id:processModel
    }
    Rectangle
    {
        id:maskItem
        anchors.fill:parent
        color: Qt.rgba(0,0,0,0.9)           
    }    
    CircleProcess
    {
        id:process
        anchors.horizontalCenter:parent.horizontalCenter
        anchors.top:parent.top
        anchors.topMargin:parent.height*0.2
        value: 0
    }  
    Column
    {
        id:column
        anchors.top:process.bottom
        anchors.topMargin:20
        height: isShowBtn ?implicitHeight : parent.height*0.3
        width: 250
        anchors.horizontalCenter:parent.horizontalCenter
        padding: 10
        spacing: 10
        add: Transition {
            NumberAnimation { 
                property: "opacity"; 
                from: 0; to: 1; 
                duration: 500 
            }
            NumberAnimation { 
                property: "y"; 
                from: column.height;  // 从容器底部开始
                duration: 500 
            }
        }
        Repeater
        {
            model:processModel
            delegate: 
            Item
            {              
                height: infoText.implicitHeight+10
                width: parent.width  
                Image
                {
                    width: 14
                    height: 14
                    anchors.verticalCenter:parent.verticalCenter
                    anchors.left:parent.left
                    source: if(msgType === 0 )
                    {
                        return "../../image/normalCheck.png"
                    }
                    else if(msgType === 1)
                    {
                         return "../../image/worningChecked.png"
                    }
                    else 
                    {
                        return "../../image/successChecked.png"
                    }
                } 
                Text
                {
                    id:infoText
                    font.family:"微软雅黑"
                    font.pixelSize:14
                    font.bold:false
                    anchors.verticalCenter:parent.verticalCenter
                    anchors.left:parent.left
                    anchors.leftMargin:14 + 12
                    anchors.right:parent.right
                    wrapMode: Text.WordWrap
                    color: msgType === 1 ? "#FF4D4F" : "#FFF"
                    text: msgInfo
                }          
            }
        }
    }  
    Item
    {
        anchors.top:column.bottom
        anchors.topMargin:20
        width: 250
        height: 40
        visible: isShowBtn
        anchors.horizontalCenter:parent.horizontalCenter
        Rectangle
        {
            width: 88
            height: 32
            color: "#0057FF"
            radius: 6
            anchors.verticalCenter:parent.verticalCenter
            anchors.right:parent.right
            anchors.rightMargin:40
            Text
            {
                font.family:"微软雅黑"
                font.pixelSize:14
                color: "#FFF"
                anchors.centerIn:parent
                text: qsTr("Recalculate")
            }
            MouseArea
            {
                anchors.fill:parent
                onClicked: 
                {
                    process.value = 0
                    realValue = 0
                    curStep = 1
                    isShowBtn = false
                    processModel.clear()
                    OperateApi.reUploadQuantumMachineByPlatform()
                }
            }
        }
        Rectangle
        {
            width: 65
            height: 32
            color: "transparent"
            border.color:Qt.rgba(255/255,255/255,255/255,0.36)
            radius: 6
            anchors.verticalCenter:parent.verticalCenter
            anchors.left:parent.left
            anchors.leftMargin:40
            Text
            {
                font.family:"微软雅黑"
                font.pixelSize:14
                color: "#FFF"
                anchors.centerIn:parent
                text: qsTr("Exit")
            }
            MouseArea
            {
                anchors.fill:parent
                onClicked: 
                {                    
                    closeCurResultWidget()
                }
            }
        }
    }      
    Timer
    {
        id:closeTimer
        repeat:false
        interval: 2000
        onTriggered:
        {
            closeCurResultWidget()
        }
    }
    Timer
    {
        id:conutTimer
        interval:500
        repeat:true
        onTriggered:
        {
            if(curStep < 4)
            {
                realValue +=10
            }
            else
            {
                realValue += 1
            }                       
            if(realValue >= 98)
            {
                realValue = 100
                conutTimer.stop()
            }
            process.value = realValue
        }
    }
    function setProcessInfo(msgType,msgInfo,processStep)
    {         
        curStep = processStep                            
        if(msgType === 3)
        {
            closeTimer.start()
            return
        }   
        if(processStep === 1 && msgType === 0)
        {
            conutTimer.start()
        }             
        var isFind = false
        for(var i = 0 ; i < processModel.count ; i++)
        {
            if(processModel.get(i).step === processStep)
            {
                isFind = true
                processModel.get(i).msgInfo = msgInfo
                processModel.get(i).msgType = msgType 
                if(msgType === 1)
                {
                    isShowBtn = true
                    conutTimer.stop()
                }                                        
                break
            }
        }
        if(!isFind)
        {           
            processModel.append({"msgInfo":msgInfo,"msgType":msgType,"step":processStep})
        }
        if(processStep === 4 && msgType === 2)
        {
            conutTimer.stop
            process.value = 100
        } 
    }
}