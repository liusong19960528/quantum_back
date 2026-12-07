import QtQuick
import QtQuick.Controls
import Qt5Compat.GraphicalEffects
import "commonUI"
Rectangle {
    id:appWnd
    property string curLeftType:"equation"
    property string curParamJsonStr:""
    property string curSelectedEquationName:""
    
    property var curSelectedEquationMethodList:[]   

    // 全部参数
    property var optionMap: new Map()
    // 每个分类选择具体的那个参数
    property var typeOptionMap: new Map()    
   
    //信息操作界面
    property var curOperateWidget:"tabCalc" 

    // 量子线路url
    property var curCircuitUrl:""

    // 公式
    property string curEquationUrl:""

    // 自定义表达式相关数据（已废弃，改用expressionFuncListModel）
    property string curExpressionName:"f(x)"
    property string curExpressionValue:"b*sin(x)"
    property string curExpressionLatex:"f(x) = b \\sin(x)"
    property string curExpressionHelp:""

    // 成功率
    property string curSuccessRate:"99.96%"
    // 中英文切换
    property bool iszn_CH:true
    property string curTranslateText:"中文"
    property string curTranslateType:"zh"

    // 窗口的状态
    property bool isWindMax:false
    property point dragStartPos: Qt.point(0, 0)
    // 左侧菜单栏是否展开
    property bool isExpand:true  

    // 当前选中的参数等级
    property int levelIndex:0 

    // 结果展示页
    property bool isLoading:false

    // 开始计算的状态
    property bool isCalculating:false
    
    // 结果区域是否展开
    property bool isResultExpanded:false
    ListModel
    {
        id:translateModel
        ListElement
        {
            tsText:"中文"
            tsType:"zh"
            selected:true
        }
        ListElement
        {
            tsText:"English"
            tsType:"en"
            selected:false
        }
        ListElement
        {
            tsText:"Français"
            tsType:"fr"
            selected:false
        }
    }

    ListModel
    {
        id:paramTypeModel
        ListElement
        {
            itemName:qsTr("equation type") // 方程类型
            selected:true
            imageSource:"../image/equation.png"
            hoverSource:"../image/equation_hover.png"
            itemType:"equation"
        }
        ListElement
        {
            itemName:qsTr("boundary condition") // 边界条件
            selected:false
            imageSource:"../image/boundaryCondition.png"
            hoverSource:"../image/boundaryCondition_hover.png"
            itemType:"boundaryCondition"
        }
        ListElement
        {
            itemName: qsTr("initial condition")// 初始条件
            selected:false
            imageSource:"../image/initialCondition.png"
            hoverSource:"../image/initialCondition_hover.png"
            itemType:"initialCondition"
        }       
        ListElement
        {
            itemName:qsTr("discrete format") // 离散格式
            selected:false
            imageSource:"../image/discreteFormat.png"
            hoverSource:"../image/discreteFormat_hover.png"
            itemType:"discreteFormat"
        }
        ListElement
        {
            itemName:qsTr("schrodinger") // 薛定谔化
            selected:false
            imageSource:"../image/solutionMethod.png"
            hoverSource:"../image/solutionMethod_hover.png"
            itemType:"solutionMethod"
        }
        ListElement
        {
            itemName:qsTr("start calculation") // 开始计算
            selected:false
            imageSource:"../image/localCalc.png"
            hoverSource:"../image/localCalc.png"
            itemType:"startCalculation"
        }
        // ListElement
        // {
        //     itemName:qsTr("cloud calculation") // 云计算
        //     selected:false
        //     imageSource:"../image/cloudCalc.png"
        //     hoverSource:"../image/cloudCalc.png"
        //     itemType:"cloudCalculation"
        // }
    }  
    ListModel
    {
        id:operateTabModel
        ListElement
        {
            tabName:qsTr("calculation information") // 计算信息
            type:"tabCalc"
            selected:true
        }
        ListElement
        {
            tabName:qsTr("quantum circuit") // 量子线路
            type:"tabCircuit"
            selected:false
        }
    }
    ListModel
    {
        id:calcInfoTextModel       
    }
    ListModel
    {
        id:resulIamgeModel
    }
    ListModel
    {
        id:equationTypeModel
    }
    ListModel
    {
        id:equationGroupModel
    } 
    ListModel
    {
        id:hamiltonianListModel
    }
    ListModel
    {
        id:paramListModel
    }
    ListModel
    {
        id:variableListModel
    }
    ListModel
    {
        id:expressionFuncListModel  // 存储所有自定义函数
        // 每个函数包含: name, value, help, variables(ListModel)
    }
    

    // 切换参数的弹窗
    Dialog
    {
        id:swtichParamLevelDiglog
        width: Math.max(paramLevleCol.implicitWidth + padding * 2,110)
        height: 130
        closePolicy: Popup.CloseOnReleaseOutside
        modal: false
        padding: 4
        property var textModel: [qsTr("General parameters"), qsTr("Middle parameters"), qsTr("Senior parameters")]
        background: Rectangle
        {
            color: "#000"
            radius: 6
            border.color:Qt.rgba(255/255,255/255,255/255,0.2)            
        }
        contentItem: Column
        {
            id:paramLevleCol
            property real maxWidth: 0
            Repeater
            {
                model:swtichParamLevelDiglog.textModel
                delegate: Rectangle
                {
                    id:perParamLevelRect
                    objectName: "perParamLevelRect"
                    width: Math.max(paramLevleCol.maxWidth,110 -8)
                    height: 40
                    radius: 4
                    Text
                    {
                        id:perParamLevelText
                        color: "#FFF"                     
                        font.family: "微软雅黑"
                        font.pixelSize: 14
                        anchors.verticalCenter:parent.verticalCenter
                        anchors.left:parent.left
                        anchors.leftMargin:10
                        text: modelData
                    }
                    Image
                    {
                        width: 20
                        height: 20
                        visible: levelIndex === index
                        anchors.verticalCenter:parent.verticalCenter
                        anchors.right:parent.right
                        anchors.rightMargin:6
                        source: "../image/choosed.png"
                    }
                    function calculateImplicitWidth() 
                    {
                        implicitWidth = perParamLevelText.implicitWidth +20+ + 10 + 8
                    }
                    color: perConfigParamMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                    MouseArea
                    {
                        id:perConfigParamMouse
                        anchors.fill:parent
                        hoverEnabled: true
                        cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                        onClicked: 
                        {
                            levelIndex = index
                            OperateApi.configParamLevelInfo(index)
                            showMsg(CustomMessageTip.SELF_SUCCESS,qsTr("load parameters success"))
                            swtichParamLevelDiglog.close()
                        }
                    }
                    Component.onCompleted:
                    {
                        paramLevleCol.updateMaxWidth()
                    }
                }
            }
            function updateMaxWidth() 
            {
                var max = 0
                for (var i = 0; i < children.length; ++i) {
                    var child = children[i]
                    if (child.objectName === "perParamLevelRect") {   
                        child.calculateImplicitWidth()                                
                        max = Math.max(max, child.implicitWidth)
                    }
                }
                paramLevleCol.maxWidth = max
            }
        }
    }
    
    // 文件主菜单
    Popup
    {
        id: fileMainMenu
        width: Math.max(fileMenuCol.maxWidth + padding * 2, 150)
        height: fileMenuCol.implicitHeight + padding * 2
        closePolicy: Popup.CloseOnReleaseOutside
        modal: false
        padding: 4
        background: Rectangle
        {
            color: "#000"
            radius: 6
            border.color: Qt.rgba(255/255,255/255,255/255,0.2)
        }
        contentItem: Column
        {
            id: fileMenuCol
            spacing: 0
            property real maxWidth: 0
            
            // 上传菜单项
            Rectangle
            {
                id: uploadMenuItem
                objectName: "menuItem"
                width: Math.max(fileMenuCol.maxWidth, 142)
                height: 40
                radius: 4
                color: uploadMenuMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                property real itemImplicitWidth: 0
                Row
                {
                    id: uploadRow
                    anchors.verticalCenter: parent.verticalCenter
                    anchors.left: parent.left
                    anchors.leftMargin: 10
                    spacing: 8
                    Image
                    {
                        width: 14
                        height: 14
                        anchors.verticalCenter: parent.verticalCenter
                        source: "../image/upLoad.png"
                    }
                    Text
                    {
                        id: uploadText
                        color: "#FFF"
                        font.family: "微软雅黑"
                        font.pixelSize: 14
                        anchors.verticalCenter: parent.verticalCenter
                        text: qsTr("upload") // 上传
                        Component.onCompleted: {
                            uploadMenuItem.calculateImplicitWidth()
                            fileMenuCol.updateMaxWidth()
                        }
                        onTextChanged: {
                            uploadMenuItem.calculateImplicitWidth()
                            fileMenuCol.updateMaxWidth()
                        }
                    }
                }
                function calculateImplicitWidth() 
                {
                    // 左边距10 + 图标14 + 间距8 + 文字宽度 + 右边距10
                    itemImplicitWidth = 10 + 14 + 8 + uploadText.contentWidth + 10
                }
                MouseArea
                {
                    id: uploadMenuMouse
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                    onEntered: 
                    {
                        // 鼠标进入上传菜单项时，关闭二级菜单
                        paramLevelSubMenu.close()
                    }
                    onClicked: 
                    {
                        var path = OperateApi.openImageFile()
                        fileMainMenu.close()
                    }
                }
            }
            // 保存菜单项
            Rectangle
            {
                id: saveMenuItem
                objectName: "menuItem"
                width: Math.max(fileMenuCol.maxWidth, 142)
                height: 40
                radius: 4
                color: saveMenuMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                property real itemImplicitWidth: 0
                Row
                {
                    id: saveRow
                    anchors.verticalCenter: parent.verticalCenter
                    anchors.left: parent.left
                    anchors.leftMargin: 10
                    spacing: 8
                    Image
                    {
                        width: 14
                        height: 14
                        anchors.verticalCenter: parent.verticalCenter
                        source: "../image/save.png"
                    }
                    Text
                    {
                        id: saveText
                        color: "#FFF"
                        font.family: "微软雅黑"
                        font.pixelSize: 14
                        anchors.verticalCenter: parent.verticalCenter
                        text: qsTr("save") // 保存
                        Component.onCompleted: {
                            saveMenuItem.calculateImplicitWidth()
                            fileMenuCol.updateMaxWidth()
                        }
                        onTextChanged: {
                            saveMenuItem.calculateImplicitWidth()
                            fileMenuCol.updateMaxWidth()
                        }
                    }
                }
                function calculateImplicitWidth() 
                {
                    // 左边距10 + 图标14 + 间距8 + 文字宽度 + 右边距10
                    itemImplicitWidth = 10 + 14 + 8 + saveText.contentWidth + 10
                }
                MouseArea
                {
                    id: saveMenuMouse
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                    onEntered: 
                    {
                        // 鼠标进入保存菜单项时，关闭二级菜单
                        paramLevelSubMenu.close()
                    }
                    onClicked: 
                    {
                        // 保存当前界面修改的参数
                        var curOptionType = ""                      
                        // 离散格式 边界条件 初始条件整合在一起了
                        if(curLeftType === "discreteFormat" || curLeftType === "boundaryCondition" || curLeftType === "initialCondition")
                        {
                            curOptionType = typeOptionMap.get("equation")
                        }
                        else
                        {
                            curOptionType = typeOptionMap.get(curLeftType)                                    
                        }
                        var curOptionInfo = optionMap.get(curOptionType)
                        var saveOption = saveOptionDetail(curOptionInfo)
                        optionMap.set(curOptionType,saveOption)
                        // 保存文件
                        var optionList = new Array()
                        for(const value of optionMap.values())
                        {
                            optionList.push(value)
                        }
                        OperateApi.saveOptionListInfo(optionList)
                        showMsg(CustomMessageTip.SELF_SUCCESS,qsTr("save parameter file success"))
                        fileMainMenu.close()
                    }
                }
            }
            // 另存为菜单项
            Rectangle
            {
                id: saveAsMenuItem
                objectName: "menuItem"
                width: Math.max(fileMenuCol.maxWidth, 142)
                height: 40
                radius: 4
                color: saveAsMenuMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                property real itemImplicitWidth: 0
                Row
                {
                    id: saveAsRow
                    anchors.verticalCenter: parent.verticalCenter
                    anchors.left: parent.left
                    anchors.leftMargin: 10
                    spacing: 8
                    Image
                    {
                        width: 14
                        height: 14
                        anchors.verticalCenter: parent.verticalCenter
                        source: "../image/save.png"
                    }
                    Text
                    {
                        id: saveAsText
                        color: "#FFF"
                        font.family: "微软雅黑"
                        font.pixelSize: 14
                        anchors.verticalCenter: parent.verticalCenter
                        text: qsTr("save as") // 另存为
                        Component.onCompleted: {
                            saveAsMenuItem.calculateImplicitWidth()
                            fileMenuCol.updateMaxWidth()
                        }
                        onTextChanged: {
                            saveAsMenuItem.calculateImplicitWidth()
                            fileMenuCol.updateMaxWidth()
                        }
                    }
                }
                function calculateImplicitWidth() 
                {
                    // 左边距10 + 图标14 + 间距8 + 文字宽度 + 右边距10
                    itemImplicitWidth = 10 + 14 + 8 + saveAsText.contentWidth + 10
                }
                MouseArea
                {
                    id: saveAsMenuMouse
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                    onEntered: 
                    {
                        // 鼠标进入另存为菜单项时，关闭二级菜单
                        paramLevelSubMenu.close()
                    }
                    onClicked: 
                    {
                        // 保存当前界面修改的参数
                        var curOptionType = ""                      
                        // 离散格式 边界条件 初始条件整合在一起了
                        if(curLeftType === "discreteFormat" || curLeftType === "boundaryCondition" || curLeftType === "initialCondition")
                        {
                            curOptionType = typeOptionMap.get("equation")
                        }
                        else
                        {
                            curOptionType = typeOptionMap.get(curLeftType)                                    
                        }
                        var curOptionInfo = optionMap.get(curOptionType)
                        var saveOption = saveOptionDetail(curOptionInfo)
                        optionMap.set(curOptionType,saveOption)
                        // 另存为文件
                        var optionList = new Array()
                        for(const value of optionMap.values())
                        {
                            optionList.push(value)
                        }
                        var success = OperateApi.saveAsOptionListInfo(optionList)
                        if(success) {
                            showMsg(CustomMessageTip.SELF_SUCCESS,qsTr("save as parameter file success"))
                        }
                        fileMainMenu.close()
                    }
                }
            }
            // 参数设置菜单项（带二级菜单）
            Rectangle
            {
                id: paramSettingMenuItem
                objectName: "menuItem"
                width: Math.max(fileMenuCol.maxWidth, 142)
                height: 40
                radius: 4
                color: paramSettingMenuMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                property real itemImplicitWidth: 0
                Row
                {
                    id: paramSettingRow
                    anchors.verticalCenter: parent.verticalCenter
                    anchors.left: parent.left
                    anchors.leftMargin: 10
                    spacing: 8
                    Image
                    {
                        width: 14
                        height: 14
                        anchors.verticalCenter: parent.verticalCenter
                        source: "../image/switchPar.png"
                    }
                    Text
                    {
                        id: paramSettingText
                        color: "#FFF"
                        font.family: "微软雅黑"
                        font.pixelSize: 14
                        anchors.verticalCenter: parent.verticalCenter
                        text: qsTr("config param level") // 参数设置
                        Component.onCompleted: {
                            paramSettingMenuItem.calculateImplicitWidth()
                            fileMenuCol.updateMaxWidth()
                        }
                        onTextChanged: {
                            paramSettingMenuItem.calculateImplicitWidth()
                            fileMenuCol.updateMaxWidth()
                        }
                    }
                }
                Image
                {
                    width: 12
                    height: 12
                    anchors.verticalCenter: parent.verticalCenter
                    anchors.right: parent.right
                    anchors.rightMargin: 8
                    source: "../image/down.png"
                    rotation: -90
                }
                function calculateImplicitWidth() 
                {
                    // 左边距10 + 图标14 + 间距8 + 文字宽度 + 右侧箭头(12+8) + 右边距8
                    itemImplicitWidth = 10 + 14 + 8 + paramSettingText.contentWidth + 12 + 8 + 8
                }
                MouseArea
                {
                    id: paramSettingMenuMouse
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                    onEntered: 
                    {
                        // 显示二级菜单
                        let pos = paramSettingMenuItem.mapToItem(null, 0, 0)
                        paramLevelSubMenu.x = pos.x + paramSettingMenuItem.width
                        paramLevelSubMenu.y = pos.y
                        paramLevelSubMenu.open()
                    }
                }
            }
            
            function updateMaxWidth() 
            {
                var max = 0
                for (var i = 0; i < children.length; ++i) {
                    var child = children[i]
                    if (child.objectName === "menuItem") {   
                        child.calculateImplicitWidth()                                
                        max = Math.max(max, child.itemImplicitWidth)
                    }
                }
                fileMenuCol.maxWidth = max
            }
        }
        onClosed: 
        {
            paramLevelSubMenu.close()
        }
    }
    
    // 参数设置二级菜单
    Popup
    {
        id: paramLevelSubMenu
        width: Math.max(paramLevelSubCol.maxWidth + padding * 2, 130)
        height: paramLevelSubCol.implicitHeight + padding * 2
        closePolicy: Popup.CloseOnReleaseOutside
        modal: false
        padding: 4
        background: Rectangle
        {
            color: "#000"
            radius: 6
            border.color: Qt.rgba(255/255,255/255,255/255,0.2)
        }
        contentItem: Column
        {
            id: paramLevelSubCol
            spacing: 0
            property real maxWidth: 0
            property var levelNames: [qsTr("General parameters"), qsTr("Middle parameters"), qsTr("Senior parameters")]
            
            Repeater
            {
                model: paramLevelSubCol.levelNames
                delegate: Rectangle
                {
                    id: paramLevelItem
                    objectName: "paramLevelItem"
                    width: Math.max(paramLevelSubCol.maxWidth, 122)
                    height: 40
                    radius: 4
                    color: paramLevelItemMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                    property real itemImplicitWidth: 0
                    
                    Text
                    {
                        id: paramLevelText
                        color: "#FFF"
                        font.family: "微软雅黑"
                        font.pixelSize: 14
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.left: parent.left
                        anchors.leftMargin: 10
                        text: modelData
                        Component.onCompleted: {
                            paramLevelItem.calculateImplicitWidth()
                            paramLevelSubCol.updateMaxWidth()
                        }
                        onTextChanged: {
                            paramLevelItem.calculateImplicitWidth()
                            paramLevelSubCol.updateMaxWidth()
                        }
                    }
                    Image
                    {
                        width: 20
                        height: 20
                        visible: levelIndex === index
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.right: parent.right
                        anchors.rightMargin: 6
                        source: "../image/choosed.png"
                    }
                    
                    function calculateImplicitWidth() 
                    {
                        // 左边距10 + 文字宽度 + 选中图标(20+6) + 右边距6
                        itemImplicitWidth = 10 + paramLevelText.contentWidth + 20 + 6 + 6
                    }
                    
                    MouseArea
                    {
                        id: paramLevelItemMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                        onClicked: 
                        {
                            levelIndex = index
                            OperateApi.configParamLevelInfo(index)
                            showMsg(CustomMessageTip.SELF_SUCCESS, qsTr("load parameters success"))
                            paramLevelSubMenu.close()
                            fileMainMenu.close()
                        }
                    }
                }
            }
            
            function updateMaxWidth() 
            {
                var max = 0
                for (var i = 0; i < children.length; ++i) {
                    var child = children[i]
                    if (child.objectName === "paramLevelItem") {   
                        if (child.calculateImplicitWidth) {
                            child.calculateImplicitWidth()
                        }
                        max = Math.max(max, child.itemImplicitWidth)
                    }
                }
                paramLevelSubCol.maxWidth = max
            }
        }
        onAboutToShow: 
        {
            // 确保二级菜单不会被主菜单关闭
            fileMainMenu.closePolicy = Popup.NoAutoClose
        }
        onClosed: 
        {
            fileMainMenu.closePolicy = Popup.CloseOnReleaseOutside
        }
    }
    
    // 插件主菜单
    Popup
    {
        id: pluginMainMenu
        width: Math.max(pluginMenuCol.maxWidth + padding * 2, 150)
        height: pluginMenuCol.implicitHeight + padding * 2
        closePolicy: Popup.CloseOnReleaseOutside
        modal: false
        padding: 4
        background: Rectangle
        {
            color: "#000"
            radius: 6
            border.color: Qt.rgba(255/255,255/255,255/255,0.2)
        }
        contentItem: Column
        {
            id: pluginMenuCol
            spacing: 0
            property real maxWidth: 0
            
            // 机器学习菜单项
            Rectangle
            {
                id: mlMenuItem
                objectName: "menuItem"
                width: Math.max(pluginMenuCol.maxWidth, 142)
                height: 40
                radius: 4
                color: mlMenuMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                property real itemImplicitWidth: 0
                Row
                {
                    id: mlRow
                    anchors.verticalCenter: parent.verticalCenter
                    anchors.left: parent.left
                    anchors.leftMargin: 10
                    spacing: 8
                    Image
                    {
                        width: 18
                        height: 18
                        anchors.verticalCenter: parent.verticalCenter
                        source: "../image/quantumAI.png"
                    }
                    Text
                    {
                        id: mlText
                        color: "#FFF"
                        font.family: "微软雅黑"
                        font.pixelSize: 14
                        anchors.verticalCenter: parent.verticalCenter
                        text: qsTr("Machine Learning") // 机器学习
                        Component.onCompleted: {
                            mlMenuItem.calculateImplicitWidth()
                            pluginMenuCol.updateMaxWidth()
                        }
                        onTextChanged: {
                            mlMenuItem.calculateImplicitWidth()
                            pluginMenuCol.updateMaxWidth()
                        }
                    }
                }
                function calculateImplicitWidth() 
                {
                    // 左边距10 + 图标14 + 间距8 + 文字宽度 + 右边距10
                    itemImplicitWidth = 10 + 14 + 8 + mlText.contentWidth + 10
                }
                MouseArea
                {
                    id: mlMenuMouse
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                    onClicked: 
                    {
                        OperateApi.openQuantumAiClient()
                        pluginMainMenu.close()
                    }
                }
            }
            // 量子电路设计菜单项
            Rectangle
            {
                id: qcMenuItem
                objectName: "menuItem"
                width: Math.max(pluginMenuCol.maxWidth, 142)
                height: 40
                radius: 4
                color: qcMenuMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                property real itemImplicitWidth: 0
                Row
                {
                    id: qcRow
                    anchors.verticalCenter: parent.verticalCenter
                    anchors.left: parent.left
                    anchors.leftMargin: 10
                    spacing: 8
                    Image
                    {
                        width: 18
                        height: 18
                        anchors.verticalCenter: parent.verticalCenter
                        source: "../image/quantumCircut.png"
                    }
                    Text
                    {
                        id: qcText
                        color: "#FFF"
                        font.family: "微软雅黑"
                        font.pixelSize: 14
                        anchors.verticalCenter: parent.verticalCenter
                        text: qsTr("Quantum Circuit Design") // 量子电路设计
                        Component.onCompleted: {
                            qcMenuItem.calculateImplicitWidth()
                            pluginMenuCol.updateMaxWidth()
                        }
                        onTextChanged: {
                            qcMenuItem.calculateImplicitWidth()
                            pluginMenuCol.updateMaxWidth()
                        }
                    }
                }
                function calculateImplicitWidth() 
                {
                    // 左边距10 + 图标14 + 间距8 + 文字宽度 + 右边距10
                    itemImplicitWidth = 10 + 14 + 8 + qcText.contentWidth + 10
                }
                MouseArea
                {
                    id: qcMenuMouse
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                    onClicked: 
                    {
                        OperateApi.openQuantumCircutClient()
                        pluginMainMenu.close()
                    }
                }
            }
            
            function updateMaxWidth() 
            {
                var max = 0
                for (var i = 0; i < children.length; ++i) {
                    var child = children[i]
                    if (child.objectName === "menuItem") {   
                        child.calculateImplicitWidth()                                
                        max = Math.max(max, child.itemImplicitWidth)
                    }
                }
                pluginMenuCol.maxWidth = max
            }
        }
    }
    
    // 帮助主菜单
    Popup
    {
        id: helpMainMenu
        width: Math.max(helpMenuCol.maxWidth + padding * 2, 150)
        height: helpMenuCol.implicitHeight + padding * 2
        closePolicy: Popup.CloseOnReleaseOutside
        modal: false
        padding: 4
        background: Rectangle
        {
            color: "#000"
            radius: 6
            border.color: Qt.rgba(255/255,255/255,255/255,0.2)
        }
        contentItem: Column
        {
            id: helpMenuCol
            spacing: 0
            property real maxWidth: 0
            
            // 帮助文档菜单项
            Rectangle
            {
                id: helpDocMenuItem
                objectName: "menuItem"
                width: Math.max(helpMenuCol.maxWidth, 142)
                height: 40
                radius: 4
                color: helpDocMenuMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                property real itemImplicitWidth: 0
                Row
                {
                    id: helpDocRow
                    anchors.verticalCenter: parent.verticalCenter
                    anchors.left: parent.left
                    anchors.leftMargin: 10
                    spacing: 8
                    Text
                    {
                        id: helpDocText
                        color: "#FFF"
                        font.family: "微软雅黑"
                        font.pixelSize: 14
                        anchors.verticalCenter: parent.verticalCenter
                        text: qsTr("Help Documentation") // 帮助文档
                        Component.onCompleted: {
                            helpDocMenuItem.calculateImplicitWidth()
                            helpMenuCol.updateMaxWidth()
                        }
                        onTextChanged: {
                            helpDocMenuItem.calculateImplicitWidth()
                            helpMenuCol.updateMaxWidth()
                        }
                    }
                }
                function calculateImplicitWidth() 
                {
                    // 左边距10 + 图标14 + 间距8 + 文字宽度 + 右边距10
                    itemImplicitWidth = 10 + 14 + 8 + helpDocText.contentWidth + 10
                }
                MouseArea
                {
                    id: helpDocMenuMouse
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                    onClicked: 
                    {
                        OperateApi.openHelpInfoUrl("equation")
                        helpMainMenu.close()
                    }
                }
            }
            // 关于菜单项
            Rectangle
            {
                id: aboutMenuItem
                objectName: "menuItem"
                width: Math.max(helpMenuCol.maxWidth, 142)
                height: 40
                radius: 4
                color: aboutMenuMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                property real itemImplicitWidth: 0
                Row
                {
                    id: aboutRow
                    anchors.verticalCenter: parent.verticalCenter
                    anchors.left: parent.left
                    anchors.leftMargin: 10
                    spacing: 8
                    Text
                    {
                        id: aboutText
                        color: "#FFF"
                        font.family: "微软雅黑"
                        font.pixelSize: 14
                        anchors.verticalCenter: parent.verticalCenter
                        text: qsTr("About") // 关于
                        Component.onCompleted: {
                            aboutMenuItem.calculateImplicitWidth()
                            helpMenuCol.updateMaxWidth()
                        }
                        onTextChanged: {
                            aboutMenuItem.calculateImplicitWidth()
                            helpMenuCol.updateMaxWidth()
                        }
                    }
                }
                function calculateImplicitWidth() 
                {
                    // 左边距10 + 图标14 + 间距8 + 文字宽度 + 右边距10
                    itemImplicitWidth = 10 + 14 + 8 + aboutText.contentWidth + 10
                }
                MouseArea
                {
                    id: aboutMenuMouse
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                    onClicked: 
                    {
                        authorizationItem.source = "commonUI/CustomDiglog.qml"
                        authorizationItem.item.dilogWidth = 480
                        authorizationItem.item.diglogHeight = 280 
                        authorizationItem.item.isMaskClick = true
                        authorizationItem.item.isCloseDiglog = true
                        authorizationItem.item.dialogRadius = 20
                        authorizationItem.item.openClientVersionInfo()
                        helpMainMenu.close()
                    }
                }
            }
            
            function updateMaxWidth() 
            {
                var max = 0
                for (var i = 0; i < children.length; ++i) {
                    var child = children[i]
                    if (child.objectName === "menuItem") {   
                        child.calculateImplicitWidth()                                
                        max = Math.max(max, child.itemImplicitWidth)
                    }
                }
                helpMenuCol.maxWidth = max
            }
        }
    }
       
    color: "transparent"
    Image
    {
        id:backImage
        anchors.fill: parent
        source: "../image/backGround.png"       
    }      
    // 标题栏
    Item {
        id: titleItem
        width: parent.width
        height: 60
        anchors.top: parent.top
        Item
        {
            id:logoPng
            width: 1
            height: 48
            anchors.verticalCenter:parent.verticalCenter
        }       
        Text {
            id: titleName
            anchors.left:logoPng.right
            anchors.leftMargin:8
            anchors.verticalCenter:parent.verticalCenter
            color: "#FFF"
            lineHeight: 1.2         
            font.family: "微软雅黑"
            font.pixelSize: 20
            text: "UnitaryLab - "+qsTr("Quantum PDE solver") // 量子PDE求解器
        }
        // 文件菜单按钮
        Rectangle
        {
            id: fileMenuButton
            width: 80
            height: 40
            anchors.left: titleName.right
            anchors.leftMargin: 20
            anchors.verticalCenter: parent.verticalCenter
            radius: 4
            color: fileMenuMouse.containsMouse || fileMainMenu.visible ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
            
            Text
            {
                text: qsTr("File") // 文件
                color: "#FFF"
                anchors.centerIn: parent
                font.family: "微软雅黑"
                lineHeight: 1.2 
                font.pixelSize: 16
            }
            
            MouseArea
            {
                id: fileMenuMouse
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: 
                {
                    let pos = fileMenuButton.mapToItem(null, 0, 0)
                    fileMainMenu.x = pos.x
                    fileMainMenu.y = pos.y + fileMenuButton.height + 4
                    fileMainMenu.open()
                }
            }
        }
        // 插件菜单按钮
        Rectangle
        {
            id: pluginMenuButton
            width: 80
            height: 40
            anchors.left: fileMenuButton.right
            anchors.leftMargin: 10
            anchors.verticalCenter: parent.verticalCenter
            radius: 4
            color: pluginMenuMouse.containsMouse || pluginMainMenu.visible ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
            
            Text
            {
                text: qsTr("Plugin") // 插件
                color: "#FFF"
                anchors.centerIn: parent
                font.family: "微软雅黑"
                lineHeight: 1.2 
                font.pixelSize: 16
            }
            
            MouseArea
            {
                id: pluginMenuMouse
                anchors.fill: parent
                hoverEnabled: true
                cursorShape:Qt.PointingHandCursor
                onClicked: 
                {
                    let pos = pluginMenuButton.mapToItem(null, 0, 0)
                    pluginMainMenu.x = pos.x
                    pluginMainMenu.y = pos.y + pluginMenuButton.height + 4
                    pluginMainMenu.open()
                }
            }
        }
        // 帮助菜单按钮
        Rectangle
        {
            id: helpMenuButton
            width: 80
            height: 40
            anchors.left: pluginMenuButton.right
            anchors.leftMargin: 10
            anchors.verticalCenter: parent.verticalCenter
            radius: 4
            color: helpMenuMouse.containsMouse || helpMainMenu.visible ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
            
            Text
            {
                text: qsTr("Help") // 帮助
                color: "#FFF"
                anchors.centerIn: parent
                font.family: "微软雅黑"
                lineHeight: 1.2 
                font.pixelSize: 16
            }
            
            MouseArea
            {
                id: helpMenuMouse
                anchors.fill: parent
                hoverEnabled: true
                cursorShape:Qt.PointingHandCursor
                onClicked: 
                {
                    let pos = helpMenuButton.mapToItem(null, 0, 0)
                    helpMainMenu.x = pos.x
                    helpMainMenu.y = pos.y + helpMenuButton.height + 4
                    helpMainMenu.open()
                }
            }
        }
        MouseArea
        {
            anchors.fill:parent
            // 排除文件菜单按钮、插件菜单按钮和帮助菜单按钮区域，让其可以接收点击事件
            propagateComposedEvents: true
            onDoubleClicked: function(mouse) {
                // 检查是否点击在文件菜单按钮区域
                let fileBtnPos = fileMenuButton.mapToItem(titleItem, 0, 0)
                if (mouse.x >= fileBtnPos.x && mouse.x <= fileBtnPos.x + fileMenuButton.width &&
                    mouse.y >= fileBtnPos.y && mouse.y <= fileBtnPos.y + fileMenuButton.height) {
                    mouse.accepted = false
                    return
                }
                // 检查是否点击在插件菜单按钮区域
                let pluginBtnPos = pluginMenuButton.mapToItem(titleItem, 0, 0)
                if (mouse.x >= pluginBtnPos.x && mouse.x <= pluginBtnPos.x + pluginMenuButton.width &&
                    mouse.y >= pluginBtnPos.y && mouse.y <= pluginBtnPos.y + pluginMenuButton.height) {
                    mouse.accepted = false
                    return
                }
                // 检查是否点击在帮助菜单按钮区域
                let helpBtnPos = helpMenuButton.mapToItem(titleItem, 0, 0)
                if (mouse.x >= helpBtnPos.x && mouse.x <= helpBtnPos.x + helpMenuButton.width &&
                    mouse.y >= helpBtnPos.y && mouse.y <= helpBtnPos.y + helpMenuButton.height) {
                    mouse.accepted = false
                    return
                }
                isWindMax = !isWindMax
                OperateApi.maxApp(isWindMax)
            }
            onPressed: function(mouse) {
                // 检查是否点击在文件菜单按钮区域
                let fileBtnPos = fileMenuButton.mapToItem(titleItem, 0, 0)
                if (mouse.x >= fileBtnPos.x && mouse.x <= fileBtnPos.x + fileMenuButton.width &&
                    mouse.y >= fileBtnPos.y && mouse.y <= fileBtnPos.y + fileMenuButton.height) {
                    mouse.accepted = false
                    return
                }
                // 检查是否点击在插件菜单按钮区域
                let pluginBtnPos = pluginMenuButton.mapToItem(titleItem, 0, 0)
                if (mouse.x >= pluginBtnPos.x && mouse.x <= pluginBtnPos.x + pluginMenuButton.width &&
                    mouse.y >= pluginBtnPos.y && mouse.y <= pluginBtnPos.y + pluginMenuButton.height) {
                    mouse.accepted = false
                    return
                }
                // 检查是否点击在帮助菜单按钮区域
                let helpBtnPos = helpMenuButton.mapToItem(titleItem, 0, 0)
                if (mouse.x >= helpBtnPos.x && mouse.x <= helpBtnPos.x + helpMenuButton.width &&
                    mouse.y >= helpBtnPos.y && mouse.y <= helpBtnPos.y + helpMenuButton.height) {
                    mouse.accepted = false
                    return
                }
                dragStartPos = Qt.point(mouse.x, mouse.y) // 记录初始点击位置
            }
            onPositionChanged:function(mouse)  {
            if (pressed) {
                // 计算偏移量并更新窗口坐标
                var delta = Qt.point(mouse.x - dragStartPos.x, mouse.y - dragStartPos.y)
                OperateApi.moveApp(delta)
                if(isWindMax)
                {
                    isWindMax = !isWindMax                                   
                }
            }
        }
        }
        Row
        {
            anchors.right:parent.right
            layoutDirection: Qt.RightToLeft
            anchors.verticalCenter:parent.verticalCenter
            rightPadding: 16
            spacing: 16
            Rectangle
            {
                width: 40
                height: 40
                anchors.verticalCenter:parent.verticalCenter
                radius: 4        
                color: closeMainWidgetMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"        
                Image
                {
                    id:closeWidgetImage
                    width: 24
                    height: 24                  
                    anchors.centerIn:parent
                    source: "../image/closeMainWidget.png"
                }
                MouseArea
                {
                    id:closeMainWidgetMouse
                    anchors.fill:parent
                    hoverEnabled: true
                    cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor 
                    onClicked: 
                    {
                        operateDiglogItem.source = "commonUI/OperateDialog.qml" 
                        // 退出的相关信息
                        const dataInfo = {
                            status:1,
                            type:"closeClient",
                            tileName:qsTr("close UnitaryLab client"),
                            content:qsTr("Please confirm whether to exit the client. If there is an equation being calculated, the calculation will be terminated"),
                            btnList: [
                                {
                                    "btnName":qsTr("Close"),
                                    "btnType":"close",
                                    "btnIndex":0
                                },
                                {
                                    "btnName":qsTr("Cancel"),
                                    "btnType":"cancel",
                                    "btnIndex":1
                                }
                            ]
                        }
                        operateDiglogItem.item.setOperateJson(JSON.stringify(dataInfo))                     
                    }                   
                }
            }
            Rectangle
            {
                width: 40
                height: 40
                anchors.verticalCenter:parent.verticalCenter
                radius: 4        
                color: stateMainWidgetMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"        
                Image
                {
                    id:stateWidgetImage
                    width: 24
                    height: 24                  
                    anchors.centerIn:parent
                    source: isWindMax ? "../image/maxWindow.png" : "../image/normalWidget.png"
                }
                MouseArea
                {
                    id:stateMainWidgetMouse
                    anchors.fill:parent
                    hoverEnabled: true
                    cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor  
                    onClicked: 
                    {
                        isWindMax = !isWindMax
                        OperateApi.maxApp(isWindMax)
                    }                  
                }
            }
            Rectangle
            {
                width: 40
                height: 40
                anchors.verticalCenter:parent.verticalCenter
                radius: 4        
                color: minWidgetMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"        
                Image
                {
                    id:minWidgetImage
                    width: 24
                    height: 24                  
                    anchors.centerIn:parent
                    source: "../image/minWidget.png"
                }
                MouseArea
                {
                    id:minWidgetMouse
                    anchors.fill:parent
                    hoverEnabled: true
                    cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor  
                    onClicked: 
                    {
                        OperateApi.minApp()
                    }                  
                }
            }           
            Rectangle
            {
                id:operateTsBtn
                width: 8 + translateImage.width + 8 + translateText.implicitWidth + 8 + 14 + 8
                height: 40
                anchors.verticalCenter:parent.verticalCenter
                radius: 4
                color: languageMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                Image
                {
                    id:translateImage
                    width: 24
                    height: 24
                    source:"../image/translate.png"
                    anchors.verticalCenter:parent.verticalCenter
                    anchors.left:parent.left
                    anchors.leftMargin:8
                }
                Text
                {
                    id:translateText
                    font.pixelSize:14
                    color: "#FFF"
                    font.family:"微软雅黑"
                    horizontalAlignment: Text.AlignLeft
                    anchors.left:translateImage.right
                    anchors.verticalCenter:parent.verticalCenter
                    anchors.leftMargin:8
                    text: curTranslateText
                }
                Image
                {
                    width: 14
                    height: 14
                    source: "../image/down.png"
                    anchors.verticalCenter:parent.verticalCenter
                    anchors.left:translateText.right
                    anchors.leftMargin:8
                }
                MouseArea
                {
                    id:languageMouse
                    anchors.fill:parent
                    hoverEnabled: true
                    cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor                        
                    onClicked: 
                    {                  
                        translateMenu.x = operateTsBtn.x
                        translateMenu.y = operateTsBtn.y + operateTsBtn.height + 4                          
                        translateMenu.open()
                        
                    }
                }             
                // 下拉菜单
                Menu
                {
                    id:translateMenu
                    width: 105
                    height: tsCol.implicitHeight + 10
                    background: Rectangle {
                                color: "#000000"
                                radius: 6
                                border.color: Qt.rgba(255/255,255/255,255/255, 0.2)
                            }
                    padding: 4 
                    Column
                    {
                        id:tsCol
                        anchors.fill: parent          
                        Repeater
                        {
                            model:translateModel
                            delegate: Rectangle {
                                id: perTsRect                   
                                width: parent.width
                                height: 40
                                color: perTsInfoMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                radius: 4                   
                                Text {
                                    id:perTsInfoText
                                    text: tsText
                                    color: "#FFF"
                                    font {
                                        family:"微软雅黑"
                                        pixelSize: 14 
                                    }
                                    anchors.verticalCenter: parent.verticalCenter
                                    leftPadding: 12
                                }     
                                Image
                                {
                                    width: 20
                                    height: 20
                                    visible: selected
                                    anchors.verticalCenter:parent.verticalCenter
                                    anchors.right:parent.right
                                    anchors.rightMargin:6
                                    source: "../image/choosed.png"
                                }            
                                MouseArea
                                {
                                    id:perTsInfoMouse
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                                    onClicked: 
                                    {
                                        for(var i = 0; i< translateModel.count ; i++)
                                        {
                                            translateModel.get(i).selected = false
                                        }
                                        selected = true
                                        curTranslateText = tsText
                                        curTranslateType = tsType
                                        // 切换
                                        var languageInfo = ""
                                        if(curTranslateType === "zh")
                                        {
                                            languageInfo = "zh_CN"
                                        }
                                        else if(curTranslateType === "en")
                                        {
                                            languageInfo = "en_US"
                                        }
                                        else if(curTranslateType === "fr")
                                        {
                                            languageInfo = "fr_FR"
                                        }
                                        OperateApi.switchLanguageInfo(languageInfo)
                                        updateParameterTranslationInfo()
                                        Qt.callLater(leftParamTypeView.updateMaxWidth)
                                        translateMenu.close()                          
                                    }
                                }                    
                            }
                        }           
                    }
                } 
            } 
        }
                  
    }  

    // 分割线
    Rectangle
    {
        id:spitRect
        width: parent.width
        height: 1
        anchors.top: titleItem.bottom
        anchors.horizontalCenter: parent.horizontalCenter
        color: Qt.rgba(255/255,255/255,255/255,0.1)
    }
    // 操作区域
    Item
    {
        id:operateAreaItem
        anchors.left: parent.left
        anchors.leftMargin: 1
        anchors.right: parent.right
        anchors.rightMargin: 1
        anchors.top: spitRect.bottom
        anchors.bottomMargin: 1
        anchors.bottom: parent.bottom
        clip: true
        SplitView {
            anchors.fill: parent
            orientation: Qt.Horizontal

            // 参数配置区域
            Rectangle {
                id:projectRect
                implicitWidth: isResultExpanded ? appWnd.width * 0.32 : appWnd.width * 0.38
                SplitView.maximumWidth: appWnd.width * 0.45
                SplitView.minimumWidth: appWnd.width * 0.25
                color: Qt.rgba(9/255,12/255,20/255,0.7)  
                bottomLeftRadius:10            
                ListView
                {
                    id:leftParamTypeView
                    anchors.left:parent.left
                    anchors.leftMargin:10
                    anchors.top:paramRectInfo.top
                    height: contentHeight+10
                    width: isExpand ? Math.max(maxExpandedWidth, 126) : Math.max(maxCollapsedWidth, 74)
                    model: paramTypeModel
                    spacing: 8
                    interactive: false
                    clip: true
                    
                    property real maxExpandedWidth: 126
                    property real maxCollapsedWidth: 74
                    
                    function updateMaxWidth() {
                        var maxExpanded = 0
                        var maxCollapsed = 0
                        for (var i = 0; i < count; i++) {
                            var item = itemAtIndex(i)
                            if (item && item.objectName === "perTypeRect") {
                                item.calculateImplicitWidth()
                                maxExpanded = Math.max(maxExpanded, item.expandedWidth)
                                maxCollapsed = Math.max(maxCollapsed, item.collapsedWidth)
                            }
                        }
                        maxExpandedWidth = maxExpanded
                        maxCollapsedWidth = maxCollapsed
                    }
                    
                    onCountChanged: {
                        Qt.callLater(updateMaxWidth)
                    }
                    
                    delegate: Rectangle
                    {
                        id:perTypeRect
                        objectName: "perTypeRect"
                        width: leftParamTypeView.width
                        height: 54
                        
                        property real expandedWidth: 126
                        property real collapsedWidth: 74
                        
                        function calculateImplicitWidth() {
                            // 展开状态宽度：左边距14 + 图标36 + 文字到图标间距(通过left计算) + 文字宽度 + 右边距18
                            var textWidth = perTypeText.implicitWidth
                            expandedWidth = 14 + 36 + (perTypeText.anchors.left === perTypeImage.right ? 0 : 0) + textWidth + 18
                            
                            // 收起状态宽度：图标36 + 两侧留白
                            collapsedWidth = 36 + 38 // 左右各19的padding，总共74
                        }
                        
                        color: if(itemType === "startCalculation" ||  itemType == "cloudCalculation")
                        {
                            return perTypeMouse.containsMouse ? "#1967FF" : "#0057FF"
                        }
                        else
                        {
                            return perTypeMouse.containsMouse && !selected ? Qt.rgba(255/255,255/255,255/255,0.2) : Qt.rgba(255/255,255/255,255/255,0.1)
                        }
                        border.color:selected ? "#0057FF" :"transparent"                       
                        border.width: 1
                        radius: 8
                        
                        Component.onCompleted: {
                            calculateImplicitWidth()
                            Qt.callLater(leftParamTypeView.updateMaxWidth)
                        }
                        
                        Image
                        {
                            id: perTypeImage
                            visible: isExpand
                            source:  perTypeMouse.containsMouse || selected ? hoverSource : imageSource
                            width: 36
                            height: 36 
                            anchors.left:parent.left
                            anchors.leftMargin:14
                            anchors.verticalCenter:parent.verticalCenter                           
                        }
                        Image
                        {
                            id: perNotExpand
                            visible: !isExpand
                            source:  perTypeMouse.containsMouse || selected ? hoverSource : imageSource
                            width: 36
                            height: 36 
                            anchors.centerIn:parent                          
                        }
                        Text
                        {
                            id: perTypeText
                            text: itemName
                            visible: isExpand
                            anchors.left:perTypeImage.right
                            anchors.right:parent.right
                            anchors.rightMargin:18  
                            anchors.verticalCenter:parent.verticalCenter                          
                            color: (selected)  && (itemType !== "startCalculation" &&  itemType !== "cloudCalculation")?"#2B99FF":"#FFF"
                            font.pixelSize:14
                            font.bold:selected
                            font.family:"微软雅黑"
                            horizontalAlignment: Text.AlignLeft
                            
                            onTextChanged: {
                                perTypeRect.calculateImplicitWidth()
                                Qt.callLater(leftParamTypeView.updateMaxWidth)
                            }
                        }                     
                        MouseArea
                        {
                            id:perTypeMouse
                            anchors.fill:parent
                            hoverEnabled: true
                            cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor                           
                            ToolTip
                            {
                                x:perTypeMouse.width*0.9
                                y:perTypeMouse.height*0.25
                                visible:parent.containsMouse
                                delay: 500
                                background: CustomToolTip
                                {                                                                 
                                    text: itemName                                    
                                    arrowPosition: 3  // 3: 左
                                    arrowOffset: 0
                                    arrowSize:6
                                    borderColor:Qt.rgba(1,1,1,0.07)
                                    backgroundColor: Qt.rgba(0,0,0)
                                    textColor: "#FFF"
                                }
                            }                          
                            onPressed: 
                            {
                                perTypeRect.scale = 0.99
                            }
                            onReleased: 
                            {
                                perTypeRect.scale = 1.0
                                // 保存当前界面修改的参数
                                var curOptionType = ""                      
                                // 离散格式 边界条件 初始条件整合在一起了
                                if(curLeftType === "discreteFormat" || curLeftType === "boundaryCondition" || curLeftType === "initialCondition")
                                {
                                    curOptionType = typeOptionMap.get("equation")
                                }
                                else
                                {
                                    curOptionType = typeOptionMap.get(curLeftType)                                    
                                }
                                var curOptionInfo = optionMap.get(curOptionType) 
                                                            
                                var saveOption = saveOptionDetail(curOptionInfo)
                                optionMap.set(curOptionType,saveOption)
                                if(itemType === "startCalculation")
                                {             
                                    if(isCalculating) 
                                    {
                                        showMsg(1,qsTr("Calculating, please terminate first"))
                                        return 
                                    }                    
                                    // 获取所有的参数
                                    var jsonArray = new Array()
                                    for (const value of typeOptionMap.values()) {
                                        console.log(value);
                                        if(optionMap.has(value))
                                        {
                                            jsonArray.push(optionMap.get(value))
                                        }                                      
                                    }
                                    // 弹窗 
                                    paramDialogLoader.source = "commonUI/CustomDiglog.qml"
                                    paramDialogLoader.item.openDioalog(jsonArray,curTranslateType)                                                                      
                                    // 触发计算成功率
                                    OperateApi.calcSchrodingerSuccessRate(jsonArray)
                                    return
                                }
                                else if("cloudCalculation" === itemType )
                                {
                                    // 获取所有的参数
                                    var jsonArray = new Array()
                                    for (const value of typeOptionMap.values()) {
                                        console.log(value);
                                        if(optionMap.has(value))
                                        {
                                            jsonArray.push(optionMap.get(value))
                                        }   
                                    }
                                    cloudDiglogLoader.source = "commonUI/CustomDiglog.qml"
                                    cloudDiglogLoader.item.openCloudCalcDialog(jsonArray,curTranslateType)                                                                      
                                    return
                                }
                                
                                for(var i = 0 ; i < paramTypeModel.count ; i++)
                                {
                                    paramTypeModel.get(i).selected = false
                                }                                
                                // 切换条件选择                                                            
                                curLeftType = itemType            
                                selected = true
                                // 解析字符串
                                var obj = JSON.parse(curParamJsonStr)
                                var dataObj = obj.data
                                if(dataObj.length === 0)
                                {
                                    // 提示当前json字符串格式或参数不对
                                    return
                                }
                                equationTypeModel.clear()
                                for(var i = 0 ; i < dataObj.length; i++)
                                {
                                    var type = dataObj[i].type    
                                    var optionList = []                                                                                                                                     
                                    if(type === curLeftType || ((curLeftType === "initialCondition" || curLeftType === "discreteFormat" || curLeftType === "boundaryCondition") && type === "equation")) // 判断当前是哪个参数
                                    {
                                        if(type === curLeftType)
                                        {
                                            optionList = dataObj[i].options
                                        }
                                        else if(type === "equation" && curLeftType=== "initialCondition")
                                        {
                                            var equationType =  typeOptionMap.get(type)
                                            try {
                                                var parsedData = JSON.parse(optionMap.get(equationType))
                                                optionList = parsedData.initialCondition || []
                                            } catch(e) {
                                                optionList = []
                                            }
                                        }
                                        else if(type === "equation" && curLeftType=== "boundaryCondition")
                                        {
                                            var equationType =  typeOptionMap.get(type)
                                            try {
                                                var parsedData = JSON.parse(optionMap.get(equationType))
                                                optionList = parsedData.boundaryCondition || []
                                            } catch(e) {
                                                optionList = []
                                            }
                                        }
                                        else if(type === "equation" && curLeftType=== "discreteFormat")
                                        {
                                            var equationType =  typeOptionMap.get(type)
                                            try {
                                                var parsedData = JSON.parse(optionMap.get(equationType))
                                                optionList = parsedData.discreteFormat || []
                                            } catch(e) {
                                                optionList = []
                                            }
                                        }                                      
                                        for(var j = 0; j < optionList.length; j++)
                                        {
                                            var optionObj = optionList[j]
                                            var boundaryCondition = ""
                                            var discreteFormat = ""
                                            var initialCondition = ""
                                            if(curLeftType=== "equation")
                                            {
                                                optionObj = optionList[j].equation
                                                try {
                                                    var parsedOption = JSON.parse(optionMap.get(optionObj.type))
                                                    if(parsedOption && parsedOption.equation) {
                                                        boundaryCondition = parsedOption.equation.boundaryCondition || ""
                                                        discreteFormat = parsedOption.equation.discreteFormat || ""
                                                        initialCondition = parsedOption.equation.initialCondition || ""
                                                    }
                                                } catch(e) {
                                                    console.log("Error parsing option:", e)
                                                    boundaryCondition = ""
                                                    discreteFormat = ""
                                                    initialCondition = ""
                                                }
                                            }
                                            var itemName =OperateApi.getParamTsInfo(optionObj.name,curTranslateType)                                           
                                            var latex = optionObj.latex 
                                            var customEquationPath = optionObj.customEquationPath || ""
                                            var hamiltonian = ""
                                            var methodList = []
                                            if(curLeftType === "equation")
                                            {
                                                hamiltonian = optionObj.hamiltonian
                                                methodList = optionObj.methodList || []
                                            }
                                            var optionType = optionObj.type                                                                               
                                            var isSelected = false                                            
                                            if(typeOptionMap.has(curLeftType))
                                            {                              
                                                if(typeOptionMap.get(curLeftType) === optionType)
                                                {
                                                    isSelected = true
                                                }
                                            }
                                            else
                                            {
                                                if(j === 0)
                                                {                   
                                                    isSelected = true // 默认选中第一个
                                                    typeOptionMap.set(curLeftType,optionType)                                                 
                                                } 
                                            }  
                                            if(isSelected)   
                                            {        
                                                var optionInfo = optionMap.get(optionType)
                                                if(type !== curLeftType)
                                                {
                                                    optionInfo = optionMap.get(typeOptionMap.get(type))
                                                }                                              
                                                                                                                                                                                               
                                                parseOptionDetail(optionInfo,optionType)
                                                if(optionType.search("boundaryCondition") !== -1 || optionType.search("initialCondition") !== -1 /*|| optionType.search("equation") !== -1*/)
                                                {
                                                    OperateApi.getLatexRenderPng(latex,optionType,1.0)
                                                }
                                                // 更新当前选中方程的methodList
                                                if(curLeftType === "equation")
                                                {
                                                    curSelectedEquationMethodList = methodList
                                                }
                                            }                                                                                                                               
                                            equationTypeModel.append({"itemName":itemName,"itemType":optionType,"latex":latex,"hamiltonian":hamiltonian,"selected":isSelected,"boundaryCondition":boundaryCondition,"discreteFormat":discreteFormat,"initialCondition":initialCondition,"customEquationPath":customEquationPath})                                                        
                                        }
                                        break    
                                    }                                                                                                               
                                }
                                
                                // 如果切换到薛定谔化模块，检查当前选择的方法是否在可用列表中
                                if(curLeftType === "solutionMethod" && curSelectedEquationMethodList.length > 0)
                                {
                                    var currentSelected = typeOptionMap.get(curLeftType)
                                    var isValidMethod = false
                                    
                                    // 检查当前选中的方法是否在可用列表中
                                    for(var k = 0; k < curSelectedEquationMethodList.length; k++)
                                    {
                                        if(currentSelected === curSelectedEquationMethodList[k])
                                        {
                                            isValidMethod = true
                                            break
                                        }
                                    }
                                    
                                    // 如果当前方法不可用，取消所有选择并默认选择第一个
                                    if(!isValidMethod)
                                    {
                                        for(var m = 0; m < equationTypeModel.count; m++)
                                        {
                                            equationTypeModel.get(m).selected = false
                                        }
                                        
                                        // 选择第一个可用的方法
                                        if(equationTypeModel.count > 0)
                                        {
                                            equationTypeModel.get(0).selected = true
                                            var firstItemType = equationTypeModel.get(0).itemType
                                            typeOptionMap.set(curLeftType, firstItemType)
                                            
                                            // 解析第一个方法的参数
                                            var firstOptionJson = optionMap.get(firstItemType)
                                            parseOptionDetail(firstOptionJson, firstItemType)
                                        }
                                    }
                                }
                            }
                        }
                    }
                } 
                Rectangle
                {
                    width: 34
                    height: 34
                    anchors.right:paramRectInfo.left
                    anchors.rightMargin:8
                    anchors.top:leftParamTypeView.bottom
                    radius: 8
                    Image
                    {
                        width: 14
                        height: 14
                        anchors.centerIn:parent
                        source: isExpand ?"../image/notExpand.png":"../image/expand.png"
                    }
                    MouseArea
                    {
                        id:expandMouse
                        anchors.fill:parent
                        hoverEnabled: true
                        ToolTip
                        {                                                                                                   
                            visible:parent.containsMouse
                            delay: 100                                                       
                            y: parent.height*0.5 -expandMenuTip.height*0.5
                            x: parent.width
                            background: CustomToolTip
                            {              
                                id: expandMenuTip                                                      
                                text: isExpand ?qsTr("Contract​​") :qsTr("Expand")                           
                                arrowPosition: 3  
                                arrowOffset: 0
                                arrowSize:6
                                backgroundColor: Qt.rgba(0,0,0)
                                borderColor:Qt.rgba(1,1,1,0.07)
                                textColor: "#FFF"                                                       
                            }
                        } 
                        onClicked: 
                        {
                            isExpand = !isExpand
                        }
                    }
                    color:expandMouse.containsMouse? Qt.rgba(255/255,255/255,255/255,0.2) : Qt.rgba(255/255,255/255,255/255,0.1)
                }
                Rectangle
                {
                    width: leftParamTypeView.width
                    height: 54
                    anchors.left:parent.left
                    anchors.leftMargin:10
                    anchors.bottom:parent.bottom
                    anchors.bottomMargin:16
                    border.color:cloudCalculationMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.3) : Qt.rgba(255/255,255/255,255/255,0.1)
                    border.width: 1
                    radius: 8
                    scale: cloudCalculationMouse.containsMouse ? 1.02 : 1.0
                    Behavior on scale { NumberAnimation { duration: 100 } }
                    color: cloudCalculationMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                    Text
                    {
                        id:cloudCalculationText
                        visible:isExpand
                        text: qsTr("cloud calculation") // 云计算
                        color: "#FFF"
                        font.family:"微软雅黑"
                        font.pixelSize:14
                        anchors.centerIn:parent
                    }
                    Image
                    {
                        width: 36
                        height: 36
                        visible:!isExpand
                        anchors.centerIn:parent
                        source: "../image/cloudCalc.png"
                    }
                    MouseArea
                    {
                        id:cloudCalculationMouse
                        anchors.fill:parent
                        cursorShape: Qt.PointingHandCursor
                        hoverEnabled: true
                        ToolTip
                        {
                            x:cloudCalculationMouse.width*0.9
                            y:cloudCalculationMouse.height*0.25
                            visible:parent.containsMouse && !isExpand
                            delay: 500
                            background: CustomToolTip
                            {                                                                 
                                text: cloudCalculationText.text                                    
                                arrowPosition: 3  // 3: 左
                                arrowOffset: 0
                                arrowSize:6
                                borderColor:Qt.rgba(1,1,1,0.07)
                                backgroundColor: Qt.rgba(0,0,0)
                                textColor: "#FFF"
                            }
                        }
                        onClicked:                      
                        {    
                            var curOptionType = ""                      
                            // 离散格式 边界条件 初始条件整合在一起了
                            if(curLeftType === "discreteFormat" || curLeftType === "boundaryCondition" || curLeftType === "initialCondition")
                            {
                                curOptionType = typeOptionMap.get("equation")
                            }
                            else
                            {
                                curOptionType = typeOptionMap.get(curLeftType)                                    
                            }
                            var curOptionInfo = optionMap.get(curOptionType) 
                                                        
                            var saveOption = saveOptionDetail(curOptionInfo)
                            optionMap.set(curOptionType,saveOption)
                            var jsonArray = new Array()
                            for (const value of typeOptionMap.values()) {
                                console.log(value);
                                if(optionMap.has(value))
                                {
                                    jsonArray.push(optionMap.get(value))
                                }   
                            }
                            cloudDiglogLoader.source = "commonUI/CustomDiglog.qml"
                            cloudDiglogLoader.item.openCloudCalcDialog(jsonArray,curTranslateType)                        
                        }
                    }
                }
                Text
                {
                    id:paramTitleText
                    font.family:"微软雅黑"
                    font.pixelSize:16
                    font.bold:true
                    text: qsTr("parameter setting") // 参数设置
                    anchors.left:paramRectInfo.left
                    anchors.top:parent.top
                    anchors.topMargin:16
                    color: "#FFF"
                }
                Rectangle
                {
                    id:paramRectInfo
                    anchors.left:leftParamTypeView.right
                    anchors.leftMargin:8
                    anchors.bottom:parent.bottom
                    anchors.bottomMargin:16
                    anchors.top:paramTitleText.bottom
                    anchors.topMargin:16
                    anchors.right:parent.right
                    anchors.rightMargin:10
                    radius:8                   
                    color:Qt.rgba(255/255,255/255,255/255,0.05)
                    clip: true
                    Flickable
                    {
                        id:scrollView
                        anchors.fill:parent                        
                        contentHeight:paramCol.implicitHeight                                                     
                        Column
                        {
                            id:paramCol                       
                            padding: 10
                            spacing: 20                         
                            Item
                            {
                                width: paramRectInfo.width - paramCol.padding* 3
                                height: if(curLeftType === "equation") 
                                        {
                                            return equationTypeView.visible ? equationTypeTitle.height + equationTypeView.height + 6 + equationSelected.height + 6 : equationTypeTitle.height + equationSelected.height + 6 
                                        }
                                        else
                                        {
                                            return equationTypeTitle.height + equationTypeView_.height + 6
                                        }
                                Text
                                {
                                    id:equationTypeTitle
                                    text: qsTr("option type*") // 类型*
                                    font.family:"微软雅黑"
                                    font.pixelSize:14
                                    color: "#FFF"
                                    anchors.left:parent.left
                                    anchors.top:parent.top
                                }                               
                                Image
                                {
                                    width: 14
                                    height: 14
                                    anchors.left:equationTypeTitle.right
                                    anchors.leftMargin:4
                                    anchors.verticalCenter:equationTypeTitle.verticalCenter
                                    source: "../image/tipBtn.png"
                                    MouseArea
                                    {
                                        anchors.fill:parent
                                        hoverEnabled: true
                                        cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                                        ToolTip
                                        {                                                                                                   
                                            visible:parent.containsMouse
                                            delay: 500                                                       
                                            y: -allHelpInfoTip.height-parent.height*0.5-4
                                            x: (parent.width -allHelpInfoTip.width)*0.5
                                            background: CustomToolTip
                                            {              
                                                id: allHelpInfoTip                                                      
                                                text: qsTr("click for web help info")                               
                                                arrowPosition: 2 
                                                arrowOffset: 0
                                                arrowSize:6
                                                borderColor:Qt.rgba(1,1,1,0.07)
                                                backgroundColor: Qt.rgba(0,0,0)
                                                textColor: "#FFF"
                                            }
                                        } 
                                        onClicked: 
                                        {
                                            OperateApi.openHelpInfoUrl(curLeftType)
                                        }                                       
                                    }
                                }
                                Rectangle
                                {
                                    id: addEquationHoverBg
                                    width: 24
                                    height: 24
                                    anchors.right:parent.right
                                    anchors.rightMargin:0
                                    anchors.verticalCenter:equationTypeTitle.verticalCenter
                                    radius: 6
                                    color:addEquationMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.10) : "transparent"     
                                    Behavior on color { ColorAnimation { duration: 100 } }
                                    Image
                                    {
                                        width: 16
                                        height: 16
                                        anchors.centerIn:parent
                                        source: "../image/add.png"
                                    }
                                    MouseArea
                                    {
                                        id:addEquationMouse
                                        anchors.fill:parent
                                        hoverEnabled: true
                                        cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor                                       
                                        ToolTip
                                        {
                                            visible:parent.containsMouse
                                            delay: 500                                                       
                                            y: -addEquationToModelTip.height-parent.height*0.5-4
                                            x: (parent.width -addEquationToModelTip.width)*0.5
                                            background: CustomToolTip
                                            {
                                                id: addEquationToModelTip
                                                text: qsTr("add equation to model")
                                                arrowPosition: 2 
                                                arrowOffset: 0
                                                arrowSize:6
                                                borderColor:Qt.rgba(1,1,1,0.07)
                                                backgroundColor: Qt.rgba(0,0,0)
                                                textColor: "#FFF"
                                            }
                                        }
                                        onClicked: 
                                        {
                                            openQuantumIde("")
                                        }
                                    }
                                }                               
                                Rectangle
                                {
                                    id:equationSelected
                                    visible: curLeftType === "equation"
                                    property bool isShowAllEquation :false
                                    anchors.top:equationTypeTitle .bottom
                                    anchors.topMargin:8
                                    color: Qt.rgba(255/255,255/255,255/255,0.07)                                    
                                    width: equationTypeView.width
                                    height: 38
                                    radius: 6
                                    Text
                                    {
                                        id:selectedItemText
                                        anchors.left:parent.left
                                        anchors.leftMargin:10
                                        anchors.right:parent.right
                                        anchors.rightMargin:14+16+4
                                        elide: Qt.ElideRight
                                        anchors.verticalCenter:parent.verticalCenter
                                        text: curSelectedEquationName
                                        color: "#FFF"
                                        font.family:"微软雅黑"
                                        font.pixelSize:14
                                    }
                                    Image
                                    {
                                        width: 14
                                        height: 14
                                        anchors.verticalCenter:parent.verticalCenter
                                        anchors.right:parent.right
                                        anchors.rightMargin:16
                                        source: "../image/down.png"
                                        rotation: equationSelected.isShowAllEquation? 0 : -90                                       
                                    }
                                    MouseArea
                                    {
                                        anchors.fill:parent
                                        onClicked: 
                                        {
                                            equationSelected.isShowAllEquation = !equationSelected.isShowAllEquation
                                        }
                                    }
                                }
                                // 方程分组树形结构
                                ListView
                                {
                                    id:equationTypeView
                                    visible: equationSelected.isShowAllEquation && curLeftType === "equation"
                                    anchors.top:curLeftType=== "equation" ? equationSelected .bottom : equationTypeTitle.bottom
                                    anchors.topMargin:6
                                    spacing: 4
                                    model: equationGroupModel
                                    clip: true
                                    interactive: false
                                    width: parent.width
                                    height: contentHeight

                                    // 分组项
                                    delegate: Column
                                    {
                                        width: equationTypeView.width
                                        spacing: 4

                                        // 分组标题
                                        Rectangle
                                        {
                                            id: groupHeader
                                            width: parent.width
                                            height: 38
                                            radius: 6
                                            color: groupMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.07) : "transparent"
                                            // border.color: Qt.rgba(255/255,255/255,255/255,0.2)

                                            // 展开/折叠箭头
                                            Image
                                            {
                                                id: expandIcon
                                                width: 14
                                                height: 14
                                                anchors.left: parent.left
                                                anchors.leftMargin: 10
                                                anchors.verticalCenter: parent.verticalCenter
                                                source: "../image/down.png"
                                                rotation: isExpanded ? 0 : -90
                                                Behavior on rotation { NumberAnimation { duration: 200 } }
                                            }

                                            Text
                                            {
                                                id: groupText
                                                anchors.left: expandIcon.right
                                                anchors.leftMargin: 8
                                                anchors.right: parent.right
                                                anchors.rightMargin: 10
                                                anchors.verticalCenter: parent.verticalCenter
                                                text: groupName
                                                color: "#FFF"
                                                font.family: "微软雅黑"
                                                font.pixelSize: 14
                                                elide: Qt.ElideRight
                                            }

                                            MouseArea
                                            {
                                                id: groupMouse
                                                anchors.fill: parent
                                                hoverEnabled: true
                                                cursorShape: Qt.PointingHandCursor
                                                onClicked:
                                                {
                                                    isExpanded = !isExpanded
                                                }
                                            }
                                        }

                                        // 方程列表
                                        Column
                                        {
                                            id: equationsColumn
                                            width: parent.width
                                            spacing: 4
                                            visible: isExpanded

                                            Repeater
                                            {
                                                model: equations
                                                delegate: Rectangle
                                                {
                                                    width: equationsColumn.width
                                                    height: 38
                                                    radius: 6
                                                    color: perEquationTypeMouse.containsMouse || selected ? Qt.rgba(0,87/255,255/255,0.15):"transparent"
                                                    border.color: perEquationTypeMouse.containsMouse || selected ? "#0057FF" : Qt.rgba(255/255,255/255,255/255,0.2)                                                   
                                                    Text
                                                    {
                                                        anchors.left: parent.left
                                                        anchors.leftMargin: 36
                                                        anchors.right: parent.right
                                                        anchors.rightMargin: 14+16+4
                                                        anchors.verticalCenter: parent.verticalCenter
                                                        text: itemName
                                                        color: "#FFF"
                                                        font.family: "微软雅黑"
                                                        font.pixelSize: 14
                                                        elide: Qt.ElideRight
                                                    }

                                                    Image
                                                    {
                                                        width: 14
                                                        height: 14
                                                        anchors.right: parent.right
                                                        anchors.rightMargin: 20
                                                        anchors.verticalCenter: parent.verticalCenter
                                                        source: selected ? "../image/selectedStu.png" : "../image/unSelected.png"
                                                    }

                                                    MouseArea
                                                    {
                                                        id: perEquationTypeMouse
                                                        anchors.fill: parent
                                                        hoverEnabled: true
                                                        cursorShape: Qt.PointingHandCursor
                                                        onClicked:
                                                        {
                                                            // 清除所有选中状态
                                                            for(var i = 0; i < equationGroupModel.count; i++)
                                                            {
                                                                var group = equationGroupModel.get(i);
                                                                if(group.equations)
                                                                {
                                                                    for(var j = 0; j < group.equations.count; j++)
                                                                    {
                                                                        group.equations.setProperty(j, "selected", false);
                                                                    }
                                                                }
                                                            }

                                                            selected = true
                                                            if(curLeftType === "equation")
                                                            {
                                                                curSelectedEquationName = itemName
                                                                curSelectedEquationMethodList = []                                                              
                                                                curSelectedEquationMethodList= JSON.parse(optionMap.get(itemType)).equation.methodList || []
                                                                typeOptionMap.set("boundaryCondition",boundaryCondition)
                                                                typeOptionMap.set("discreteFormat",discreteFormat)
                                                                typeOptionMap.set("initialCondition",initialCondition)
                                                                typeOptionMap.set("hamiltonian",JSON.parse(optionMap.get(itemType)).equation.hamiltonian)                                                 
                                                                equationSelected.isShowAllEquation = !equationSelected.isShowAllEquation
                                                                parseHamiltonianInfo(JSON.parse(optionMap.get(itemType)).hamiltonian,JSON.parse(optionMap.get(itemType)).equation.hamiltonian)
                                                            }
                                                            if(curLeftType === "equation" || curLeftType === "boundaryCondition" || curLeftType === "initialCondition")
                                                            {
                                                                if(curLeftType === "equation")
                                                                {
                                                                    OperateApi.getLatexRenderPng(latex,itemType,1.0)
                                                                    // 绘制初始条件latex
                                                                    parseOptionForLatex(JSON.parse(optionMap.get(itemType)),hamiltonian)
                                                                    parseOptionForLatex(JSON.parse(optionMap.get(itemType)),boundaryCondition)
                                                                    parseOptionForLatex(JSON.parse(optionMap.get(itemType)),initialCondition)
                                                                }
                                                                else
                                                                {
                                                                    OperateApi.getLatexRenderPng(latex,itemType,1.0)
                                                                }
                                                            }
                                                            // 保存上一次操作的参数
                                                            var lastItemtype = ""
                                                            // 离散格式 边界条件 初始条件整合在一起了
                                                            if(curLeftType === "discreteFormat" || curLeftType === "boundaryCondition" || curLeftType === "initialCondition")
                                                            {
                                                                lastItemtype = typeOptionMap.get("equation")
                                                            }
                                                            else
                                                            {
                                                                lastItemtype = typeOptionMap.get(curLeftType)
                                                            }
                                                            // 参数的选择
                                                            typeOptionMap.set(curLeftType,itemType)
                                                            var lastOptionJson = optionMap.get(lastItemtype)
                                                            var saveOption = saveOptionDetail(lastOptionJson)
                                                            optionMap.set(lastItemtype,saveOption)
                                                            // 解析当下条件的参数
                                                            var optionJson = optionMap.get(itemType)
                                                            if(curLeftType === "discreteFormat" || curLeftType === "boundaryCondition" || curLeftType === "initialCondition")
                                                            {
                                                                optionJson = optionMap.get(typeOptionMap.get("equation"))
                                                            }
                                                            parseOptionDetail(optionJson,itemType)

                                                            // 更新薛定谔化方法
                                                            var currentSelected = typeOptionMap.get("solutionMethod")
                                                            var isValidMethod = false
                                                            for(var k = 0; k < curSelectedEquationMethodList.length; k++)
                                                            {
                                                                if(currentSelected === curSelectedEquationMethodList[k])
                                                                {
                                                                    isValidMethod = true
                                                                    break
                                                                }
                                                            }
                                                            if(!isValidMethod && curSelectedEquationMethodList.length > 0)
                                                            {
                                                                typeOptionMap.set("solutionMethod",curSelectedEquationMethodList[0])
                                                            }
                                                        }

                                                        // 更多操作按钮（自定义方程）
                                                        Rectangle
                                                        {
                                                            id: moreBtn
                                                            property string curCustomEquationPath: model.customEquationPath || ""
                                                            property string curEquationName: model.itemName
                                                            property string curEquationtype: model.itemType
                                                            visible: moreBtn.curCustomEquationPath !== ""
                                                            width: 24
                                                            height: 24
                                                            anchors.right: parent.right
                                                            anchors.rightMargin: 20 + 14 + 16
                                                            anchors.verticalCenter: parent.verticalCenter
                                                            color: moreBtnMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                                            radius: 6

                                                            Image
                                                            {
                                                                width: 14
                                                                height: 14
                                                                anchors.centerIn: parent
                                                                source: "../image/icon-more.png"
                                                                visible: moreBtn.curCustomEquationPath !== ""
                                                            }

                                                            MouseArea
                                                            {
                                                                id: moreBtnMouse
                                                                anchors.fill: parent
                                                                cursorShape: Qt.PointingHandCursor
                                                                hoverEnabled: true
                                                                ToolTip
                                                                {
                                                                    visible: parent.containsMouse
                                                                    delay: 500
                                                                    y: -moreHelpTip.height-parent.height*0.5-4
                                                                    x: (parent.width -moreHelpTip.width)*0.5
                                                                    background: CustomToolTip
                                                                    {
                                                                        id: moreHelpTip
                                                                        text: qsTr("more")
                                                                        arrowPosition: 2
                                                                        arrowOffset: 0
                                                                        arrowSize:6
                                                                        borderColor:Qt.rgba(1,1,1,0.07)
                                                                        backgroundColor: Qt.rgba(0,0,0)
                                                                        textColor: "#FFF"
                                                                    }
                                                                }
                                                                onClicked:
                                                                {
                                                                    moreMenu.open()
                                                                }
                                                            }

                                                            Menu
                                                            {
                                                                id: moreMenu
                                                                width: 120
                                                                height: moreCol.implicitHeight + 10
                                                                closePolicy: Popup.CloseOnReleaseOutside
                                                                x: 0
                                                                y: moreBtn.height + 4
                                                                modal: true
                                                                background: Rectangle {
                                                                    color: "#000000"
                                                                    radius: 6
                                                                    border.color: Qt.rgba(255/255,255/255,255/255, 0.2)
                                                                }
                                                                padding: 4

                                                                Column
                                                                {
                                                                    id: moreCol
                                                                    anchors.fill: parent

                                                                    Repeater
                                                                    {
                                                                        model: ListModel
                                                                        {
                                                                            id: moreModel
                                                                            ListElement
                                                                            {
                                                                                textInfo: qsTr("edit")
                                                                                imageSource: "../image/icon-edit.png"
                                                                                optionType: "edit"
                                                                            }
                                                                            ListElement
                                                                            {
                                                                                textInfo: qsTr("delete")
                                                                                imageSource: "../image/icon-delete.png"
                                                                                optionType: "delete"
                                                                            }
                                                                        }

                                                                        delegate: Rectangle {
                                                                            id: perTsRect
                                                                            width: parent.width
                                                                            height: 40
                                                                            color: perMoreInfoMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                                                            radius: 4

                                                                            Image
                                                                            {
                                                                                width: 14
                                                                                height: 14
                                                                                anchors.verticalCenter:parent.verticalCenter
                                                                                anchors.left:parent.left
                                                                                anchors.leftMargin:6
                                                                                source: imageSource
                                                                            }

                                                                            Text {
                                                                                id: perMoreInfoText
                                                                                text: textInfo
                                                                                color: "#FFF"
                                                                                font {
                                                                                    family:"微软雅黑"
                                                                                    pixelSize: 14
                                                                                }
                                                                                anchors.verticalCenter: parent.verticalCenter
                                                                                anchors.left:parent.left
                                                                                anchors.leftMargin:16+14
                                                                            }

                                                                            MouseArea
                                                                            {
                                                                                id: perMoreInfoMouse
                                                                                anchors.fill: parent
                                                                                hoverEnabled: true
                                                                                cursorShape: Qt.PointingHandCursor
                                                                                onClicked:
                                                                                {
                                                                                    if(optionType === "edit")
                                                                                    {
                                                                                        openQuantumIde(moreBtn.curCustomEquationPath)
                                                                                        moreMenu.close()
                                                                                    }
                                                                                    else if(optionType === "delete")
                                                                                    {
                                                                                        operateDiglogItem.source = "commonUI/OperateDialog.qml"
                                                                                        operateDiglogItem.item.algorithmPath = moreBtn.curCustomEquationPath
                                                                                        operateDiglogItem.item.equationType = moreBtn.curEquationtype
                                                                                        // 退出的相关信息
                                                                                        const dataInfo = {
                                                                                            status:1,
                                                                                            type:"deleteCustomEquation",
                                                                                            tileName:qsTr("delete custom equation"),
                                                                                            content:qsTr("Please confirm whether to delete the custom equation: ")+moreBtn.curEquationName,
                                                                                            btnList: [
                                                                                                {
                                                                                                    "btnName":qsTr("Delete"),
                                                                                                    "btnType":"delete",
                                                                                                    "btnIndex":0
                                                                                                },
                                                                                                {
                                                                                                    "btnName":qsTr("Cancel"),
                                                                                                    "btnType":"cancel",
                                                                                                    "btnIndex":1
                                                                                                }
                                                                                            ]
                                                                                        }
                                                                                        operateDiglogItem.item.setOperateJson(JSON.stringify(dataInfo))
                                                                                        moreMenu.close()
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
                                        }
                                    }
                                }
                                ListView
                                {
                                    id:equationTypeView_
                                    visible:  curLeftType !== "equation"
                                    anchors.top:curLeftType=== "equation" ? equationSelected .bottom : equationTypeTitle.bottom
                                    anchors.topMargin:6
                                    spacing: 8
                                    model: equationTypeModel
                                    clip: true
                                    interactive: false
                                    width: parent.width
                                    height: contentHeight
                                    delegate: Rectangle
                                    {
                                        id:perEquationTypeRect
                                        width: equationTypeView.width
                                        height: 38
                                        radius: 6
                                        color: perEquationTypeMouse.containsMouse || selected ? Qt.rgba(0,87/255,255/255,0.15):"transparent"
                                        border.color:perEquationTypeMouse.containsMouse || selected ? "#0057FF" : Qt.rgba(255/255,255/255,255/255,0.2)
                                        opacity: curLeftType === "solutionMethod" && !curSelectedEquationMethodList.includes(itemType) && curSelectedEquationMethodList.length !== 0  ? 0.5 : 1
                                        //enabled: curLeftType === "solutionMethod" && !curSelectedEquationMethodList.includes(itemType) && curSelectedEquationMethodList.length !== 0 ? false: true
                                        Text
                                        {
                                            anchors.right:parent.right
                                            anchors.rightMargin:14+16+4
                                            anchors.left:parent.left
                                            anchors.leftMargin:10
                                            elide: Qt.ElideRight
                                            anchors.verticalCenter:parent.verticalCenter
                                            text: itemName
                                            color: "#FFF"
                                            font.family:"微软雅黑"
                                            font.pixelSize:14
                                        }                                     
                                        Image
                                        {
                                            width: 14
                                            height: 14
                                            anchors.right:parent.right
                                            anchors.rightMargin:20
                                            anchors.verticalCenter:parent.verticalCenter
                                            source: selected ? "../image/selectedStu.png" : "../image/unSelected.png"
                                        }
                                        MouseArea
                                        {
                                            id:perEquationTypeMouse
                                            anchors.fill:parent
                                            hoverEnabled: true
                                            cursorShape:perEquationTypeRect.opacity === 0.5 ? Qt.ForbiddenCursor : Qt.PointingHandCursor
                                            ToolTip
                                            {                                                                                                   
                                                visible:parent.containsMouse && perEquationTypeRect.opacity === 0.5
                                                delay: 500                                                       
                                                y: -enabledTip.height-parent.height*0.5-4
                                                x: (parent.width -enabledTip.width)*0.5
                                                background: CustomToolTip
                                                {              
                                                    id: enabledTip                                                      
                                                    text: qsTr("The current method's functionality is not supported, and further development is underway...")                               
                                                    arrowPosition: 2 
                                                    arrowOffset: 0
                                                    arrowSize:6
                                                    borderColor:Qt.rgba(1,1,1,0.07)
                                                    backgroundColor: Qt.rgba(0,0,0)
                                                    textColor: "#FFF"
                                                }
                                            } 
                                            onClicked: 
                                            {
                                                if(perEquationTypeRect.opacity === 0.5)
                                                {
                                                    return
                                                }
                                                for(var i = 0 ; i < equationTypeModel.count; i++)
                                                {
                                                    equationTypeModel.get(i).selected = false
                                                }
                                                selected = true
                                                if(curLeftType === "equation")
                                                {                                                   
                                                    curSelectedEquationName = itemName
                                                    typeOptionMap.set("boundaryCondition",boundaryCondition)
                                                    typeOptionMap.set("discreteFormat",discreteFormat)
                                                    typeOptionMap.set("initialCondition",initialCondition) 
                                                    typeOptionMap.set("hamiltonian",hamiltonian)                                                                                                                                               
                                                    equationSelected.isShowAllEquation = !equationSelected.isShowAllEquation
                                                    parseHamiltonianInfo(JSON.parse(optionMap.get(itemType)).hamiltonian,hamiltonian)                                                  
                                                } 
                                                if(curLeftType === "equation" || curLeftType === "boundaryCondition" || curLeftType === "initialCondition")
                                                {                            
                                                    if(curLeftType === "equation")
                                                    {                                                       
                                                        OperateApi.getLatexRenderPng(latex,itemType,1.0) 
                                                        // 绘制初始条件latex
                                                        parseOptionForLatex(JSON.parse(optionMap.get(itemType)),hamiltonian)
                                                        parseOptionForLatex(JSON.parse(optionMap.get(itemType)),boundaryCondition)
                                                        parseOptionForLatex(JSON.parse(optionMap.get(itemType)),initialCondition)
                                                    }
                                                    else
                                                    {
                                                        OperateApi.getLatexRenderPng(latex,itemType,1.0) 
                                                    }
                                                }   
                                                // 保存上一次操作的参数
                                                var lastItemtype = ""                      
                                                // 离散格式 边界条件 初始条件整合在一起了
                                                if(curLeftType === "discreteFormat" || curLeftType === "boundaryCondition" || curLeftType === "initialCondition")
                                                {
                                                    lastItemtype = typeOptionMap.get("equation")
                                                }
                                                else
                                                {
                                                    lastItemtype = typeOptionMap.get(curLeftType)                                    
                                                }  
                                                // 参数的选择
                                                typeOptionMap.set(curLeftType,itemType)                                            
                                                var lastOptionJson = optionMap.get(lastItemtype) 
                                                var saveOption = saveOptionDetail(lastOptionJson)
                                                optionMap.set(lastItemtype,saveOption)                                               
                                                // 解析当下条件的参数                                               
                                                var optionJson = optionMap.get(itemType)
                                                if(curLeftType === "discreteFormat" || curLeftType === "boundaryCondition" || curLeftType === "initialCondition")
                                                {
                                                    optionJson = optionMap.get(typeOptionMap.get("equation"))
                                                }   
                                                parseOptionDetail(optionJson,itemType)                                                                                          
                                            }
                                            Rectangle
                                            {
                                                id:moreBtn
                                                property string curCustomEquationPath:model.customEquationPath || ""
                                                property string curEquationName:model.itemName
                                                property string curEquationtype:model.itemType
                                                visible: moreBtn.curCustomEquationPath !== ""
                                                width: 24
                                                height: 24
                                                anchors.right:parent.right
                                                anchors.rightMargin:20 + 14 + 16
                                                anchors.verticalCenter:parent.verticalCenter
                                                color:moreBtnMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                                radius:6
                                                Image
                                                {                                                   
                                                    width: 14
                                                    height: 14
                                                    anchors.centerIn:parent
                                                    source:"../image/icon-more.png"
                                                    visible: moreBtn.curCustomEquationPath !== ""                                                
                                                }
                                                MouseArea
                                                {
                                                    id:moreBtnMouse
                                                    anchors.fill:parent
                                                    cursorShape: Qt.PointingHandCursor
                                                    hoverEnabled: true    
                                                    ToolTip
                                                    {                                                                                                   
                                                        visible:parent.containsMouse
                                                        delay: 500                                                       
                                                        y: -moreHelpTip.height-parent.height*0.5-4
                                                        x: (parent.width -moreHelpTip.width)*0.5
                                                        background: CustomToolTip
                                                        {              
                                                            id: moreHelpTip                                                      
                                                            text: qsTr("more")                               
                                                            arrowPosition: 2 
                                                            arrowOffset: 0
                                                            arrowSize:6
                                                            borderColor:Qt.rgba(1,1,1,0.07)
                                                            backgroundColor: Qt.rgba(0,0,0)
                                                            textColor: "#FFF"
                                                        }
                                                    }                                                   
                                                    onClicked: 
                                                    {                                                      
                                                        moreMenu.open()
                                                    }
                                                }
                                                Menu
                                                {
                                                    id:moreMenu
                                                    width: 120
                                                    height: moreCol.implicitHeight + 10
                                                    closePolicy: Popup.CloseOnReleaseOutside
                                                    x:0
                                                    y:moreBtn.height + 4
                                                    modal: true
                                                    background: Rectangle {
                                                                color: "#000000"
                                                                radius: 6
                                                                border.color: Qt.rgba(255/255,255/255,255/255, 0.2)
                                                            }
                                                    padding: 4 
                                                    Column
                                                    {
                                                        id:moreCol
                                                        anchors.fill: parent          
                                                        Repeater
                                                        {
                                                            model:ListModel
                                                            {
                                                                id:moreModel
                                                                ListElement
                                                                {
                                                                    textInfo: qsTr("edit")
                                                                    imageSource: "../image/icon-edit.png"
                                                                    optionType: "edit"
                                                                }
                                                                ListElement
                                                                {
                                                                    textInfo: qsTr("delete")
                                                                    imageSource: "../image/icon-delete.png"
                                                                    optionType: "delete"
                                                                }                                                              
                                                            }
                                                            delegate: Rectangle {
                                                                id: perTsRect                   
                                                                width: parent.width
                                                                height: 40
                                                                color: perMoreInfoMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                                                radius: 4   
                                                                Image
                                                                {
                                                                    width: 14
                                                                    height: 14                                                             
                                                                    anchors.verticalCenter:parent.verticalCenter
                                                                    anchors.left:parent.left
                                                                    anchors.leftMargin:6
                                                                    source: imageSource
                                                                }            
                                                                Text {
                                                                    id:perMoreInfoText
                                                                    text: textInfo
                                                                    color: "#FFF"
                                                                    font {
                                                                        family:"微软雅黑"
                                                                        pixelSize: 14 
                                                                    }
                                                                    anchors.verticalCenter: parent.verticalCenter
                                                                    anchors.left:parent.left
                                                                    anchors.leftMargin:16+14
                                                                }     
                                                                          
                                                                MouseArea
                                                                {
                                                                    id:perMoreInfoMouse
                                                                    anchors.fill: parent
                                                                    hoverEnabled: true
                                                                    cursorShape: Qt.PointingHandCursor
                                                                    onClicked: 
                                                                    {
                                                                        if(optionType === "edit")
                                                                        {
                                                                            openQuantumIde(moreBtn.curCustomEquationPath)
                                                                            moreMenu.close()
                                                                        }
                                                                        else if(optionType === "delete")
                                                                        {
                                                                            operateDiglogItem.source = "commonUI/OperateDialog.qml" 
                                                                            operateDiglogItem.item.algorithmPath = moreBtn.curCustomEquationPath
                                                                            operateDiglogItem.item.equationType = moreBtn.curEquationtype
                                                                            // 退出的相关信息
                                                                            const dataInfo = {
                                                                                status:1,
                                                                                type:"deleteCustomEquation",
                                                                                tileName:qsTr("delete custom equation"),
                                                                                content:qsTr("Please confirm whether to delete the custom equation: ")+moreBtn.curEquationName,
                                                                                btnList: [
                                                                                    {
                                                                                        "btnName":qsTr("Delete"),
                                                                                        "btnType":"delete",
                                                                                        "btnIndex":0
                                                                                    },
                                                                                    {
                                                                                        "btnName":qsTr("Cancel"),
                                                                                        "btnType":"cancel",
                                                                                        "btnIndex":1
                                                                                    }
                                                                                ]
                                                                            }
                                                                            operateDiglogItem.item.setOperateJson(JSON.stringify(dataInfo))
                                                                            moreMenu.close()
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
                            }
                            // 哈密顿量
                            Item
                            {
                                id:hamiltonianInfoItem
                                property string curHamiltonianDes:""
                                property string curHamiltonianHelp:""
                                property string curHamiltonianName:"11"
                                width: paramRectInfo.width - paramCol.padding* 3
                                height:if(hamiltonianSelected.isShowAllHamiltonian)
                                {
                                    return hamiltonianListView.height+8 + hamiltonianDesText.height + hamiltonianSelected.height+ 8
                                }
                                else
                                {
                                    return hamiltonianDesText.height + hamiltonianSelected.height+ 8
                                }
                                visible: curLeftType === "equation"
                                Text
                                {
                                    id:hamiltonianDesText
                                    text: hamiltonianInfoItem.curHamiltonianDes
                                    font.family:"微软雅黑"
                                    font.pixelSize:14
                                    color: "#FFF"
                                    anchors.left:parent.left
                                    anchors.top:parent.top
                                }                               
                                Image
                                {
                                    width: 14
                                    height: 14
                                    anchors.left:hamiltonianDesText.right
                                    anchors.leftMargin:4
                                    anchors.verticalCenter:hamiltonianDesText.verticalCenter
                                    source: "../image/tipBtn.png"
                                    MouseArea
                                    {
                                        anchors.fill:parent
                                        hoverEnabled: true
                                        cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                                        ToolTip
                                        {                                                                                                   
                                            visible:parent.containsMouse
                                            delay: 500                                                       
                                            y: -hamiltonianHelpTip.height-parent.height*0.5-4
                                            x: (parent.width -hamiltonianHelpTip.width)*0.5
                                            background: CustomToolTip
                                            {              
                                                id: hamiltonianHelpTip                                                      
                                                text: hamiltonianInfoItem.curHamiltonianHelp                               
                                                arrowPosition: 2 
                                                arrowOffset: 0
                                                arrowSize:6
                                                borderColor:Qt.rgba(1,1,1,0.07)
                                                backgroundColor: Qt.rgba(0,0,0)
                                                textColor: "#FFF"
                                            }
                                        }                                                                              
                                    }
                                }
                                Rectangle
                                {
                                    id:hamiltonianSelected                                  
                                    property bool isShowAllHamiltonian :false
                                    anchors.top:hamiltonianDesText.bottom
                                    anchors.topMargin:8
                                    color: Qt.rgba(255/255,255/255,255/255,0.07)                                    
                                    width: parent.width
                                    height: 38
                                    radius: 6
                                    Text
                                    {
                                        id:selectedHamiltonianText
                                        anchors.left:parent.left
                                        anchors.leftMargin:10
                                        anchors.right:parent.right
                                        anchors.rightMargin:14+16+4
                                        elide: Qt.ElideRight
                                        anchors.verticalCenter:parent.verticalCenter
                                        text: hamiltonianInfoItem.curHamiltonianName
                                        color: "#FFF"
                                        font.family:"微软雅黑"
                                        font.pixelSize:14
                                    }
                                    Image
                                    {
                                        width: 14
                                        height: 14
                                        anchors.verticalCenter:parent.verticalCenter
                                        anchors.right:parent.right
                                        anchors.rightMargin:16
                                        source: "../image/down.png"
                                        rotation: hamiltonianSelected.isShowAllHamiltonian? 0 : -90
                                        Behavior on rotation {
                                            NumberAnimation { duration: 150 }
                                        }
                                    }
                                    MouseArea
                                    {
                                        anchors.fill:parent
                                        onClicked: 
                                        {
                                            hamiltonianSelected.isShowAllHamiltonian = !hamiltonianSelected.isShowAllHamiltonian
                                        }
                                    }
                                }
                                ListView
                                {
                                    id:hamiltonianListView
                                    visible: hamiltonianSelected.isShowAllHamiltonian
                                    anchors.top: hamiltonianSelected.bottom
                                    anchors.topMargin:6
                                    spacing: 8
                                    model: hamiltonianListModel
                                    clip: true
                                    interactive: false
                                    width: parent.width
                                    height: contentHeight
                                    delegate: Rectangle
                                    {
                                        width: hamiltonianListView.width
                                        height: 38
                                        radius: 6
                                        color: perHamiltonianMouse.containsMouse || selected ? Qt.rgba(0,87/255,255/255,0.15):"transparent"
                                        border.color:perHamiltonianMouse.containsMouse || selected ? "#0057FF" : Qt.rgba(255/255,255/255,255/255,0.2)
                                        Text
                                        {
                                            anchors.right:parent.right
                                            anchors.rightMargin:14+16+4
                                            anchors.left:parent.left
                                            anchors.leftMargin:10
                                            elide: Qt.ElideRight
                                            anchors.verticalCenter:parent.verticalCenter
                                            text: itemName
                                            color: "#FFF"
                                            font.family:"微软雅黑"
                                            font.pixelSize:14
                                        }
                                        Image
                                        {
                                            width: 14
                                            height: 14
                                            anchors.right:parent.right
                                            anchors.rightMargin:20
                                            anchors.verticalCenter:parent.verticalCenter
                                            source: selected ? "../image/selectedStu.png" : "../image/unSelected.png"
                                        }
                                        MouseArea
                                        {
                                            id:perHamiltonianMouse
                                            anchors.fill:parent
                                            hoverEnabled: true
                                            cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                                            onClicked: 
                                            {
                                                for(var i = 0 ; i< hamiltonianListModel.count; i++)
                                                {
                                                    hamiltonianListModel.get(i).selected = false
                                                }
                                                selected = true
                                                hamiltonianInfoItem.curHamiltonianDes = description
                                                hamiltonianInfoItem.curHamiltonianHelp = help
                                                hamiltonianInfoItem.curHamiltonianName = itemName 
                                                typeOptionMap.set("hamiltonian",itemType)
                                                var equationJson =  optionMap.get(typeOptionMap.get("equation")) 
                                                var obj = JSON.parse(equationJson)  
                                                obj.equation.hamiltonian = itemType   
                                                optionMap.set(typeOptionMap.get("equation"),JSON.stringify(obj))
                                                hamiltonianSelected.isShowAllHamiltonian = false                                       
                                            }
                                        }
                                    }
                                }
                            }
                            Item
                            {
                                width: paramRectInfo.width - paramCol.padding* 3
                                height: paramListView.height                            
                                ListView
                                {
                                    id:paramListView
                                    width: parent.width
                                    height: contentHeight
                                    clip: true
                                    interactive: false
                                    model:paramListModel
                                    spacing: 20
                                    delegate: Item
                                    {
                                        width: paramListView.width
                                        height: perParamTitle.height + 8 + valueRect.height
                                        Text
                                        {
                                            id:perParamTitle
                                            text: description+ "（"+ paramName+"）*"
                                            elide: Qt.ElideRight
                                            font.family:"微软雅黑"
                                            font.pixelSize:14
                                            color: "#FFF"
                                            width: Math.min(parent.width -14-8-4,perParamTitle.implicitWidth)
                                            anchors.left:parent.left
                                            anchors.top:parent.top
                                        }
                                        Image
                                        {
                                            width: 14
                                            height: 14
                                            anchors.left:perParamTitle.right
                                            anchors.leftMargin:4
                                            anchors.verticalCenter:perParamTitle.verticalCenter
                                            source: "../image/tipBtn.png"
                                            MouseArea
                                            {
                                                anchors.fill:parent
                                                hoverEnabled: true
                                                cursorShape: Qt.PointingHandCursor
                                                ToolTip
                                                {                                                                                                   
                                                    visible:parent.containsMouse
                                                    delay: 500                                                       
                                                    y: -perParamHelpInfoTip.height-parent.height*0.5-4
                                                    x: (parent.width -perParamHelpInfoTip.width)*0.5
                                                    background: CustomToolTip
                                                    {              
                                                        id: perParamHelpInfoTip                                                      
                                                        text: help                          
                                                        arrowPosition: 2  
                                                        arrowOffset: 0
                                                        arrowSize:6
                                                        backgroundColor: Qt.rgba(0,0,0)
                                                        borderColor:Qt.rgba(1,1,1,0.07)
                                                        textColor: "#FFF"                                                       
                                                    }
                                                } 
                                            }
                                        }
                                        Rectangle
                                        {
                                            id:valueRect
                                            property var curValue:value
                                            anchors.top:perParamTitle.bottom
                                            anchors.topMargin:8
                                            width: parent.width
                                            height: 38
                                            radius: 6
                                            color: Qt.rgba(255/255,255/255,255/255,0.07)
                                            TextField
                                            {
                                                id:perParValueInput
                                                anchors.fill:parent
                                                anchors.leftMargin:10
                                                anchors.rightMargin:10
                                                text: valueRect.curValue
                                                font.family:"微软雅黑"
                                                font.pixelSize:14
                                                color: "#FFF"
                                                background: Rectangle
                                                {
                                                    color: "transparent"
                                                }
                                                onTextEdited:  
                                                {
                                                    value = perParValueInput.text                                                                                                      
                                                }
                                            }
                                            border.color:perParValueInput.activeFocus ?"#0057FF" :"transparent"                                      
                                        }
                                    }
                                }
                            }
                            Rectangle
                            {
                                width: paramRectInfo.width - paramCol.padding* 3
                                height: 1
                                anchors.horizontalCenter:parent.horizontalCenter
                                color: Qt.rgba(255/255,255/255,255/255,0.1)
                            }
                            Item
                            {
                                width: paramRectInfo.width - paramCol.padding* 3
                                height: expressionFuncRepeater.count > 0 ? expressionFuncColumn.implicitHeight : 0
                                visible: expressionFuncListModel.count > 0
                                Column
                                {
                                    id:expressionFuncColumn
                                    width: parent.width
                                    spacing: 20
                                    
                                    // 参数列表大标题（只显示一次）
                                    Text
                                    {
                                        text: qsTr("parameter list") // 参数列表
                                        font.family:"微软雅黑"
                                        font.pixelSize:14
                                        font.bold: true
                                        color: "#FFF"
                                    }
                                    
                                    // 遍历所有自定义函数
                                    Repeater
                                    {
                                        id:expressionFuncRepeater
                                        model: expressionFuncListModel
                                        delegate: Column
                                        {
                                            id: perFuncColumn
                                            width: expressionFuncColumn.width
                                            spacing: 10
                                            property int funcIndex: index
                                            
                                            // 分隔线（除了第一个函数）- 虚线样式
                                            Canvas
                                            {
                                                visible: index > 0
                                                width: parent.width
                                                height: 1
                                                onPaint: {
                                                    var ctx = getContext("2d");
                                                    ctx.clearRect(0, 0, width, height);
                                                    ctx.strokeStyle = Qt.rgba(255/255, 255/255, 255/255, 0.1);
                                                    ctx.lineWidth = 1;
                                                    ctx.setLineDash([4, 4]); // 虚线样式：4px实线，4px空白
                                                    ctx.beginPath();
                                                    ctx.moveTo(0, 0.5);
                                                    ctx.lineTo(width, 0.5);
                                                    ctx.stroke();
                                                }
                                                onWidthChanged: requestPaint()
                                            }
                                            
                                            Item
                                            {
                                                width: parent.width * 0.94
                                                height: funcNameText.implicitHeight
                                                Text
                                                {
                                                    id:funcNameText
                                                    anchors.verticalCenter:parent.verticalCenter
                                                    font.family:"微软雅黑"
                                                    font.pixelSize:14
                                                    color: "#FFF"
                                                    text: funcName + "："
                                                }
                                                Image
                                                {
                                                    width: 14
                                                    height: 14
                                                    anchors.left:funcNameText.right
                                                    anchors.leftMargin:4
                                                    anchors.verticalCenter:parent.verticalCenter
                                                    source: "../image/tipBtn.png"
                                                    MouseArea
                                                    {
                                                        anchors.fill:parent
                                                        hoverEnabled: true
                                                        cursorShape: Qt.PointingHandCursor
                                                        onClicked: {
                                                            OperateApi.openHelpInfoUrl('q2')
                                                        }
                                                        ToolTip
                                                        {
                                                            visible:parent.containsMouse
                                                            delay: 500
                                                            y: -funcHelpTip.height-parent.height*0.5-4
                                                            x: (parent.width -funcHelpTip.width)*0.5
                                                            background: CustomToolTip
                                                            {
                                                                id: funcHelpTip
                                                                text: funcHelp + " " + qsTr("click for web help info")
                                                                arrowPosition: 2
                                                                arrowOffset: 0
                                                                arrowSize:6
                                                                backgroundColor: Qt.rgba(0,0,0)
                                                                borderColor:Qt.rgba(1,1,1,0.07)
                                                                textColor: "#FFF"
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                            
                                            Rectangle
                                            {
                                                id:funcExpressionRect
                                                width: parent.width * 0.94
                                                height: 38
                                                radius: 6
                                                color: Qt.rgba(255/255,255/255,255/255,0.1)
                                                
                                                TextField
                                                {
                                                    id:funcExpressionInput
                                                    height: parent.height
                                                    anchors.left:parent.left
                                                    anchors.leftMargin:8
                                                    anchors.right:parent.right
                                                    anchors.rightMargin:10
                                                    placeholderText: qsTr("please input") // 请输入
                                                    placeholderTextColor: Qt.rgba(255/255,255/255,255/255,0.3)
                                                    font.family:"微软雅黑"
                                                    font.pixelSize:14
                                                    color: "#FFF"
                                                    text: funcValue
                                                    background: Rectangle{
                                                        color: "transparent"
                                                    }
                                                    onTextEdited: {
                                                        expressionFuncListModel.setProperty(perFuncColumn.funcIndex, "funcValue", funcExpressionInput.text)
                                                    }
                                                }
                                                border.color:funcExpressionInput.activeFocus ?"#0057FF" :"transparent"
                                            }
                                            
                                            // 该函数的参数列表
                                            Repeater
                                            {
                                                id:funcVariableRepeater
                                                model: funcVariables
                                                delegate: Item
                                                {
                                                    width: perFuncColumn.width
                                                    height: 38 + funcParNameText.implicitHeight + 10
                                                    property var currentParName: parName !== undefined ? parName : ""
                                                    property var currentParValue: parValue !== undefined ? parValue : ""
                                                    Text
                                                    {
                                                        id:funcParNameText
                                                        anchors.left:parent.left
                                                        font.family:"微软雅黑"
                                                        font.pixelSize:14
                                                        color: "#FFF"
                                                        text: qsTr("parameter name:") // 参数名称：
                                                    }
                                                    Rectangle
                                                    {
                                                        width: parent.width * 0.46
                                                        height: 38
                                                        radius: 4
                                                        anchors.top:funcParNameText.bottom
                                                        anchors.topMargin:10
                                                        anchors.left:parent.left
                                                        color: Qt.rgba(255/255,255/255,255/255,0.1)
                                                        TextField
                                                        {
                                                            id:funcParamNameInput
                                                            height: parent.height
                                                            anchors.left:parent.left
                                                            anchors.leftMargin:8
                                                            anchors.right:parent.right
                                                            anchors.rightMargin:10
                                                            placeholderText: qsTr("please input") // 请输入
                                                            placeholderTextColor: Qt.rgba(255/255,255/255,255/255,0.2)
                                                            font.family:"微软雅黑"
                                                            font.pixelSize:14
                                                            color: "#FFF"
                                                            text: currentParName
                                                            background: Rectangle{
                                                                color: "transparent"
                                                            }
                                                            onTextEdited: {
                                                                var vars = expressionFuncListModel.get(perFuncColumn.funcIndex).funcVariables
                                                                vars.setProperty(index, "parName", funcParamNameInput.text)
                                                            }
                                                        }
                                                        border.color:funcParamNameInput.activeFocus ?"#0057FF" :"transparent"
                                                    }
                                                    Text
                                                    {
                                                        id:funcParValueText
                                                        anchors.left:parent.left
                                                        anchors.leftMargin:parent.width * 0.02 + parent.width * 0.46
                                                        font.family:"微软雅黑"
                                                        font.pixelSize:14
                                                        color: "#FFF"
                                                        text: qsTr("parameter value:") // 参数值：
                                                    }
                                                    Rectangle
                                                    {
                                                        id:funcParamValueInputRect
                                                        width: parent.width * 0.46
                                                        height: 38
                                                        radius: 4
                                                        anchors.top:funcParValueText.bottom
                                                        anchors.topMargin:10
                                                        anchors.left:parent.left
                                                        anchors.leftMargin:parent.width * 0.02 + parent.width * 0.46
                                                        color: Qt.rgba(255/255,255/255,255/255,0.1)
                                                        TextField
                                                        {
                                                            id:funcParamValueInput
                                                            height: parent.height
                                                            anchors.left:parent.left
                                                            anchors.leftMargin:8
                                                            anchors.right:parent.right
                                                            anchors.rightMargin:10
                                                            text: currentParValue
                                                            placeholderText: qsTr("please input") // 请输入
                                                            placeholderTextColor: Qt.rgba(255/255,255/255,255/255,0.2)
                                                            font.family:"微软雅黑"
                                                            font.pixelSize:14
                                                            color: "#FFF"
                                                            background: Rectangle{
                                                                color: "transparent"
                                                            }
                                                            onTextEdited: {
                                                                var vars = expressionFuncListModel.get(perFuncColumn.funcIndex).funcVariables
                                                                vars.setProperty(index, "parValue", funcParamValueInput.text)
                                                            }
                                                        }
                                                        border.color:funcParamValueInput.activeFocus ?"#0057FF" :"transparent"
                                                    }
                                                    Image
                                                    {
                                                        width: 14
                                                        height: 14
                                                        source: "../image/close-circle.png"
                                                        anchors.left:funcParamValueInputRect.right
                                                        anchors.verticalCenter:funcParamValueInputRect.verticalCenter
                                                        anchors.leftMargin:Math.min(20,parent.width * 0.05)
                                                        MouseArea
                                                        {
                                                            id:deleteFuncParaMouse
                                                            anchors.fill:parent
                                                            cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                                                            hoverEnabled: true
                                                            ToolTip
                                                            {
                                                                visible:parent.containsMouse
                                                                delay: 500
                                                                y: -deleteFuncParaTip.height-deleteFuncParaMouse.width*0.5-4
                                                                x: (deleteFuncParaMouse.width -deleteFuncParaTip.width)*0.5
                                                                background: CustomToolTip
                                                                {
                                                                    id:deleteFuncParaTip
                                                                    text: qsTr("delete parameter") // 删除参数
                                                                    arrowPosition: 2
                                                                    arrowOffset: 0
                                                                    arrowSize:6
                                                                    borderColor:Qt.rgba(1,1,1,0.07)
                                                                    backgroundColor: Qt.rgba(0,0,0)
                                                                    textColor: "#FFF"
                                                                }
                                                            }
                                                            onClicked: {
                                                                var vars = expressionFuncListModel.get(perFuncColumn.funcIndex).funcVariables
                                                                vars.remove(index)
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                            
                                            Label
                                            {
                                                width: 24
                                                height: 24
                                                font.family:"微软雅黑"
                                                color: "#FFF"
                                                font.pixelSize:20
                                                text: "+"
                                                horizontalAlignment: Text.AlignHCenter
                                                verticalAlignment: Text.AlignVCenter
                                                MouseArea
                                                {
                                                    id:addFuncParaMouse
                                                    anchors.fill:parent
                                                    cursorShape: addFuncParaMouse.containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                                                    hoverEnabled: true
                                                    ToolTip
                                                    {
                                                        visible:parent.containsMouse
                                                        delay: 500
                                                        y: -addFuncParaTip.height-parent.height*0.5+4
                                                        x: (parent.width -addFuncParaTip.width)*0.5
                                                        background: CustomToolTip
                                                        {
                                                            id: addFuncParaTip
                                                            text: qsTr("add parameter") // 新增参数
                                                            arrowPosition: 2
                                                            arrowOffset: 0
                                                            arrowSize:6
                                                            backgroundColor: Qt.rgba(0,0,0)
                                                            borderColor:Qt.rgba(1,1,1,0.07)
                                                            textColor: "#FFF"
                                                        }
                                                    }
                                                    onClicked: {
                                                        var vars = expressionFuncListModel.get(perFuncColumn.funcIndex).funcVariables
                                                        vars.append({"parName":"","parValue":""})
                                                        scrollView.contentY += 40
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }                          
                        }                                               
                    }
                    // 自定义垂直滚动条
                    Rectangle {
                        id: customScrollBar
                        width: 8
                        height: scrollView.height
                        anchors.right: parent.right
                        color:  "transparent"
                        radius: 4
                        visible: scrollView.height < scrollView.contentHeight

                        // 滑块
                        Rectangle {
                            id: handle
                            width: parent.width
                            height: Math.max(20, scrollView.height * (scrollView.height / scrollView.contentHeight))
                            color:Qt.rgba(255/255,255/255,255/255,0.2)
                            radius: 4

                            // 绑定位置到内容滚动比例
                            y: (scrollView.contentY / (scrollView.contentHeight - scrollView.height)) * (scrollView.height - height)

                            // 拖动滑块滚动内容
                            MouseArea {
                                id: handleArea
                                anchors.fill: parent
                                drag.target: handle
                                drag.axis: Drag.YAxis
                                drag.minimumY: 0
                                drag.maximumY: scrollView.height - handle.height

                                onPositionChanged: {
                                    if (drag.active) {
                                        scrollView.contentY = (handle.y / (scrollView.height - handle.height)) * (scrollView.contentHeight - scrollView.height)
                                    }
                                }
                            }
                        }
                    }                    
                }               
            }

            // 拖动手柄
            handle: Rectangle {
                implicitWidth: 6
                color: Qt.rgba(9/255,12/255,20/255,0.7) 
                Rectangle {
                    id: visualHandle
                    width: 1
                    height: parent.height
                    color: Qt.rgba(255/255,255/255,255/255,0.1)
                    anchors.centerIn: parent
                    Behavior on width { 
                        NumberAnimation { duration: 150 }
                    }
                }               
                HoverHandler {
                    acceptedDevices: PointerDevice.Mouse
                    cursorShape:Qt.SizeHorCursor
                    onHoveredChanged: {
                        if (hovered) {
                            visualHandle.color = Qt.rgba(255/255,255/255,255/255,0.2)
                            visualHandle.width = 8;
                        } else {
                            visualHandle.color = Qt.rgba(255/255,255/255,255/255,0.1)
                            visualHandle.width = 1;
                        }
                    }
                }
            }
           
            // 中间展示区域
            Rectangle {
                id: centerItem
                SplitView.minimumWidth: 50
                SplitView.fillWidth: true
                color: Qt.rgba(9/255,12/255,20/255,0.7) 
                Text
                {
                    id:formulaTitileText
                    font.family:"微软雅黑"
                    font.pixelSize:16
                    font.bold:true
                    text: qsTr("equation formula") // 方程公式
                    anchors.left:formulaRect.left
                    anchors.top:parent.top
                    anchors.topMargin:16
                    color: "#FFF"
                } 
                Rectangle
                {
                    id:formulaRect
                    property int formulaHeight: parent.height * 0.48
                    anchors.left:parent.left
                    anchors.leftMargin:10
                    anchors.right:parent.right
                    anchors.rightMargin:isResultExpanded ? 10 : 30
                    height:parent.height * 0.4
                    anchors.top:formulaTitileText.bottom
                    anchors.topMargin:16
                    radius:8                   
                    color:Qt.rgba(255/255,255/255,255/255,0.05)  
                    Column
                    {
                        padding: 16
                        anchors.fill:parent
                        spacing: formulaRect.formulaHeight * 0.024
                        Rectangle
                        {
                            width: formulaRect.width - 32
                            height: formulaRect.formulaHeight * 0.4
                            radius: 8
                            color: Qt.rgba(255/255,255/255,255/255,0.05) 
                            Flickable
                            {
                                id: formulaFlickable
                                x: 8
                                width: parent.width - 16
                                height: parent.height
                                contentWidth: formulaImage.width + 16
                                contentHeight: formulaImage.height
                                boundsBehavior: Flickable.StopAtBounds
                                clip: true

                                // 显示水平滚动条
                                ScrollBar.horizontal: ScrollBar {
                                    parent: formulaFlickable.parent
                                    active: formulaFlickable.moving || formulaFlickable.moving
                                    anchors.left: parent.left
                                    anchors.right: parent.right
                                    anchors.bottom: parent.bottom
                                    policy: ScrollBar.AlwaysOff
                                    visible: formulaFlickable.contentWidth > formulaFlickable.width
                                }

                                Image {
                                    id: formulaImage
                                    source: curEquationUrl
                                    asynchronous: true
                                    smooth: false
                                    antialiasing: false
                                    cache: true
                                    // 保持图片垂直居中
                                    y: (formulaFlickable.height - height) / 2
                                    // 水平居中显示：如果图片比容器小，则居中；如果比容器大，则从左边距8开始显示
                                    x: width < formulaFlickable.width ? (formulaFlickable.width - width) / 2 : 8
                                    // 水平位置可以通过拖动或Flickable控制
                                }
                            }                                                      
                            Text
                            {
                                id:euqtionFormulaText
                                anchors.left:parent.left
                                anchors.top:parent.top
                                anchors.leftMargin:10
                                anchors.topMargin:10
                                text:curSelectedEquationName
                                font.family:"微软雅黑"
                                font.pixelSize:14
                                color: Qt.rgba(255/255,255/255,255/255,0.7)
                            }                            
                        }
                        Item
                        {
                            width: formulaRect.width - 32
                            height: formulaRect.formulaHeight * 0.48
                            Column
                            {
                                anchors.fill:parent
                                Item
                                {
                                    height: parent.height * 0.33
                                    width: formulaRect.width - 32
                                    clip: true
                                    visible:false
                                    Rectangle
                                    {
                                        id:hamiltonianTitle
                                        width: Math.max(latexBoundaryText.implicitWidth,latexInitialText.implicitWidth,latexHamiltonianText.implicitWidth) +10
                                        height: 30
                                        anchors.verticalCenter:parent.verticalCenter
                                        color: Qt.rgba(255/255,255/255,255/255,0.2)
                                        topRightRadius: height * 0.5
                                        bottomRightRadius: height * 0.5
                                        Text
                                        {        
                                            id:latexHamiltonianText                                                             
                                            text: qsTr("Hamiltonian") // 初始条件
                                            font.family:"微软雅黑"
                                            font.pixelSize:14
                                            leftPadding: 8
                                            rightPadding: 4
                                            anchors.verticalCenter:parent.verticalCenter
                                            horizontalAlignment: Text.AlignLeft
                                            color: "#FFF"
                                        }
                                    }                                     
                                    ScrollView {
                                        id: hamiltonianScrollView
                                        height: parent.height
                                        anchors.left: hamiltonianTitle.right
                                        anchors.leftMargin: 32
                                        anchors.right: parent.right
                                        
                                        wheelEnabled: false
                                        
                                        ScrollBar.vertical.policy: ScrollBar.AlwaysOff
                                        ScrollBar.horizontal.policy: ScrollBar.AsNeeded
                                        contentWidth: hamiltonianImageContainer.width
                                                        
                                        Item {
                                            id: hamiltonianImageContainer                
                                            width: Math.max(hamiltonianImage.implicitWidth, hamiltonianScrollView.width)
                                            height: hamiltonianScrollView.height                 
                                            Image {
                                                id: hamiltonianImage                                                  
                                                fillMode: Image.Pad
                                                asynchronous: true
                                                // mipmap: true
                                                antialiasing: false
                                                smooth: false
                                                cache: true                        
                                                anchors.verticalCenter: parent.verticalCenter
                                                anchors.left: parent.left
                                            }
                                        }
                                    }                            
                                    
                                }
                                Item
                                {
                                    height: parent.height * 0.33
                                    width: formulaRect.width - 32
                                    clip: true
                                    Rectangle
                                    {
                                        id:initialConditionTitle
                                        width: Math.max(latexBoundaryText.implicitWidth,latexInitialText.implicitWidth,latexHamiltonianText.implicitWidth) +10
                                        height: 30
                                        anchors.verticalCenter:parent.verticalCenter
                                        color: Qt.rgba(255/255,255/255,255/255,0.2)
                                        topRightRadius: height * 0.5
                                        bottomRightRadius: height * 0.5
                                        MouseArea
                                        {
                                            anchors.fill: parent
                                            cursorShape: Qt.PointingHandCursor
                                            hoverEnabled: true
                                            onEntered: {
                                                        parent.color = Qt.rgba(255/255,255/255,255/255,0.3)
                                                    }
                                            onExited: {
                                                        parent.color = Qt.rgba(255/255,255/255,255/255,0.2)
                                                    }
                                            onClicked: {
                                                switchToModuleType("initialCondition")
                                            }
                                        }
                                        Text
                                        {
                                            id:latexInitialText
                                            text: qsTr("initial condition") // 初始条件
                                            font.family:"微软雅黑"
                                            font.pixelSize:14
                                            anchors.verticalCenter:parent.verticalCenter
                                            horizontalAlignment: Text.AlignLeft
                                            leftPadding: 8
                                            rightPadding: 4
                                            color: "#FFF"
                                        }
                                    }                                                               
                                    ScrollView {
                                        id: initialConditionScrollView
                                        height: parent.height
                                        anchors.left: initialConditionTitle.right
                                        anchors.leftMargin: 32
                                        anchors.right: parent.right
                                        
                                        wheelEnabled: false
                                        
                                        ScrollBar.vertical.policy: ScrollBar.AlwaysOff
                                        ScrollBar.horizontal.policy: ScrollBar.AsNeeded
                                        contentWidth: initialConditionImageContainer.width
                                                        
                                        Item {
                                            id: initialConditionImageContainer                
                                            width: Math.max(hamiltonianImage.implicitWidth, initialConditionScrollView.width)
                                            height: initialConditionScrollView.height                 
                                            Image {
                                                id: initialConditionImage                                                
                                                fillMode: Image.Pad
                                                asynchronous: true
                                                // mipmap: true
                                                antialiasing: false
                                                smooth: false
                                                cache: true                        
                                                anchors.verticalCenter: parent.verticalCenter
                                                anchors.left: parent.left
                                            }
                                        }
                                    } 
                                }
                                Item
                                {
                                    height: parent.height * 0.33
                                    width: formulaRect.width - 32
                                    clip: true
                                    Rectangle
                                    {
                                        id:boundaryConditionTitle
                                        width: Math.max(latexBoundaryText.implicitWidth,latexInitialText.implicitWidth,latexHamiltonianText.implicitWidth) +10
                                        height: 30
                                        anchors.verticalCenter:parent.verticalCenter
                                        color: Qt.rgba(255/255,255/255,255/255,0.2)
                                        topRightRadius: height * 0.5
                                        bottomRightRadius: height * 0.5
                                        MouseArea
                                        {
                                            anchors.fill: parent
                                            cursorShape: Qt.PointingHandCursor
                                            hoverEnabled: true
                                            onEntered: {
                                                        parent.color = Qt.rgba(255/255,255/255,255/255,0.3)
                                                    }
                                            onExited: {
                                                        parent.color = Qt.rgba(255/255,255/255,255/255,0.2)
                                                    }
                                            onClicked: {
                                                switchToModuleType("boundaryCondition")
                                            }
                                        }
                                        Text
                                        {
                                            id:latexBoundaryText
                                            text: qsTr("boundary condition") // 边界条件
                                            font.family:"微软雅黑"
                                            font.pixelSize:14
                                            leftPadding: 8
                                            rightPadding: 4
                                            anchors.verticalCenter:parent.verticalCenter
                                            horizontalAlignment: Text.AlignLeft
                                            color: "#FFF"
                                        }
                                    }                                                             
                                    ScrollView {
                                        id: boundaryConditionScrollView
                                        height: parent.height
                                        anchors.left: boundaryConditionTitle.right
                                        anchors.leftMargin: 32
                                        anchors.right: parent.right
                                        
                                        wheelEnabled: false
                                        
                                        ScrollBar.vertical.policy: ScrollBar.AlwaysOff
                                        ScrollBar.horizontal.policy: ScrollBar.AsNeeded
                                        contentWidth: boundaryConditionImageContainer.width
                                                        
                                        Item {
                                            id: boundaryConditionImageContainer                
                                            width: Math.max(boundaryConditionImage.implicitWidth, boundaryConditionScrollView.width)
                                            height: boundaryConditionScrollView.height                 
                                            Image {
                                                id: boundaryConditionImage                                              
                                                fillMode: Image.Pad
                                                asynchronous: true
                                                // mipmap: true
                                                antialiasing: false
                                                smooth: false
                                                cache: true                        
                                                anchors.verticalCenter: parent.verticalCenter
                                                anchors.left: parent.left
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
                    id:operateInfoTitileText
                    anchors.left:formulaRect.left
                    anchors.right:parent.right
                    anchors.top:formulaRect.bottom
                    anchors.topMargin:10
                    height: 40 
                    clip: true                   
                    Row
                    {
                        anchors.fill:parent
                        leftPadding: 16
                        spacing: 16
                        Repeater
                        {
                            model: operateTabModel
                            delegate: Item
                            {
                                width: tabTitle.width + 10
                                height: operateInfoTitileText.height
                                Text
                                {
                                    id:tabTitle
                                    text: tabName
                                    font.family:"微软雅黑"
                                    font.pixelSize:16
                                    font.bold:true
                                    color: "#FFF"
                                    anchors.centerIn:parent
                                }                               
                                Rectangle
                                {
                                    visible: selected
                                    width: parent.width
                                    height: 2
                                    color: "#0057FF"
                                    anchors.bottom:parent.bottom
                                }
                                MouseArea
                                {
                                    anchors.fill:parent
                                    onClicked: 
                                    {
                                        for(var i = 0; i < operateTabModel.count; i++)
                                        {
                                            operateTabModel.get(i).selected = false
                                        }
                                        selected = true
                                        curOperateWidget = type
                                        operateSwipview.currentIndex = index
                                    }
                                }
                                Image
                                {
                                    visible: "tabCircuit" === type
                                    width: 14
                                    height: 14
                                    anchors.verticalCenter:parent.verticalCenter
                                    anchors.right:parent.right
                                    anchors.rightMargin:-13
                                    source: "../image/tipBtn.png"
                                    MouseArea
                                    {
                                        anchors.fill:parent
                                        hoverEnabled: true
                                        cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                                        ToolTip
                                        {                                                                                                   
                                            visible:parent.containsMouse
                                            delay: 500                                                       
                                            y: -circutHelpInfoTip.height-parent.height*0.5-4
                                            x: (parent.width -circutHelpInfoTip.width)*0.5
                                            background: CustomToolTip
                                            {              
                                                id: circutHelpInfoTip                                                      
                                                                             
                                                arrowPosition: 2 
                                                arrowOffset: 0
                                                arrowSize:6
                                                borderColor:Qt.rgba(1,1,1,0.07)
                                                backgroundColor: Qt.rgba(0,0,0)
                                                textColor: "#FFF"
                                            }
                                        } 
                                        onEntered: 
                                        {
                                            var optionInfo = optionMap.get(typeOptionMap.get("solutionMethod"))
                                            var obj = JSON.parse(optionInfo)
                                            circutHelpInfoTip.text = OperateApi.getParamTsInfo(obj.help,curTranslateType)+qsTr("click for web help info")  
                                        }
                                        onClicked: 
                                        {
                                            OperateApi.openHelpInfoUrl("solutionMethod")
                                        }                                       
                                    }
                                }
                            }
                        }
                    }
                }
                Rectangle
                {
                    id:operateInfoRect
                    anchors.left:parent.left
                    anchors.leftMargin:10
                    anchors.right:parent.right
                    anchors.rightMargin:isResultExpanded ? 10 : 30               
                    anchors.bottom:parent.bottom
                    anchors.bottomMargin:16
                    anchors.top:operateInfoTitileText.bottom
                    radius:8                   
                    color:Qt.rgba(255/255,255/255,255/255,0.05) 
                    clip: true
                    SwipeView
                    {
                        id:operateSwipview
                        anchors.fill:parent
                        currentIndex: 0
                        interactive: false
                        Item
                        {
                            id:calcPage
                            Rectangle
                            {
                                anchors.bottom:isCalculating ? stopCalcInfoItem.top : parent.bottom
                                anchors.top:parent.top    
                                anchors.left:parent.left                           
                                anchors.right:parent.right
                                anchors.leftMargin:16
                                anchors.rightMargin:16
                                anchors.topMargin:16
                                anchors.bottomMargin:isCalculating ? 8 : 16
                                radius: 12
                                color:Qt.rgba(0,0,0,0.4) 
                                clip: true                                                           
                                ListView
                                {
                                    id:calcView
                                    anchors.fill:parent
                                    anchors.leftMargin:16
                                    anchors.rightMargin:16
                                    anchors.topMargin:16
                                    anchors.bottomMargin:10
                                    clip: true
                                    model: calcInfoTextModel
                                    boundsBehavior: Flickable.StopAtBounds
                                    delegate: Item
                                    {
                                        width: calcView.width
                                        height: textItem.implicitHeight
                                        Text {
                                            id: textItem
                                            width: parent.width - 10
                                            anchors.left:parent.left
                                            text: content
                                            wrapMode: Text.Wrap
                                            lineHeight: 1.4
                                            font.family:"微软雅黑"
                                            font.pixelSize:14
                                            color: infoType === 0?"#FFF":"#FF4D4F"
                                        }
                                    }
                                    onCountChanged: 
                                    {
                                        positionViewAtEnd()
                                    }
                                    function positionViewAtEnd() {                                      
                                        if (count > 0) {                                        
                                            currentIndex = count - 1                                          
                                            positionViewAtIndex(currentIndex, ListView.End)
                                        }
                                    }
                                }                                   
                                VerticalScrollBar
                                {
                                    anchors.right:parent.right
                                    anchors.top:calcView.top
                                    scrollView:calcView
                                }
                            }
                            Rectangle
                            {
                                id: stopCalcInfoItem
                                visible: isCalculating
                                width: 44 + stopText.implicitWidth
                                height: 36
                                anchors.right:parent.right
                                anchors.rightMargin:16
                                anchors.bottom:parent.bottom
                                anchors.bottomMargin:8
                                radius: 8
                                color:stopCalcMouse.containsMouse ? "#FF6B6E" : "#FF4D4F"
                                
                                Behavior on color {
                                    ColorAnimation { duration: 150 }
                                }
                                Image
                                {
                                    width: 20
                                    height: 20
                                    anchors.left:parent.left
                                    anchors.leftMargin:8
                                    anchors.verticalCenter:parent.verticalCenter
                                    source: "../image/stop-white.png"
                                }
                                Text
                                {
                                    id:stopText
                                    text: qsTr("stop") // 终止
                                    font.family:"微软雅黑"
                                    font.pixelSize:14                                  
                                    color: "#FFF"
                                    anchors.right:parent.right
                                    anchors.rightMargin:8
                                    anchors.verticalCenter:parent.verticalCenter
                                }
                                MouseArea
                                {
                                    id:stopCalcMouse
                                    anchors.fill:parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: 
                                    {
                                        OperateApi.stopCalculationEquation()
                                        isLoading = false
                                        isCalculating = false                             
                                        calcInfoTextModel.append({"content":qsTr("Calculation task has been terminated"),"infoType":1})
                                        showMsg(CustomMessageTip.SELF_SUCCESS,qsTr("operate success"))
                                    }
                                }
                            }
                        }
                        Item
                        {
                            id:circuitPage
                            Item
                            {
                                visible: curCircuitUrl === ""
                                anchors.fill:parent
                                Image
                                {
                                    width: 192
                                    height: 192
                                    anchors.centerIn:parent
                                    source: "../image/dataEmpty.png"
                                }
                                Text
                                {
                                    text: qsTr("no data") // 暂无数据
                                    font.family:"微软雅黑"
                                    font.pixelSize:14                                  
                                    color: Qt.rgba(255/255,255/255,255/255,0.7)
                                    anchors.horizontalCenter:parent.horizontalCenter
                                    anchors.bottom:parent.bottom
                                    anchors.bottomMargin:parent.height *0.2
                                }
                            }
                            Item
                            {
                                visible: curCircuitUrl !== ""
                                anchors.fill:parent
                                anchors.margins:16
                                Flickable {
                                    id: circuitFlickable
                                    anchors.fill: parent
                                    contentWidth: imageContainer.width
                                    contentHeight: imageContainer.height
                                    clip: true
                                    interactive: true
                                    boundsBehavior: Flickable.StopAtBounds
                                    Item {
                                        id: imageContainer
                                        width: Math.max(circuitImage.implicitWidth, circuitFlickable.width)
                                        height: Math.max(circuitImage.implicitHeight, circuitFlickable.height)
                                        Image {
                                            id: circuitImage
                                            source: curCircuitUrl
                                            fillMode: Image.Pad
                                            asynchronous: true
                                            antialiasing: false
                                            smooth: false
                                            cache: true  
                                            anchors.centerIn: parent
                                        }
                                    }                                                                    
                                }
                                VerticalScrollBar
                                {
                                    anchors.right:parent.right
                                    anchors.rightMargin:-10
                                    scrollView:circuitFlickable
                                }
                                HorizontalScrollBar
                                {
                                    anchors.bottom:parent.bottom
                                    anchors.bottomMargin:-10
                                    scrollView:circuitFlickable
                                }
                                Rectangle
                                {
                                    width: 30
                                    height: 30
                                    radius: 24
                                    anchors.right:parent.right
                                    anchors.rightMargin:16
                                    anchors.bottom:parent.bottom
                                    anchors.bottomMargin:16
                                    color:fullScreenMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : Qt.rgba(0,0,0,0.3)
                                    border.color:Qt.rgba(255/255,255/255,255/255,0.3)
                                    Image
                                    {
                                        width: 14
                                        height: 14
                                        anchors.centerIn:parent
                                        source: "../image/fullScreen.png"
                                    }
                                    MouseArea
                                    {
                                        id:fullScreenMouse
                                        anchors.fill:parent
                                        hoverEnabled: true
                                        cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                                        onClicked: 
                                        {
                                            circuitInfoItem.source = "menu/CircuitInfo.qml" 
                                            circuitInfoItem.item.circuitImagePath = curCircuitUrl
                                        }
                                    }
                                }
                            }
                        }
                    }
                }              
                Rectangle
                {
                    id:resultExpandMidRect
                    width: 18
                    height: 100
                    visible:!isResultExpanded
                    color: resultExpandMidMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.2) : Qt.rgba(255/255,255/255,255/255,0.05)
                    anchors.right:parent.right
                    anchors.verticalCenter: parent.verticalCenter
                    topLeftRadius:8  
                    bottomLeftRadius:8  
                    Image
                    {
                        width: 14
                        height: 14
                        anchors.centerIn:parent
                        source: "../image/down.png"
                        rotation: 90
                    }                                                                  
                    MouseArea {
                        id: resultExpandMidMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: {
                            isResultExpanded = true
                        }
                    }                                    
                }
            }

            // 结果展示区域
            Rectangle {
                visible:isResultExpanded
                implicitWidth:  appWnd.width * 0.28
                SplitView.maximumWidth: appWnd.width * 0.35
                SplitView.minimumWidth: appWnd.width * 0.2
                color: Qt.rgba(9/255,12/255,20/255,0.7) 
                bottomRightRadius:10
                
                Behavior on implicitWidth {
                    NumberAnimation { duration: 200; easing.type: Easing.InOutQuad }
                }
                
                Rectangle
                {
                    id:resultExpandRect
                    width: 18
                    height: 100
                    color: resultExpandMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.2) : Qt.rgba(255/255,255/255,255/255,0.05)
                    anchors.left: resultShowRect.left
                    anchors.verticalCenter: parent.verticalCenter
                    topRightRadius:8
                    bottomRightRadius:8
                    Image
                    {
                        width: 14
                        height: 14
                        anchors.centerIn:parent
                        source: "../image/down.png"
                        rotation: -90
                    } 
                    MouseArea {
                        id: resultExpandMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: {
                            isResultExpanded = false
                        }
                    }                                    
                }
                                              
                Text
                {
                    id:resultTitileText
                    font.family:"微软雅黑"
                    font.pixelSize:16
                    font.bold:true
                    text: qsTr("calculation results") // 计算结果
                    anchors.left:resultShowRect.left
                    anchors.top:parent.top
                    anchors.topMargin:16
                    color: "#FFF"
                } 
                Rectangle
                {
                    id:downLoadBtn
                    width: 30
                    height: 30
                    anchors.top:parent.top
                    anchors.topMargin:16
                    color: downLoadMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.2) : Qt.rgba(255/255,255/255,255/255,0.1)
                    radius: 4
                    anchors.right:parent.right
                    anchors.rightMargin:32
                    Image
                    {
                        width: 14
                        height: 14
                        anchors.centerIn:parent
                        source: "../image/downLoad.png"
                    }
                    MouseArea
                    {
                        id:downLoadMouse
                        anchors.fill:parent
                        hoverEnabled: true
                        cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor               
                        onClicked: 
                        {                                                  
                            downLoadItem.open()

                        }
                    }                  
                } 
                // 下载图片的弹窗
                Dialog 
                {
                    id: downLoadItem
                    x:  downLoadBtn.x-Math.max(dlCol.implicitWidth + padding * 2,110)+ downLoadBtn.width
                    y:  downLoadBtn.y +downLoadBtn.height + 4 
                    width: Math.max(dlCol.implicitWidth + padding * 2,110)
                    height: 130
                    closePolicy: Popup.CloseOnReleaseOutside
                    modal: false
                    padding: 4
                    property var textModel: [qsTr("download data"), qsTr("download pictures"), qsTr("download all")]
                    background: Rectangle {
                        color: "#000"
                        radius: 6
                        border.color: Qt.rgba(1, 1, 1, 0.2)
                    }       
                    contentItem: Column {
                        id: dlCol  
                        property real maxWidth: 0              
                        Repeater {
                            model: downLoadItem.textModel
                            delegate: Rectangle {
                                id: perDLRect  
                                objectName: "perDLRect"                
                                width: Math.max(dlCol.maxWidth,110-8)
                                height: 40
                                radius: 4
                                color: perDownLoadMouse.containsMouse ? Qt.rgba(1, 1, 1, 0.1) : "transparent"
                                Text {
                                    id:perDLText
                                    color: "#FFF"
                                    font.family: "微软雅黑"
                                    font.pixelSize: 14
                                    anchors.left:parent.left
                                    anchors.leftMargin:8
                                    anchors.verticalCenter:parent.verticalCenter
                                    text: modelData
                                }
                                function calculateImplicitWidth() 
                                {
                                    implicitWidth = perDLText.implicitWidth +8
                                }
                                MouseArea {
                                    id: perDownLoadMouse
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                                    onClicked: {
                                        OperateApi.downdResultPicInfo(index)
                                        downLoadItem.close()
                                    }
                                }
                                Component.onCompleted:
                                {
                                    dlCol.updateMaxWidth()
                                }
                            }
                        }           
                        function updateMaxWidth() 
                        {
                            var max = 0
                            for (var i = 0; i < children.length; ++i) {
                                var child = children[i]
                                if (child.objectName === "perDLRect") {   
                                    child.calculateImplicitWidth()                                
                                    max = Math.max(max, child.implicitWidth)
                                }
                            }
                            dlCol.maxWidth = max
                        }
                    }
                }
                Rectangle
                {
                    id:resultShowRect
                    anchors.left:parent.left
                    anchors.leftMargin:10
                    anchors.right:parent.right
                    anchors.rightMargin:10
                    anchors.bottom:parent.bottom
                    anchors.bottomMargin:16
                    anchors.top:resultTitileText.bottom
                    anchors.topMargin:16
                    radius:8
                    border.color:"#28000000"
                    color:Qt.rgba(255/255,255/255,255/255,0.05)
                    Item
                    {
                        id:resultEmptyItem
                        anchors.fill:parent
                        visible: resulIamgeModel.count === 0 && !isLoading
                        Image
                        {
                            id:resultEmptyImage
                            width:192
                            height: 192
                            source: "../image/empty.png"
                            anchors.horizontalCenter:parent.horizontalCenter
                            anchors.top:parent.top
                            anchors.topMargin:0.3* parent.height
                            
                        }
                        Text
                        {
                            font.family:"微软雅黑"
                            font.pixelSize:14
                            text: qsTr("no data") // 暂无数据
                            anchors.horizontalCenter:parent.horizontalCenter
                            anchors.top:resultEmptyImage.bottom
                            color: Qt.rgba(255/255,255/255,255/255,0.7)
                        }
                    }
                    Item
                    {
                        id:resultLoadingItem
                        anchors.fill:parent
                        visible: isLoading || resultLoadingItem.loadingPhase < 5

                        property real progressValue: 0
                        property int loadingPhase: 0  
                        property int completionTimer: 0  
                        property real stopPoint: 0  // 随机停止点

                        Timer {
                            id: progressTimer
                            interval: 100
                            running: isLoading || resultLoadingItem.loadingPhase < 5
                            repeat: true
                            onTriggered: 
                            {                              
                                if (isLoading && resultLoadingItem.loadingPhase === 5) {
                                    resultLoadingItem.progressValue = 0
                                    resultLoadingItem.loadingPhase = 0
                                    resultLoadingItem.completionTimer = 0
                                    // 生成80-99之间的随机停止点
                                    resultLoadingItem.stopPoint = 80 + Math.random() * 19
                                }
                                if (resultLoadingItem.loadingPhase === 0) {                                  
                                    if (!isLoading) {                                      
                                        resultLoadingItem.progressValue = 100
                                        resultLoadingItem.loadingPhase = 4
                                        resultLoadingItem.completionTimer = 0
                                    } else {
                                        resultLoadingItem.progressValue += 1.0  // 从2降低到1
                                        if (resultLoadingItem.progressValue >= 40) {  // 从50降低到40
                                            resultLoadingItem.progressValue = 40
                                            resultLoadingItem.loadingPhase = 1
                                        }
                                    }
                                } else if (resultLoadingItem.loadingPhase === 1) {
                                    // 40-70%慢速增长，但检查isLoading
                                    if (!isLoading) {
                                        // 如果加载完成，直接跳到100%
                                        resultLoadingItem.progressValue = 100
                                        resultLoadingItem.loadingPhase = 4
                                        resultLoadingItem.completionTimer = 0
                                    } else {
                                        resultLoadingItem.progressValue += 0.3  // 从0.5降低到0.3
                                        if (resultLoadingItem.progressValue >= 70) {  // 从90降低到70
                                            resultLoadingItem.progressValue = 70
                                            resultLoadingItem.loadingPhase = 2
                                        }
                                    }
                                } else if (resultLoadingItem.loadingPhase === 2) {
                                    // 70-停止点 很慢增长，但检查isLoading
                                    if (!isLoading) {
                                        // 如果加载完成，直接跳到100%
                                        resultLoadingItem.progressValue = 100
                                        resultLoadingItem.loadingPhase = 4
                                        resultLoadingItem.completionTimer = 0
                                    } else {
                                        resultLoadingItem.progressValue += 0.15  // 从0.2降低到0.15
                                        if (resultLoadingItem.progressValue >= resultLoadingItem.stopPoint) {
                                            resultLoadingItem.progressValue = resultLoadingItem.stopPoint
                                            resultLoadingItem.loadingPhase = 3
                                        }
                                    }
                                } else if (resultLoadingItem.loadingPhase === 3) {
                                    // 停止点阶段，检查isLoading是否为false
                                    if (!isLoading) {
                                        // 当isLoading变为false时，直接跳到100%
                                        resultLoadingItem.progressValue = 100
                                        resultLoadingItem.loadingPhase = 4
                                        resultLoadingItem.completionTimer = 0  // 重置停顿计时器
                                    }
                                } else if (resultLoadingItem.loadingPhase === 4) {
                                    // 100%完成状态，停顿0.3秒（3个100ms间隔）
                                    resultLoadingItem.completionTimer++
                                    if (resultLoadingItem.completionTimer >= 3) {  // 0.3秒停顿
                                        resultLoadingItem.loadingPhase = 5
                                    }
                                } else if (resultLoadingItem.loadingPhase === 5) {
                                    // 停顿完成，停止计时器
                                    running = false
                                }
                            }
                        }
                        onVisibleChanged: {
                            if (visible && loadingPhase === 0) {
                                progressValue = 0
                                completionTimer = 0
                                // 生成80-99之间的随机停止点
                                stopPoint = 80 + Math.random() * 19
                            }
                        }
                 
                        // 圆环进度条
                        Canvas {
                            id: progressCanvas
                            width: 100
                            height: 100
                            anchors.horizontalCenter: parent.horizontalCenter
                            anchors.top: parent.top
                            anchors.topMargin: 0.25 * parent.height

                            onPaint: {
                                var ctx = getContext("2d");
                                var centerX = width / 2;
                                var centerY = height / 2;
                                var radius = 30;
                                var lineWidth = 6;

                                // 清除画布
                                ctx.clearRect(0, 0, width, height);

                                // 绘制背景圆环
                                ctx.beginPath();
                                ctx.arc(centerX, centerY, radius, 0, 2 * Math.PI);
                                ctx.strokeStyle = "rgba(255, 255, 255, 0.2)";
                                ctx.lineWidth = lineWidth;
                                ctx.stroke();

                                // 绘制进度圆环
                                var progress = resultLoadingItem.progressValue / 100;
                                var endAngle = -Math.PI / 2 + (2 * Math.PI * progress);

                                ctx.beginPath();
                                ctx.arc(centerX, centerY, radius, -Math.PI / 2, endAngle);
                                ctx.strokeStyle = "#0057FF";
                                ctx.lineWidth = lineWidth;
                                ctx.lineCap = "round";
                                ctx.stroke();

                                // 绘制进度文字
                                ctx.fillStyle = "white";
                                ctx.font = "16px Arial";
                                ctx.textAlign = "center";
                                ctx.textBaseline = "middle";
                                ctx.fillText(Math.round(resultLoadingItem.progressValue) + "%", centerX, centerY);
                            }
                        }

                        onProgressValueChanged: {
                            progressCanvas.requestPaint()
                        }
                        Text
                        {
                            font.family:"微软雅黑"
                            font.pixelSize:16
                            text: qsTr("Loading Data...")
                            anchors.horizontalCenter:parent.horizontalCenter
                            anchors.top:progressCanvas.bottom
                            anchors.topMargin:10
                            color: "#FFF"
                        }
                    }
                    Item
                    {
                        id:resultImageListItem
                        anchors.fill:parent
                        visible: resulIamgeModel.count !== 0 && !isLoading && !resultLoadingItem.visible
                        clip: true
                        Flickable
                        {
                            id:imageListView
                            anchors.fill:parent
                            anchors.topMargin:24
                            anchors.bottomMargin:24
                            anchors.leftMargin:28
                            anchors.rightMargin:28
                            contentHeight: subImageView.contentHeight

                            ListView
                            {
                                id:subImageView
                                anchors.fill:parent
                                spacing: 30
                                model: resulIamgeModel
                                clip: true
                                delegate: Item
                                {
                                    width: subImageView.width
                                    height: imageLoader.item ? (imageLoader.item.implicitHeight > 0 ? subImageView.width * (imageLoader.item.implicitHeight / imageLoader.item.implicitWidth) : subImageView.width * 0.75) : subImageView.width * 0.75
                                    
                                    property bool isGif: {
                                        var src = imageSource.toString().toLowerCase()
                                        return src.endsWith('.gif')
                                    }
                                    
                                    Loader
                                    {
                                        id: imageLoader
                                        anchors.fill: parent
                                        sourceComponent: parent.isGif ? animatedImageComponent : staticImageComponent
                                    }
                                    
                                    Component
                                    {
                                        id: staticImageComponent
                                        Image
                                        {
                                            fillMode: Image.PreserveAspectFit                                       
                                            antialiasing: true
                                            mipmap: true
                                            smooth: true
                                            cache: true  
                                            source: imageSource
                                            asynchronous: true
                                        }
                                    }
                                    
                                    Component
                                    {
                                        id: animatedImageComponent
                                        AnimatedImage
                                        {
                                            fillMode: Image.PreserveAspectFit
                                            antialiasing: true
                                            smooth: true
                                            cache: false
                                            source: imageSource
                                            asynchronous: true
                                            playing: true
                                            paused: false
                                        }
                                    }
                                }
                            }
                        }
                        VerticalScrollBar
                        {
                            anchors.right:parent.right
                            scrollView:imageListView
                        }
                        Rectangle
                        {
                            width: 30
                            height: 30
                            radius: 24
                            anchors.right:parent.right
                            anchors.rightMargin:16
                            anchors.bottom:parent.bottom
                            anchors.bottomMargin:16
                            color:calcFullScreenMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : Qt.rgba(0,0,0,0.3)
                            border.color:Qt.rgba(255/255,255/255,255/255,0.3)
                            Image
                            {
                                width: 14
                                height: 14
                                anchors.centerIn:parent
                                source: "../image/fullScreen.png"
                            }
                            MouseArea
                            {
                                id:calcFullScreenMouse
                                anchors.fill:parent
                                hoverEnabled: true
                                cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                                onClicked: 
                                {
                                    circuitInfoItem.source = "menu/CalcResult.qml"                                   
                                }
                            }
                        }
                    }
                }               
            }
        }

    }

    Loader
    {
        id:paramDialogLoader
        anchors.fill:parent
    }
    Loader
    {
        id:cloudDiglogLoader
        anchors.fill:parent
    }
    Loader
    {
        id:cloudCalcInfoList
        anchors.fill:parent
    }
    Loader
    {
        id:authorizationItem
        anchors.fill:parent
    }
    Loader
    {
        id:operateDiglogItem
        anchors.fill:parent
    }
    Loader
    {
        id:circuitInfoItem
        anchors.fill:parent
    }       
    Item
    {
        id: quantumIdeOverlay
        anchors.fill: parent
        visible: false
        Rectangle
        {
            id: quantumIdeMask
            anchors.fill: parent
            color: "#00000000"
            visible: quantumIdeOverlay.visible
            MouseArea
            {
                anchors.fill: parent
                onClicked: { 
                    closeQuantumIde()
                }
            }
        }
        Rectangle
        {
            id: quantumIdePanel
            anchors.top: parent.top
            anchors.bottom: parent.bottom
            anchors.right: parent.right
            width: 0
            height: parent.height
            topLeftRadius: 20
            bottomLeftRadius: 20
            color: "#161A22"           
            property bool resizing: false
            property int minPanelWidth: 320
            property int maxPanelWidth: parent.width
            Behavior on width { enabled: !quantumIdePanel.resizing; NumberAnimation { duration: 200; easing.type: Easing.InOutQuad } }
            onWidthChanged:
            {
                if(width === 0)
                {
                    quantumIdeOverlay.visible = false
                }
            }            
            Loader
            {
                id: quantumIdeLoader
                anchors.fill:parent              
            }   
            layer.enabled: true  // 启用分层
            layer.effect: DropShadow {                    
                        horizontalOffset: -10
                        verticalOffset: 0
                        radius: 12
                        samples: 16
                        color: Qt.rgba(0, 0, 0, 0.35)
            }        
            Rectangle
            {
                id: quantumIdeResizeHandle
                width: 8
                anchors.left: parent.left
                anchors.top: parent.top
                anchors.bottom: parent.bottom
                color: "transparent"
                z: 10
                MouseArea
                {
                    id: quantumIdeResizeArea
                    anchors.fill: parent
                    hoverEnabled: true
                    preventStealing: true
                    cursorShape: Qt.SizeHorCursor
                    property real pressSceneX: 0
                    property real startWidth: 0
                    onPressed:(mouse)=>
                    {
                        var p = quantumIdeResizeArea.mapToItem(null, mouseX, mouseY)
                        pressSceneX = p.x
                        startWidth = quantumIdePanel.width
                        quantumIdePanel.resizing = true
                    }
                    onPositionChanged:(mouse)=>
                    {
                        if(!pressed)
                        {
                            return
                        }
                        var p = quantumIdeResizeArea.mapToItem(null, mouseX, mouseY)
                        var currentX = p.x
                        var delta = pressSceneX - currentX
                        var newWidth = startWidth + delta
                        if(newWidth < quantumIdePanel.minPanelWidth) newWidth = quantumIdePanel.minPanelWidth
                        var maxW = quantumIdePanel.parent ? quantumIdePanel.parent.width : newWidth
                        if(newWidth > maxW) newWidth = maxW
                        if(newWidth < 816) newWidth = 830
                        quantumIdePanel.width = newWidth
                    }
                    onReleased:(mouse)=>
                    {
                        quantumIdePanel.resizing = false
                    }
                }
            }
        }
    }
    Loader
    {
        id:messageBoxLoader
        anchors.horizontalCenter:parent.horizontalCenter
        anchors.top:parent.top
        anchors.topMargin:Math.min(parent.height * 0.05,30)
    } 
    function openQuantumIde(filePath)
    {
        quantumIdeLoader.source = "qrc:/qml/QuantumIde/components/CodeEditor.qml"
        quantumIdeOverlay.visible = true
        quantumIdePanel.width = Math.max(appWnd.width * 0.45, 830)       
        if (quantumIdeLoader.item && quantumIdeLoader.item.updateFileModel) {
            quantumIdeLoader.item.updateFileModel(filePath)
        }
    }
    function closeQuantumIde()
    {
        quantumIdePanel.width = 0
        quantumIdeLoader.source = ""
    }
    Connections {
        target: quantumIdeLoader.item
        function onCloseWidget()
        {
            if(target)
            {
                closeQuantumIde()
            }
        }
    }
    // 参数弹框槽函数处理
    Connections {
        target: operateDiglogItem.item
        function onCloseCurDiglog()
        {
            if(target)
            {
                operateDiglogItem.source = ""
            }          
        }
    }   
    Connections {
        target: circuitInfoItem.item
        function onCloseWidget()
        {
            if(target)
            {
                circuitInfoItem.source = ""
            }          
        }       
    }   
    Connections {
        target: cloudCalcInfoList.item
        function onCloseCurResultWidget()
        {
            if(target)
            {
                cloudCalcInfoList.source = ""
            }          
        }
    } 
    Connections {
        target: paramDialogLoader.item
        function onCloseCurDiglog()
        {
            if(target)
            {
                paramDialogLoader.source = ""
            }          
        }
    }     
    Connections {
        target: cloudDiglogLoader.item
        function onCloseCurDiglog()
        {
            if(target)
            {
                cloudDiglogLoader.source = ""
            }          
        }
    }  
    Connections {
        target: authorizationItem.item
        function onCloseCurDiglog()
        {
            if(target)
            {
                authorizationItem.source = ""
            }          
        }
    }    
    function judgeAuthorization(isShow,isZN)
    {
        iszn_CH = isZN
        for(var i = 0; i< translateModel.count ; i++)
        {
            translateModel.get(i).selected = false
            if(iszn_CH && translateModel.get(i).tsType === "zh")
            {
                translateModel.get(i).selected = true
                curTranslateText = translateModel.get(i).tsText
                curTranslateType = translateModel.get(i).tsType
            }
            else if(!iszn_CH && translateModel.get(i).tsType === "en")
            {
                translateModel.get(i).selected = true
                curTranslateText = translateModel.get(i).tsText
                curTranslateType = translateModel.get(i).tsType
            }
        }
        if(!isShow)
        {
            authorizationItem.source = "commonUI/CustomDiglog.qml"
            authorizationItem.item.dilogWidth = 500
            authorizationItem.item.diglogHeight = 300 
            authorizationItem.item.isMaskClick = true
            authorizationItem.item.isCloseDiglog = false
            authorizationItem.item.dialogRadius = 20
            authorizationItem.item.openAuthorizationDialog(iszn_CH)
        }
    }
    //展示计算信息
    function setProcessInfo(msgType,msgInfo,processStep)
    {
        cloudCalcInfoList.source  = "menu/CloudCalcStatus.qml"
        cloudCalcInfoList.item.setProcessInfo(msgType,msgInfo,processStep)     
    }   
    // 展示提示信息
    function showMsg(type , info)
    {
        messageBoxLoader.source = "commonUI/CustomMessageTip.qml"                             
        messageBoxLoader.item.showMessageInfo(type,info)
    }
    // 更新计算信息
    function updateCalcInfoText(infoType: int,calcInfo: string)
    {
        if(infoType === 1) 
        {
            isLoading = false
            isCalculating = false
        }
        calcInfoTextModel.append({"content":calcInfo,"infoType":infoType})
    }

    function normalizePath(p) {
        if (!p) return "";
        return ("" + p).replace(/\\/g, "/"); 
    }

    // 更新量子电路图
    function updateCircuitUrl(filePath:string)
    {
        isLoading = false
        curCircuitUrl = "file:///"+normalizePath(filePath)       
    }

    // 更新计算结果得到的图
    function updateResultInfoImage(resultInfo)
    {   
        isLoading = false
        isCalculating = false
        for(var i = 0 ; i < resultInfo.length; i++)
        {          
            var source = "file:///"+normalizePath(resultInfo[i])
            resulIamgeModel.append({"imageSource":source})
        }            
    }
    // 根绝渲染的type更新界面上的公式
    function updateLatexRenderInfo(filePath: string , optionType: string, errorMsg: string)
    {      
        if(optionType.search("config") !== -1)
        {
            return
        }
        if(optionType.search("equation") !== -1)
        {
            curEquationUrl = "file:///" + normalizePath(filePath)
        }
        else if(optionType.search("boundaryCondition") !== -1)
        {
            boundaryConditionImage.source = "file:///" + filePath
        }
        else if(optionType.search("initialCondition") !== -1)
        {
            initialConditionImage.source = "file:///" + normalizePath(filePath)
        }
        else if(optionType.search("hamiltonian")  !== -1)
        {
            hamiltonianImage.source = "file:///" + normalizePath(filePath)
        }
    }

    // 切换到指定模块类型的公共函数
    function switchToModuleType(targetType) {
        // 保存当前界面修改的参数
        var curOptionType = ""
        // 离散格式 边界条件 初始条件整合在一起了
        if(curLeftType === "discreteFormat" || curLeftType === "boundaryCondition" || curLeftType === "initialCondition")
        {
            curOptionType = typeOptionMap.get("equation")
        }
        else
        {
            curOptionType = typeOptionMap.get(curLeftType)
        }
        var curOptionInfo = optionMap.get(curOptionType)
        var saveOption = saveOptionDetail(curOptionInfo)
        optionMap.set(curOptionType, saveOption)

        // 切换条件选择
        for(var i = 0; i < paramTypeModel.count; i++)
        {
            paramTypeModel.get(i).selected = false
        }
        curLeftType = targetType

        // 找到并选中目标类型的菜单项
        for(var i = 0; i < paramTypeModel.count; i++)
        {
            if(paramTypeModel.get(i).itemType === targetType)
            {
                paramTypeModel.get(i).selected = true
                break
            }
        }

        // 解析字符串并更新界面
        var obj = JSON.parse(curParamJsonStr)
        var dataObj = obj.data
        if(dataObj.length === 0)
        {
            // 提示当前json字符串格式或参数不对
            return
        }
        equationTypeModel.clear()
        for(var i = 0; i < dataObj.length; i++)
        {
            var type = dataObj[i].type
            var optionList = []
            if(type === curLeftType || ((curLeftType === "initialCondition" || curLeftType === "discreteFormat" || curLeftType === "boundaryCondition") && type === "equation")) // 判断当前是哪个参数
            {
                if(type === curLeftType)
                {
                    optionList = dataObj[i].options
                }
                else if(type === "equation" && curLeftType=== "initialCondition")
                {
                    var equationType = typeOptionMap.get(type)
                    try {
                        var parsedData = JSON.parse(optionMap.get(equationType))
                        optionList = parsedData.initialCondition || []
                    } catch(e) {
                        optionList = []
                    }
                }
                else if(type === "equation" && curLeftType=== "boundaryCondition")
                {
                    var equationType = typeOptionMap.get(type)
                    try {
                        var parsedData = JSON.parse(optionMap.get(equationType))
                        optionList = parsedData.boundaryCondition || []
                    } catch(e) {
                        optionList = []
                    }
                }
                else if(type === "equation" && curLeftType=== "discreteFormat")
                {
                    var equationType = typeOptionMap.get(type)
                    try {
                        var parsedData = JSON.parse(optionMap.get(equationType))
                        optionList = parsedData.discreteFormat || []
                    } catch(e) {
                        optionList = []
                    }
                }
                for(var j = 0; j < optionList.length; j++)
                {
                    var optionObj = optionList[j]
                    var boundaryCondition = ""
                    var discreteFormat = ""
                    var initialCondition = ""
                    if(curLeftType=== "equation")
                    {
                        optionObj = optionList[j].equation
                        try {
                            var parsedOption = JSON.parse(optionMap.get(optionObj.type))
                            if(parsedOption && parsedOption.equation) {
                                boundaryCondition = parsedOption.equation.boundaryCondition || ""
                                discreteFormat = parsedOption.equation.discreteFormat || ""
                                initialCondition = parsedOption.equation.initialCondition || ""
                            }
                        } catch(e) {
                            console.log("Error parsing option:", e)
                            boundaryCondition = ""
                            discreteFormat = ""
                            initialCondition = ""
                        }
                    }
                    var itemName =OperateApi.getParamTsInfo(optionObj.name,curTranslateType)
                    var latex = optionObj.latex
                    var customEquationPath = optionObj.customEquationPath || ""
                    var hamiltonian = ""
                    var methodList = []
                    if(curLeftType === "equation")
                    {
                        hamiltonian = optionObj.hamiltonian
                        methodList = optionObj.methodList || []
                    }
                    var optionType = optionObj.type
                    var isSelected = false
                    if(typeOptionMap.has(curLeftType))
                    {
                        if(typeOptionMap.get(curLeftType) === optionType)
                        {
                            isSelected = true
                        }
                    }
                    else
                    {
                        if(j === 0)
                        {
                            isSelected = true // 默认选中第一个
                            typeOptionMap.set(curLeftType,optionType)
                        }
                    }
                    if(isSelected)
                    {
                        var optionInfo = optionMap.get(optionType)
                        if(type !== curLeftType)
                        {
                            optionInfo = optionMap.get(typeOptionMap.get(type))
                        }

                        parseOptionDetail(optionInfo,optionType)
                        if(optionType.search("boundaryCondition") !== -1 || optionType.search("initialCondition") !== -1 /*|| optionType.search("equation") !== -1*/)
                        {
                            OperateApi.getLatexRenderPng(latex,optionType,1.0)
                        }
                        // 更新当前选中方程的methodList
                        if(curLeftType === "equation")
                        {
                            curSelectedEquationMethodList = methodList
                        }
                    }
                    equationTypeModel.append({"itemName":itemName,"itemType":optionType,"latex":latex,"hamiltonian":hamiltonian,"selected":isSelected,"boundaryCondition":boundaryCondition,"discreteFormat":discreteFormat,"initialCondition":initialCondition,"customEquationPath":customEquationPath })
                }
                break
            }
        }
        
        // 如果切换到薛定谔化模块，检查当前选择的方法是否在可用列表中
        if(curLeftType === "solutionMethod" && curSelectedEquationMethodList.length > 0)
        {
            var currentSelected = typeOptionMap.get(curLeftType)
            var isValidMethod = false
            
            // 检查当前选中的方法是否在可用列表中
            for(var k = 0; k < curSelectedEquationMethodList.length; k++)
            {
                if(currentSelected === curSelectedEquationMethodList[k])
                {
                    isValidMethod = true
                    break
                }
            }
            
            // 如果当前方法不可用，取消所有选择并默认选择第一个
            if(!isValidMethod)
            {
                for(var m = 0; m < equationTypeModel.count; m++)
                {
                    equationTypeModel.get(m).selected = false
                }
                
                // 选择第一个可用的方法
                if(equationTypeModel.count > 0)
                {
                    equationTypeModel.get(0).selected = true
                    var firstItemType = equationTypeModel.get(0).itemType
                    typeOptionMap.set(curLeftType, firstItemType)
                    
                    // 解析第一个方法的参数
                    var firstOptionJson = optionMap.get(firstItemType)
                    parseOptionDetail(firstOptionJson, firstItemType)
                }
            }
        }
    }

    // 保存上一次操作完的参数
    function saveOptionDetail(lastOptionJson)
    {        
        var operateObj = null
        var jsonObj = JSON.parse(lastOptionJson)
        if(curLeftType === "initialCondition")   
        {
            var optionList = jsonObj.initialCondition
            jsonObj.equation.initialCondition = typeOptionMap.get(curLeftType)
            for(var i = 0 ; i< optionList.length; i++)
            {
                if(optionList[i].type === typeOptionMap.get("initialCondition"))
                {
                    operateObj = optionList[i]
                    break
                }
            }
        }  
        else if(curLeftType === "discreteFormat")   
        {
            var optionList = jsonObj.discreteFormat
            jsonObj.equation.discreteFormat = typeOptionMap.get(curLeftType)
            for(var i = 0 ; i< optionList.length; i++)
            {
                if(optionList[i].type === typeOptionMap.get("discreteFormat"))
                {
                    operateObj = optionList[i]
                    break
                }
            }
        } 
        else if(curLeftType === "boundaryCondition")   
        {
            var optionList = jsonObj.boundaryCondition
            jsonObj.equation.boundaryCondition = typeOptionMap.get(curLeftType)
            for(var i = 0 ; i< optionList.length; i++)
            {
                if(optionList[i].type === typeOptionMap.get("boundaryCondition"))
                {
                    operateObj = optionList[i]
                    break
                }
            }
        } 
        else if(curLeftType === "equation") 
        {
            operateObj = jsonObj.equation
        }
        else 
        {
            operateObj = jsonObj
        }
        // 参数值获取
        if(operateObj && operateObj.par_fix)
        {
            for(var i = 0 ; i < paramListModel.count; i++)
            {
                var valueInfo = paramListModel.get(i).value
                if(operateObj.par_fix[i])
                {
                    operateObj.par_fix[i].value = valueInfo
                }
            }
        }
        // 高级参数列表（自定义函数列表）
        if(operateObj.par_func && operateObj.par_func.length !== 0)
        {
            // 遍历所有自定义函数
            for(var funcIdx = 0; funcIdx < expressionFuncListModel.count; funcIdx++)
            {
                if(funcIdx < operateObj.par_func.length)
                {
                    var funcData = expressionFuncListModel.get(funcIdx)
                    operateObj.par_func[funcIdx].value = funcData.funcValue
                    
                    // 获取该函数的参数列表
                    var parList = []
                    var funcVars = funcData.funcVariables
                    for(var j = 0; j < funcVars.count; j++)
                    {
                        parList.push({
                            "name": funcVars.get(j).parName,
                            "value": funcVars.get(j).parValue
                        })
                    }
                    operateObj.par_func[funcIdx].par = parList
                }
            }
        }

        // 如果 operateObj 为 null，返回原始 JSON
        if(!operateObj)
        {
            return JSON.stringify(jsonObj)
        }

        return JSON.stringify(jsonObj)
    }
    // 解析每个参数下的具体参数项目
    function parseOptionDetail(jsonStr: string,itemType: string)
    {        
        var optionObj = JSON.parse(jsonStr)
        if(curLeftType === "boundaryCondition")
        {
            var optionList = optionObj.boundaryCondition
            for(var i = 0; i < optionList.length; i++)
            {
                if(optionList[i].type === itemType)
                {
                    optionObj = optionList[i]
                    break
                }
            }
        }
        else if(curLeftType === "initialCondition")
        {
            var optionList = optionObj.initialCondition
            for(var i = 0; i < optionList.length; i++)
            {
                if(optionList[i].type === itemType)
                {
                    optionObj = optionList[i]
                    break
                }
            }
        }
        else if(curLeftType === "discreteFormat")
        {
            var optionList = optionObj.discreteFormat
            for(var i = 0; i < optionList.length; i++)
            {
                if(optionList[i].type === itemType)
                {
                    optionObj = optionList[i]
                    break
                }
            }
        }
        else if(curLeftType === "equation")
        {
            optionObj = optionObj.equation
        }
        
        var paramList = optionObj.par_fix || []
        var funList = optionObj.par_func || []                                              
        // 方程参数配置解析
        paramListModel.clear()
        for(var k = 0 ; k < paramList.length; k++)
        {
            var paramName = paramList[k].name
            var description =OperateApi.getParamTsInfo(paramList[k].description,curTranslateType)   
            var help = OperateApi.getParamTsInfo(paramList[k].help,curTranslateType)  
            var value = paramList[k].value
            paramListModel.append({"paramName":paramName,"value":value,"help":help,"description":description})
        } 
        // 函数表达式配置解析
        variableListModel.clear()
        expressionFuncListModel.clear()
        curExpressionName = ""
        curExpressionLatex = ""
        curExpressionValue = ""
        
        // 遍历所有自定义函数
        for(var m = 0 ; m < funList.length; m++)
        {
            var funcName = funList[m].name
            var funcValue = funList[m].value
            var funcHelp = OperateApi.getParamTsInfo(funList[m].help, curTranslateType)
            var parList = funList[m].par || []
            
            // 创建该函数的参数ListModel
            var funcVariablesModel = Qt.createQmlObject('import QtQuick; ListModel {}', expressionFuncListModel)
            for(var n = 0; n < parList.length; n++)
            {
                funcVariablesModel.append({
                    "parName": parList[n].name,
                    "parValue": parList[n].value
                })
            }
            
            // 添加函数到列表
            expressionFuncListModel.append({
                "funcName": funcName,
                "funcValue": funcValue,
                "funcHelp": funcHelp,
                "funcVariables": funcVariablesModel
            })
            
            // 兼容旧代码，保留第一个函数的信息
            if(m === 0)
            {
                curExpressionName = funcName
                curExpressionValue = funcValue
                curExpressionHelp = funcHelp
            }
        } 
    }

    function setIsLoadingStatus(loading)
    {
        isLoading = loading
    } 

    // 更新计算成功率
    function updateRateInfo(rateInfo,error)
    {
        if(error === "")
        {
            curSuccessRate = rateInfo
        }
        else
        {
            curSuccessRate = "--"
            showMsg(CustomMessageTip.SELF_ERROR,qsTr("Parameter parsing error,Please refer to the detailed information of the calculation interface"))
            if(paramDialogLoader.source !== "" )
            {
                var optionList = error.split("@")
                paramDialogLoader.item.updateCalcDiglogInfo(optionList,curTranslateType)
            }
        }
    }
    function setCurCloudRunningInfo(jsonStr,runningList)
    {
        cloudDiglogLoader.item.setCloudRunningInfo(jsonStr,runningList)
    }
    function updateParameterTranslationInfo()
    {
        // 更新当前所有选方程的名字
        var curEquation = optionMap.get(typeOptionMap.get("equation"))
        var optionObj = JSON.parse(curEquation)
        curSelectedEquationName = OperateApi.getParamTsInfo(optionObj.equation.name,curTranslateType)
        var selectedEquationType = typeOptionMap.has("equation") ? typeOptionMap.get("equation") : ""

        // 更新当前参数信息
        var obj = JSON.parse(curParamJsonStr)
        var dataObj = obj.data
        if(dataObj.length === 0)
        {
            // 提示当前json字符串格式或参数不对
            return
        }
        equationTypeModel.clear()
        equationGroupModel.clear()
        hamiltonianListModel.clear()

        // 重新创建分组结构
        var groupsStr = OperateApi.getGroupList(levelIndex)
        var groups = JSON.parse(groupsStr)
        var groupMap = new Map()

        for(var g = 0; g < groups.length; g++)
        {
            var groupId = groups[g].groupIndex || g  // 使用 groupIndex 字段
            var groupName = groups[g].groupName || qsTr("Default Group")  // 使用 groupName 字段
            groupMap.set(groupId, groupName)

            var equationsModel = Qt.createQmlObject('import QtQuick; ListModel {}', equationGroupModel)
            equationGroupModel.append({
                "groupId": groupId,
                "groupName": OperateApi.getParamTsInfo(groupName,curTranslateType),
                "equations": equationsModel,
                "isExpanded": false
            })
        }

        if(groups.length === 0)
        {
            var defaultGroupModel = Qt.createQmlObject('import QtQuick; ListModel {}', equationGroupModel)
            equationGroupModel.append({
                "groupId": 0,
                "groupName": qsTr("Default"),
                "equations": defaultGroupModel,
                "isExpanded": true
            })
            groupMap.set(0, qsTr("Default"))
        }

        for(var clearIndex = 0; clearIndex < equationGroupModel.count; clearIndex++)
        {
            var clearGroup = equationGroupModel.get(clearIndex)
            if(clearGroup.equations)
            {
                clearGroup.equations.clear()
            }
        }

        var equationOptionList = []
        for(var eqIdx = 0; eqIdx < dataObj.length; eqIdx++)
        {
            if(dataObj[eqIdx].type === "equation")
            {
                equationOptionList = dataObj[eqIdx].options || []
                break
            }
        }

        for(var eqIndex = 0; eqIndex < equationOptionList.length; eqIndex++)
        {
            var eqWrapper = equationOptionList[eqIndex]
            var equationEntry = eqWrapper.equation ? eqWrapper.equation : eqWrapper
            var groupIndex = equationEntry.groupIndex !== undefined ? equationEntry.groupIndex : (eqWrapper.groupIndex || 0)
            if(!groupMap.has(groupIndex))
            {
                groupIndex = 0
            }

            var equationName = OperateApi.getParamTsInfo(equationEntry.name,curTranslateType)
            var equationTypeValue = equationEntry.type
            var equationHamiltonian = equationEntry.hamiltonian || ""
            var equationBoundary = equationEntry.boundaryCondition || ""
            var equationDiscrete = equationEntry.discreteFormat || ""
            var equationInitial = equationEntry.initialCondition || ""
            var equationCustomPath = equationEntry.customEquationPath || ""
            var equationMethodList = equationEntry.methodList || []
            var isEquationSelected = false
            if(selectedEquationType !== "")
            {
                isEquationSelected = (selectedEquationType === equationTypeValue)
            }
            else
            {
                isEquationSelected = (eqIndex === 0)
            }

            if(isEquationSelected)
            {
                if(selectedEquationType !== equationTypeValue)
                {
                    selectedEquationType = equationTypeValue
                    typeOptionMap.set("equation", equationTypeValue)
                }
                curSelectedEquationName = equationName
                curSelectedEquationMethodList = equationMethodList
            }

            var equationData = {
                "itemName": equationName,
                "itemType": equationTypeValue,
                "latex": equationEntry.latex,
                "hamiltonian": equationHamiltonian,
                "selected": isEquationSelected,
                "boundaryCondition": equationBoundary,
                "discreteFormat": equationDiscrete,
                "initialCondition": equationInitial,
                "customEquationPath": equationCustomPath
            }

            for(var gi = 0; gi < equationGroupModel.count; gi++)
            {
                var group = equationGroupModel.get(gi)
                if(group.groupId === groupIndex && group.equations)
                {
                    if(isEquationSelected)
                    {
                        group.isExpanded = true
                    }
                    group.equations.append(equationData)
                    break
                }
            }
        }

        // 更新哈密顿量
        var tempObj = JSON.parse(optionMap.get(typeOptionMap.get("equation")))
        var hamiltonianList = tempObj.hamiltonian
        var hamiltonianType = tempObj.equation.hamiltonian
        parseHamiltonianInfo(hamiltonianList,hamiltonianType)
        for(var i = 0 ; i < dataObj.length; i++)
        {
            var type = dataObj[i].type    
            var optionList = []                                                                                                                                     
            if(type === curLeftType || ((curLeftType === "initialCondition" || curLeftType === "discreteFormat" || curLeftType === "boundaryCondition") && type === "equation")) // 判断当前是哪个参数
            {
                if(type === curLeftType)
                {
                    optionList = dataObj[i].options
                }
                else if(type === "equation" && curLeftType=== "initialCondition")
                {
                    var equationType =  typeOptionMap.get(type)
                    optionList = JSON.parse(optionMap.get(equationType)).initialCondition
                }  
                else if(type === "equation" && curLeftType=== "boundaryCondition")
                {
                    var equationType =  typeOptionMap.get(type)
                    optionList = JSON.parse(optionMap.get(equationType)).boundaryCondition
                } 
                else if(type === "equation" && curLeftType=== "discreteFormat")
                {
                    var equationType =  typeOptionMap.get(type)
                    optionList = JSON.parse(optionMap.get(equationType)).discreteFormat
                }                                      
                for(var j = 0; j < optionList.length; j++)
                {
                    optionObj = optionList[j]
                    var boundaryCondition = ""
                    var discreteFormat = ""
                    var initialCondition = ""
                    var hamiltonian = ""
                    if(curLeftType=== "equation")
                    {
                        optionObj = optionList[j].equation
                        try {
                            var parsedOption = JSON.parse(optionMap.get(optionObj.type))
                            if(parsedOption && parsedOption.equation) {
                                boundaryCondition = parsedOption.equation.boundaryCondition || ""
                                discreteFormat = parsedOption.equation.discreteFormat || ""
                                initialCondition = parsedOption.equation.initialCondition || ""
                            }
                        } catch(e) {
                            console.log("Error parsing option:", e)
                            boundaryCondition = ""
                            discreteFormat = ""
                            initialCondition = ""
                        }
                    }
                    var itemName =OperateApi.getParamTsInfo(optionObj.name,curTranslateType)                                           
                    var latex = optionObj.latex 
                    var customEquationPath = optionObj.customEquationPath || ""
                    var methodList = []
                    if(curLeftType === "equation")
                    {
                        hamiltonian = optionObj.hamiltonian
                        methodList = optionObj.methodList || []
                    }
                    var optionType = optionObj.type                                                                               
                    var isSelected = false                                            
                    if(typeOptionMap.has(curLeftType))
                    {   
                        var mappedType = typeOptionMap.get(curLeftType)                           
                        if(curLeftType === "equation")
                        {
                            selectedEquationType = mappedType
                        }
                        if(mappedType === optionType)
                        {
                            isSelected = true
                        }
                    }
                    else
                    {
                        if(j === 0)
                        {                   
                            isSelected = true // 默认选中第一个             
                            if(curLeftType === "equation")
                            {
                                selectedEquationType = optionType
                            }                                                              
                        } 
                    }  
                    if(isSelected)   
                    {        
                        var optionInfo = optionMap.get(optionType)
                        if(type !== curLeftType)
                        {
                            optionInfo = optionMap.get(typeOptionMap.get(type))
                        }                                                                                                                                                                                                                     
                        parseOptionDetail(optionInfo,optionType)
                        if(optionType.search("boundaryCondition") !== -1 || optionType.search("initialCondition") !== -1)
                        {
                            OperateApi.getLatexRenderPng(latex,optionType,1.0)
                        }
                        // 更新当前选中方程的methodList
                        if(curLeftType === "equation")
                        {
                            curSelectedEquationMethodList = methodList
                        }
                    }
                    equationTypeModel.append({"itemName":itemName,"itemType":optionType,"latex":latex,"hamiltonian":hamiltonian,"selected":isSelected,"boundaryCondition":boundaryCondition,"discreteFormat":discreteFormat,"initialCondition":initialCondition,"customEquationPath":customEquationPath})
                }
            }
        }      
       
        // 更新语言后重新计算左侧菜单宽度
        Qt.callLater(leftParamTypeView.updateMaxWidth)
    }
    // 参数选项更新
    function updateParameterOptions(jsonStr: string,tsTypeInfo:string)
    {
        // 数据清空
        curTranslateType = tsTypeInfo
        equationTypeModel.clear()
        equationGroupModel.clear()
        paramListModel.clear()
        variableListModel.clear()
        expressionFuncListModel.clear()
        curExpressionName = ""
        curExpressionLatex = ""
        curExpressionValue = ""
        curSelectedEquationName = ""
        curLeftType = "equation"
        typeOptionMap.clear()
        optionMap.clear()
        for(var i = 0 ; i < paramTypeModel.count ; i++)
        {
            paramTypeModel.get(i).selected = false
            if(i == 0)
            {
                paramTypeModel.get(i).selected = true
            }
        }

        // 获取分组信息
        var groupsStr = OperateApi.getGroupList(levelIndex)
        var groups = JSON.parse(groupsStr)

        // 创建分组映射
        var groupMap = new Map()
        for(var g = 0; g < groups.length; g++)
        {
            var groupId = groups[g].groupIndex || g  // 使用 groupIndex 字段
            var groupName = groups[g].groupName || qsTr("Default Group")  // 使用 groupName 字段
            groupMap.set(groupId, groupName)

            // 为每个分组创建空的方程列表
            var equationsModel = Qt.createQmlObject('import QtQuick; ListModel {}', equationGroupModel)
            equationGroupModel.append({
                "groupId": groupId,
                "groupName": OperateApi.getParamTsInfo(groupName,curTranslateType),
                "equations": equationsModel,
                "isExpanded": g === 0  // 默认展开第一个分组
            })
        }

        // 处理没有分组的情况
        if(groups.length === 0)
        {
            var defaultGroupModel = Qt.createQmlObject('import QtQuick; ListModel {}', equationGroupModel)
            equationGroupModel.append({
                "groupId": 0,
                "groupName": qsTr("Default"),
                "equations": defaultGroupModel,
                "isExpanded": true
            })
            groupMap.set(0, qsTr("Default"))
        }    

        curParamJsonStr = jsonStr
        var obj = JSON.parse(jsonStr)
        var dataObj = obj.data
        if(dataObj.length === 0)
        {
            // 提示当前json字符串格式或参数不对
            return
        }
        for(var i = 0 ; i < dataObj.length; i++)
        {
            var type = dataObj[i].type    
            var optionList = dataObj[i].options                                                
            for(var j = 0; j < optionList.length; j++)
            {
                if(type === "equation") // 默认展示方程类型选择界面
                {
                    var equationObj = optionList[j].equation
                    var itemName = equationObj.name
                    var itemType = equationObj.type
                    var paramList = equationObj.par_fix
                    var funList = equationObj.par_func  
                    var hamiltonian = equationObj.hamiltonian    
                    var latex = equationObj.latex
                    var methodList = equationObj.methodList || []
                    var isSelected = false    
                    // 当前方程选择的初始条件、边界条件、离散格式
                    var boundaryCondition = equationObj.boundaryCondition || ""
                    var discreteFormat = equationObj.discreteFormat || ""
                    var initialCondition = equationObj.initialCondition || ""   
                    // 自定义方程路径
                    var customEquationPath = equationObj.customEquationPath || ""

                    // 获取方程的分组索引，如果没有则使用默认分组
                    var groupIndex = equationObj.groupIndex || 0
                    if(!groupMap.has(groupIndex))
                    {
                        groupIndex = 0
                    }
                    if(j === 0)
                    {                                          
                        isSelected = true // 默认选中第一个
                        curSelectedEquationName = OperateApi.getParamTsInfo(itemName,curTranslateType)
                        curSelectedEquationMethodList = methodList
                        typeOptionMap.set(curLeftType,itemType)  
                        typeOptionMap.set("boundaryCondition",boundaryCondition)
                        typeOptionMap.set("discreteFormat",discreteFormat)
                        typeOptionMap.set("initialCondition",initialCondition)
                        typeOptionMap.set("hamiltonian",hamiltonian)
                        OperateApi.getLatexRenderPng(latex,itemType,1.0)   
                        // 解析哈密顿量
                        var hamiltonianList = optionList[j].hamiltonian  
                        parseHamiltonianInfo(hamiltonianList,hamiltonian)                
                        // 方程参数配置解析
                        for(var k = 0 ; k < paramList.length; k++)
                        {
                            var paramName = paramList[k].name
                            var description = paramList[k].description
                            var help = paramList[k].help
                            var value = paramList[k].value
                            paramListModel.append({"paramName":paramName,"value":value,"help":OperateApi.getParamTsInfo(help,curTranslateType),"description":OperateApi.getParamTsInfo(description,curTranslateType)})
                        } 
                        // 函数表达式配置解析
                        for(var m = 0 ; m < funList.length; m++)
                        {
                            var funcName = funList[m].name
                            var funcValue = funList[m].value
                            var funcHelp = OperateApi.getParamTsInfo(funList[m].help, curTranslateType)
                            var parList = funList[m].par
                            
                            // 创建该函数的参数ListModel
                            var funcVariablesModel = Qt.createQmlObject('import QtQuick; ListModel {}', expressionFuncListModel)
                            for(var n = 0 ; n < parList.length; n++)
                            {
                                funcVariablesModel.append({
                                    "parName": parList[n].name,
                                    "parValue": parList[n].value
                                })
                            }
                            
                            // 添加函数到列表
                            expressionFuncListModel.append({
                                "funcName": funcName,
                                "funcValue": funcValue,
                                "funcHelp": funcHelp,
                                "funcVariables": funcVariablesModel
                            })
                            
                            // 兼容旧代码，保留第一个函数的信息
                            if(m === 0)
                            {
                                curExpressionName = funcName
                                curExpressionValue = funcValue
                                curExpressionHelp = funcHelp
                            }
                        }                       
                        // 绘制初始条件latex
                        parseOptionForLatex(optionList[j],hamiltonian)
                        parseOptionForLatex(optionList[j],boundaryCondition)
                        parseOptionForLatex(optionList[j],initialCondition)
                    } 
                    curLeftType = type
                    equationTypeModel.append({"itemName":OperateApi.getParamTsInfo(itemName,curTranslateType),"itemType":itemType,"latex":latex,"hamiltonian":hamiltonian,"selected":isSelected,"boundaryCondition":boundaryCondition,"discreteFormat":discreteFormat,"initialCondition":initialCondition,"customEquationPath":customEquationPath})

                    // 添加到分组树结构
                    var equationData = {
                        "itemName": OperateApi.getParamTsInfo(itemName,curTranslateType),
                        "itemType": itemType,
                        "latex": latex,
                        "hamiltonian": hamiltonian,
                        "selected": isSelected,
                        "boundaryCondition": boundaryCondition,
                        "discreteFormat": discreteFormat,
                        "initialCondition": initialCondition,
                        "customEquationPath": customEquationPath
                    }

                    // 找到对应的分组并添加方程
                    for(var gi = 0; gi < equationGroupModel.count; gi++)
                    {
                        var group = equationGroupModel.get(gi)
                        if(group.groupId === groupIndex)
                        {
                            group.equations.append(equationData)
                            break
                        }
                    }

                    optionMap.set(itemType,JSON.stringify(optionList[j]))
                }
                else if(type === "solutionMethod") 
                {
                    var itemType = optionList[j].type
                    // 默认选中第一个
                    if(j === 0)
                    {
                        typeOptionMap.set(type,itemType)
                    }
                    optionMap.set(itemType,JSON.stringify(optionList[j]))
                }               
            }                                  
        }       
    }
    function parseHamiltonianInfo(objList,typeInfo)
    {
        hamiltonianListModel.clear()
        for(var i = 0; i < objList.length ; i++)
        {
            var description = OperateApi.getParamTsInfo(objList[i].description,curTranslateType)
            var help = OperateApi.getParamTsInfo(objList[i].help,curTranslateType) 
            var latex = objList[i].latex
            var name = OperateApi.getParamTsInfo(objList[i].name,curTranslateType)
            var type = objList[i].type
            var selected = false
            if(type === typeInfo)
            {
                hamiltonianInfoItem.curHamiltonianDes = description
                hamiltonianInfoItem.curHamiltonianHelp = help
                hamiltonianInfoItem.curHamiltonianName = name
                selected = true
            }
            hamiltonianListModel.append({"description":description,"help":help,"latex":latex,"itemName":name,"itemType":type,"selected":selected})
        }
    }
    // 解析初始条件 和 边界条件 绘制latex
    function parseOptionForLatex(option,typeInfo)
    {      
        var optionObj = option
        if(typeInfo.search("boundaryCondition") !== -1)
        {
            optionObj = option.boundaryCondition
        }
        else if(typeInfo.search("initialCondition") !== -1)
        {
            optionObj = option.initialCondition
        }
        else if(typeInfo.search("hamiltonian") !== -1)
        {
            optionObj = option.hamiltonian
        }
        for(var i = 0; i < optionObj.length; i++)
        {
            if(optionObj[i].type === typeInfo)
            {
                var latex = optionObj[i].latex
                OperateApi.getLatexRenderPng(latex,typeInfo,1.0) 
                break
            }
        }
    }
}
