import QtQuick
import QtQuick.Controls
import Qt5Compat.GraphicalEffects
Item
{
    id:operateDialog
    signal closeCurDiglog()
    property bool isMask:true
    property alias isMaskClick:maskItemMouse.enabled
    property bool isBackgroundImage:true
    property alias maskColor:maskItem.color
    property int statusInfo:0
    property string contentInfo:""
    property string titleName:""
    property string operateType:""
    property string algorithmPath:""
    property string equationType:""
    ListModel 
    {
        id:btnModel
    }
    Rectangle
    {
        id:maskItem
        visible: isMask
        anchors.fill:parent
        color: Qt.rgba(0,0,0,0.6)
        MouseArea
        {
            id:maskItemMouse
            anchors.fill:parent
            propagateComposedEvents: false
            enabled: true
            onClicked:function(mouse) 
            {                
                dialog.close() 
                closeCurDiglog() 
                mouse.accepted = true                          
            }
        }
    } 
    Dialog
    {
        id:dialog
        parent: operateDialog
        anchors.centerIn:parent
        modal: true
        width: 500
        height: Math.max(contentCol.implicitHeight,200) 
        closePolicy:Popup.NoAutoClose
        padding: 0
        // 自定义背景
        background: Rectangle {
            Image
            {
                id:backImg
                anchors.fill:parent  
                anchors.leftMargin:1
                anchors.rightMargin:1
                anchors.topMargin:1
                anchors.bottomMargin:1                                                
                fillMode: Image.Pad
                verticalAlignment: Image.AlignHCenter
                horizontalAlignment: Image.AlignHCenter
                visible: false
                source: "../../image/backGround.png"
            }
            Rectangle {
                id: backMask
                anchors.fill: parent
                anchors.leftMargin:1
                anchors.rightMargin:1
                anchors.topMargin:1
                anchors.bottomMargin:1
                radius: 20
                visible: false  // 遮罩图形隐藏
                
            }
            OpacityMask {
                anchors.fill: parent
                anchors.leftMargin:1
                anchors.rightMargin:1
                anchors.topMargin:1
                anchors.bottomMargin:1
                source: backImg
                maskSource: backMask 
            }
            color: "transparent"
            radius: 20
            border.color: Qt.rgba(255/255,255/255,255/255,0.3)
            Rectangle
            {
                anchors.fill:parent
                anchors.leftMargin:1
                anchors.rightMargin:1
                anchors.topMargin:1
                anchors.bottomMargin:1
                color: Qt.rgba(9/255,12/255,20/255,0.7)
                radius: 20
            }                        
        }  
        contentItem: Item {  
            Column
            {
                id:contentCol
                anchors.fill:parent
                leftPadding: 24
                rightPadding: 24
                topPadding: 24
                bottomPadding: 16
                spacing: 10
                Item
                {
                    width: parent.width -48
                    height: 40
                    Image
                    {
                        width: 32
                        height: 32
                        anchors.left:parent.left
                        anchors.verticalCenter:parent.verticalCenter
                        source: if(statusInfo === 0)
                        {
                            return "../../image/infoShow.png"
                        }
                        else if(statusInfo === 1)
                        {
                            return "../../image/request.png"
                        }
                        else
                        {
                            return "../../image/warningRed.png"
                        }
                    }
                    Text
                    {
                        font.family:"微软雅黑"
                        font.pixelSize:16
                        text: titleName
                        color: "#FFF"
                        anchors.left:parent.left
                        anchors.leftMargin:32+16
                        anchors.verticalCenter:parent.verticalCenter
                    }
                }
                Item
                {
                    width: parent.width-48
                    height: Math.max(contentArea.implicitHeight,60)                   
                    TextArea
                    {
                        id:contentArea
                        height: parent.height 
                        anchors.left:parent.left
                        anchors.leftMargin:32+15
                        anchors.right:parent.right 
                        padding: 0                          
                        color: Qt.rgba(255/255,255/255,255/255,0.7)
                        wrapMode: TextArea.Wrap
                        font.pixelSize: 14   
                        selectByMouse:true                        
                        // 自定义背景
                        background: Rectangle {
                            color: "transparent"
                            border.color:"transparent" 
                            border.width: 1
                            radius: 4
                        } 
                        text: contentInfo
                    }
                }
                Item
                {
                    width: parent.width -48
                    height: 40
                    Row
                    {
                        spacing: 10
                        width: parent.width
                        layoutDirection: Qt.RightToLeft
                        anchors.verticalCenter:parent.verticalCenter
                        Repeater
                        {
                            model: btnModel
                            delegate: Rectangle
                            {
                                id:perBtnRect
                                width: 65
                                height: 32
                                radius: 6
                                anchors.verticalCenter:parent.verticalCenter
                                color: if(index === 0)
                                {
                                    return perOperateMouse.containsMouse ? "#1967FF": "#0057FF"
                                }
                                else
                                {
                                    return perOperateMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1): "transparent"
                                } 
                                border.color: if(index > 0)
                                {
                                    return perOperateMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.46): Qt.rgba(255/255,255/255,255/255,0.36)
                                } 
                                else
                                {
                                    return "transparent"
                                }                              
                                Text
                                {
                                    anchors.centerIn:parent
                                    font.family:"微软雅黑"
                                    font.pixelSize:14
                                    color: "#FFF"
                                    text: btnName
                                }
                                Behavior on color
                                {
                                    ColorAnimation
                                    {
                                        duration: 200
                                    }
                                }
                                Behavior on border.color
                                {
                                    ColorAnimation
                                    {
                                        duration: 200
                                    }
                                }
                                Behavior on scale
                                {
                                    NumberAnimation
                                    {
                                        duration: 200
                                    }
                                }
                                MouseArea
                                {
                                    id:perOperateMouse
                                    hoverEnabled: true
                                    anchors.fill:parent
                                    cursorShape:Qt.PointingHandCursor
                                    onEntered: 
                                    {
                                        perBtnRect.scale = 1.02
                                    }
                                    onExited: 
                                    {
                                        perBtnRect.scale = 1.0
                                    }
                                    onClicked: 
                                    {
                                        if(operateType === "closeClient")
                                        {
                                            if(btnType === "close")
                                            {
                                                OperateApi.exitApp()
                                            }
                                            else if(btnType === "cancel")
                                            {
                                                dialog.close() 
                                                closeCurDiglog() 
                                            }
                                        }
                                        else if(operateType === "deleteCustomEquation")
                                        {
                                            if(btnType === "delete")
                                            {
                                                // 删除文件夹中的所有文件
                                                var files = backend.getPythonFiles(algorithmPath) || []            
                                                for (var i = 0; i < files.length; i++) {
                                                    var filePath = joinPath(algorithmPath, files[i])
                                                    if (backend.pathExists(filePath)) {                                                       
                                                        backend.deleteFile(filePath)
                                                    }
                                                }
                                                
                                                // 删除其他常见文件
                                                var commonFiles = ["parameters.json", "README.md", "base_plugin.py"]
                                                for (var j = 0; j < commonFiles.length; j++) {
                                                    var commonFilePath = joinPath(algorithmPath, commonFiles[j])
                                                    if (backend.pathExists(commonFilePath)) {                                                       
                                                        backend.deleteFile(commonFilePath)
                                                    }
                                                }
                                                
                                                // 尝试删除空文件夹
                                                if (backend.removeEmptyDirectory) {
                                                    console.log("Trying to remove empty directory")
                                                    var emptyDirDeleted = backend.removeEmptyDirectory(algorithmPath)                                                                  
                                                } 
                                                
                                                // 从配置文件中删除对应的方程数据
                                                OperateApi.deleteCustomEquationFromConfig(equationType)
                                                
                                                closeCurDiglog() 
                                            }
                                            else if(btnType === "cancel")
                                            {
                                                dialog.close() 
                                                closeCurDiglog() 
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }        
    }
    function normalizePath(p) {
        if (!p) return "";
        return ("" + p).replace(/\\/g, "/"); 
    }
    function joinPath(a, b) {
        var as = normalizePath(a)
        var bs = normalizePath(b)
        if (!as) return bs
        if (!bs) return as
        if (as.endsWith("/")) return as + bs
        return as + "/" + bs
    }
    function setOperateJson(jsonStr)
    {
        dialog.open()
        var obj = JSON.parse(jsonStr)
        titleName = obj.tileName
        operateType =obj.type
        statusInfo = obj.status
        contentInfo = obj.content
        var btnList = obj.btnList
        for(var i = 0; i < btnList.length; i++)
        {
            var btnName = btnList[i].btnName
            var btnType = btnList[i].btnType
            btnModel.append({"btnName":btnName,"btnType":btnType})
        }
    }      
}