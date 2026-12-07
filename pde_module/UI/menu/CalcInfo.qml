import QtQuick
import QtQuick.Controls
import "../commonUI"
Item
{
    property var curOptionInfoList:[]
    property string curTsType :"zh"
    property string calcHamiltonianDes:""
    property string calcHamiltonianName:""
    property bool calcInfoStatus:true
    anchors.fill:parent
    ListModel
    {
        id:optionListModel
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
            text: qsTr("calculation information")  // 计算信息                 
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
    Flickable
    {
        id:optionListView                             
        anchors.left:parent.left
        anchors.leftMargin:24
        anchors.right:parent.right
        anchors.rightMargin:24
        anchors.top:splitRect.bottom
        anchors.topMargin:20
        anchors.bottom:parent.bottom
        anchors.bottomMargin:80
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
                                        tempValueColor:valueColor
                                        tempValueError:errorInfo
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
                                            tempValueColor: valueColor
                                            tempValueError: errorInfo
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
    Item
    {
        width: parent.width
        height: 80
        anchors.bottom:parent.bottom
        Item
        {
            id:deepOptimizationItem
            property bool isOpened : false
            width: deepTitleText.implicitWidth + 6 + 28
            height: 30
            anchors.left:parent.left  
            anchors.leftMargin:24
            anchors.verticalCenter:parent.verticalCenter    
            visible:false     
            Text
            {
                id: deepTitleText
                text: qsTr("Deep optimization") // 类型*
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
        Text
        {
            anchors.verticalCenter:parent.verticalCenter
            anchors.right:parent.right
            anchors.rightMargin:24 + 88 + 16 + 8 + 88
            font.family:"微软雅黑"
            font.pixelSize:14
            text: qsTr("Success rate ") + curSuccessRate// 成功率 薛定谔化
            color: "#52C41A"
        }
        Rectangle
        {
            width: 88
            height: 32
            color: calcRunMouse.containsMouse ? "#1967FF": "#0057FF"
            radius: 6
            anchors.verticalCenter:parent.verticalCenter
            anchors.right:parent.right
            anchors.rightMargin:24
            scale: calcRunMouse.containsMouse? 1.02 : 1.0
            Text
            {
                anchors.centerIn:parent
                font.family:"微软雅黑"
                font.pixelSize:14
                text: qsTr("start calculation") // 开始计算
                color: "#FFF"
            }
            MouseArea
            {
                id:calcRunMouse
                anchors.fill:parent
                hoverEnabled: true                       
                onClicked: 
                {       
                    if(!calcInfoStatus) 
                    {
                        showMsg(CustomMessageTip.SELF_ERROR,qsTr("Parameter parsing error,Please refer to the detailed information of the calculation interface"))
                        return
                    }    
                    // 先立即更新UI状态，给用户反馈
                    operateSwipview.currentIndex = 0 
                    for(var i = 0; i < operateTabModel.count; i++)
                    {
                        operateTabModel.get(i).selected = false
                        if(i === 0) operateTabModel.get(i).selected = true
                    }
                    isCalculating = true  
                    setIsLoadingStatus(true)  
                    resulIamgeModel.clear()
                    calcInfoTextModel.clear() 
                    curCircuitUrl = ""
                    diglog.close()
                    closeCurDiglog()
                    
                    // 然后启动计算（避免阻塞UI）
                    isResultExpanded = true
                    OperateApi.startCalcResult(curOptionInfoList)                 
                }
            }
        }
        Rectangle
        {
            width: 65
            height: 32
            color: calcCancelMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) :"transparent"
            border.color:calcCancelMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.46) :Qt.rgba(255/255,255/255,255/255,0.36) 
            radius: 6
            anchors.verticalCenter:parent.verticalCenter
            anchors.right:parent.right
            anchors.rightMargin:24 + 88 + 16
            scale: calcCancelMouse.containsMouse? 1.02 : 1.0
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
                id:calcCancelMouse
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
    function setCurOptionListInfo(jsonInfo,tsType)
    {
        optionListModel.clear()
        curOptionInfoList = []
        curTsType = tsType
        calcInfoStatus = true 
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
        var itemName = OperateApi.getParamTsInfo(optionObj.name,curTsType) 
        var itemType = optionObj.type
        var latex = optionObj.latex       
        // 参数列表
        var paramList = new Array()
        var par_fix = optionObj.par_fix || []
        var funList = optionObj.par_func || []
        for(var j = 0 ; j < par_fix.length ; j++)
        {
            var paramName = par_fix[j].name
            var description = OperateApi.getParamTsInfo(par_fix[j].description,curTsType)  
            var value = par_fix[j].value
            var valueErrorList = value.split("&")       
            var valueColor = "#FFF"
            var valueError = ""
            if(valueErrorList.length === 2)
            {
                value = valueErrorList[0]
                valueColor = "#FF4D4F"
                valueError = OperateApi.getParamTsInfo(valueErrorList[1],curTsType)//valueErrorList[1]
                calcInfoStatus = false
            }
            paramList.push({"paramName":paramName,"description":description,"value":value,"valueColor":valueColor,"errorInfo":valueError})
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
                var valueErrorList = parValue.split("&")       
                var valueColor = "#FFF"
                var valueError = ""
                if(valueErrorList.length === 2)
                {
                    parValue = valueErrorList[0]
                    valueColor = "#FF4D4F"
                    valueError = OperateApi.getParamTsInfo(valueErrorList[1],curTsType) //valueErrorList[1]
                    calcInfoStatus = false
                }                    
                funcParList.push({"parName":parName,"parValue":parValue,"valueColor":valueColor,"errorInfo":valueError})                   
            }
            funcExpressionList.push({"funcName":funcName,"funcValue":funcValue,"funcLatex":funcLatex,"funcParList":funcParList})
        }
        // 加载到数据中
        optionListModel.append({"itemName":itemName,"itemType":itemType,"latex":latex,"paramList":paramList,"funcExpressionList":funcExpressionList})
    }
} 