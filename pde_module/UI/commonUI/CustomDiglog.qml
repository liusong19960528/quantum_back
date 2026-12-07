import QtQuick
import QtQuick.Controls
import Qt5Compat.GraphicalEffects
Item
{
    id:customDialog
    signal closeCurDiglog()
    property bool isMask:true
    property alias isMaskClick:maskItemMouse.enabled
    property bool isCloseDiglog:true
    property bool isBackgroundImage:true
    property alias maskColor:maskItem.color
    property alias dilogWidth:diglog.width
    property alias diglogHeight:diglog.height
    property int dialogRadius:12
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
            enabled: true
            propagateComposedEvents: false
            hoverEnabled: false
            onClicked:function(mouse) 
            {           
                if(isCloseDiglog)  
                {
                    diglog.close()
                    closeCurDiglog()  
                }                  
                mouse.accepted = true              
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
                fillMode: Image.Pad
                verticalAlignment: Image.AlignTop
                visible: false
                source: "../../image/backGround.png"
            }
            Rectangle {
                id: imageMask
                anchors.fill: parent
                anchors.leftMargin:1
                anchors.rightMargin:1
                anchors.topMargin:1
                anchors.bottomMargin:1
                radius: dialogRadius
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
            radius: dialogRadius
            border.color: Qt.rgba(255/255,255/255,255/255,0.3)
            Rectangle
            {
                anchors.fill:parent
                anchors.leftMargin:1
                anchors.rightMargin:1
                anchors.topMargin:1
                anchors.bottomMargin:1
                color: Qt.rgba(9/255,12/255,20/255,0.7)
                radius: dialogRadius
            }                        
        }  
        contentItem: Item { id: dialogContent } 
    }   
    function openDioalog(jsonInfo,isZh)
    {       
        diglog.open()
        // 自定义属性调用
        let component = Qt.createComponent("../menu/CalcInfo.qml");
        if (component.status === Component.Ready) {
            const calcItem = component.createObject(dialogContent, {});           
            calcItem.setCurOptionListInfo(jsonInfo,isZh)
        }         
    }
    function updateCalcDiglogInfo(jsonInfo,isZh)
    {
        if(dialogContent.children.length !== 0)
        {
            dialogContent.children[0].setCurOptionListInfo(jsonInfo,isZh)
        } 
    }
    function openAuthorizationDialog(isZh)
    {
        diglog.open()
        let component = Qt.createComponent("../menu/Authorization.qml");
        if (component.status === Component.Ready) {
            var macCode = OperateApi.getMacInfo()
            const calcItem = component.createObject(dialogContent, {"curMacCode":macCode,"curIsZh":isZh});  
        }  
    }
    function openClientVersionInfo()
    {
        diglog.open()
        let component = Qt.createComponent("../menu/ClientVersionInfo.qml");
        if (component.status === Component.Ready) {
            const calcItem = component.createObject(dialogContent, {});  
        }
    }
    function openCloudCalcDialog(jsonInfo,isZh)
    {
        diglog.open()
        // 自定义属性调用
        let component = Qt.createComponent("../menu/CloudCalc.qml");
        if (component.status === Component.Ready) {
            const calcItem = component.createObject(dialogContent, {});  
            var initCloudJson = OperateApi.getCloudInitInfo()        
            calcItem.setCurCalcInfo(jsonInfo,initCloudJson,isZh)
        }  
    }
    function setCloudRunningInfo(jsonStr,runningList)
    {
        if(dialogContent.children.length !== 0)
        {
            dialogContent.children[0].setCurComputerInfo(jsonStr,runningList)
        }      
    }
}