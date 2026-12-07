import QtQuick
import QtQuick.Controls 
import QtQuick.Layouts
import Qt5Compat.GraphicalEffects
import "../../UI/commonUI"
import ".."
Item
{
    id:root

    property int editingGroupIndex: -1
    RowLayout
    {
        anchors.fill:parent
        spacing:0
        Item{
            Layout.preferredWidth:paramTypeListView.maxItemWidth + 16
            Layout.fillHeight: true
            ListView
            {
                id:paramTypeListView
                property real maxItemWidth:96
                clip:true
                anchors.top:parent.top
                anchors.topMargin:16
                anchors.bottom:parent.bottom
                anchors.bottomMargin:16
                width:paramTypeListView.maxItemWidth
                anchors.horizontalCenter:parent.horizontalCenter                                          
                model:paramTypeModel
                interactive:false
                spacing:1
                Component.onCompleted: {
                    updateMaxWidth()
                }                                           
                delegate:Rectangle
                {
                    id:perParamTypeRect
                    objectName:"perParamTypeRect"
                    width:paramTypeListView.maxItemWidth
                    height:36
                    color:perParamTypeMouse.containsMouse && !selected ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                    border.color:selected ? "#0057FF" : "transparent"
                    radius:6  
                    scale:perParamTypeMouse.pressed ? 0.95 : 1.0
                    Behavior on scale
                    {
                        NumberAnimation
                        {
                            duration:100
                        }
                    }                                             
                    Text
                    {
                        id:perParamTypeText
                        visible:paramTypeListView.maxItemWidth > 96
                        text:model.itemName
                        font.family: "微软雅黑"
                        font.pixelSize: 14
                        anchors.left:parent.left
                        anchors.leftMargin:16
                        anchors.verticalCenter:parent.verticalCenter
                        color:selected ? "#2B99FF" : "#FFF"
                    }
                    Text
                    {
                        visible:paramTypeListView.maxItemWidth <= 96
                        text:model.itemName
                        font.family: "微软雅黑"
                        font.pixelSize: 14
                        anchors.centerIn:parent
                        color:selected ? "#2B99FF" : "#FFF"
                    }
                    function calculateImplicitWidth()
                    {
                        implicitWidth = perParamTypeText.implicitWidth + 32
                    }
                    MouseArea
                    {
                        id:perParamTypeMouse
                        anchors.fill:parent
                        hoverEnabled:true
                        cursorShape:Qt.PointingHandCursor
                        onClicked:{
                            for(var i = 0; i < paramTypeModel.count; i++)
                            {
                                paramTypeModel.setProperty(i,"selected",false)
                            }
                            paramTypeModel.setProperty(index,"selected",true)
                            currentParamType = model.itemType
                        }
                    }
                    Component.onCompleted:
                    {
                        calculateImplicitWidth()
                        Qt.callLater(paramTypeListView.updateMaxWidth)
                    }
                }
                function updateMaxWidth() 
                {
                    var max = 96
                    for (var i = 0; i < paramTypeModel.count; i++) {
                        var item = itemAtIndex(i)
                        if (item && item.calculateImplicitWidth) {
                            item.calculateImplicitWidth()
                            max = Math.max(max, item.implicitWidth)
                        }
                    }
                    if (maxItemWidth !== max) {
                        maxItemWidth = max
                    }
                }
            }
            Rectangle
            {
                id:splitLine
                width:1
                height:parent.height
                color:Qt.rgba(1,1,1,0.09)
                anchors.right:parent.right
            }
        }                                   
        Item{
            Layout.fillWidth:true
            Layout.fillHeight:true
            Rectangle
            {
                id:configJsonEditor
                width:parent.width > 500 ? 500 : parent.width
                height:parent.height
                color:"#161A22"
                Item {
                    visible: currentParamType === "equation"
                    anchors.fill: parent
                    Flickable 
                    {
                        id: equationFlickable
                        objectName: "equationFlickable"
                        anchors.fill: parent
                        anchors.top:parent.top
                        anchors.topMargin:16
                        anchors.bottom:parent.bottom
                        anchors.bottomMargin:8
                        contentWidth: parent.width
                        contentHeight: equationConfigCol.implicitHeight
                        clip: true
                        focus: true  // 启用焦点以接收键盘事件
                        
                        // 键盘事件处理
                        Keys.onUpPressed: {
                            var scrollStep = 50  // 每次滚动的像素数
                            contentY = Math.max(0, contentY - scrollStep)
                        }
                        Keys.onDownPressed: {
                            var scrollStep = 50  // 每次滚动的像素数
                            var maxContentY = Math.max(0, contentHeight - height)
                            contentY = Math.min(maxContentY, contentY + scrollStep)
                        }
                        
                        // 鼠标点击时获取焦点
                        MouseArea {
                            anchors.fill: parent
                            onClicked: {
                                equationFlickable.forceActiveFocus()
                            }
                            onWheel: (wheel)=>
                            {                                                          
                                wheel.accepted = false
                            }
                        }
                        
                        HoverHandler {
                            id: equationFlickableHover
                            acceptedDevices: PointerDevice.Mouse
                        }
                        Column
                        {
                            id: equationConfigCol
                            anchors.fill: parent
                            leftPadding: 24
                            rightPadding: 24
                            spacing: 30
                            
                            Repeater
                            {
                                model: equationInfoList
                                delegate: Rectangle
                                {
                                    color:"transparent"
                                    width: parent.width - 48
                                    height: model.itemType !== "equation" ? perConfigTitleItem.height + perConfigParamterCol.implicitHeight + 10 : perConfigTitleItem.height + perConfigParamterCol.implicitHeight -10
                                    Item
                                    {
                                        id:perConfigTitleItem
                                        width: parent.width
                                        height: 32
                                        Rectangle
                                        {
                                            width: 2
                                            height: 14
                                            anchors.left: parent.left
                                            anchors.verticalCenter: parent.verticalCenter
                                            color: "#0057FF"
                                        }
                                        Text
                                        {
                                            text: model.itemName
                                            font.family: "微软雅黑"
                                            font.pixelSize: 14
                                            anchors.left: parent.left
                                            anchors.leftMargin: 8
                                            anchors.verticalCenter: parent.verticalCenter
                                            color: "#FFF"
                                        }
                                        Rectangle
                                        {
                                            width:24
                                            height: 24
                                            visible: model.itemType !== "equation"
                                            anchors.right: parent.right
                                            anchors.verticalCenter: parent.verticalCenter
                                            color: perAddMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent" 
                                            radius:4
                                            Image
                                            {
                                                source: "../../image/add.png"
                                                width:16
                                                height:16
                                                anchors.centerIn:parent                                                                            
                                            } 
                                            MouseArea
                                            {
                                                id:perAddMouse
                                                anchors.fill:parent
                                                hoverEnabled:true
                                                cursorShape:Qt.PointingHandCursor
                                                onClicked:{  
                                                    var newParameter = createParameterConfig(model.itemType)
                                                    if (newParameter) {
                                                        model.subItems.insert(0,newParameter)
                                                    }
                                                }
                                            }  
                                        }
                                    }
                                    Column
                                    {
                                        id:perConfigParamterCol
                                        anchors.top: perConfigTitleItem.bottom
                                        anchors.topMargin:model.itemType !== "equation" ? 10 : 4
                                        anchors.bottom:parent.bottom
                                        anchors.left:parent.left
                                        anchors.right:parent.right
                                        property string perItemType:model.itemType    
                                        property var curTempSubItems:model.subItems
                                        spacing:16                                                                  
                                        Repeater
                                        {
                                            model:subItems
                                            delegate:Rectangle
                                            {
                                                id:perConfigContentRect                                                      
                                                width: parent.width
                                                height: perContentCol.implicitHeight + 16
                                                radius: 6
                                                color: perConfigParamterCol.perItemType !== "equation" ? Qt.rgba(255/255,255/255,255/255,0.05) : "transparent"
                                                border.color: perConfigParamterCol.perItemType !== "equation" ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                                
                                                // 新增模块动画效果
                                                opacity: 0
                                                scale: 0.8
                                                
                                                Component.onCompleted: {
                                                    // 如果是第一个位置的新增模块，播放动画
                                                    if (index === 0) {
                                                        addAnimation.start()
                                                    }
                                                    else {
                                                        // 非新增模块直接显示
                                                        opacity = 1
                                                        scale = 1
                                                    }
                                                }
                                                
                                                ParallelAnimation {
                                                    id: addAnimation
                                                    NumberAnimation {
                                                        target: perConfigContentRect
                                                        property: "opacity"
                                                        from: 0
                                                        to: 1
                                                        duration: 300
                                                        easing.type: Easing.OutQuad
                                                    }
                                                    NumberAnimation {
                                                        target: perConfigContentRect
                                                        property: "scale"
                                                        from: 0.8
                                                        to: 1
                                                        duration: 300
                                                        easing.type: Easing.OutBack
                                                    }
                                                }
                                                
                                                // 删除模块动画效果
                                                NumberAnimation {
                                                    id: removeAnimation
                                                    target: perConfigContentRect
                                                    property: "height"
                                                    from: perConfigContentRect.height
                                                    to: 0
                                                    duration: 200
                                                    easing.type: Easing.InOutQuad 
                                                    onFinished: {
                                                        perConfigParamterCol.curTempSubItems.remove(index)
                                                    }                                                                             
                                                }                                                                                                                                                    
                                                function startRemoveAnimation() 
                                                {
                                                    removeAnimation.start()
                                                }                                                                    
                                                Column
                                                {
                                                    id:perContentCol
                                                    anchors.fill:parent                                                                      
                                                    // 方程类型模块
                                                    Item
                                                    {
                                                        visible: perConfigParamterCol.perItemType === "equation"
                                                        width: parent.width
                                                        height: visible ? equationConfigCol.implicitHeight : 0
                                                        Column
                                                        {
                                                            id: equationConfigCol
                                                            anchors.fill: parent
                                                            spacing: 12
                                                            property var curEquationLatex:""
                                                            Component.onCompleted: 
                                                            {                                                             
                                                                for (var i = 0; i < subItems.count; i++) 
                                                                {
                                                                    if (subItems.get(i).itemType === "latex") 
                                                                    {
                                                                        equationConfigCol.curEquationLatex = subItems.get(i).value || ""                                                                                                                                          
                                                                        break
                                                                    }
                                                                }
                                                            }
                                                            Repeater
                                                            {
                                                                model: subItems
                                                                delegate: ParamInfo
                                                                {
                                                                    id: perEquationParamInfo
                                                                    width: parent.width
                                                                    height: (model.operateType || "") === "latexDisplay" ? 188 : 60
                                                                    titleName: model.title || ""
                                                                    operateType: model.operateType || ""
                                                                    msgTip: model.errorText || ""
                                                                    titlePixelSize: 14
                                                                    titleFontWeight: Font.Normal 
                                                                    value: model.value || ""
                                                                    regex: model.regex || ""
                                                                    placeholder: model.placeholder || ""
                                                                    valueHeight: (  model.operateType || "") === "latexDisplay" ? 160 : 32  
                                                                    forceError: model.forceError || false                                                                 
                                                                    onCurValueChanged:(value)=>
                                                                    {
                                                                        model.value = value
                                                                        if(model.itemType === "latex")
                                                                        {
                                                                            equationConfigCol.curEquationLatex = value;
                                                                        }
                                                                    }
                                                                    onPreviewLatex:
                                                                    {
                                                                        OperateApi.getLatexRenderPng(equationConfigCol.curEquationLatex, "equ_config",1.0)
                                                                    }  
                                                                    Connections
                                                                    {
                                                                        target: OperateApi
                                                                        enabled: model.operateType === "latexDisplay" && perConfigParamterCol.perItemType === "equation"
                                                                        function onConfigLatexImage(filePath, optionType)
                                                                        {
                                                                            if(optionType.search("equ_config") === -1)
                                                                            {
                                                                                return
                                                                            }                                                                           
                                                                            perEquationParamInfo.updateLatexImage(filePath, optionType)
                                                                        }
                                                                    }                                                                                                                                                                          
                                                                }
                                                            }
                                                        }
                                                    }                                                                       
                                                    // 预处理哈密顿量模块
                                                    Item
                                                    {
                                                        visible: perConfigParamterCol.perItemType === "hamiltonian"
                                                        width: parent.width
                                                        height: visible ? perHamiltonianItemCol.implicitHeight : 0
                                                        Column
                                                        {                                                                                        
                                                            id:perHamiltonianItemCol
                                                            anchors.fill: parent
                                                            property string curHamiltonianName:""
                                                            property string curHamiltonianLatex:""
                                                            property var curDerivatives:model.derivatives
                                                            width: parent.width
                                                            spacing: 12
                                                            leftPadding: 16
                                                            rightPadding: 16
                                                            Component.onCompleted: 
                                                            {                                           
                                                                for (var i = 0; i < subItems.count; i++) 
                                                                {
                                                                    if (subItems.get(i).itemType === "latex") 
                                                                    {
                                                                        perHamiltonianItemCol.curHamiltonianLatex = subItems.get(i).value || ""                                                                       
                                                                        break
                                                                    }
                                                                    else if(subItems.get(i).itemType === "name")
                                                                    {
                                                                        perHamiltonianItemCol.curHamiltonianName = subItems.get(i).value || ""                                                                       
                                                                        break
                                                                    }
                                                                }
                                                            }
                                                            Item
                                                            {
                                                                width: parent.width-32 
                                                                height:38
                                                                MouseArea
                                                                {
                                                                    anchors.fill:parent 
                                                                    Text
                                                                    {
                                                                        text: (model.itemName || "") + "-" +  perHamiltonianItemCol.curHamiltonianName
                                                                        font.family: "微软雅黑"
                                                                        font.pixelSize: 14
                                                                        anchors.left: parent.left
                                                                        anchors.right: parent.right
                                                                        anchors.rightMargin:parent.containsMouse ? -16 : 0
                                                                        anchors.verticalCenter: parent.verticalCenter
                                                                        elide: Text.ElideRight
                                                                        color: "#FFF"
                                                                        MouseArea
                                                                        {
                                                                            hoverEnabled:true
                                                                            height:parent.height
                                                                            width:parent.implicitWidth
                                                                            ToolTip
                                                                            {
                                                                                visible:parent.containsMouse
                                                                                delay:300
                                                                                timeout:3000
                                                                                Behavior on visible
                                                                                {
                                                                                    enabled: true
                                                                                    NumberAnimation {
                                                                                        properties: "y";
                                                                                        duration: 200;
                                                                                    }
                                                                                }
                                                                                background:Rectangle
                                                                                {
                                                                                    color:"#000"
                                                                                    border.color:Qt.rgba(255/255,255/255,255/255,0.1)
                                                                                    radius:4
                                                                                }
                                                                                contentItem:Text
                                                                                {
                                                                                    font.family: "微软雅黑"
                                                                                    font.pixelSize: 14
                                                                                    color:"#FFF"
                                                                                    text: (model.itemName || "") + "-" +  perHamiltonianItemCol.curHamiltonianName
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                    Rectangle
                                                                    {
                                                                        height:1
                                                                        width:parent.width + 32
                                                                        anchors.bottom:parent.bottom
                                                                        anchors.left:parent.left
                                                                        anchors.leftMargin:-16
                                                                        color:Qt.rgba(255/255,255/255,255/255,0.1)
                                                                    }
                                                                    Rectangle
                                                                    {
                                                                        width:24
                                                                        height:24
                                                                        anchors.right: parent.right
                                                                        anchors.rightMargin:-2
                                                                        anchors.verticalCenter: parent.verticalCenter
                                                                        color:perHamiltonianDelMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                                                        radius:4
                                                                        visible:parent.containsMouse
                                                                        enabled:perConfigParamterCol.curTempSubItems.count > 1
                                                                        Image
                                                                        {
                                                                            source: "../../image/icon-delete.png"
                                                                            width:16
                                                                            height:16
                                                                            anchors.centerIn:parent 
                                                                            opacity:perConfigParamterCol.curTempSubItems.count > 1 ? 1.0 : 0.4 
                                                                        } 
                                                                        MouseArea
                                                                        {
                                                                            id:perHamiltonianDelMouse
                                                                            anchors.fill:parent
                                                                            hoverEnabled:true
                                                                            cursorShape:Qt.PointingHandCursor
                                                                            onClicked:{
                                                                                perConfigContentRect.opacity = 0 
                                                                                perConfigContentRect.startRemoveAnimation()
                                                                            }
                                                                        }
                                                                    }
                                                                    hoverEnabled:true                                                                                               
                                                                }                                                                                           
                                                            }
                                                            // 预处理基本信息
                                                            Repeater
                                                            {
                                                                model: subItems
                                                                delegate: ParamInfo
                                                                {
                                                                    id: perHamiltonianParamInfo
                                                                    width: parent.width -32
                                                                    height: (model.operateType || "") === "latexDisplay" ? 188 : 60
                                                                    titleName: model.title || ""
                                                                    operateType: model.operateType || "textInput"
                                                                    msgTip: model.errorText || ""
                                                                    titlePixelSize: 14
                                                                    titleFontWeight: Font.Normal
                                                                    value: model.value || ""
                                                                    regex: model.regex || ""
                                                                    placeholder: model.placeholder || ""
                                                                    valueHeight: (model.operateType || "") === "latexDisplay" ? 160 : 32
                                                                    forceError: model.forceError || false                                                                 
                                                                    onCurValueChanged: (value)=>
                                                                    {
                                                                        model.value = value;
                                                                        if(model.itemType === "name")
                                                                        {
                                                                            perHamiltonianItemCol.curHamiltonianName = value;
                                                                        }
                                                                        else if(model.itemType === "latex")
                                                                        {
                                                                            perHamiltonianItemCol.curHamiltonianLatex = value;
                                                                        }
                                                                    } 
                                                                    onPreviewLatex:
                                                                    {
                                                                        OperateApi.getLatexRenderPng(perHamiltonianItemCol.curHamiltonianLatex, "hamiltonian_config",1.0)
                                                                    }  
                                                                    Connections
                                                                    {
                                                                        target: OperateApi
                                                                        enabled: model.operateType === "latexDisplay" && perConfigParamterCol.perItemType === "hamiltonian"
                                                                        function onConfigLatexImage(filePath, optionType)
                                                                        {
                                                                            if(optionType.search("hamiltonian_config") === -1)
                                                                            {
                                                                                return
                                                                            }                                                                          
                                                                            perHamiltonianParamInfo.updateLatexImage(filePath, optionType)
                                                                        }
                                                                    }                                                                                                                                                                                                                                                                                                
                                                                }
                                                            }
                                                            Item
                                                            {
                                                                width:parent.width - 32
                                                                height:8
                                                                Rectangle
                                                                {
                                                                    width:parent.width 
                                                                    height:1
                                                                    anchors.centerIn:parent
                                                                    color:Qt.rgba(255/255,255/255,255/255,0.1)
                                                                } 
                                                            }                                                                                                                                                                            
                                                            // 导数参数部分
                                                            Text
                                                            {                                                                                         
                                                                text: derivativeTitle || qsTr("Derivative Parameters")
                                                                color: "#FFF"
                                                                font.pixelSize: 14                                                                                          
                                                            }
                                                            Repeater
                                                            {
                                                                model:derivatives || []
                                                                delegate:Item
                                                                {
                                                                    width:parent.width - 32
                                                                    height:60
                                                                    RowLayout
                                                                    {
                                                                        anchors.fill:parent
                                                                        spacing:8
                                                                        Repeater
                                                                        {
                                                                            model:parameters || []
                                                                            delegate:ParamInfo
                                                                            {
                                                                                Layout.fillHeight: true
                                                                                Layout.fillWidth:true
                                                                                titleName: model.title || ""
                                                                                operateType: "textInput"
                                                                                msgTip: model.errorText || ""
                                                                                titlePixelSize: 14
                                                                                titleFontWeight: Font.Normal
                                                                                value: model.value || ""
                                                                                regex: model.regex || ""
                                                                                placeholder: model.placeholder || ""
                                                                                valueHeight: 32
                                                                                forceError: model.forceError || false
                                                                                onCurValueChanged: (value)=>
                                                                                {
                                                                                    model.value = value;
                                                                                }
                                                                            }
                                                                        }                                                                                                
                                                                        Rectangle
                                                                        {
                                                                            Layout.minimumWidth:20
                                                                            Layout.minimumHeight:20
                                                                            Layout.topMargin:28
                                                                            radius:4
                                                                            color:derivativeDelMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                                                            Image
                                                                            {
                                                                                width:14
                                                                                height:14
                                                                                source:"../../image/close-circle.png"
                                                                                anchors.centerIn:parent
                                                                            }
                                                                            MouseArea
                                                                            {
                                                                                id:derivativeDelMouse
                                                                                anchors.fill:parent
                                                                                hoverEnabled:true
                                                                                cursorShape:Qt.PointingHandCursor
                                                                                onClicked:
                                                                                {
                                                                                    perHamiltonianItemCol.curDerivatives.remove(index)
                                                                                }
                                                                                ToolTip 
                                                                                {                                                                                                   
                                                                                    visible:parent.containsMouse
                                                                                    delay: 200
                                                                                    timeout:3000                                                      
                                                                                    y: -derivativeDelInfoTip.height-parent.height*0.5-4
                                                                                    x: (parent.width -derivativeDelInfoTip.width)*0.5
                                                                                    background: CustomToolTip
                                                                                    {              
                                                                                        id: derivativeDelInfoTip                                                      
                                                                                        text: qsTr("Delete")                          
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
                                                                }
                                                            }                                                                                      
                                                            Rectangle
                                                            {
                                                                width:24
                                                                height:24
                                                                color:addDerivativeMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                                                radius:4
                                                                Image
                                                                {
                                                                    width:14
                                                                    height:14
                                                                    source:"../../image/add.png"
                                                                    anchors.centerIn:parent
                                                                }
                                                                MouseArea
                                                                {
                                                                    id:addDerivativeMouse
                                                                    anchors.fill:parent
                                                                    hoverEnabled:true
                                                                    cursorShape:Qt.PointingHandCursor
                                                                    onClicked:
                                                                    {
                                                                        var newDerivativeParam = 
                                                                        {
                                                                            parameters: [
                                                                                {
                                                                                    itemType: "parameter_indicator",
                                                                                    title: qsTr("derivative indicators *"), // 导数指标
                                                                                    placeholder: qsTr("please input"),   // 请输入
                                                                                    value: "",       
                                                                                    errorText: qsTr(""),
                                                                                    regex: ""
                                                                                },
                                                                                {
                                                                                    itemType: "parameter_coefficient",
                                                                                    title: qsTr("derivative coefficient *"), // 导数系数
                                                                                    placeholder: qsTr("please input"),   // 请输入
                                                                                    value: "",       
                                                                                    errorText: qsTr(""),
                                                                                    regex: ""
                                                                                }
                                                                            ]
                                                                        };
                                                                        derivatives.append(newDerivativeParam)
                                                                    }
                                                                    ToolTip 
                                                                    {                                                                                                   
                                                                        visible:parent.containsMouse
                                                                        delay: 200
                                                                        timeout:3000                                                      
                                                                        y: -addDerivativeHelpInfoTip.height-parent.height*0.5-4
                                                                        x: (parent.width -addDerivativeHelpInfoTip.width)*0.5                                                                                                   
                                                                        background: CustomToolTip
                                                                        {              
                                                                            id: addDerivativeHelpInfoTip                                                      
                                                                            text: qsTr("Add derivative parameter")                          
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
                                                    }                                                                       
                                                    // 方程参数模块
                                                    Item
                                                    {
                                                        visible: perConfigParamterCol.perItemType === "equation parameter"
                                                        width: parent.width
                                                        height: visible ? parameterConfigCol.implicitHeight: 0
                                                        Column
                                                        {
                                                            id: parameterConfigCol
                                                            property string curParameterName:""
                                                            anchors.fill: parent
                                                            spacing: 12
                                                            leftPadding: 16
                                                            rightPadding: 16
                                                            Component.onCompleted: {
                                                                for (var i = 0; i < subItems.count; i++) 
                                                                {
                                                                    if (subItems.get(i).itemType === "description") 
                                                                    {
                                                                        parameterConfigCol.curParameterName = subItems.get(i).value || ""
                                                                        break
                                                                    }
                                                                }
                                                            }
                                                            Item
                                                            {
                                                                width: parent.width-32 
                                                                height:38
                                                                MouseArea
                                                                {
                                                                    anchors.fill:parent 
                                                                    Text
                                                                    {
                                                                        text: qsTr("equation parameters") + "-" +  parameterConfigCol.curParameterName
                                                                        font.family: "微软雅黑"
                                                                        font.pixelSize: 14
                                                                        anchors.left: parent.left
                                                                        anchors.right: parent.right
                                                                        anchors.rightMargin:parent.containsMouse ? -16 : 0
                                                                        anchors.verticalCenter: parent.verticalCenter
                                                                        elide: Text.ElideRight
                                                                        color: "#FFF"
                                                                        MouseArea
                                                                        {
                                                                            hoverEnabled:true
                                                                            height:parent.height
                                                                            width:parent.implicitWidth
                                                                            ToolTip
                                                                            {
                                                                                visible:parent.containsMouse
                                                                                delay:300
                                                                                timeout:3000
                                                                                Behavior on visible
                                                                                {
                                                                                    enabled: true
                                                                                    NumberAnimation {
                                                                                        properties: "y";
                                                                                        duration: 200;
                                                                                    }
                                                                                }
                                                                                background:Rectangle
                                                                                {
                                                                                    color:"#000"
                                                                                    border.color:Qt.rgba(255/255,255/255,255/255,0.1)
                                                                                    radius:4
                                                                                }
                                                                                contentItem:Text
                                                                                {
                                                                                    font.family: "微软雅黑"
                                                                                    font.pixelSize: 14
                                                                                    color:"#FFF"
                                                                                    text: qsTr("equation parameters") + "-" +  parameterConfigCol.curParameterName
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                    Rectangle
                                                                    {
                                                                        height:1
                                                                        width:parent.width + 32
                                                                        anchors.bottom:parent.bottom
                                                                        anchors.left:parent.left
                                                                        anchors.leftMargin:-16
                                                                        color:Qt.rgba(255/255,255/255,255/255,0.1)
                                                                    }
                                                                    Rectangle
                                                                    {
                                                                        width:24
                                                                        height:24
                                                                        anchors.right: parent.right
                                                                        anchors.rightMargin:-2
                                                                        anchors.verticalCenter: parent.verticalCenter
                                                                        color:perParameterDelMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                                                        radius:4
                                                                        visible:parent.containsMouse
                                                                        Image
                                                                        {
                                                                            source: "../../image/icon-delete.png"
                                                                            width:16
                                                                            height:16
                                                                            anchors.centerIn:parent                                                                            
                                                                        } 
                                                                        MouseArea
                                                                        {
                                                                            id:perParameterDelMouse
                                                                            anchors.fill:parent
                                                                            hoverEnabled:true
                                                                            cursorShape:Qt.PointingHandCursor
                                                                            onClicked:{  
                                                                                perConfigContentRect.opacity = 0 
                                                                                perConfigContentRect.startRemoveAnimation()
                                                                            }
                                                                        }
                                                                    }
                                                                    hoverEnabled:true                                                                                               
                                                                }                                                                                           
                                                            }
                                                            Repeater
                                                            {
                                                                model: subItems
                                                                delegate: ParamInfo
                                                                {
                                                                    width: parent.width -32
                                                                    height: 60
                                                                    titleName: model.title || ""
                                                                    operateType: model.operateType || "textInput"
                                                                    msgTip: model.errorText || ""
                                                                    titlePixelSize: 14
                                                                    titleFontWeight: Font.Normal
                                                                    value: model.value || ""
                                                                    regex: model.regex || ""
                                                                    placeholder: model.placeholder || ""
                                                                    valueHeight: 32
                                                                    forceError: model.forceError || false                                                                 
                                                                    onCurValueChanged: (value)=>
                                                                    {
                                                                        model.value = value;
                                                                        if(model.itemType === "description")
                                                                        {
                                                                            parameterConfigCol.curParameterName = value;
                                                                        }
                                                                    }
                                                                }
                                                            }
                                                        }
                                                    }                                                                              
                                                    // 自定义函数模块
                                                    Item
                                                    {
                                                        visible: perConfigParamterCol.perItemType === "custom function"
                                                        width: parent.width
                                                        height: visible ? functionConfigCol.implicitHeight: 0
                                                        Column
                                                        {
                                                            id: functionConfigCol
                                                            property string curFunctionName:""
                                                            anchors.fill: parent
                                                            spacing: 12
                                                            leftPadding: 16
                                                            rightPadding: 16
                                                            property var tempFunctionParameters:model.functionParameters
                                                            Item
                                                            {
                                                                width: parent.width-32 
                                                                height:38
                                                                MouseArea
                                                                {
                                                                    anchors.fill:parent 
                                                                    Text
                                                                    {
                                                                        text: qsTr("custom function") + "-" +  functionConfigCol.curFunctionName
                                                                        font.family: "微软雅黑"
                                                                        font.pixelSize: 14
                                                                        anchors.left: parent.left
                                                                        anchors.right: parent.right
                                                                        anchors.rightMargin:parent.containsMouse ? -16 : 0
                                                                        anchors.verticalCenter: parent.verticalCenter
                                                                        elide: Text.ElideRight
                                                                        color: "#FFF"
                                                                        MouseArea
                                                                        {
                                                                            hoverEnabled:true
                                                                            height:parent.height
                                                                            width:parent.implicitWidth
                                                                            ToolTip
                                                                            {
                                                                                visible:parent.containsMouse
                                                                                delay:300
                                                                                timeout:3000
                                                                                Behavior on visible
                                                                                {
                                                                                    enabled: true
                                                                                    NumberAnimation {
                                                                                        properties: "y";
                                                                                        duration: 200;
                                                                                    }
                                                                                }
                                                                                background:Rectangle
                                                                                {
                                                                                    color:"#000"
                                                                                    border.color:Qt.rgba(255/255,255/255,255/255,0.1)
                                                                                    radius:4
                                                                                }
                                                                                contentItem:Text
                                                                                {
                                                                                    font.family: "微软雅黑"
                                                                                    font.pixelSize: 14
                                                                                    color:"#FFF"
                                                                                    text: qsTr("custom function") + "-" +  functionConfigCol.curFunctionName
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                    Rectangle
                                                                    {
                                                                        height:1
                                                                        width:parent.width + 32
                                                                        anchors.bottom:parent.bottom
                                                                        anchors.left:parent.left
                                                                        anchors.leftMargin:-16
                                                                        color:Qt.rgba(255/255,255/255,255/255,0.1)
                                                                    }
                                                                    Rectangle
                                                                    {
                                                                        width:24
                                                                        height:24
                                                                        anchors.right: parent.right
                                                                        anchors.rightMargin:-2
                                                                        anchors.verticalCenter: parent.verticalCenter
                                                                        color:perFunctionDelMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                                                        radius:4
                                                                        visible:parent.containsMouse
                                                                        Image
                                                                        {
                                                                            source: "../../image/icon-delete.png"
                                                                            width:16
                                                                            height:16
                                                                            anchors.centerIn:parent                                                                            
                                                                        } 
                                                                        MouseArea
                                                                        {
                                                                            id:perFunctionDelMouse
                                                                            anchors.fill:parent
                                                                            hoverEnabled:true
                                                                            cursorShape:Qt.PointingHandCursor
                                                                            onClicked:{  
                                                                                perConfigContentRect.opacity = 0 
                                                                                perConfigContentRect.startRemoveAnimation()
                                                                            }
                                                                        }
                                                                    }
                                                                    hoverEnabled:true                                                                                               
                                                                }                                                                                           
                                                            }
                                                            Repeater
                                                            {
                                                                model:subItems
                                                                delegate: ParamInfo
                                                                {
                                                                    width: parent.width -32
                                                                    height: 60
                                                                    titleName: model.title || ""
                                                                    operateType: model.operateType || "textInput"
                                                                    msgTip: model.errorText || ""
                                                                    titlePixelSize: 14
                                                                    titleFontWeight: Font.Medium
                                                                    value: model.value || ""
                                                                    regex: model.regex || ""
                                                                    placeholder: model.placeholder || ""
                                                                    valueHeight: 32
                                                                    forceError: model.forceError || false                                                                  
                                                                    onCurValueChanged: (value)=>
                                                                    {
                                                                        model.value = value;
                                                                        if(model.itemType === "description")
                                                                        {
                                                                            functionConfigCol.curFunctionName = value;
                                                                        }
                                                                    }
                                                                }
                                                            }
                                                            Item
                                                            {
                                                                width:parent.width - 32
                                                                height:10
                                                                Rectangle
                                                                {
                                                                    width:parent.width 
                                                                    height:1
                                                                    anchors.top:parent.top
                                                                    anchors.topMargin:6
                                                                    color:Qt.rgba(255/255,255/255,255/255,0.1)
                                                                } 
                                                            } 
                                                            // 自定义函数参数
                                                            Text
                                                            {                                                                                         
                                                                text: functionTitle || qsTr("custom function")
                                                                color: "#FFF"
                                                                font.pixelSize: 14                                                                                          
                                                            }
                                                            Repeater
                                                            {
                                                                model: functionParameters || []
                                                                delegate:Item
                                                                {
                                                                    width:parent.width - 32
                                                                    height:60
                                                                    RowLayout
                                                                    {
                                                                        anchors.fill:parent
                                                                        spacing:8
                                                                        Repeater
                                                                        {
                                                                            model:parameters || []
                                                                            delegate:ParamInfo
                                                                            {
                                                                                Layout.fillHeight: true
                                                                                Layout.fillWidth:true
                                                                                titleName: model.title || ""
                                                                                operateType: "textInput"
                                                                                msgTip: model.errorText || ""
                                                                                titlePixelSize: 14
                                                                                titleFontWeight: Font.Normal
                                                                                value: model.value || ""
                                                                                regex: model.regex || ""
                                                                                placeholder: model.placeholder || ""
                                                                                valueHeight: 32
                                                                                forceError: model.forceError || false
                                                                                onCurValueChanged: (value)=>
                                                                                {
                                                                                    model.value = value;
                                                                                }
                                                                            }
                                                                        }                                                                                                
                                                                        Rectangle
                                                                        {
                                                                            Layout.minimumWidth:20
                                                                            Layout.minimumHeight:20
                                                                            Layout.topMargin:28
                                                                            radius:4
                                                                            color:functionDelMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                                                            Image
                                                                            {
                                                                                width:14
                                                                                height:14
                                                                                source:"../../image/close-circle.png"
                                                                                anchors.centerIn:parent
                                                                            }
                                                                            MouseArea
                                                                            {
                                                                                id:functionDelMouse
                                                                                anchors.fill:parent
                                                                                hoverEnabled:true
                                                                                cursorShape:Qt.PointingHandCursor
                                                                                onClicked: {
                                                                                    functionConfigCol.tempFunctionParameters.remove(index)
                                                                                }
                                                                                ToolTip 
                                                                                {                                                                                                   
                                                                                    visible:parent.containsMouse
                                                                                    delay: 200
                                                                                    timeout:3000                                                      
                                                                                    y: -functionDelInfoTip.height-parent.height*0.5-4
                                                                                    x: (parent.width -functionDelInfoTip.width)*0.5
                                                                                    background: CustomToolTip
                                                                                    {              
                                                                                        id: functionDelInfoTip                                                      
                                                                                        text: qsTr("Delete")                          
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
                                                                }
                                                            }                                                                                      
                                                            Rectangle
                                                            {
                                                                width:24
                                                                height:24
                                                                color:addFunctionMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                                                radius:4
                                                                Image
                                                                {
                                                                    width:14
                                                                    height:14
                                                                    source:"../../image/add.png"
                                                                    anchors.centerIn:parent
                                                                }
                                                                MouseArea
                                                                {
                                                                    id:addFunctionMouse
                                                                    anchors.fill:parent
                                                                    hoverEnabled:true
                                                                    cursorShape:Qt.PointingHandCursor
                                                                    onClicked: {
                                                                        var newParameter = {
                                                                            parameters: [
                                                                                {
                                                                                    itemType: "name",
                                                                                    title: qsTr("parameter id *"),
                                                                                    placeholder: qsTr("please input"),
                                                                                    operateType: "textInput",
                                                                                    value: "",
                                                                                    errorText: qsTr("please input letters and numbers"),
                                                                                    regex: "^[a-zA-Z][a-zA-Z0-9]*$",
                                                                                    forceError: false
                                                                                },
                                                                                {
                                                                                    itemType: "value",
                                                                                    title: qsTr("parameter value *"), // 参数值
                                                                                    placeholder: qsTr("please input"),   // 请输入参数值
                                                                                    operateType: "textInput",
                                                                                    value: "",                
                                                                                    errorText: qsTr("please input numbers"), //请输入数字
                                                                                    regex: "^\\d+(\\.\\d+)?$",
                                                                                    forceError: false
                                                                                }
                                                                            ]
                                                                        };
                                                                        functionParameters.append(newParameter)
                                                                    }
                                                                    ToolTip 
                                                                    {                                                                                                   
                                                                        visible:parent.containsMouse
                                                                        delay: 200
                                                                        timeout:3000                                                      
                                                                        y: -addFunctionHelpInfoTip.height-parent.height*0.5-4
                                                                        x: (parent.width -addFunctionHelpInfoTip.width)*0.5
                                                                        background: CustomToolTip
                                                                        {              
                                                                            id: addFunctionHelpInfoTip                                                      
                                                                            text: qsTr("Add function parameter")                          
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
                                                    }
                                                }    
                                            }
                                        }
                                        Rectangle
                                        {
                                            height:100
                                            width:parent.width
                                            color:Qt.rgba(255/255,255/255,255/255,0.05)
                                            radius:6
                                            border.width:1
                                            border.color:Qt.rgba(255/255,255/255,255/255,0.1)
                                            Text
                                            {
                                                text:qsTr("No data")
                                                font.family: "微软雅黑"
                                                font.pixelSize: 14
                                                anchors.centerIn:parent
                                                color:"#FFF"
                                            }
                                            visible:model.itemType !== "equation" && model.itemType !== "hamiltonian" && model.subItems.count === 0
                                        }
                                    }
                                    
                                }
                            }
                        }
                        ScrollBar.vertical:ScrollBar
                        {
                            id:vbarFlickable
                            hoverEnabled: true
                            interactive: true
                            policy: ScrollBar.AsNeeded
                            width: 10
                            background: null
                            contentItem: Rectangle 
                            {                                                          
                                color: vbarFlickable.pressed ? "#505050" : (vbarFlickable.hovered ? "#707070" : Qt.rgba(1, 1, 1, 0.2))
                                radius: width / 2
                                visible: (equationFlickableHover.hovered || vbarFlickable.hovered || vbarFlickable.pressed) && equationFlickable.contentHeight > equationFlickable.height
                            }                        
                        }
                    }
                }

                // Group Management
                Item {
                    visible: currentParamType === "groupManagement"
                    anchors.fill: parent
                    
                    Flickable {
                        id: groupManagementFlickable
                        anchors.fill: parent
                        anchors.top: parent.top
                        anchors.topMargin: 16
                        anchors.bottom: parent.bottom
                        anchors.bottomMargin: 8
                        contentWidth: parent.width
                        contentHeight: groupManagementColumn.implicitHeight
                        clip: true
                        
                        HoverHandler {
                            id: groupManagementFlickableHover
                            acceptedDevices: PointerDevice.Mouse
                        }
                        
                        Column {
                            id: groupManagementColumn
                            anchors.fill: parent
                            leftPadding: 24
                            rightPadding: 24
                            spacing: 30
                            
                            // 分组管理模块
                            Rectangle {
                                id: groupManagementRect
                                width: parent.width - 48
                                height: groupManagementHeader.height + groupListColumn.implicitHeight + 16
                                color: "transparent"
                                
                                Column {
                                    anchors.fill: parent
                                    spacing: 0
                                    
                                    // 标题栏
                                    Item {
                                        id: groupManagementHeader
                                        width: parent.width
                                        height: 40
                                        
                                        Rectangle {
                                            width: 2
                                            height: 14
                                            anchors.left: parent.left
                                            anchors.verticalCenter: parent.verticalCenter
                                            color: "#0057FF"
                                        }
                                        
                                        Text {
                                            text: qsTr("Group Management")
                                            font.family: "微软雅黑"
                                            font.pixelSize: 14
                                            anchors.left: parent.left
                                            anchors.leftMargin: 8
                                            anchors.verticalCenter: parent.verticalCenter
                                            color: "#FFF"
                                        }
                                        
                                        // 新增分组按钮
                                        Rectangle {
                                            width: 28
                                            height: 28
                                            anchors.right: parent.right
                                            anchors.verticalCenter: parent.verticalCenter
                                            color: addGroupMouse.containsMouse ? Qt.rgba(255/255, 255/255, 255/255, 0.1) : "transparent"
                                            radius: 6
                                            
                                            Behavior on color {
                                                ColorAnimation { duration: 150 }
                                            }
                                            
                                            Row {
                                                anchors.centerIn: parent
                                                spacing: 4
                                                
                                                Image {
                                                    source: "../../image/add.png"
                                                    width: 14
                                                    height: 14
                                                    anchors.verticalCenter: parent.verticalCenter
                                                }                                                                                           
                                            }
                                            
                                            MouseArea {
                                                id: addGroupMouse
                                                anchors.fill: parent
                                                hoverEnabled: true
                                                cursorShape: Qt.PointingHandCursor
                                                onClicked: {
                                                    addGroupDialog.open()
                                                }
                                            }
                                        }
                                    }
                                    
                                    // 分组列表
                                    Column {
                                        id: groupListColumn
                                        width: parent.width
                                        spacing: 8
                                        topPadding: 16
                                        
                                        Repeater {
                                            id: groupRepeater
                                            model: groupModel
                                            
                                            delegate: Rectangle {
                                                id: groupItemDelegate
                                                width: parent.width
                                                height: 40
                                                color: groupItemHover.hovered || groupActionMenu.visible ? Qt.rgba(255/255, 255/255, 255/255, 0.05) : "transparent"
                                                border.color: model.selected ? "#0057FF" : "transparent"
                                                border.width: 1
                                                radius: 6
                                                
                                                property bool showActionButton: (groupItemHover.hovered || groupActionMenu.visible) && model.selfType !== "default"
                                                
                                                Behavior on color {
                                                    ColorAnimation { duration: 150 }
                                                }
                                                
                                                // 使用 HoverHandler 检测整个区域的鼠标悬浮
                                                HoverHandler {
                                                    id: groupItemHover
                                                    acceptedDevices: PointerDevice.Mouse
                                                }
                                                
                                                MouseArea {
                                                    id: groupItemMouse
                                                    anchors.fill: parent
                                                    anchors.rightMargin: 40
                                                    hoverEnabled: true
                                                    cursorShape: Qt.PointingHandCursor
                                                    onClicked: {
                                                        // 如果正在编辑其他项，先完成编辑
                                                        if (root.editingGroupIndex !== -1 && root.editingGroupIndex !== index) {
                                                            var editingIndex = root.editingGroupIndex
                                                            var editingItem = groupModel.get(editingIndex)
                                                            var newName = editingItem.groupName.trim()
                                                            if (newName.length === 0) {
                                                                // 恢复原始名称
                                                                // 从delegate中获取原始名称
                                                                var delegate = groupRepeater.itemAt(editingIndex)
                                                                if (delegate && delegate.groupNameContainer && delegate.groupNameContainer.children[1] && delegate.groupNameContainer.children[1].children[0]) {
                                                                    var input = delegate.groupNameContainer.children[1].children[0]
                                                                    groupModel.setProperty(editingIndex, "groupName", input.originalGroupName || "")
                                                                }
                                                            } else {
                                                                editGroup(editingIndex, newName)
                                                            }
                                                            root.editingGroupIndex = -1
                                                        }

                                                        // 单选模式：取消所有其他选项，只选中当前项
                                                        for (var j = 0; j < groupModel.count; j++) {
                                                            groupModel.setProperty(j, "selected", j === index)
                                                        }
                                                        selectedGroupIndex = model.groupIndex
                                                        console.log("Selected group:", selectedGroupIndex)
                                                    }
                                                }
                                                
                                                Row {
                                                    anchors.left: parent.left
                                                    anchors.right: parent.right
                                                    anchors.top: parent.top
                                                    anchors.bottom: parent.bottom
                                                    anchors.leftMargin: 12
                                                    anchors.rightMargin: 30
                                                    spacing: 12
                                                    
                                                    // 分类图标
                                                    Image {
                                                        source: "../../image/icon-fenlei.png"
                                                        width: 16
                                                        height: 16
                                                        anchors.verticalCenter: parent.verticalCenter
                                                    }

                                                    // 分组名称显示或编辑
                                                    Item {
                                                        id: groupNameContainer
                                                        anchors.verticalCenter: parent.verticalCenter
                                                        width: parent.width - 48 - 14 - 24
                                                        height: 32

                                                        Text {
                                                            id: groupTextDisplay
                                                            visible: root.editingGroupIndex !== index
                                                            text: model.groupName || ""
                                                            font.family: "微软雅黑"
                                                            font.pixelSize: 14
                                                            color: model.selected ? "#2B99FF" : "#FFF"
                                                            anchors.fill: parent
                                                            anchors.verticalCenter: parent.verticalCenter
                                                            elide: Text.ElideRight
                                                            verticalAlignment: Text.AlignVCenter
                                                        }

                                                        Rectangle {
                                                            id: groupEditContainer
                                                            visible: root.editingGroupIndex === index
                                                            anchors.fill: parent
                                                            color: Qt.rgba(255/255, 255/255, 255/255, 0.08)
                                                            border.color: groupGroupNameInput.activeFocus ? "#0057FF" : Qt.rgba(255/255, 255/255, 255/255, 0.3)
                                                            border.width: groupGroupNameInput.activeFocus ? 2 : 1
                                                            radius: 6

                                                            TextField {
                                                                id: groupGroupNameInput
                                                                anchors.fill: parent
                                                                anchors.leftMargin: 8
                                                                anchors.rightMargin: 8
                                                                anchors.verticalCenter: parent.verticalCenter
                                                                font.family: "微软雅黑"
                                                                font.pixelSize: 14
                                                                color: "#FFFFFF"
                                                                // 移除绑定，使用单向赋值
                                                                text: ""
                                                                selectByMouse: true
                                                                verticalAlignment: TextInput.AlignVCenter
                                                                background: null
                                                                placeholderText: ""

                                                                // 避免双向绑定循环，只在不是由模型更新时才更新模型
                                                                property bool updatingFromModel: false

                                                                // 保存原始值，用于取消编辑时恢复
                                                                property string originalGroupName: ""

                                                                // 当模型数据改变时更新文本（避免绑定循环）
                                                                Connections {
                                                                    target: model
                                                                    function onGroupNameChanged() {
                                                                        if (!groupGroupNameInput.activeFocus) {
                                                                            groupGroupNameInput.text = model.groupName || ""
                                                                        }
                                                                    }
                                                                }

                                                                onTextChanged: {
                                                                    if (!updatingFromModel && activeFocus) {
                                                                        // 只在用户主动编辑时更新模型
                                                                        updatingFromModel = true
                                                                        model.groupName = text
                                                                        updatingFromModel = false
                                                                    }
                                                                }

                                                                Keys.onPressed: (event) => {
                                                                    if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter) {
                                                                        saveAndExit()
                                                                    } else if (event.key === Qt.Key_Escape) {
                                                                        cancelAndExit()
                                                                    }
                                                                }

                                                                onActiveFocusChanged: {
                                                                    if (activeFocus) {
                                                                        // 获得焦点时保存原始值
                                                                        originalGroupName = model.groupName || ""
                                                                        // 确保文本框显示当前值
                                                                        if (text !== (model.groupName || "")) {
                                                                            updatingFromModel = true
                                                                            text = model.groupName || ""
                                                                            updatingFromModel = false
                                                                        }
                                                                    } else if (visible) {
                                                                        // 失去焦点时保存
                                                                        saveAndExit()
                                                                    }
                                                                }

                                                                function saveAndExit() {
                                                                    var newName = text.trim()
                                                                    if (newName.length === 0) {
                                                                        if (typeof showMsg !== 'undefined') {
                                                                            showMsg(1, qsTr("Group name cannot be empty"))
                                                                        }
                                                                        // 恢复原始名称
                                                                        updatingFromModel = true
                                                                        text = originalGroupName
                                                                        model.groupName = originalGroupName
                                                                        updatingFromModel = false
                                                                    } else {
                                                                        editGroup(index, newName)
                                                                    }
                                                                    root.editingGroupIndex = -1
                                                                }

                                                                function cancelAndExit() {
                                                                    // 恢复原始名称
                                                                    updatingFromModel = true
                                                                    text = originalGroupName
                                                                    model.groupName = originalGroupName
                                                                    updatingFromModel = false
                                                                    root.editingGroupIndex = -1
                                                                }

                                                                Component.onCompleted: {
                                                                    if (root.editingGroupIndex === index) {
                                                                        originalGroupName = model.groupName || ""
                                                                        text = originalGroupName
                                                                        Qt.callLater(function() {
                                                                            forceActiveFocus()
                                                                            selectAll()
                                                                        })
                                                                    }
                                                                }

                                                                onVisibleChanged: {
                                                                    if (visible) {
                                                                        // 使用延迟确保焦点设置正确
                                                                        Qt.callLater(function() {
                                                                            if (root && root.editingGroupIndex === index) {
                                                                                originalGroupName = model.groupName || ""
                                                                                text = originalGroupName
                                                                                forceActiveFocus()
                                                                                selectAll()
                                                                            }
                                                                        })
                                                                    }
                                                                }
                                                            }
                                                        }
                                                    }
                                                    
                                                    Item {
                                                        Layout.fillWidth: true
                                                        height: 1
                                                    }
                                                    
                                                    // 更多操作按钮
                                                    Rectangle {
                                                        width: 24
                                                        height: 24
                                                        visible: model.selfType !== "default"
                                                        color: moreActionMouse.containsMouse ? Qt.rgba(255/255, 255/255, 255/255, 0.15) : "transparent"
                                                        radius: 4
                                                        anchors.verticalCenter: parent.verticalCenter
                                                        
                                                        // 更多操作图标
                                                        Image {
                                                            source: "../../image/icon-more.png"
                                                            width: 16
                                                            height: 16
                                                            anchors.centerIn: parent
                                                        }
                                                        
                                                        MouseArea {
                                                            id: moreActionMouse
                                                            anchors.fill: parent
                                                            hoverEnabled: true
                                                            cursorShape: Qt.PointingHandCursor
                                                            onClicked: {
                                                                groupActionMenu.popup()
                                                            }
                                                        }
                                                        
                                                        // 操作菜单
                                                        Menu {
                                                            id: groupActionMenu
                                                            
                                                            background: Rectangle {
                                                                color: "#000000"
                                                                border.color: Qt.rgba(1, 1, 1, 0.2)
                                                                border.width: 1
                                                                radius: 6
                                                                implicitWidth: 120
                                                            }
                                                            
                                                            // 编辑选项
                                                            MenuItem {
                                                                height: 36
                                                                
                                                                background: Rectangle {
                                                                    color: parent.hovered ? Qt.rgba(1, 1, 1, 0.1) : "transparent"
                                                                    radius: 4
                                                                }
                                                                
                                                                contentItem: Row {
                                                                    spacing: 8
                                                                    leftPadding: 12
                                                                    
                                                                    Image {
                                                                        source: "../../image/icon-edit.png"
                                                                        width: 14
                                                                        height: 14
                                                                        anchors.verticalCenter: parent.verticalCenter
                                                                    }
                                                                    
                                                                    Text {
                                                                        text: qsTr("Edit")
                                                                        font.family: "微软雅黑"
                                                                        font.pixelSize: 13
                                                                        color: "#FFF"
                                                                        anchors.verticalCenter: parent.verticalCenter
                                                                    }
                                                                }
                                                                
                                                                onTriggered: {
                                                                    root.editingGroupIndex = index
                                                                }
                                                            }
                                                            
                                                            // 删除选项
                                                            MenuItem {
                                                                height: 36
                                                                
                                                                background: Rectangle {
                                                                    color: parent.hovered ? Qt.rgba(1, 1, 1, 0.1) : "transparent"
                                                                    radius: 4
                                                                }
                                                                
                                                                contentItem: Row {
                                                                    spacing: 8
                                                                    leftPadding: 12
                                                                    
                                                                    Image {
                                                                        source: "../../image/icon-delete.png"
                                                                        width: 14
                                                                        height: 14
                                                                        anchors.verticalCenter: parent.verticalCenter
                                                                    }
                                                                    
                                                                    Text {
                                                                        text: qsTr("Delete")
                                                                        font.family: "微软雅黑"
                                                                        font.pixelSize: 13
                                                                        color: "#FFF"
                                                                        anchors.verticalCenter: parent.verticalCenter
                                                                    }
                                                                }
                                                                
                                                                onTriggered: {
                                                                    deleteGroupDialog.groupIndex = index
                                                                    deleteGroupDialog.groupName = model.groupName
                                                                    deleteGroupDialog.open()
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                                
                                                // 选中按钮 - 固定在最右边
                                                Image {
                                                    source: model.selected ? "../../image/selectedStu.png" : "../../image/unSelected.png"
                                                    width: 16
                                                    height: 16
                                                    anchors.right: parent.right
                                                    anchors.rightMargin: 12
                                                    anchors.verticalCenter: parent.verticalCenter
                                                }
                                            }
                                        }
                                        
                                        // 提示信息（当没有分组时显示）
                                        Text {
                                            visible: groupModel.count === 0
                                            text: qsTr("No groups available")
                                            font.family: "微软雅黑"
                                            font.pixelSize: 12
                                            color: Qt.rgba(255/255, 255/255, 255/255, 0.5)
                                            anchors.horizontalCenter: parent.horizontalCenter
                                        }
                                    }
                                }
                            }
                        }
                        
                        ScrollBar.vertical: ScrollBar {
                            id: vbarGroupManagement
                            hoverEnabled: true
                            interactive: true
                            policy: ScrollBar.AsNeeded
                            width: 10
                            background: null
                            contentItem: Rectangle {                                                          
                                color: vbarGroupManagement.pressed ? "#505050" : (vbarGroupManagement.hovered ? "#707070" : Qt.rgba(1, 1, 1, 0.2))
                                radius: width / 2
                                visible: (groupManagementFlickableHover.hovered || vbarGroupManagement.hovered || vbarGroupManagement.pressed) && groupManagementFlickable.contentHeight > groupManagementFlickable.height
                            }                        
                        }
                    }
                }

                // Boundary Condition Editor
                Item {
                    visible: currentParamType === "boundaryCondition"
                    anchors.fill: parent
                    Item
                    {
                        id:boundaryConditionTitleItem
                        width: parent.width
                        height: 32
                        anchors.top:parent.top
                        anchors.topMargin:16
                        anchors.left:parent.left
                        anchors.leftMargin:16
                        Rectangle
                        {
                            width: 2
                            height: 14
                            anchors.left: parent.left
                            anchors.verticalCenter: parent.verticalCenter
                            color: "#0057FF"
                        }
                        Text
                        {
                            text: qsTr("boundary condition")
                            font.family: "微软雅黑"
                            font.pixelSize: 14
                            anchors.left: parent.left
                            anchors.leftMargin: 8
                            anchors.verticalCenter: parent.verticalCenter
                            color: "#FFF"
                        }                                                   
                    }                                               
                    function loadBoundaryConditions() {
                        if (!backend) return
                        var items = backend.getBoundaryConditions ? backend.getBoundaryConditions() : []
                        boundaryConditionModel.clear()
                        for (var i = 0; i < items.length; i++) {                                                      
                            var obj = items[i]                                                      
                            boundaryConditionModel.append({
                                name: OperateApi.getParamTsInfo(obj.name,curTranslateType) || "",
                                type: obj.type || "",
                                jsonStr:JSON.stringify(obj),
                                selected: false
                            })
                        }                                                 
                    }

                    Component.onCompleted: {
                        loadBoundaryConditions()
                    }
                    ListView
                    {
                        id:boundaryConditionListView
                        anchors.left:parent.left
                        anchors.leftMargin:16
                        anchors.top:boundaryConditionTitleItem.bottom
                        anchors.topMargin:8
                        anchors.right:parent.right
                        anchors.rightMargin:16
                        anchors.bottom:parent.bottom
                        anchors.bottomMargin:16
                        model: boundaryConditionModel
                        spacing: 8  
                        clip: true
                        delegate: Rectangle
                        {
                            id:perBoundaryConditionItem
                            radius:6
                            width:boundaryConditionListView.width
                            height:32
                            color:boundaryConditionMouse.containsMouse && !selected? Qt.rgba(1,1,1,0.1) : "transparent"
                            border.color:selected? "#0057FF" : Qt.rgba(1,1,1,0.3)
                            border.width:1                                                       
                            Text
                            {
                                text: name
                                font.family: "微软雅黑"
                                font.pixelSize: 14
                                anchors.left: parent.left
                                anchors.leftMargin: 8
                                anchors.verticalCenter: parent.verticalCenter
                                color: "#FFF"
                            }
                            Image
                            {
                                source: model.selected ? "../../image/selectedStu.png" : "../../image/unSelected.png"
                                width: 14
                                height: 14
                                anchors.right: parent.right
                                anchors.rightMargin: 8
                                anchors.verticalCenter: parent.verticalCenter
                            }
                            MouseArea
                            {
                                id:boundaryConditionMouse
                                anchors.fill:parent
                                hoverEnabled:true
                                cursorShape:Qt.PointingHandCursor
                                onClicked: {
                                    selected = !selected
                                }
                            }
                        }
                    }
                }

                // Initial Condition Editor
                Item {
                    visible: currentParamType === "initialCondition"
                    anchors.fill: parent
                    Flickable 
                    {
                        id: initialConditionFlickable
                        objectName: "initialConditionFlickable"
                        anchors.fill: parent
                        anchors.top:parent.top
                        anchors.topMargin:16
                        anchors.bottom:parent.bottom
                        anchors.bottomMargin:8
                        contentWidth: parent.width
                        contentHeight: initialConditionConfigCol.implicitHeight
                        clip: true  
                        focus: true
                        // 键盘事件处理
                        Keys.onUpPressed: {
                            var scrollStep = 50  // 每次滚动的像素数
                            contentY = Math.max(0, contentY - scrollStep)
                        }
                        Keys.onDownPressed: {
                            var scrollStep = 50  // 每次滚动的像素数
                            var maxContentY = Math.max(0, contentHeight - height)
                            contentY = Math.min(maxContentY, contentY + scrollStep)
                        }
                        
                        // 鼠标点击时获取焦点
                        MouseArea {
                            anchors.fill: parent
                            onClicked: {
                                initialConditionFlickable.forceActiveFocus()
                            }
                            onWheel: (wheel)=>
                            {                                                          
                                wheel.accepted = false
                            }
                        }                                                 
                        HoverHandler {
                            id: initialConditionFlickableHover
                            acceptedDevices: PointerDevice.Mouse
                        }
                        Column
                        {
                            id: initialConditionConfigCol
                            anchors.fill: parent
                            leftPadding: 24
                            rightPadding: 24
                            spacing: 30
                            Repeater
                            {
                                model: initialConditions
                                delegate: Rectangle
                                {
                                    color:"transparent"
                                    width: parent.width - 48
                                    height: model.itemType !== "initial condition" ? perInitialConfigTitleItem.height + perInitialConfigCol.implicitHeight + 10 : perInitialConfigTitleItem.height + perInitialConfigCol.implicitHeight -10
                                    Item
                                    {
                                        id:perInitialConfigTitleItem
                                        width: parent.width
                                        height: 32
                                        Rectangle
                                        {
                                            width: 2
                                            height: 14
                                            anchors.left: parent.left
                                            anchors.verticalCenter: parent.verticalCenter
                                            color: "#0057FF"
                                        }
                                        Text
                                        {
                                            text: model.itemName
                                            font.family: "微软雅黑"
                                            font.pixelSize: 14
                                            anchors.left: parent.left
                                            anchors.leftMargin: 8
                                            anchors.verticalCenter: parent.verticalCenter
                                            color: "#FFF"
                                        }
                                        Rectangle
                                        {
                                            width:24
                                            height: 24
                                            visible: model.itemType !== "initial condition"
                                            anchors.right: parent.right
                                            anchors.verticalCenter: parent.verticalCenter
                                            color: perAddMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent" 
                                            radius:4
                                            Image
                                            {
                                                source: "../../image/add.png"
                                                width:16
                                                height:16
                                                anchors.centerIn:parent                                                                            
                                            } 
                                            MouseArea
                                            {
                                                id:perAddMouse
                                                anchors.fill:parent
                                                hoverEnabled:true
                                                cursorShape:Qt.PointingHandCursor
                                                onClicked:{  
                                                    var newParameter = createParameterConfig(model.itemType)
                                                    if (newParameter) {
                                                        model.subItems.insert(0,newParameter)
                                                    }
                                                }
                                            }  
                                        }
                                    } 
                                    Column
                                    {
                                        id:perInitialConfigCol
                                        anchors.top: perInitialConfigTitleItem.bottom
                                        anchors.topMargin:model.itemType !== "initial condition" ? 10 : 4
                                        anchors.bottom:parent.bottom
                                        anchors.left:parent.left
                                        anchors.right:parent.right
                                        property string perItemType:model.itemType    
                                        property var curTempSubItems:model.subItems
                                        spacing:16
                                        Repeater
                                        {
                                            model:subItems
                                            delegate:Rectangle
                                            {
                                                id:perConfigContentRect
                                                width: parent.width
                                                height: perContentCol.implicitHeight + 16
                                                radius: 6
                                                color: perInitialConfigCol.perItemType !== "initial condition" ? Qt.rgba(255/255,255/255,255/255,0.05) : "transparent"
                                                border.color: perInitialConfigCol.perItemType !== "initial condition" ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"                                                                    
                                                    // 新增模块动画效果
                                                opacity: 0
                                                scale: 0.8

                                                Component.onCompleted: {
                                                    // 如果是第一个位置的新增模块，播放动画
                                                    if (index === 0) {
                                                        addAnimation.start()
                                                    }
                                                    else {
                                                        // 非新增模块直接显示
                                                        opacity = 1
                                                        scale = 1
                                                    }
                                                }
                                                
                                                ParallelAnimation {
                                                    id: addAnimation
                                                    NumberAnimation {
                                                        target: perConfigContentRect
                                                        property: "opacity"
                                                        from: 0
                                                        to: 1
                                                        duration: 300
                                                        easing.type: Easing.OutQuad
                                                    }
                                                    NumberAnimation {
                                                        target: perConfigContentRect
                                                        property: "scale"
                                                        from: 0.8
                                                        to: 1
                                                        duration: 300
                                                        easing.type: Easing.OutBack
                                                    }
                                                }
                                                
                                                // 删除模块动画效果
                                                NumberAnimation {
                                                    id: removeAnimation
                                                    target: perConfigContentRect
                                                    property: "height"
                                                    from: perConfigContentRect.height
                                                    to: 0
                                                    duration: 200
                                                    easing.type: Easing.InOutQuad 
                                                    onFinished: {
                                                        perInitialConfigCol.curTempSubItems.remove(index)
                                                    }                                                                             
                                                }                                                                                                                                                    
                                                function startRemoveAnimation() 
                                                {
                                                    removeAnimation.start()
                                                } 
                                                Column
                                                {
                                                    id:perContentCol
                                                    anchors.fill:parent                                                                      
                                                    // 初始条件类型模块
                                                    Item
                                                    {
                                                        visible: perInitialConfigCol.perItemType === "initial condition"
                                                        width: parent.width
                                                        height: visible ? initialConditionConfigCol.implicitHeight : 0
                                                        Column
                                                        {
                                                            id: initialConditionConfigCol
                                                            property string curInitialConditionLatex:""
                                                            anchors.fill: parent
                                                            spacing: 12
                                                            Component.onCompleted: {                                                              
                                                                for (var i = 0; i < subItems.count; i++) 
                                                                {
                                                                    if (subItems.get(i).itemType === "latex") 
                                                                    {
                                                                        initialConditionConfigCol.curInitialConditionLatex = subItems.get(i).value || ""
                                                                        break
                                                                    }                               
                                                                }
                                                            }
                                                            Repeater
                                                            {
                                                                model: subItems
                                                                delegate: ParamInfo
                                                                {
                                                                    id: perInitialConditionParamInfo
                                                                    width: parent.width
                                                                    height: (model.operateType || "") === "latexDisplay" ? 188 : 60
                                                                    titleName: model.title || ""
                                                                    operateType: model.operateType || ""
                                                                    msgTip: model.errorText || ""
                                                                    titlePixelSize: 14
                                                                    titleFontWeight: Font.Normal 
                                                                    value: model.value || ""
                                                                    regex: model.regex || ""
                                                                    placeholder: model.placeholder || ""
                                                                    valueHeight: (model.operateType || "") === "latexDisplay" ? 160 : 32
                                                                    forceError: model.forceError || false                                                                
                                                                    onCurValueChanged:(value)=>
                                                                    {
                                                                        model.value = value;                                                                                                  
                                                                        if(model.itemType === "latex")
                                                                        {
                                                                            initialConditionConfigCol.curInitialConditionLatex = value;
                                                                        }
                                                                    } 
                                                                    onPreviewLatex:
                                                                    {
                                                                        OperateApi.getLatexRenderPng(initialConditionConfigCol.curInitialConditionLatex, "initialCondition_config",1.0)
                                                                    }  
                                                                    Connections
                                                                    {
                                                                        target: OperateApi
                                                                        enabled: model.operateType === "latexDisplay" && perInitialConfigCol.perItemType === "initial condition"
                                                                        function onConfigLatexImage(filePath, optionType)
                                                                        {
                                                                            if(optionType.search("initialCondition_config") === -1)
                                                                            {
                                                                                return
                                                                            }                                                                          
                                                                            perInitialConditionParamInfo.updateLatexImage(filePath, optionType)
                                                                        }
                                                                    }                                                                                                                                                                                                                                                                   
                                                                }
                                                            }
                                                        }
                                                    }                                                                                                                                                                                                                                                                                                                                                                   
                                                    // 自定义函数模块
                                                    Item
                                                    {
                                                        visible: perInitialConfigCol.perItemType === "custom function"
                                                        width: parent.width
                                                        height: visible ? functionConfigCol.implicitHeight: 0
                                                        Column
                                                        {
                                                            id: functionConfigCol
                                                            property string curFunctionName:""
                                                            property var tempFunctionParameters:functionParameters
                                                            anchors.fill: parent
                                                            spacing: 12
                                                            leftPadding: 16
                                                            rightPadding: 16
                                                            Item
                                                            {
                                                                width: parent.width-32 
                                                                height:38
                                                                MouseArea
                                                                {
                                                                    anchors.fill:parent 
                                                                    Text
                                                                    {
                                                                        text: qsTr("custom function") + "-" +  functionConfigCol.curFunctionName
                                                                        font.family: "微软雅黑"
                                                                        font.pixelSize: 14
                                                                        anchors.left: parent.left
                                                                        anchors.right: parent.right
                                                                        anchors.rightMargin:parent.containsMouse ? -16 : 0
                                                                        anchors.verticalCenter: parent.verticalCenter
                                                                        elide: Text.ElideRight
                                                                        color: "#FFF"
                                                                        MouseArea
                                                                        {
                                                                            hoverEnabled:true
                                                                            height:parent.height
                                                                            width:parent.implicitWidth
                                                                            ToolTip
                                                                            {
                                                                                visible:parent.containsMouse
                                                                                delay:300
                                                                                timeout:3000
                                                                                Behavior on visible
                                                                                {
                                                                                    enabled: true
                                                                                    NumberAnimation {
                                                                                        properties: "y";
                                                                                        duration: 200;
                                                                                    }
                                                                                }
                                                                                background:Rectangle
                                                                                {
                                                                                    color:"#000"
                                                                                    border.color:Qt.rgba(255/255,255/255,255/255,0.1)
                                                                                    radius:4
                                                                                }
                                                                                contentItem:Text
                                                                                {
                                                                                    font.family: "微软雅黑"
                                                                                    font.pixelSize: 14
                                                                                    color:"#FFF"
                                                                                    text: qsTr("custom function") + "-" +  functionConfigCol.curFunctionName
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                    Rectangle
                                                                    {
                                                                        height:1
                                                                        width:parent.width + 32
                                                                        anchors.bottom:parent.bottom
                                                                        anchors.left:parent.left
                                                                        anchors.leftMargin:-16
                                                                        color:Qt.rgba(255/255,255/255,255/255,0.1)
                                                                    }
                                                                    Rectangle
                                                                    {
                                                                        width:24
                                                                        height:24
                                                                        anchors.right: parent.right
                                                                        anchors.rightMargin:-2
                                                                        anchors.verticalCenter: parent.verticalCenter
                                                                        color:perFunctionDelMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                                                        radius:4
                                                                        visible:parent.containsMouse
                                                                        Image
                                                                        {
                                                                            source: "../../image/icon-delete.png"
                                                                            width:16
                                                                            height:16
                                                                            anchors.centerIn:parent                                                                            
                                                                        } 
                                                                        MouseArea
                                                                        {
                                                                            id:perFunctionDelMouse
                                                                            anchors.fill:parent
                                                                            hoverEnabled:true
                                                                            cursorShape:Qt.PointingHandCursor
                                                                            onClicked:{  
                                                                                perConfigContentRect.opacity = 0 
                                                                                perConfigContentRect.startRemoveAnimation()
                                                                            }
                                                                        }
                                                                    }
                                                                    hoverEnabled:true                                                                                               
                                                                }                                                                                           
                                                            }
                                                            Repeater
                                                            {
                                                                model:subItems
                                                                delegate: ParamInfo
                                                                {
                                                                    width: parent.width -32
                                                                    height: 60
                                                                    titleName: model.title || ""
                                                                    operateType: model.operateType || "textInput"
                                                                    msgTip: model.errorText || ""
                                                                    titlePixelSize: 14
                                                                    titleFontWeight: Font.Medium
                                                                    value: model.value || ""
                                                                    regex: model.regex || ""
                                                                    placeholder: model.placeholder || ""
                                                                    valueHeight: 32
                                                                    forceError: model.forceError || false                                                                 
                                                                    onCurValueChanged:(value)=>
                                                                    {
                                                                        model.value = value;
                                                                        if(model.itemType === "description")
                                                                        {
                                                                            functionConfigCol.curFunctionName = value;
                                                                        }
                                                                    }  
                                                                }
                                                            }
                                                            Item
                                                            {
                                                                width:parent.width - 32
                                                                height:10
                                                                Rectangle
                                                                {
                                                                    width:parent.width 
                                                                    height:1
                                                                    anchors.top:parent.top
                                                                    anchors.topMargin:6
                                                                    color:Qt.rgba(255/255,255/255,255/255,0.1)
                                                                } 
                                                            } 
                                                            // 自定义函数参数
                                                            Text
                                                            {                                                                                         
                                                                text: functionTitle || qsTr("custom function")
                                                                color: "#FFF"
                                                                font.pixelSize: 14                                                                                          
                                                            }
                                                            Repeater
                                                            {
                                                                model: functionParameters || []
                                                                delegate:Item
                                                                {
                                                                    width:parent.width - 32
                                                                    height:60
                                                                    RowLayout
                                                                    {
                                                                        anchors.fill:parent
                                                                        spacing:8
                                                                        Repeater
                                                                        {
                                                                            model:parameters || []
                                                                            delegate:ParamInfo
                                                                            {
                                                                                Layout.fillHeight: true
                                                                                Layout.fillWidth:true
                                                                                titleName: model.title || ""
                                                                                operateType: "textInput"
                                                                                msgTip: model.errorText || ""
                                                                                titlePixelSize: 14
                                                                                titleFontWeight: Font.Normal
                                                                                value: model.value || ""
                                                                                regex: model.regex || ""
                                                                                placeholder: model.placeholder || ""
                                                                                valueHeight: 32
                                                                                forceError: model.forceError || false
                                                                                onCurValueChanged:(value)=>
                                                                                {
                                                                                    model.value = value
                                                                                } 
                                                                            }
                                                                        }                                                                                                
                                                                        Rectangle
                                                                        {
                                                                            Layout.minimumWidth:20
                                                                            Layout.minimumHeight:20
                                                                            Layout.topMargin:28
                                                                            radius:4
                                                                            color:functionDelMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                                                            Image
                                                                            {
                                                                                width:14
                                                                                height:14
                                                                                source:"../../image/close-circle.png"
                                                                                anchors.centerIn:parent
                                                                            }
                                                                            MouseArea
                                                                            {
                                                                                id:functionDelMouse
                                                                                anchors.fill:parent
                                                                                hoverEnabled:true
                                                                                cursorShape:Qt.PointingHandCursor
                                                                                onClicked:
                                                                                {
                                                                                    functionConfigCol.tempFunctionParameters.remove(index)
                                                                                }
                                                                                ToolTip 
                                                                                {                                                                                                   
                                                                                    visible:parent.containsMouse
                                                                                    delay: 200
                                                                                    timeout:3000                                                      
                                                                                    y: -functionDelInfoTip.height-parent.height*0.5-4
                                                                                    x: (parent.width -functionDelInfoTip.width)*0.5
                                                                                    background: CustomToolTip
                                                                                    {              
                                                                                        id: functionDelInfoTip                                                      
                                                                                        text: qsTr("Delete")                          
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
                                                                }
                                                            }                                                                                      
                                                            Rectangle
                                                            {
                                                                width:24
                                                                height:24
                                                                color:addFunctionMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                                                                radius:4
                                                                Image
                                                                {
                                                                    width:14
                                                                    height:14
                                                                    source:"../../image/add.png"
                                                                    anchors.centerIn:parent
                                                                }
                                                                MouseArea
                                                                {
                                                                    id:addFunctionMouse
                                                                    anchors.fill:parent
                                                                    hoverEnabled:true
                                                                    cursorShape:Qt.PointingHandCursor
                                                                    onClicked:
                                                                    {
                                                                        var newParameter = {
                                                                            parameters: [
                                                                                {
                                                                                    itemType: "name",
                                                                                    title: qsTr("parameter id *"),
                                                                                    placeholder: qsTr("please input"),
                                                                                    operateType: "textInput",
                                                                                    value: "",
                                                                                    errorText: qsTr("please input letters and numbers"),
                                                                                    regex: "^[a-zA-Z][a-zA-Z0-9]*$",
                                                                                    forceError: false
                                                                                },
                                                                                {
                                                                                    itemType: "value",
                                                                                    title: qsTr("parameter value *"), // 参数值
                                                                                    placeholder: qsTr("please input"),
                                                                                    operateType: "textInput",
                                                                                    value: "",
                                                                                    errorText: qsTr("please input numbers"), //请输入数字
                                                                                    regex: "^\\d+(\\.\\d+)?$",
                                                                                    forceError: false
                                                                                }
                                                                            ]
                                                                        };
                                                                        functionParameters.append(newParameter)
                                                                    }
                                                                    ToolTip 
                                                                    {                                                                                                   
                                                                        visible:parent.containsMouse
                                                                        delay: 200
                                                                        timeout:3000                                                      
                                                                        y: -addFunctionHelpInfoTip.height-parent.height*0.5-4
                                                                        x: (parent.width -addFunctionHelpInfoTip.width)*0.5
                                                                        background: CustomToolTip
                                                                        {              
                                                                            id: addFunctionHelpInfoTip                                                      
                                                                            text: qsTr("Add function parameter")                          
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
                                                    }                                                                               
                                                }    
                                            }
                                        }
                                        Rectangle
                                        {
                                            height:100
                                            width:parent.width
                                            color:Qt.rgba(255/255,255/255,255/255,0.05)
                                            radius:6
                                            border.width:1
                                            border.color:Qt.rgba(255/255,255/255,255/255,0.1)
                                            Text
                                            {
                                                text:qsTr("No data")
                                                font.family: "微软雅黑"
                                                font.pixelSize: 14
                                                anchors.centerIn:parent
                                                color:"#FFF"
                                            }
                                            visible:model.itemType !== "initial condition" && model.subItems.count === 0
                                        }
                                    }                                                                                                                       
                                }
                            }
                        }
                        ScrollBar.vertical:ScrollBar
                        {
                            id:vbarInitialFlickable
                            hoverEnabled: true
                            interactive: true
                            policy: ScrollBar.AsNeeded
                            width: 10
                            background: null
                            contentItem: Rectangle 
                            {                                                          
                                color: vbarInitialFlickable.pressed ? "#505050" : (vbarInitialFlickable.hovered ? "#707070" : Qt.rgba(1, 1, 1, 0.2))
                                radius: width / 2
                                visible: (initialConditionFlickableHover.hovered || vbarInitialFlickable.hovered || vbarInitialFlickable.pressed) && initialConditionFlickable.contentHeight > initialConditionFlickable.height
                            }                        
                        }
                    }
                }

                // Discrete Format Editor
                Item {
                    visible: currentParamType === "discreteFormat"
                    anchors.fill: parent
                    Item
                    {
                        id:discreteFormatTitleItem
                        width: parent.width
                        height: 32
                        anchors.top:parent.top
                        anchors.topMargin:16
                        anchors.left:parent.left
                        anchors.leftMargin:16
                        Rectangle
                        {
                            width: 2
                            height: 14
                            anchors.left: parent.left
                            anchors.verticalCenter: parent.verticalCenter
                            color: "#0057FF"
                        }
                        Text
                        {
                            text: qsTr("discrete format")
                            font.family: "微软雅黑"
                            font.pixelSize: 14
                            anchors.left: parent.left
                            anchors.leftMargin: 8
                            anchors.verticalCenter: parent.verticalCenter
                            color: "#FFF"
                        }                                                   
                    }                                               
                    function loadDiscreteFormat() {
                        if (!backend) return
                        var items = backend.getDiscreteFormatList ? backend.getDiscreteFormatList() : []
                        discreteFormatModel.clear()
                        for (var i = 0; i < items.length; i++) {                                                      
                            var obj = items[i]                                                      
                            discreteFormatModel.append({
                                name: OperateApi.getParamTsInfo(obj.name,curTranslateType) || "",
                                type: obj.type || "",
                                jsonStr:JSON.stringify(obj),
                                selected: false
                            })
                        }                                                 
                    }

                    Component.onCompleted: {
                        loadDiscreteFormat()
                    }
                    ListView
                    {
                        id:discreteFormatListView
                        anchors.left:parent.left
                        anchors.leftMargin:16
                        anchors.top:discreteFormatTitleItem.bottom
                        anchors.topMargin:8
                        anchors.right:parent.right
                        anchors.rightMargin:16
                        anchors.bottom:parent.bottom
                        anchors.bottomMargin:16
                        clip: true
                        model: discreteFormatModel
                        spacing: 8  
                        delegate: Rectangle
                        {
                            radius:6
                            width:discreteFormatListView.width
                            height:32
                            color:discreteFormatMouse.containsMouse && !selected? Qt.rgba(1,1,1,0.1) : "transparent"
                            border.color:selected? "#0057FF" : Qt.rgba(1,1,1,0.3)
                            border.width:1
                            Text
                            {
                                text: name
                                font.family: "微软雅黑"
                                font.pixelSize: 14
                                anchors.left: parent.left
                                anchors.leftMargin: 8
                                anchors.verticalCenter: parent.verticalCenter
                                color: "#FFF"
                            }
                            Image
                            {
                                source: model.selected ? "../../image/selectedStu.png" : "../../image/unSelected.png"
                                width: 14
                                height: 14
                                anchors.right: parent.right
                                anchors.rightMargin: 8
                                anchors.verticalCenter: parent.verticalCenter
                            }
                            MouseArea
                            {
                                id:discreteFormatMouse
                                anchors.fill:parent
                                hoverEnabled:true
                                cursorShape:Qt.PointingHandCursor
                                onClicked: {
                                    selected = !selected
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    
    // 新增分组对话框
    Dialog {
        id: addGroupDialog
        anchors.centerIn: parent
        width: 450
        height: 320
        modal: false
        closePolicy: Popup.CloseOnEscape

        property string newGroupIndex: ""
        property string newGroupName: ""
   
        background: Rectangle 
        {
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
            Column {
                anchors.fill: parent
                leftPadding: 20
                rightPadding: 20
                topPadding: 10
                bottomPadding: 16
                spacing: 10

                Item {
                    width: parent.width - 40
                    height: 40                   
                    Text {
                        font.family: "微软雅黑"
                        font.pixelSize: 16
                        text: qsTr("Add New Group")
                        color: "#FFF"
                        font.bold:true
                        anchors.left: parent.left
                        anchors.verticalCenter: parent.verticalCenter
                    }
                }

                // 表单内容区域
                Rectangle {
                    width: parent.width - 40
                    height: parent.height - 40 - 60 - 20 -40
                    color: "transparent"

                    ColumnLayout {
                        anchors.fill: parent
                        spacing: 10

                        ParamInfo
                        {
                            id: groupIdParamInfo
                            height: 60
                            Layout.fillWidth:true
                            titleName: qsTr("Group ID*")
                            operateType: "textInput"
                            titlePixelSize: 14
                            titleFontWeight: Font.Bold
                            value: ""
                            regex: "^[a-zA-Z0-9]+$"
                            msgTip: qsTr("Group ID must be letters and numbers")
                            placeholder: qsTr("Enter Group ID")
                            valueHeight: 40
                            forceError: false
                            onForceErrorChanged: (forceError)=>
                            {
                                groupIdParamInfo.forceError = forceError
                            }
                            onCurValueChanged: (value)=>
                            {
                                groupIdParamInfo.value = value
                            }
                        }
                        ParamInfo
                        {
                            id: groupNameParamInfo
                            Layout.fillWidth:true
                            height: 60
                            titleName: qsTr("Group Name*")
                            operateType: "textInput"
                            titlePixelSize: 14
                            titleFontWeight: Font.Bold
                            value: ""
                            regex: "^.+$"
                            msgTip: qsTr("Group Name cannot be empty")
                            placeholder: qsTr("Enter Group Name")
                            valueHeight: 40
                            forceError: false
                            onForceErrorChanged: (forceError)=>
                            {
                                groupNameParamInfo.forceError = forceError
                            }
                            onCurValueChanged: (value)=>
                            {
                                groupNameParamInfo.value = value
                            }
                        }
                    }
                }
                Item
                {
                    height: 10
                    width: parent.width
                }
                // 按钮区域
                Row {
                    spacing: 20
                    anchors.right: parent.right
                    anchors.rightMargin:20
                    Rectangle {
                        width: 100
                        height: 40
                        color: cancelAddMouse.containsMouse ? Qt.rgba(255/255, 255/255, 255/255, 0.15) : "transparent"
                        border.color: Qt.rgba(255/255, 255/255, 255/255, 0.3)
                        border.width: 1
                        radius: 8
                        scale: cancelAddMouse.containsMouse ? 1.02 : 1.0
                        Behavior on scale {
                            NumberAnimation {
                                duration: 200
                                easing.type: Easing.OutQuad
                            }
                        }

                        Text {
                            text: qsTr("Cancel")
                            font.family: "微软雅黑"
                            font.pixelSize: 14
                            color: "#FFF"
                            anchors.centerIn: parent
                        }

                        MouseArea {
                            id: cancelAddMouse
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                groupIdParamInfo.initValueInfo()                              
                                addGroupDialog.close()
                            }
                        }
                    }

                    Rectangle {
                        width: 100
                        height: 40
                        color: confirmAddMouse.containsMouse ? "#0066CC" : "#0057FF"
                        radius: 8
                        scale: confirmAddMouse.containsMouse ? 1.02 : 1.0
                        Behavior on color {
                            ColorAnimation {
                                duration: 200
                                easing.type: Easing.OutQuad
                            }
                        }
                        Behavior on scale {
                            NumberAnimation {
                                duration: 200
                                easing.type: Easing.OutQuad
                            }
                        }

                        Text {
                            text: qsTr("Confirm")
                            font.family: "微软雅黑"
                            font.pixelSize: 14
                            font.bold: true
                            color: "#FFFFFF"
                            anchors.centerIn: parent
                        }

                        MouseArea {
                            id: confirmAddMouse
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                var groupIdx = groupIdParamInfo.value.trim()
                                var groupName = groupNameParamInfo.value.trim()

                                // 重置错误状态
                                groupIdParamInfo.forceError = false
                                groupNameParamInfo.forceError = false

                                // 验证输入
                                var hasError = false
                                var errorMsg = ""

                                if (groupIdx.length === 0) {
                                    groupIdParamInfo.forceError = true
                                    hasError = true
                                    errorMsg = qsTr("Group ID cannot be empty")
                                } else if (!/^[a-zA-Z0-9]+$/.test(groupIdx)) {
                                    groupIdParamInfo.forceError = true
                                    hasError = true
                                    errorMsg = qsTr("Group ID must be letters and numbers only")
                                }

                                if (groupName.length === 0) {
                                    groupNameParamInfo.forceError = true
                                    hasError = true
                                    if (errorMsg === "") {
                                        errorMsg = qsTr("Group Name cannot be empty")
                                    }
                                }

                                if (hasError) {
                                    if (typeof showMsg !== 'undefined') {
                                        showMsg(1, errorMsg)
                                    }
                                    return
                                }

                                // 检查分组是否已存在
                                for (var i = 0; i < groupModel.count; i++) {
                                    if (groupModel.get(i).configIndex === groupIdx) {
                                        groupIdParamInfo.forceError = true
                                        if (typeof showMsg !== 'undefined') {
                                            showMsg(2, qsTr("Group ID already exists"))
                                        }
                                        return
                                    }
                                }

                                var success = addNewGroup(groupIdx, groupName, "root")
                                if (success) {
                                    // 清空输入框
                                    groupIdParamInfo.value = ""
                                    groupNameParamInfo.value = ""
                                    groupIdParamInfo.forceError = false
                                    groupNameParamInfo.forceError = false
                                    addGroupDialog.close()
                                } else {
                                    if (typeof showMsg !== 'undefined') {
                                        showMsg(2, qsTr("Failed to add group"))
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
      
    // 删除分组确认对话框
    Dialog {
        id: deleteGroupDialog
        anchors.centerIn: parent
        width: 400
        height: 200
        modal: true
        closePolicy: Popup.CloseOnEscape

        property int groupIndex: -1
        property string groupName: ""

        background: Rectangle {
            Image {
                id: deleteBackImg
                anchors.fill: parent
                anchors.leftMargin: 1
                anchors.rightMargin: 1
                anchors.topMargin: 1
                anchors.bottomMargin: 1
                fillMode: Image.Pad
                verticalAlignment: Image.AlignHCenter
                horizontalAlignment: Image.AlignHCenter
                visible: false
                source: "../../image/backGround.png"
            }
            Rectangle {
                id: deleteBackMask
                anchors.fill: parent
                anchors.leftMargin: 1
                anchors.rightMargin: 1
                anchors.topMargin: 1
                anchors.bottomMargin: 1
                radius: 20
                visible: false
            }
            OpacityMask {
                anchors.fill: parent
                anchors.leftMargin: 1
                anchors.rightMargin: 1
                anchors.topMargin: 1
                anchors.bottomMargin: 1
                source: deleteBackImg
                maskSource: deleteBackMask
            }
            color: "transparent"
            radius: 20
            border.color: Qt.rgba(255/255, 255/255, 255/255, 0.3)
            Rectangle {
                anchors.fill: parent
                anchors.leftMargin: 1
                anchors.rightMargin: 1
                anchors.topMargin: 1
                anchors.bottomMargin: 1
                color: Qt.rgba(9/255, 12/255, 20/255, 0.7)
                radius: 20
            }
        }

        contentItem: Item {
            Column {
                anchors.fill: parent
                leftPadding: 20
                rightPadding: 20
                topPadding: 20
                bottomPadding: 16
                spacing: 10

                Item
                {
                    width: parent.width -40
                    height: 40
                    Image
                    {
                        width: 32
                        height: 32
                        anchors.left:parent.left
                        anchors.verticalCenter:parent.verticalCenter
                        source: "../../image/request.png"
                    }
                    Text
                    {
                        font.family:"微软雅黑"
                        font.pixelSize:16
                        text: qsTr("Delete Group") // 删除文件
                        color: "#FFF"
                        anchors.left:parent.left
                        anchors.leftMargin:32+16
                        anchors.verticalCenter:parent.verticalCenter
                    }
                }

                // 消息内容区域
                Rectangle {
                    width: parent.width - 40
                    height: parent.height - 40 - 60 - 20
                    color: "transparent"

                    Text {
                        id: deleteGroupText
                        anchors.centerIn: parent
                        text: qsTr("Are you sure you want to delete group '%1'?").arg(deleteGroupDialog.groupName)
                        font.family: "微软雅黑"
                        font.pixelSize: 14
                        color: "#FFF"
                        wrapMode: Text.Wrap
                        width: parent.width
                        horizontalAlignment: Text.AlignHCenter
                    }
                }

                // 按钮区域
                Row {
                    spacing: 20
                    anchors.right: parent.right
                    anchors.rightMargin: 20
                    Rectangle {
                        width: 80
                        height: 32
                        color: cancelDeleteMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.15) : "transparent"
                        border.color: Qt.rgba(255/255,255/255,255/255,0.36)
                        border.width: 1
                        radius: 6
                        scale: cancelDeleteMouse.containsMouse? 1.02 : 1.0

                        Behavior on color {
                            ColorAnimation {
                                duration: 200
                                easing.type: Easing.OutQuad
                            }
                        }

                        Behavior on scale {
                            NumberAnimation {
                                duration: 200
                                easing.type: Easing.OutQuad
                            }
                        }

                        Text {
                            text: qsTr("Cancel")
                            font.family: "微软雅黑"
                            font.pixelSize: 14
                            color: "#FFF"
                            anchors.centerIn: parent
                        }

                        MouseArea {
                            id: cancelDeleteMouse
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                deleteGroupDialog.close()
                            }
                        }
                    }

                    Rectangle {
                        width: 80
                        height: 32
                        color: confirmDeleteMouse.containsMouse ? "#1A68FF" : "#0057FF"
                        radius: 6
                        scale: confirmDeleteMouse.containsMouse? 1.02 : 1.0
                        Behavior on color {
                            ColorAnimation {
                                duration: 200
                                easing.type: Easing.OutQuad
                            }
                        }
                        Behavior on scale {
                            NumberAnimation {
                                duration: 200
                                easing.type: Easing.OutQuad
                            }
                        }

                        Text {
                            text: qsTr("Delete")
                            font.family: "微软雅黑"
                            font.pixelSize: 14
                            color: "#FFF"
                            anchors.centerIn: parent
                        }

                        MouseArea {
                            id: confirmDeleteMouse
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                var success = deleteGroup(deleteGroupDialog.groupIndex)
                                if (success) {
                                    deleteGroupDialog.close()
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}