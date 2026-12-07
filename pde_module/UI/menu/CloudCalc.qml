import QtQuick
import QtQuick.Controls
import "../commonUI"
Item
{
    anchors.fill:parent
    property string calcHamiltonianDes:""
    property string calcHamiltonianName:""
    property var curOptionInfoList:[]
    property string curIsZh :"zh"
    property int  curPlatIndex:-1            // 平台选择
    property string curDevicesInfo:""
    property string curComputerCode:""       // 设备选择
    property string curComputerName:""
    property bool isMapping:false
    clip: true
    ListModel
    {
        id:cloudPlatformModel                 // 服务平台
    }
    ListModel
    {
        id:optionListModel                   // 计算参数信息
    }
    ListModel
    {
        id:quantumMachineModel              // 量子计算机model
    }
    ListModel
    {
        id:simulatorModel                  //  仿真机model
    }   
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
            text: qsTr("cloud calculation")  // 计算信息                 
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
    // 显示区域
    Item
    {
        width: parent.width
        anchors.top:splitRect.bottom
        anchors.bottom:operateItem.top
        SwipeView
        {
            id:cloudStepView
            anchors.fill:parent
            currentIndex: 0   
            interactive: false      
            Item
            {
                id:step_01 
                Rectangle
                {
                    width: 2
                    height: 16
                    anchors.left:parent.left
                    anchors.leftMargin:24
                    anchors.top:parent.top
                    color: "#0057FF"
                    anchors.topMargin:18
                }
                Text
                {
                    id:platformTitle
                    font.family:"微软雅黑"
                    font.pixelSize:14
                    font.bold:true
                    color: "#FFF"
                    anchors.left:parent.left
                    anchors.leftMargin:34
                    anchors.top:parent.top
                    anchors.topMargin:16
                    text: qsTr("platform service")
                }
                GridView
                {
                    id:platformGridview
                    anchors.left:parent.left
                    anchors.leftMargin:24
                    anchors.right:parent.right
                    anchors.rightMargin:22                   
                    anchors.top:platformTitle.bottom
                    anchors.topMargin:10
                    anchors.bottom:parent.bottom                    
                    model: cloudPlatformModel
                    cellWidth: 323 + 14
                    cellHeight: 252 + 16
                    clip: true
                    delegate: Rectangle
                    {
                        id:perPlatformRect
                        width: 325
                        height: 252
                        radius: 8
                        color: selected ? Qt.rgba(255/255,255/255,255/255,0.15) : Qt.rgba(255/255,255/255,255/255,0.05)
                        border.color:selected ? "#1677FF" : "transparent"
                        Rectangle
                        {
                            anchors.left:parent.left
                            anchors.leftMargin:18
                            anchors.right:parent.right
                            anchors.rightMargin:18
                            anchors.top:parent.top
                            anchors.topMargin:18
                            anchors.bottom:parent.bottom
                            anchors.bottomMargin:50
                            radius: 8
                            color: Qt.rgba(255/255,255/255,255/255,0.05)
                            Image
                            {                               
                                fillMode: Image.PreserveAspectFit
                                anchors.fill:parent
                                source: platform_image
                                Text
                                {
                                    visible: platform_type === "--"
                                    anchors.centerIn:parent
                                    horizontalAlignment: Text.AlignHCenter
                                    color: "#FFF"
                                    font.family:"微软雅黑"
                                    font.pixelSize:14
                                    text: qsTr("Please look forward")
                                }
                            }
                        }
                        
                        Text
                        {
                            width: parent.width
                            anchors.bottom:parent.bottom
                            anchors.bottomMargin:18
                            horizontalAlignment: Text.AlignHCenter
                            color: "#FFF"
                            font.family:"微软雅黑"
                            font.pixelSize:14
                            text: platform_name
                        }
                        MouseArea
                        {
                            anchors.fill:parent
                            hoverEnabled: true
                            onClicked: 
                            {
                                if(platform_type === "--") return
                                for(var i = 0 ; i < cloudPlatformModel.count ; i++)
                                {
                                    cloudPlatformModel.get(i).selected = false
                                }
                                selected = true
                                curPlatIndex = index
                                curDevicesInfo = devices
                            }
                        }
                    }
                }            
                VerticalScrollBar
                {
                    scrollView:platformGridview
                    barWidth:8
                    barRadius:4
                    anchors.right:parent.right
                    anchors.rightMargin:2
                }
            }
            Item
            {
                id:step_02 
                Rectangle
                {
                    width: 2
                    height: 16
                    anchors.left:parent.left
                    anchors.leftMargin:24
                    anchors.top:parent.top
                    color: "#0057FF"
                    anchors.topMargin:18
                }
                Text
                {
                    id:apiTokenTitle
                    font.family:"微软雅黑"
                    font.pixelSize:14
                    font.bold:true
                    color: "#FFF"
                    anchors.left:parent.left
                    anchors.leftMargin:34
                    anchors.top:parent.top
                    anchors.topMargin:16
                    text: qsTr("API key")
                } 
                Rectangle
                {
                    anchors.top:apiTokenTitle.bottom
                    anchors.topMargin:10
                    anchors.left:parent.left
                    anchors.leftMargin:24
                    anchors.right:parent.right
                    anchors.rightMargin:24
                    radius: 8
                    height: tokenLabel.height + 16 + 8 + 16 + textAreaInfoRect.height
                    color: Qt.rgba(255/255,255/255,255/255,0.05)
                    Text
                    {
                        id:tokenLabel
                        font.family:"微软雅黑"
                        font.pixelSize:14
                        color: "#FFF"
                        anchors.left:parent.left
                        anchors.leftMargin:16
                        anchors.top:parent.top
                        anchors.topMargin:16
                        text: qsTr("token:")
                    }
                    Rectangle
                    {
                        id:textAreaInfoRect
                        anchors.top:tokenLabel.bottom
                        anchors.topMargin:8
                        anchors.left:parent.left
                        anchors.leftMargin:16
                        anchors.right:parent.right
                        anchors.rightMargin:16
                        radius: 8
                        height: Math.max(200,multiLineInput.implicitHeight)
                        color: Qt.rgba(255/255,255/255,255/255,0.1)
                        border.color: multiLineInput.activeFocus ? Qt.rgba(255/255,255/255,255/255,0.3) :"transparent"
                        TextArea {
                            id: multiLineInput
                            anchors {
                                fill: parent
                                margins: 10
                            }                            
                            placeholderText: qsTr("please input")
                            placeholderTextColor: Qt.rgba(255/255,255/255,255/255,0.3)
                            color: "#FFF"
                            wrapMode: TextArea.Wrap
                            font.pixelSize: 14                           
                            // 自定义背景
                            background: Rectangle {
                                color: "transparent"
                                border.color:"transparent" 
                                border.width: 1
                                radius: 4
                            }
                            onTextChanged: 
                            {
                                if(textAreaInfoRect.height >= 440) return
                                textAreaInfoRect.height = Math.max(200,multiLineInput.implicitHeight+20)                               
                            }
                        }
                    }
                }              
            }
            Item
            {
                id:step_03  
                property int curMachineType:0
                property int curWidget:0
                Row
                {
                    id:machineTitleRow
                    height: 32
                    anchors.left:parent.left
                    anchors.leftMargin:24
                    anchors.top:parent.top
                    anchors.topMargin:10
                    anchors.right:parent.right
                    anchors.rightMargin:20
                    spacing: 10
                    Rectangle
                    {
                        height: 32
                        width: realMachineTitle.implicitWidth + 20
                        color: "transparent"
                        Text
                        {
                            id:realMachineTitle
                            font.family:"微软雅黑"
                            font.pixelSize:14
                            font.bold:true
                            color: "#FFF"
                            anchors.centerIn:parent
                            text:qsTr("Quantum machine")
                        }
                        Rectangle
                        {
                            visible: step_03.curMachineType === 0
                            width: parent.width
                            anchors.bottom:parent.bottom
                            color: "#0057FF"
                            height: 2
                        }
                        MouseArea
                        {
                            anchors.fill:parent
                            onClicked: 
                            {
                                if(step_03.curMachineType === 0) return
                                step_03.curMachineType = 0
                            }
                        }
                    }
                    Rectangle
                    {
                        height: 32
                        width: simulatorTitle.implicitWidth + 20
                        color: "transparent"
                        Text
                        {
                            id:simulatorTitle
                            font.family:"微软雅黑"
                            font.pixelSize:14
                            font.bold:true
                            color: "#FFF"
                            anchors.centerIn:parent
                            text: qsTr("Simulator")
                        }
                        Rectangle
                        {
                            visible: step_03.curMachineType === 1
                            width: parent.width
                            anchors.bottom:parent.bottom
                            color: "#0057FF"
                            height: 2
                        }
                        MouseArea
                        {
                            anchors.fill:parent
                            onClicked: 
                            {
                                if(step_03.curMachineType === 1) return
                                step_03.curMachineType = 1
                            }
                        }
                    }
                } 
                Item
                {
                    id:step_03_loading
                    visible: step_03.curWidget === 0
                    anchors.top:machineTitleRow.bottom
                    anchors.topMargin:10
                    anchors.left:parent.left
                    anchors.leftMargin:24
                    anchors.right:parent.right
                    anchors.rightMargin:24
                    anchors.bottom:parent.bottom
                    AnimatedImage {
                        id: step_03View
                        source: "../../image/loading.gif" 
                        width: 60
                        height: 60
                        anchors.centerIn: parent
                        fillMode: Image.PreserveAspectFit  // 保持比例
                    }
                    Text
                    {
                        font.family:"微软雅黑"
                        font.bold:false
                        font.pixelSize:14
                        color: "#FFF"
                        text: qsTr("Loading Data...")
                        anchors.horizontalCenter:parent.horizontalCenter
                        anchors.top:step_03View.bottom
                        anchors.topMargin:16
                    }
                }
                Item
                {
                    id:step_03_emptyItem
                    visible:step_03.curMachineType === 0 && quantumMachineModel.count === 0 && step_03.curWidget === 1  ||  step_03.curMachineType === 1 && simulatorModel.count === 0 && step_03.curWidget === 1                  
                    anchors.top:machineTitleRow.bottom
                    anchors.topMargin:10
                    anchors.left:parent.left
                    anchors.leftMargin:24
                    anchors.right:parent.right
                    anchors.rightMargin:24
                    anchors.bottom:parent.bottom
                    Image {
                        id: step_03EmptyImage
                        source: "../../image/normalEmpty.png" 
                        width: 240
                        height: 240
                        anchors.horizontalCenter:parent.horizontalCenter
                        anchors.top:parent.top
                        anchors.topMargin:parent.height*0.1
                        fillMode: Image.PreserveAspectFit  // 保持比例
                    }
                    Text
                    {
                        font.family:"微软雅黑"
                        font.bold:false
                        font.pixelSize:14
                        color: "#FFF"
                        text: qsTr("No data")
                        anchors.horizontalCenter:parent.horizontalCenter
                        anchors.top:step_03EmptyImage.bottom
                    }
                }
                ListView
                {
                    id:devicesView
                    visible: step_03.curWidget === 1
                    anchors.top:machineTitleRow.bottom
                    anchors.topMargin:10
                    anchors.left:parent.left
                    anchors.leftMargin:24
                    anchors.right:parent.right
                    anchors.rightMargin:24
                    anchors.bottom:parent.bottom
                    model:step_03.curMachineType === 0 ? quantumMachineModel : simulatorModel
                    clip: true
                    spacing: 16
                    delegate: Rectangle
                    {
                        width: devicesView.width
                        height: deviceInfoCol.implicitHeight
                        radius: 8
                        color: selected ? Qt.rgba(255/255,255/255,255/255,0.15) : Qt.rgba(255/255,255/255,255/255,0.05)
                        border.color:selected ? "#1677FF" : "transparent"
                        Column
                        {
                            id:deviceInfoCol
                            anchors.fill:parent
                            spacing: 16
                            padding: 16
                            Text
                            {
                                font.family:"微软雅黑"
                                font.bold:true
                                font.pixelSize:14
                                color: "#2B99FF"
                                text: name_zh
                            }
                            Repeater
                            {
                                model: subNode
                                delegate: PerParam
                                {
                                    width:devicesView.width
                                    tempTitleText:paramName+"："
                                    tempValueText:paramValue
                                }
                            }
                        }
                        MouseArea
                        {
                            anchors.fill:parent
                            onClicked: 
                            {
                                for(var i = 0 ; i < quantumMachineModel.count; i++)
                                {
                                    quantumMachineModel.get(i).selected = false
                                }
                                for(var i = 0 ; i < simulatorModel.count; i++)
                                {
                                    simulatorModel.get(i).selected = false
                                }
                                selected = true
                                curComputerCode = computerCode
                                curComputerName = name_zh
                                isMapping = step_03.curMachineType === 0                              
                            }
                        }
                    }
                }
                VerticalScrollBar
                {
                    scrollView:devicesView
                    barWidth:8
                    barRadius:4
                    anchors.right:parent.right
                    anchors.rightMargin:2
                }            
            }
            Item
            {
                id:step_04
                Flickable
                {
                    id:optionListView                             
                    anchors.left:parent.left
                    anchors.leftMargin:24
                    anchors.right:parent.right
                    anchors.rightMargin:24
                    anchors.top:parent.top
                    anchors.topMargin:20
                    anchors.bottom:parent.bottom                   
                    contentHeight: colOption.implicitHeight
                    clip: true
                    focus: true
                    Column
                    {
                        id:colOption
                        anchors.fill:parent
                        spacing: 16
                        Repeater
                        {
                            model: optionListModel
                            delegate: Item
                            {
                                width: optionListView.width
                                height: perOptionCol.implicitHeight + perItemTitle.height + 8                   
                                Rectangle
                                {
                                    width: 2
                                    height: 16
                                    anchors.left:parent.left
                                    anchors.top:parent.top
                                    color: "#0057FF"
                                    anchors.topMargin:2
                                }
                                Text
                                {
                                    id:perItemTitle
                                    font.family:"微软雅黑"
                                    font.pixelSize:14
                                    font.bold:true
                                    color: "#FFF"
                                    anchors.left:parent.left
                                    anchors.leftMargin:10
                                    text: getItemTypeDes(itemType)
                                }
                                Rectangle
                                {
                                    width: parent.width
                                    height: perOptionCol.implicitHeight
                                    radius: 8
                                    color: Qt.rgba(255/255,255/255,255/255,0.05)
                                    anchors.left:parent.left
                                    anchors.top:perItemTitle.bottom
                                    anchors.topMargin:8
                                    Column
                                    {
                                        id:perOptionCol
                                        spacing: 16
                                        padding: 16
                                        // option大类
                                        PerParam
                                        {
                                            width:optionListView.width
                                            tempTitleText:qsTr("option type:") // 类型：
                                            tempValueText:itemName
                                        }
                                        // 哈密顿量
                                        PerParam
                                        {
                                            width:optionListView.width
                                            tempTitleText:calcHamiltonianDes+":"
                                            tempValueText:calcHamiltonianName
                                            visible:itemType.search("equation") !== -1
                                        }
                                        //参数
                                        Repeater
                                        {
                                            model: paramList
                                            delegate:PerParam
                                                {
                                                    width:optionListView.width
                                                    tempTitleText:description + "（"+paramName+"）："
                                                    tempValueText:value
                                                }
                                        }
                                        // 分割线（自定义函数区域前）
                                        Rectangle
                                        {
                                            visible: funcExpressionList.count > 0
                                            width: optionListView.width - 32
                                            height: 1
                                            color: Qt.rgba(255/255,255/255,255/255,0.1) 
                                        }
                                        // 函数表达式列表（支持多个函数）
                                        Repeater
                                        {
                                            model: funcExpressionList
                                            delegate: Column
                                            {
                                                width: optionListView.width
                                                spacing: 16
                                                // 函数表达式
                                                PerParam
                                                {
                                                    width: optionListView.width
                                                    tempTitleText: qsTr("function ") + funcName + ":"    // 函数
                                                    tempValueText: funcValue
                                                }
                                                // 自定义参数
                                                Repeater
                                                {
                                                    model: funcParList
                                                    delegate: PerParam
                                                    {
                                                        width: optionListView.width
                                                        tempTitleText: parName + ":"
                                                        tempValueText: parValue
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
                // 自定义竖直滚动条
                VerticalScrollBar
                {
                    scrollView:optionListView
                    barWidth:8
                    barRadius:4
                    anchors.right:parent.right
                    anchors.rightMargin:2
                }             
            }
            Item
            {
                id:step_05  
                Rectangle
                {
                    width: 2
                    height: 16
                    anchors.left:parent.left
                    anchors.leftMargin:24
                    anchors.top:parent.top
                    color: "#0057FF"
                    anchors.topMargin:18
                }
                Text
                {
                    id:taskConfigTitle
                    font.family:"微软雅黑"
                    font.pixelSize:14
                    font.bold:true
                    color: "#FFF"
                    anchors.left:parent.left
                    anchors.leftMargin:34
                    anchors.top:parent.top
                    anchors.topMargin:16
                    text: qsTr("task config")
                }  
                Rectangle
                {
                    anchors.top:taskConfigTitle.bottom
                    anchors.topMargin:10
                    anchors.left:parent.left
                    anchors.leftMargin:24
                    anchors.right:parent.right
                    anchors.rightMargin:24
                    radius: 8
                    height: 220
                    color: Qt.rgba(255/255,255/255,255/255,0.05)
                    Column
                    {
                        anchors.fill:parent
                        padding: 16
                        spacing: 16
                        Item
                        {
                            width: parent.width
                            height: taskNameTitleText.implicitHeight + 8 + taskNameValueRect.height
                            Text
                            {
                                id:taskNameTitleText
                                font.family:"微软雅黑"
                                font.pixelSize:14                               
                                color: "#FFF"
                                text: qsTr("Task name") + "*"
                            }
                            Rectangle
                            {
                                id:taskNameValueRect                               
                                anchors.top:taskNameTitleText.bottom
                                anchors.topMargin:8
                                width: parent.width -32
                                height: 38
                                radius: 6
                                color: Qt.rgba(255/255,255/255,255/255,0.07)
                                TextField
                                {
                                    id:taskNameValueInput
                                    anchors.fill:parent
                                    anchors.leftMargin:10
                                    anchors.rightMargin:10
                                    placeholderText: qsTr("Please input")
                                    placeholderTextColor: Qt.rgba(255/255,255/255,255/255,0.25)
                                    font.family:"微软雅黑"
                                    font.pixelSize:14
                                    color: "#FFF"
                                    background: Rectangle
                                    {
                                        color: "transparent"
                                    }                                   
                                }
                                border.color:taskNameValueInput.activeFocus ?"#0057FF" :"transparent"                                      
                            }                           
                        }
                        Item
                        {
                            width: parent.width
                            height: repeatedTitleText.implicitHeight + 8 + repeatedValueRect.height
                            Text
                            {
                                id:repeatedTitleText
                                font.family:"微软雅黑"
                                font.pixelSize:14                               
                                color: "#FFF"
                                text: qsTr("Number of repeated experiments") + "*"
                            }
                            Rectangle
                            {
                                id:repeatedValueRect                               
                                anchors.top:repeatedTitleText.bottom
                                anchors.topMargin:8
                                width: parent.width -32
                                height: 38
                                radius: 6
                                color: Qt.rgba(255/255,255/255,255/255,0.07)
                                TextField
                                {
                                    id:repeatedValueInput
                                    anchors.fill:parent
                                    anchors.leftMargin:10
                                    anchors.rightMargin:10
                                    placeholderText: qsTr("Please input")
                                    placeholderTextColor: Qt.rgba(255/255,255/255,255/255,0.25)
                                    font.family:"微软雅黑"
                                    font.pixelSize:14
                                    color: "#FFF"
                                    background: Rectangle
                                    {
                                        color: "transparent"
                                    }                                   
                                }
                                border.color:repeatedValueInput.activeFocus ?"#0057FF" :"transparent"                                      
                            }                           
                        }
                        Item
                        {
                            id:deepOptimizationItem
                            property bool isOpened : false
                            width: parent.width
                            height: 30       
                            Text
                            {
                                id: deepTitleText
                                text: qsTr("circuit optimization") // 类型*
                                font.family:"微软雅黑"
                                font.pixelSize:14
                                color: "#FFF"
                                anchors.verticalCenter:parent.verticalCenter
                            }
                            Image
                            {
                                anchors.left:deepTitleText.right
                                anchors.verticalCenter:parent.verticalCenter
                                anchors.leftMargin:6
                                width: 28
                                height: 16
                                source: deepOptimizationItem.isOpened ? "../../image/opendBtn.png":"../../image/closedBtn.png"
                            }
                            MouseArea
                            {
                                anchors.fill:parent
                                onClicked: 
                                {
                                    deepOptimizationItem.isOpened  = !deepOptimizationItem.isOpened
                                }
                            }
                        }
                    }
                }           
            }
        }
    }
    Item
    {       
        id:operateItem
        height: 70
        width: parent.width
        anchors.bottom:parent.bottom
        Row
        {
            anchors.fill:parent           
            layoutDirection: Qt.RightToLeft
            rightPadding: 24
            spacing: 16            
            Rectangle
            {
                width: 88
                height: 32
                color: "#0057FF"
                radius: 6 
                visible: cloudStepView.currentIndex === cloudStepView.count - 1
                anchors.verticalCenter:parent.verticalCenter              
                Text
                {
                    anchors.centerIn:parent
                    font.family:"微软雅黑"
                    font.pixelSize:14
                    text: qsTr("Run") // 开始计算
                    color: "#FFF"
                }
                MouseArea
                {
                    anchors.fill:parent
                    hoverEnabled: true                       
                    onClicked: 
                    {       
                        if(taskNameValueInput.text === "")
                        {
                            showMsg(1,qsTr("Please input task name first"))
                            return 
                        }   
                        if(repeatedValueInput.text === "")
                        {
                            showMsg(1,qsTr("Please input number of repeated experiments first"))
                            return 
                        }  
                        // 开始计算
                        const taskData = {
                            taskName:taskNameValueInput.text,
                            count:Number(repeatedValueInput.text),
                            machineName:curComputerName,
                            circuitOptimization:deepOptimizationItem.isOpened,
                            computerType:curComputerCode,
                            isMapping:isMapping
                        }   
                        isResultExpanded = true
                        OperateApi.uploadQuantumMachineByPlatform(curOptionInfoList,JSON.stringify(taskData),cloudPlatformModel.get(curPlatIndex).platform_type)                                                        
                        diglog.close()
                        closeCurDiglog()                
                    }
                }
            }
            Rectangle
            {
                width: 88
                height: 32
                color: "#0057FF"
                radius: 6 
                visible: cloudStepView.currentIndex < cloudStepView.count - 1  
                anchors.verticalCenter:parent.verticalCenter            
                Text
                {
                    anchors.centerIn:parent
                    font.family:"微软雅黑"
                    font.pixelSize:14
                    text: qsTr("next") // 下一步
                    color: "#FFF"
                }
                MouseArea
                {
                    anchors.fill:parent
                    hoverEnabled: true                       
                    onClicked: 
                    {       
                        if(cloudStepView.currentIndex === 0 && curPlatIndex === -1)
                        {
                            showMsg(1,qsTr("please choose one platform"))
                            return
                        }  
                        else if(cloudStepView.currentIndex === 1 && multiLineInput.text === "")
                        {
                            showMsg(1,qsTr("please input api key"))
                            return
                        } 
                        else if(curComputerCode === "" && cloudStepView.currentIndex === 2)
                        {
                            showMsg(1,qsTr("please choose one device for computation"))
                            return
                        }
                        if(cloudStepView.currentIndex === 1)  //加载当前的仿真机或量子计算机信息
                        {
                            step_03.curWidget = 0                           
                            OperateApi.getCurComputerList(cloudPlatformModel.get(curPlatIndex).platform_type,multiLineInput.text)                            
                        }   
                        else if(cloudStepView.currentIndex === 0)
                        {
                            var apiInfo = OperateApi.getLastApiKeyInfo(cloudPlatformModel.get(curPlatIndex).platform_type)
                            multiLineInput.text = apiInfo 
                        }                                                                                                     
                        cloudStepView.currentIndex = cloudStepView.currentIndex + 1
                    }
                }
            }
            Rectangle
            {
                width: 88
                height: 32
                color: "transparent"
                visible: cloudStepView.currentIndex !== 0
                anchors.verticalCenter:parent.verticalCenter
                border.color:Qt.rgba(255/255,255/255,255/255,0.36) 
                radius: 6               
                Text
                {
                    anchors.centerIn:parent
                    font.family:"微软雅黑"
                    font.pixelSize:14
                    text: qsTr("back") // 上一步
                    color: "#FFF"
                }
                MouseArea
                {
                    anchors.fill:parent
                    hoverEnabled: true                       
                    onClicked: 
                    {                                                                        
                        cloudStepView.currentIndex = cloudStepView.currentIndex - 1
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
                Text
                {
                    anchors.centerIn:parent
                    font.family:"微软雅黑"
                    font.pixelSize:14
                    text: qsTr("cancel") // 取消
                    color: "#FFF"
                }
                MouseArea
                {
                    anchors.fill:parent
                    hoverEnabled: true                       
                    onClicked: 
                    {                
                        diglog.close()
                        closeCurDiglog()                
                    }
                }
            }
        }
    }
    function setCurComputerInfo(jsonStr,runningList)
    {
        step_03.curWidget = 1
        simulatorModel.clear()
        quantumMachineModel.clear()
        if(runningList.length === 0)
        {
            return
        }
        var deviceList = JSON.parse(curDevicesInfo)       
        for(const deviceObj of deviceList)
        {
            var category = deviceObj.category     // 仿真机或量子计算的类型
            var name_zh = deviceObj.name_zh       
            var name_en = deviceObj.name_en
            var computerCode = deviceObj.computerCode           
            if(runningList.indexOf(computerCode) === -1) continue
            var device_type_zh = deviceObj.device_type_zh
            var device_type_en = deviceObj.device_type_en
            var qubits = deviceObj.qubits  
            var subNode = []  
            var selected = false
            if(computerCode === curComputerCode)
            {
                selected = true
            }                         
            if(category === "Simulator")
            {
                subNode.push({"paramName":qsTr("Device type"),"paramValue":curIsZh ? device_type_zh : device_type_en})
                subNode.push({"paramName":qsTr("Qubits"),"paramValue":qubits})
                simulatorModel.append({"name_zh":name_zh,"name_en":name_en,"computerCode":computerCode,"device_type_zh":device_type_zh,"device_type_en":device_type_en,"qubits":qubits,"subNode":subNode,"selected":selected})
            }
            else
            {
                var avg_t1 = deviceObj.avg_t1
                var avg_t2 = deviceObj.avg_t2
                var readout_error = deviceObj.readout_error
                var single_qubit_gate_error = deviceObj.single_qubit_gate_error
                var CZ_gate_error = deviceObj.CZ_gate_error
                subNode.push({"paramName":qsTr("Device type"),"paramValue":curIsZh ? device_type_zh : device_type_en})
                subNode.push({"paramName":qsTr("Qubits"),"paramValue":qubits})
                subNode.push({"paramName":qsTr("Average T1"),"paramValue":avg_t1})
                subNode.push({"paramName":qsTr("Average T2*"),"paramValue":avg_t2})
                subNode.push({"paramName":qsTr("Readout error"),"paramValue":readout_error})
                subNode.push({"paramName":qsTr("Single-qubit gate error"),"paramValue":single_qubit_gate_error})
                subNode.push({"paramName":qsTr("CZ gate error"),"paramValue":CZ_gate_error})
                quantumMachineModel.append({"name_zh":name_zh,"name_en":name_en,"computerCode":computerCode,"device_type_zh":device_type_zh,"device_type_en":device_type_en,"qubits":qubits,"avg_t1":avg_t1,"avg_t2":avg_t2,"readout_error":readout_error,"single_qubit_gate_error":single_qubit_gate_error,"CZ_gate_error":CZ_gate_error,"subNode":subNode,"selected":selected})
            }
        }
    }
    function getItemTypeDes(typeInfo)
    {       
        if(typeInfo.search("equation") !== -1)
        {
            return qsTr("equation type")
        }
        else if(typeInfo.search("boundaryCondition") !== -1)
        {
            return qsTr("boundary condition")
        }
        else if(typeInfo.search("initialCondition") !== -1)
        {
            return qsTr("initial condition")
        }
        else if(typeInfo.search("discreteFormat") !== -1)
        {
            return qsTr("discrete format")
        }
        else if(typeInfo.search("solutionMethod") !== -1)
        {
            return qsTr("schrodinger")
        }
        return "no type"
    }  

    function setCurCalcInfo(jsonInfo,initCloudJons,isZh)
    {
        curIsZh = isZh
        curPlatIndex = -1
        curDevicesInfo = ""
        curComputerCode = ""
        cloudPlatformModel.clear()
        optionListModel.clear()
        // 解析服务平台
        var cloudObj = JSON.parse(initCloudJons)
        var platforms= cloudObj.platforms   
        const getImage = (platType) => {
             if(platType === "tianyan_quantum")
             {
                return "../../image/tianyan_quantum.png"
             }
             else if(platType === "origin_quantum")
             {
                return "../../image/origin_quantum.png"
             }
             else if(platType === "guodun_quantum")
             {
                return "../../image/QuantumCTek.png"
             }
             else if(platType === "gdlz_quantum")
             {
                return "../../image/tu-guodunjisuan.png"
             }
        };    
        for(var i = 0; i < platforms.length; i++)
        {
            var selected = false           
            var platform_name = OperateApi.getParamTsInfo(platforms[i].platform_name_en,curIsZh) 
            var platform_type = platforms[i].platform_type
            var platform_url = platforms[i].platform_url
            var platform_image = getImage(platform_type)
            var devices = platforms[i].devices
            cloudPlatformModel.append({"platform_name":platform_name,"platform_type":platform_type,"platform_url":platform_url,"platform_image":platform_image,"devices":JSON.stringify(devices),"selected":selected})
        }
        cloudPlatformModel.append({"platform_name":"--","platform_type":"--","platform_url":"--","platform_image":"","devices":"","selected":false})       
    
        // 解析计算信息
        for(var i = 0 ; i < jsonInfo.length; i++)
        {
            curOptionInfoList.push(jsonInfo[i])
            var optionObj = JSON.parse(jsonInfo[i])
            
            if (Object.prototype.hasOwnProperty.call(optionObj, "equation")) 
            {
                // 获取方程相关信息
                createOptionListModel(optionObj.equation)
                var hamiltonian = optionObj.equation.hamiltonian
                var hamiltonianList = optionObj.hamiltonian
                for(var j = 0; j < hamiltonianList.length; j++)
                {
                    if(hamiltonianList[j].type === hamiltonian) 
                    {
                        calcHamiltonianDes = OperateApi.getParamTsInfo(hamiltonianList[j].description,curTranslateType) 
                        calcHamiltonianName =  OperateApi.getParamTsInfo(hamiltonianList[j].name,curTranslateType) 
                        break
                    }
                }
                // 边界条件
                var boundaryConditionList = optionObj.boundaryCondition
                var curConditon = optionObj.equation.boundaryCondition
                for(var j = 0 ; j < boundaryConditionList.length; j++)
                {
                    if(curConditon === boundaryConditionList[j].type)
                    {
                        createOptionListModel(boundaryConditionList[j])
                        break
                    }
                }
                // 初始条件
                var initialConditionList = optionObj.initialCondition
                curConditon = optionObj.equation.initialCondition
                for(var j = 0 ; j < initialConditionList.length; j++)
                {
                    if(curConditon === initialConditionList[j].type)
                    {
                        createOptionListModel(initialConditionList[j])
                        break
                    }
                }
                // 离散格式
                var discreteFormatList = optionObj.discreteFormat
                curConditon = optionObj.equation.discreteFormat
                for(var j = 0 ; j < discreteFormatList.length; j++)
                {
                    if(curConditon === discreteFormatList[j].type)
                    {
                        createOptionListModel(discreteFormatList[j])
                        break
                    }
                }
            } 
            else 
            {
                // 其他参数信息 薛定谔化等             
                createOptionListModel(optionObj)
            }
        }
    }
    function createOptionListModel(optionObj)
    {
        var itemName = OperateApi.getParamTsInfo(optionObj.name,curIsZh)            
        var itemType = optionObj.type       
        var latex = optionObj.latex
        // 参数列表
        var paramList = new Array()
        var par_fix = optionObj.par_fix
        var funList = optionObj.par_func
        for(var j = 0 ; j < par_fix.length ; j++)
        {
            var paramName = par_fix[j].name
            var description = OperateApi.getParamTsInfo(par_fix[j].description,curIsZh)   
            var value = par_fix[j].value
            paramList.push({"paramName":paramName,"description":description,"value":value})
        }
        // 自定义函数表达式列表（支持多个函数）
        var funcExpressionList = new Array()
        for(var m = 0 ; m < funList.length; m++)
        {
            var funcName = funList[m].name || ""    
            var funcValue = funList[m].value || ""
            var funcLatex = funList[m].latex  || ""              
            var parList = funList[m].par
            var funcParList = new Array()
            for(var n = 0 ; n < parList.length; n++)
            {
                var parName = parList[n].name || ""
                var parValue = parList[n].value || ""
                funcParList.push({"parName":parName,"parValue":parValue})                   
            }
            funcExpressionList.push({"funcName":funcName,"funcValue":funcValue,"funcLatex":funcLatex,"funcParList":funcParList})
        }
        // 加载到数据中
        optionListModel.append({"itemName":itemName,"itemType":itemType,"latex":latex,"paramList":paramList,"funcExpressionList":funcExpressionList})       
    }
}