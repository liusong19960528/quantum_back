/*
自定义网络画布组件 - 纯画布区域，用于拖拽绘制
*/
import QtQuick
import QtQuick.Controls

Item {
    id: customCanvas

    // 引用左侧参数栏
    property var leftParam: null

    // 控制自动连接的标志
    property bool disableAutoConnect: false

    // 信号：当画布模块数量发生变化时发出
    signal moduleCountChanged(int count)
    property var customParamTemplate: [
        {
            "itemType": "QuantumInput",
            "moduleType": "Input",
            "params": [
                {
                    "name": "n_qubits",
                    "value": "4",
                    "operateType": "textInput",
                    "regex": "^[1-9]\\d*$",
                    "msgTip": qsTr("请输入正整数"),
                    "operateIcon": "",
                    "menuList": []
                },
                {
                    "name": "batch_size",
                    "value": "2",
                    "operateType": "textInput",
                    "regex": "^[1-9]\\d*$",
                    "msgTip": qsTr("请输入正整数"),
                    "operateIcon": "",
                    "menuList": []
                }
            ],
            "x": 0,
            "y": 0
        },
        {
            "itemType": "AmplitudeEmbedding",
            "moduleType": "Embedding templates",
            "params": [
                {
                    "name": "normalize",
                    "value": "True",
                    "operateType": "comboBox",
                    "regex": "",
                    "msgTip": "",
                    "operateIcon": "qrc:/image/rpush.png",
                    "menuList": [
                        {
                            "itemText": qsTr("True"),
                            "operateType": "True",
                            "itemType": "menuItem",
                            "subMenu": false,
                            "subMenuModel": []
                        },
                        {
                            "itemText": qsTr("False"),
                            "operateType": "False",
                            "itemType": "menuItem",
                            "subMenu": false,
                            "subMenuModel": []
                        }
                    ]
                },
                {
                    "name": "repeat_times",
                    "value": "1",
                    "operateType": "textInput",
                    "regex": "^[1-9]\\d*$",
                    "msgTip": qsTr("请输入正整数"),
                    "operateIcon": "",
                    "menuList": []
                },
                {
                    "name": "features",
                    "value": "torch.tensor([[0.25] * 16, [0.25] * 16], dtype=torch.float64)",
                    "operateType": "textInput",
                    "regex": "",
                    "msgTip": qsTr("请输入特征参数"),
                    "operateIcon": "",
                    "menuList": []
                }
            ],
            "x": 0,
            "y": 0
        },
        {
            "itemType": "AngleEmbedding",
            "moduleType": "Embedding templates",
            "params": [
                {
                    "name": "rotation",
                    "value": "Y",
                    "operateType": "comboBox",
                    "regex": "",
                    "msgTip": "",
                    "operateIcon": "qrc:/image/rpush.png",
                    "menuList": [
                        {
                            "itemText": qsTr("X"),
                            "operateType": "X",
                            "itemType": "menuItem",
                            "subMenu": false,
                            "subMenuModel": []
                        },
                        {
                            "itemText": qsTr("Y"),
                            "operateType": "Y",
                            "itemType": "menuItem",
                            "subMenu": false,
                            "subMenuModel": []
                        },
                        {
                            "itemText": qsTr("Z"),
                            "operateType": "Z",
                            "itemType": "menuItem",
                            "subMenu": false,
                            "subMenuModel": []
                        }
                    ]
                },
                {
                    "name": "repeat_times",
                    "value": "1",
                    "operateType": "textInput",
                    "regex": "^[1-9]\\d*$",
                    "msgTip": qsTr("请输入正整数"),
                    "operateIcon": "",
                    "menuList": []
                },
                {
                    "name": "features",
                    "value": "torch.tensor([[0.1, 0.2, 0.3, 0.4], [0.5, 0.6, 0.7, 0.8]], dtype=torch.float64)",
                    "operateType": "textInput",
                    "regex": "",
                    "msgTip": qsTr("请输入特征参数"),
                    "operateIcon": "",
                    "menuList": []
                }
            ],
            "x": 0,
            "y": 0
        },
        {
            "itemType": "BasisEmbedding",
            "moduleType": "Embedding templates",
            "params": [
                {
                    "name": "repeat_times",
                    "value": "1",
                    "operateType": "textInput",
                    "regex": "^[1-9]\\d*$",
                    "msgTip": qsTr("请输入正整数"),
                    "operateIcon": "",
                    "menuList": []
                },
                {
                    "name": "features",
                    "value": "torch.tensor([[1, 0, 1, 0], [0, 1, 0, 1]], dtype=torch.int64)",
                    "operateType": "textInput",
                    "regex": "",
                    "msgTip": qsTr("请输入特征参数"),
                    "operateIcon": "",
                    "menuList": []
                }
            ],
            "x": 0,
            "y": 0
        },
        {
            "itemType": "IQPEmbedding",
            "moduleType": "Embedding templates",
            "params": [
                {
                    "name": "n_repeats",
                    "value": "1",
                    "operateType": "textInput",
                    "regex": "^[1-9]\\d*$",
                    "msgTip": qsTr("请输入正整数"),
                    "operateIcon": "",
                    "menuList": []
                },
                {
                    "name": "repeat_times",
                    "value": "1",
                    "operateType": "textInput",
                    "regex": "^[1-9]\\d*$",
                    "msgTip": qsTr("请输入正整数"),
                    "operateIcon": "",
                    "menuList": []
                },
                {
                    "name": "features",
                    "value": "torch.tensor([[0.1, 0.2, 0.3, 0.4], [0.5, 0.6, 0.7, 0.8]], dtype=torch.float64)",
                    "operateType": "textInput",
                    "regex": "",
                    "msgTip": qsTr("请输入特征参数"),
                    "operateIcon": "",
                    "menuList": []
                }
            ],
            "x": 0,
            "y": 0
        },
        {
            "itemType": "QAOAEmbedding",
            "moduleType": "Embedding templates",
            "params": [
                {
                    "name": "local_field",
                    "value": "X",
                    "operateType": "comboBox",
                    "regex": "",
                    "msgTip": "",
                    "operateIcon": "qrc:/image/rpush.png",
                    "menuList": [
                        {
                            "itemText": qsTr("X"),
                            "operateType": "X",
                            "itemType": "menuItem",
                            "subMenu": false,
                            "subMenuModel": []
                        },
                        {
                            "itemText": qsTr("Y"),
                            "operateType": "Y",
                            "itemType": "menuItem",
                            "subMenu": false,
                            "subMenuModel": []
                        },
                        {
                            "itemText": qsTr("Z"),
                            "operateType": "Z",
                            "itemType": "menuItem",
                            "subMenu": false,
                            "subMenuModel": []
                        }
                    ]
                },
                {
                    "name": "repeat_times",
                    "value": "1",
                    "operateType": "textInput",
                    "regex": "^[1-9]\\d*$",
                    "msgTip": qsTr("请输入正整数"),
                    "operateIcon": "",
                    "menuList": []
                },
                {
                    "name": "features",
                    "value": "torch.tensor([[0.3, 0.4, 0.5, 0.6], [0.7, 0.8, 0.9, 1.0]], dtype=torch.float64)",
                    "operateType": "textInput",
                    "regex": "",
                    "msgTip": qsTr("请输入特征参数"),
                    "operateIcon": "",
                    "menuList": []
                }
            ],
            "x": 0,
            "y": 0
        },
        {
            "itemType": "StronglyEntanglingLayers",
            "moduleType": "Layer templates",
            "params": [
                {
                    "name": "n_layers",
                    "value": "1",
                    "operateType": "textInput",
                    "regex": "^[1-9]\\d*$",
                    "msgTip": qsTr("请输入正整数"),
                    "operateIcon": "",
                    "menuList": []
                },
                {
                    "name": "repeat_times",
                    "value": "1",
                    "operateType": "textInput",
                    "regex": "^[1-9]\\d*$",
                    "msgTip": qsTr("请输入正整数"),
                    "operateIcon": "",
                    "menuList": []
                }
            ],
            "x": 0,
            "y": 0
        },
        {
            "itemType": "BasicEntanglerLayers",
            "moduleType": "Layer templates",
            "params": [
                {
                    "name": "n_layers",
                    "value": "1",
                    "operateType": "textInput",
                    "regex": "^[1-9]\\d*$",
                    "msgTip": qsTr("请输入正整数"),
                    "operateIcon": "",
                    "menuList": []
                },
                {
                    "name": "repeat_times",
                    "value": "1",
                    "operateType": "textInput",
                    "regex": "^[1-9]\\d*$",
                    "msgTip": qsTr("请输入正整数"),
                    "operateIcon": "",
                    "menuList": []
                }
            ],
            "x": 0,
            "y": 0
        },
        {
            "itemType": "RandomLayers",
            "moduleType": "Layer templates",
            "params": [
                {
                    "name": "ratio_imprim",
                    "value": "0.3",
                    "operateType": "textInput",
                    "regex": "^(0(\\.\\d+)?|1(\\.0+)?)$",
                    "msgTip": qsTr("请输入0-1之间的浮点数"),
                    "operateIcon": "",
                    "menuList": []
                },
                {
                    "name": "n_layers",
                    "value": "1",
                    "operateType": "textInput",
                    "regex": "^[1-9]\\d*$",
                    "msgTip": qsTr("请输入正整数"),
                    "operateIcon": "",
                    "menuList": []
                },
                {
                    "name": "repeat_times",
                    "value": "1",
                    "operateType": "textInput",
                    "regex": "^[1-9]\\d*$",
                    "msgTip": qsTr("请输入正整数"),
                    "operateIcon": "",
                    "menuList": []
                }
            ],
            "x": 0,
            "y": 0
        },
        {
            "itemType": "SimplifiedTwoDesign",
            "moduleType": "Layer templates",
            "params": [
                {
                    "name": "n_layers",
                    "value": "1",
                    "operateType": "textInput",
                    "regex": "^[1-9]\\d*$",
                    "msgTip": qsTr("请输入正整数"),
                    "operateIcon": "",
                    "menuList": []
                },
                {
                    "name": "repeat_times",
                    "value": "1",
                    "operateType": "textInput",
                    "regex": "^[1-9]\\d*$",
                    "msgTip": qsTr("请输入正整数"),
                    "operateIcon": "",
                    "menuList": []
                }
            ],
            "x": 0,
            "y": 0
        },
        {
            "itemType": "ExpvalMeasurement",
            "moduleType": "Measurement",
            "params": [
                {
                    "name": "measure_type",
                    "value": "PauliX",
                    "operateType": "comboBox",
                    "regex": "",
                    "msgTip": "",
                    "operateIcon": "qrc:/image/rpush.png",
                    "menuList": [
                        {
                            "itemText": qsTr("PauliX"),
                            "operateType": "PauliX",
                            "itemType": "menuItem",
                            "subMenu": false,
                            "subMenuModel": []
                        },
                        {
                            "itemText": qsTr("PauliY"),
                            "operateType": "PauliY",
                            "itemType": "menuItem",
                            "subMenu": false,
                            "subMenuModel": []
                        },
                        {
                            "itemText": qsTr("PauliZ"),
                            "operateType": "PauliZ",
                            "itemType": "menuItem",
                            "subMenu": false,
                            "subMenuModel": []
                        }
                    ]
                },
                {
                    "name": "measure_qubit",
                    "value": "1",
                    "operateType": "textInput",
                    "regex": "^[1-9]\\d*$",
                    "msgTip": qsTr("请输入正整数"),
                    "operateIcon": "",
                    "menuList": []
                }
            ],
            "x": 0,
            "y": 0
        },
        {
            "itemType": "ProbMeasurement",
            "moduleType": "Measurement",
            "params": [
                {
                    "name": "measure_qubit",
                    "value": "1",
                    "operateType": "textInput",
                    "regex": "^[1-9]\\d*$",
                    "msgTip": qsTr("请输入正整数"),
                    "operateIcon": "",
                    "menuList": []
                }
            ],
            "x": 0,
            "y": 0
        }
    ]

    // 自定义画布参数：记录用户在画布上实际放置的模块及其参数
    // 每次成功拖拽创建组件时，向该数组追加：{ itemType, moduleType, params, x, y }
    property var customCanvasParam: []
    // 标记：是否正在从配置加载，加载时不向 customCanvasParam 追加默认模板参数
    property bool isLoadingFromConfig: false

    // 监听左侧参数栏的组件拖拽信号
    Connections {
        target: leftParam
        function onComponentDroppedToCanvas(componentType, componentName, componentIcon, parentType, x, y) {
            var adjustedPos = adjustPositionForBounds(x, y, componentType);
            createQuantumComponent(componentType, adjustedPos.x, adjustedPos.y, parentType);
            canvasInteractionArea.dragPreviewInArea = false;
        }
    }

    // 根据组件类型更新控制台参数设置（从 customCanvasParam 获取）
    function updateConsoleParamsByType(componentType) {
        var matched = null;
        for (var i = 0; i < customCanvasParam.length; i++) {
            if (customCanvasParam[i].itemType === componentType) {
                matched = customCanvasParam[i];
                break;
            }
        }
        if (consolePanel && typeof consolePanel.updateParams === 'function') {
            var title = matched ? matched.itemType : (componentType || '--');
            var params = matched && matched.params ? matched.params : [];
            consolePanel.updateParams(title, params);
            consolePanel.currentTabIndex = 1; // 切换到参数设置标签
        } else {
        }
    }

    // 根据组件类型从固定模板中获取一份独立的参数副本
    function getParamsByItemType(itemType) {
        for (var i = 0; i < customParamTemplate.length; i++) {
            if (customParamTemplate[i].itemType === itemType) {
                var params = customParamTemplate[i].params || [];
                // 深拷贝，避免与模板共享引用
                try {
                    return JSON.parse(JSON.stringify(params));
                } catch (e) {
                    console.warn('参数拷贝失败，将返回原始引用:', e);
                    return params;
                }
            }
        }
        return [];
    }

    // 向自定义画布参数数组追加一条记录
    function pushCustomCanvasParam(itemType, moduleType, x, y) {
        var paramsCopy = getParamsByItemType(itemType);
        // 保障同一模块类型仅保留一条记录（与画布唯一性规则一致）
        for (var i = customCanvasParam.length - 1; i >= 0; i--) {
            if (customCanvasParam[i].moduleType === moduleType) {
                customCanvasParam.splice(i, 1);
            }
        }
        customCanvasParam.push({
            itemType: itemType,
            moduleType: moduleType,
            params: paramsCopy,
            x: x,
            y: y
        });
        logCustomCanvasParam('push');
        moduleCountChanged(customCanvasParam.length);
    }

    // 拖动组件时更新 customCanvasParam 中的位置
    function updateCustomCanvasParamPosition(component) {
        for (var i = 0; i < customCanvasParam.length; i++) {
            if (customCanvasParam[i].moduleType === component.parentType) {
                customCanvasParam[i].x = component.x;
                customCanvasParam[i].y = component.y;
                break;
            }
        }
    }

    // 打印 customCanvasParam 内容（带简单节流）
    property real lastParamLogTs: 0
    function logCustomCanvasParam(action) {
        try {
            var nowTs = new Date().getTime();
            if (nowTs - lastParamLogTs < 200 && action === 'drag') {
                return; // 拖拽频繁打印节流
            }
            lastParamLogTs = nowTs;
        } catch (e) {
        }
    }

    // 监听控制台面板参数变更，回写到 customCanvasParam
    Connections {
        target: consolePanel
        function onParamValueChanged(index, name, value) {
            if (!currentSelectedComponent)
                return;
            for (var i = 0; i < customCanvasParam.length; i++) {
                var rec = customCanvasParam[i];
                if (rec.moduleType === currentSelectedComponent.parentType) {
                    if (rec.params && rec.params.length > index) {
                        rec.params[index].value = value;
                    } else if (rec.params) {
                        for (var j = 0; j < rec.params.length; j++) {
                            if (rec.params[j].name === name) {
                                rec.params[j].value = value;
                                break;
                            }
                        }
                    }
                    break;
                }
            }
        }
    }

    // 画布内容区域
    Item {
        id: customContent
        anchors.fill: parent

        // 区域划分 - SplitView包含画布和控制台
        SplitView {
            id: customSplitView
            orientation: Qt.Vertical
            anchors.fill: parent

            // 画布区域 - 占据主要空间，用于拖拽绘制
            Rectangle {
                id: drawingCanvasArea
                color: Qt.rgba(0, 0, 0, 0.6)
                implicitHeight: parent.height * 0.7
                SplitView.maximumHeight: parent.height * 0.85
                SplitView.minimumHeight: parent.height * 0.5
                SplitView.fillWidth: true

                focus: true
                Keys.onPressed: event => {
                    if (event.key === Qt.Key_Delete) {
                        for (var i = quantumComponents.length - 1; i >= 0; i--) {
                            if (quantumComponents[i].selected) {
                                removeQuantumComponent(quantumComponents[i]);
                            }
                        }
                        event.accepted = true;
                    } else if (event.key === Qt.Key_Escape)
                    // 移除连接模式相关逻辑
                    {}
                }

                // 网格背景
                Canvas {
                    id: gridCanvas
                    anchors.fill: parent

                    onPaint: {
                        var ctx = getContext("2d");
                        ctx.clearRect(0, 0, width, height);

                        // 绘制网格
                        ctx.strokeStyle = Qt.rgba(1, 1, 1, 0.1);
                        ctx.lineWidth = 1;

                        var gridSize = 20;

                        // 垂直线
                        for (var x = 0; x <= width; x += gridSize) {
                            ctx.beginPath();
                            ctx.moveTo(x, 0);
                            ctx.lineTo(x, height);
                            ctx.stroke();
                        }

                        // 水平线
                        for (var y = 0; y <= height; y += gridSize) {
                            ctx.beginPath();
                            ctx.moveTo(0, y);
                            ctx.lineTo(width, y);
                            ctx.stroke();
                        }
                    }

                    onWidthChanged: requestPaint()
                    onHeightChanged: requestPaint()
                }

                // 连线画布
                Canvas {
                    id: connectionCanvas
                    anchors.fill: parent
                    z: 1

                    onPaint: {
                        var ctx = getContext("2d");
                        ctx.clearRect(0, 0, width, height);

                        // 绘制所有连线
                        for (var i = 0; i < connections.length; i++) {
                            var connection = connections[i];
                            drawConnection(ctx, connection);
                        }
                    }
                }

                // 画布交互区域
                Rectangle {
                    id: canvasInteractionArea
                    anchors.fill: parent
                    color: "transparent"

                    // 检测拖拽预览是否在此区域内
                    property bool dragPreviewInArea: leftParam && leftParam.globalDragPreview ? isPreviewInArea() : false

                    // 拖拽反馈效果
                    Rectangle {
                        anchors.fill: parent
                        color: parent.dragPreviewInArea ? Qt.rgba(0, 87, 255, 0.1) : "transparent"
                        border.color: parent.dragPreviewInArea ? Qt.rgba(0, 87, 255, 0.3) : "transparent"
                        border.width: 2
                        radius: 8

                        Behavior on color {
                            ColorAnimation {
                                duration: 200
                            }
                        }
                    }

                    // 检查拖拽预览是否在此区域内的函数
                    function isPreviewInArea() {
                        if (!leftParam || !leftParam.globalDragPreview || !leftParam.globalDragPreview.visible) {
                            return false;
                        }

                        var preview = leftParam.globalDragPreview;
                        var previewCenterX = preview.x + preview.width / 2;
                        var previewCenterY = preview.y + preview.height / 2;

                        // 将全局预览中心点转换为此区域的坐标系
                        var localPos = mapFromItem(null, previewCenterX, previewCenterY);

                        return (localPos.x >= 0 && localPos.y >= 0 && localPos.x <= width && localPos.y <= height);
                    }

                    // 定时器用于更新拖拽状态
                    Timer {
                        interval: 50
                        running: leftParam && leftParam.globalDragPreview ? leftParam.globalDragPreview.visible : false
                        repeat: true
                        onTriggered: {
                            parent.dragPreviewInArea = parent.isPreviewInArea();
                        }
                    }
                }

                // 提示文字
                Text {
                    text: "拖拽左侧模块到此处"
                    color: "#FFFFFF"
                    font {
                        family: "微软雅黑"
                        pixelSize: 18
                    }
                    anchors.centerIn: parent
                    opacity: 0.5
                    visible: quantumComponentsContainer.children.length === 0
                }

                // 量子组件容器
                Item {
                    id: quantumComponentsContainer
                    anchors.fill: parent
                    clip: true
                }

                // 画布空白区域点击：提交当前选中组件的参数修改并取消选中
                MouseArea {
                    id: canvasBlankClickArea
                    anchors.fill: parent
                    acceptedButtons: Qt.LeftButton
                    hoverEnabled: false
                    propagateComposedEvents: true
                    z: -1 // 保持在组件容器之下，避免拦截组件点击
                    onClicked: function (mouse) {
                        if (mouse.button === Qt.LeftButton) {
                            commitSelectedComponentParams();
                            // 取消所有组件选中
                            for (var i = 0; i < quantumComponents.length; i++) {
                                quantumComponents[i].selected = false;
                            }
                            currentSelectedComponent = null;
                        }
                    }
                }
            }

            // 下方控制台
            ConsolePanel {
                id: consolePanel
                implicitHeight: parent.height * 0.382
                SplitView.maximumHeight: parent.height * 0.618
                SplitView.minimumHeight: parent.height * 0.382
                SplitView.fillWidth: true
                isTemplate: false
            }

            // 分割线
            handle: Rectangle {
                implicitHeight: 6
                color: "transparent"
                Rectangle {
                    id: visualHandle
                    height: 1
                    width: parent.width
                    color: Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.1)
                    anchors.centerIn: parent
                    Behavior on height {
                        NumberAnimation {
                            duration: 150
                        }
                    }
                }
                HoverHandler {
                    acceptedDevices: PointerDevice.Mouse
                    cursorShape: Qt.SizeVerCursor
                    onHoveredChanged: {
                        if (hovered) {
                            visualHandle.color = Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.2);
                            visualHandle.height = 8;
                        } else {
                            visualHandle.color = Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.1);
                            visualHandle.height = 1;
                        }
                    }
                }
            }
        }
    }

    // 提交当前选中组件在控制台的参数到 customCanvasParam
    function commitSelectedComponentParams() {
        if (!currentSelectedComponent || !consolePanel) {
            return;
        }
        // 在 customCanvasParam 中找到对应记录（以 moduleType 唯一）
        var rec = null;
        for (var i = 0; i < customCanvasParam.length; i++) {
            if (customCanvasParam[i].moduleType === currentSelectedComponent.parentType) {
                rec = customCanvasParam[i];
                break;
            }
        }
        if (!rec || !rec.params || !consolePanel.paramModel) {
            return;
        }
        var pm = consolePanel.paramModel;
        var minLen = Math.min(rec.params.length, pm.length);
        for (var j = 0; j < minLen; j++) {
            // 将控制台的当前值写回
            rec.params[j].value = pm[j].value;
        }
        // 打印保存日志
    }

    // 私有属性：量子组件列表
    property var quantumComponents: []
    property real componentScale: 2.0
    // 当前选中的组件引用
    property var currentSelectedComponent: null

    // 连线相关属性
    property var connections: []
    // 移除连接模式相关属性
    // property var connectingComponent: null
    // property bool isConnecting: false

    // 获取组件信息的方法
    function getComponentInfo(componentType) {
        var componentMap = {
            "QuantumInput": {
                icon: "qrc:/image/input.png",
                name: "QuantumInput",
                width: 80,
                height: 80,
                shape: "square"
            },
            "AmplitudeEmbedding": {
                icon: "qrc:/image/Amplitude.png",
                name: "AmplitudeEmbedding",
                width: 101,
                height: 65,
                shape: "rect"
            },
            "AngleEmbedding": {
                icon: "qrc:/image/Angle.png",
                name: "AngleEmbedding",
                width: 101,
                height: 65,
                shape: "rect"
            },
            "BasisEmbedding": {
                icon: "qrc:/image/Basis.png",
                name: "BasisEmbedding",
                width: 101,
                height: 65,
                shape: "rect"
            },
            "IQPEmbedding": {
                icon: "qrc:/image/IQP0.png",
                name: "IQPEmbedding",
                width: 101,
                height: 65,
                shape: "rect"
            },
            "QAOAEmbedding": {
                icon: "qrc:/image/QAOA0.png",
                name: "QAOAEmbedding",
                width: 101,
                height: 65,
                shape: "rect"
            },
            "RandomLayers": {
                icon: "qrc:/image/Random0.png",
                name: "RandomLayers",
                width: 101,
                height: 65,
                shape: "rect"
            },
            "StronglyEntanglingLayers": {
                icon: "qrc:/image/StronglyEntan0.png",
                name: "StronglyEntanglingLayers",
                width: 101,
                height: 65,
                shape: "rect"
            },
            "SimplifiedTwoDesign": {
                icon: "qrc:/image/SimplifiedTwo0.png",
                name: "SimplifiedTwoDesign",
                width: 101,
                height: 65,
                shape: "rect"
            },
            "BasicEntanglerLayers": {
                icon: "qrc:/image/BasicEntangler0.png",
                name: "BasicEntanglerLayers",
                width: 101,
                height: 65,
                shape: "rect"
            },
            "ExpvalMeasurement": {
                icon: "qrc:/image/ExpvalMeasurement.png",
                name: "ExpvalMeasurement",
                width: 80,
                height: 80,
                shape: "square"
            },
            "ProbMeasurement": {
                icon: "qrc:/image/ProbMeasurement.png",
                name: "ProbMeasurement",
                width: 80,
                height: 80,
                shape: "square"
            }
        };

        return componentMap[componentType] || {
            icon: "",
            name: componentType,
            width: 80,
            height: 60,
            shape: "rect"
        };
    }

    // 创建量子组件的方法
    function createQuantumComponent(componentType, x, y, parentType) {

        // 检查是否已存在相同 parentType 的组件
        var existingComponent = findComponentByParentType(parentType);

        if (existingComponent) {
            replaceComponent(existingComponent, componentType, x, y, parentType);
            showMsg(0, "当前类型的参数已存在相同模块，已替换");
            return;
        }

        // 如果不存在相同 parentType 的组件，创建新组件（防止与现有组件重叠）
        var compInfo = getComponentInfo(componentType);
        var initialPos = adjustPositionForBounds(x, y, componentType);
        var finalPos = findNearestFreePosition(initialPos.x, initialPos.y, compInfo.width * componentScale, compInfo.height * componentScale);
        createNewQuantumComponent(componentType, finalPos.x, finalPos.y, parentType);
    }

    // 查找具有指定 parentType 的组件
    function findComponentByParentType(parentType) {
        for (var i = 0; i < quantumComponents.length; i++) {
            var component = quantumComponents[i];
            if (component && component.parentType === parentType) {
                return component;
            }
        }
        return null;
    }

    // 替换现有组件
    function replaceComponent(existingComponent, newComponentType, x, y, parentType) {

        // 保存原有组件的位置
        var originalX = existingComponent.x;
        var originalY = existingComponent.y;

        // 保存与原有组件相关的连接信息，并立即从connections数组中移除这些连接
        var relatedConnections = [];
        for (var i = connections.length - 1; i >= 0; i--) {
            var conn = connections[i];
            if (conn.from === existingComponent || conn.to === existingComponent) {
                relatedConnections.push({
                    from: conn.from === existingComponent ? null : conn.from,
                    to: conn.to === existingComponent ? null : conn.to,
                    path: conn.path,
                    id: conn.id
                });
                // 立即从connections数组中移除这个连接
                connections.splice(i, 1);
            }
        }

        // 移除原有组件
        removeComponentOnly(existingComponent);

        // 临时禁用自动连接以避免重复
        disableAutoConnect = true;

        // 创建新组件，使用避免重叠后的就近位置
        var compInfo = getComponentInfo(newComponentType);
        var adjusted = adjustPositionForBounds(originalX, originalY, newComponentType);
        var nonOverlap = findNearestFreePositionExcluding(null, adjusted.x, adjusted.y, compInfo.width * componentScale, compInfo.height * componentScale);
        var newComponent = createNewQuantumComponent(newComponentType, nonOverlap.x, nonOverlap.y, parentType);

        // 恢复自动连接功能
        disableAutoConnect = false;

        // 恢复与新组件相关的连接
        for (var j = 0; j < relatedConnections.length; j++) {
            var savedConn = relatedConnections[j];
            var newConnection = {
                from: savedConn.from || newComponent,
                to: savedConn.to || newComponent,
                path: savedConn.path,
                id: savedConn.id
            };
            connections.push(newConnection);
        }

        // 重新绘制连接
        connectionCanvas.requestPaint();
    }

    // 创建新的量子组件
    function createNewQuantumComponent(componentType, x, y, parentType) {
        var compInfo = getComponentInfo(componentType);

        // 根据组件类型创建相应的UI元素
        var component = Qt.createQmlObject(`
            import QtQuick
            Rectangle {
                id: quantumComponent
                width: ${compInfo.width * customCanvas.componentScale}
                height: ${compInfo.height * customCanvas.componentScale}
                x: ${x}
                y: ${y}
                color: Qt.rgba(255/255,255/255,255/255,0.1)
                border.color: !selected?Qt.rgba(255/255,255/255,255/255,0.3):"transparent"
                border.width: 1
                radius: 8

                property string componentType: "${componentType}"
                property string parentType: "${parentType}"
                // 组件图片
                Image {
                    id: componentImage
                    width: parent.width
                    height: parent.height
                    anchors.centerIn: parent
                    source: "${compInfo.icon}"
                    smooth: true
                    antialiasing: true
                    mipmap: true
                    fillMode: Image.PreserveAspectFit
                }

                // 选中状态指示器
                Rectangle {
                    anchors.fill: parent
                    color: "transparent"
                    border.color: "#0057FF"
                    border.width: 2
                    radius: 8
                    visible: parent.selected
                }

                // 移除连接模式指示器

                property bool selected: false
                property bool hovered: componentMouseArea.containsMouse

                // 可拖拽和选择
                MouseArea {
                    id: componentMouseArea
                    anchors.fill: parent
                    hoverEnabled: true
                    drag.target: parent
                    drag.minimumX: 0
                    drag.minimumY: 0
                    drag.maximumX: quantumComponentsContainer.width - parent.width
                    drag.maximumY: quantumComponentsContainer.height - parent.height
                    cursorShape: Qt.PointingHandCursor
                    acceptedButtons: Qt.LeftButton | Qt.RightButton

                    onClicked:(mouse)=>{
                        if (mouse.button === Qt.RightButton) {
                            // 右键删除组件
                            removeQuantumComponent(parent);
                            return;
                        }

                        // 移除连接模式相关逻辑

                        var currentlySelected = parent.selected;

                        // Deselect all other components
                        for (var i = 0; i < quantumComponents.length; i++) {
                            if (quantumComponents[i] !== parent) {
                                quantumComponents[i].selected = false;
                            }
                        }

                        // Toggle selection for the current component
                        parent.selected = !currentlySelected;
                        if (parent.selected) {
                            currentSelectedComponent = parent;
                            updateConsoleParamsByType(parent.componentType);
                        } else {
                            var anySelected = false;
                            for (var si = 0; si < quantumComponents.length; si++) {
                                if (quantumComponents[si].selected) { anySelected = true; break; }
                            }
                            if (!anySelected) {
                                currentSelectedComponent = null;
                            }
                        }
                    }

                    // 移除双击连接模式

                    onPressed: {
                        parent.z = 100;
                    }

                    onReleased: {
                        parent.z = 1;
                    }

                    // 拖拽过程中实时更新连线
                    onPositionChanged: {
                        if (drag.active) {
                            // 防重叠：若与其他组件重叠，则寻找最近空位
                            var newX = parent.x;
                            var newY = parent.y;
                            if (isPositionOccupiedExcept(parent, newX, newY, parent.width, parent.height)) {
                                var freePos = findNearestFreePositionExcluding(parent, newX, newY, parent.width, parent.height);
                                parent.x = freePos.x;
                                parent.y = freePos.y;
                            }
                            updateConnectionsForComponent(parent);
                            updateCustomCanvasParamPosition(parent);
                            logCustomCanvasParam('drag');
                        }
                    }
                }
            }
        `, quantumComponentsContainer);

        if (component) {
            quantumComponents.push(component);

            // 创建组件后自动建立连接
            createAutomaticConnections(component);

            // 在组件真正创建成功后记录参数（位置以组件最终位置为准）
            if (!isLoadingFromConfig) {
                pushCustomCanvasParam(componentType, parentType, component.x, component.y);
            }

            return component;
        }
        return null;
    }

    // 移除量子组件
    function removeQuantumComponent(component) {

        // 移除与此组件相关的连接
        var removedConnections = 0;
        for (var i = connections.length - 1; i >= 0; i--) {
            var conn = connections[i];
            if (conn.from === component || conn.to === component) {
                connections.splice(i, 1);
                removedConnections++;
                console.log("删除连线:", conn.from ? conn.from.componentType : "null", "->", conn.to ? conn.to.componentType : "null");
            }
        }

        console.log("总共删除了", removedConnections, "条连线");

        // 如果删除的是正在连接的组件，退出连接模式
        // if (connectingComponent === component) {
        //     exitConnectingMode();
        // }

        // 移除组件
        removeComponentOnly(component);

        // 同步移除 customCanvasParam 中对应记录
        for (var k = customCanvasParam.length - 1; k >= 0; k--) {
            if (customCanvasParam[k].itemType === component.componentType) {
                customCanvasParam.splice(k, 1);
            }
        }

        // 重新绘制连接画布
        connectionCanvas.requestPaint();

        // 发出模块数量变化信号
        moduleCountChanged(customCanvasParam.length);
    }

    // 从 task_config.json 加载自定义画布：根据保存的参数恢复组件与连线
    function loadFromTaskConfig(configJson) {
        try {
            if (!configJson || configJson.length === 0)
                return;
            var cfg = (typeof configJson === 'string') ? JSON.parse(configJson) : configJson;
            var parameters = cfg.parameters || {};
            if (parameters.type !== 'custom') {
                return;
            }
            var modules = parameters.params || [];

            // 清空当前画布
            clearAllComponents();

            // 设置加载标志并替换参数数组
            isLoadingFromConfig = true;
            // 深拷贝，避免共享引用
            customCanvasParam = JSON.parse(JSON.stringify(modules));

            // 创建组件
            for (var i = 0; i < modules.length; i++) {
                var m = modules[i];
                // 防御：确保字段存在
                var itemType = m.itemType || '';
                var moduleType = m.moduleType || '';
                var x = (typeof m.x === 'number') ? m.x : 0;
                var y = (typeof m.y === 'number') ? m.y : 0;
                if (itemType && moduleType) {
                    createNewQuantumComponent(itemType, x, y, moduleType);
                }
            }

            // 恢复标志并重绘连线
            isLoadingFromConfig = false;
            connectionCanvas.requestPaint();

            // 发出模块数量变化信号
            moduleCountChanged(customCanvasParam.length);
        } catch (e) {
            console.error('loadFromTaskConfig 出错:', e);
        }
    }

    // 只移除组件，不删除连接（用于替换场景）
    function removeComponentOnly(component) {
        console.log("只移除组件，保留连接:", component.componentType);

        // 如果删除的是正在连接的组件，退出连接模式
        // if (connectingComponent === component) {
        //     exitConnectingMode();
        // }

        // 移除组件，但不删除任何连接
        for (var j = 0; j < quantumComponents.length; j++) {
            if (quantumComponents[j] === component) {
                quantumComponents.splice(j, 1);
                component.destroy();
                break;
            }
        }
    }

    // 检查是否有量子组件
    function hasQuantumComponents() {
        return quantumComponents.length > 0;
    }

    // 调整位置以避免超出边界
    function adjustPositionForBounds(x, y, componentType) {
        var compInfo = getComponentInfo(componentType || "");
        var componentWidth = compInfo.width * componentScale;
        var componentHeight = compInfo.height * componentScale;

        // 获取画布有效区域
        var canvasWidth = drawingCanvasArea.width;
        var canvasHeight = drawingCanvasArea.height;

        // 精确的边界调整 - 确保图片完全在画布内
        var adjustedX = x;
        var adjustedY = y;

        // 右边界检查：如果图片右边会超出画布，调整到刚好贴边
        if (x + componentWidth > canvasWidth) {
            adjustedX = canvasWidth - componentWidth;
        }

        // 左边界检查：如果图片左边会超出画布，调整到左边贴边
        if (x < 0) {
            adjustedX = 0;
        }

        // 底边界检查：如果图片底边会超出画布，调整到刚好贴边
        if (y + componentHeight > canvasHeight) {
            adjustedY = canvasHeight - componentHeight;
        }

        // 顶边界检查：如果图片顶边会超出画布，调整到顶边贴边
        if (y < 0) {
            adjustedY = 0;
        }

        // 检查是否与现有组件重叠，如果重叠则寻找最近的空闲位置
        var finalPos = findNearestFreePosition(adjustedX, adjustedY, componentWidth, componentHeight);

        console.log("位置调整: 原始(", x, ",", y, ") -> 边界调整(", adjustedX, ",", adjustedY, ") -> 最终(", finalPos.x, ",", finalPos.y, ")");

        return {
            x: finalPos.x,
            y: finalPos.y
        };
    }

    // 寻找最近的空闲位置
    function findNearestFreePosition(x, y, width, height) {
        var gridSize = 20;  // 网格大小，仅在搜索时使用
        var maxAttempts = 100;
        var attempt = 0;

        // 首先检查精确位置是否空闲（不进行网格对齐）
        if (!isPositionOccupied(x, y, width, height)) {
            return {
                x: x,
                y: y
            };  // 直接返回精确位置
        }

        // 如果精确位置被占用，则使用网格对齐进行搜索
        var gridX = Math.round(x / gridSize) * gridSize;
        var gridY = Math.round(y / gridSize) * gridSize;

        // 检查网格对齐位置是否空闲
        if (!isPositionOccupied(gridX, gridY, width, height)) {
            return {
                x: gridX,
                y: gridY
            };
        }

        // 螺旋搜索空闲位置（以网格对齐点为中心）
        var radius = gridSize;
        while (attempt < maxAttempts && radius < Math.max(drawingCanvasArea.width, drawingCanvasArea.height)) {
            var positions = getPositionsInRadius(gridX, gridY, radius, gridSize);

            for (var i = 0; i < positions.length; i++) {
                var pos = positions[i];
                if (!isPositionOccupied(pos.x, pos.y, width, height) && isPositionInBounds(pos.x, pos.y, width, height)) {
                    return pos;
                }
            }

            radius += gridSize;
            attempt++;
        }

        // 如果找不到空闲位置，返回网格对齐位置
        return {
            x: gridX,
            y: gridY
        };
    }

    // 检查位置是否被占用（忽略指定组件本身）
    function isPositionOccupiedExcept(selfComponent, x, y, width, height) {
        for (var i = 0; i < quantumComponents.length; i++) {
            var component = quantumComponents[i];
            if (!component || component === selfComponent || typeof component.x === 'undefined')
                continue;

            var compX = component.x;
            var compY = component.y;
            var compWidth = component.width;
            var compHeight = component.height;

            var spacing = 5;
            var overlap = !(x >= compX + compWidth + spacing || x + width + spacing <= compX || y >= compY + compHeight + spacing || y + height + spacing <= compY);
            if (overlap) {
                return true;
            }
        }
        return false;
    }

    // 寻找最近的空闲位置（忽略指定组件本身）
    function findNearestFreePositionExcluding(selfComponent, x, y, width, height) {
        var gridSize = 20;
        var maxAttempts = 100;
        var attempt = 0;

        if (!isPositionOccupiedExcept(selfComponent, x, y, width, height)) {
            return {
                x: x,
                y: y
            };
        }

        var gridX = Math.round(x / gridSize) * gridSize;
        var gridY = Math.round(y / gridSize) * gridSize;
        if (!isPositionOccupiedExcept(selfComponent, gridX, gridY, width, height)) {
            return {
                x: gridX,
                y: gridY
            };
        }

        var radius = gridSize;
        while (attempt < maxAttempts && radius < Math.max(drawingCanvasArea.width, drawingCanvasArea.height)) {
            var positions = getPositionsInRadius(gridX, gridY, radius, gridSize);
            for (var i = 0; i < positions.length; i++) {
                var pos = positions[i];
                if (!isPositionOccupiedExcept(selfComponent, pos.x, pos.y, width, height) && isPositionInBounds(pos.x, pos.y, width, height)) {
                    return pos;
                }
            }
            radius += gridSize;
            attempt++;
        }

        return {
            x: gridX,
            y: gridY
        };
    }

    // 检查位置是否被占用（基于矩形重叠检测）
    function isPositionOccupied(x, y, width, height) {
        for (var i = 0; i < quantumComponents.length; i++) {
            var component = quantumComponents[i];
            if (component && typeof component.x !== 'undefined') {
                var compX = component.x;
                var compY = component.y;
                var compWidth = component.width;
                var compHeight = component.height;

                // 矩形重叠检测：添加小间距避免贴得太紧
                var spacing = 5;

                // 检查两个矩形是否重叠
                var overlap = !(x >= compX + compWidth + spacing ||        // 新组件在现有组件右边
                    x + width + spacing <= compX ||             // 新组件在现有组件左边
                    y >= compY + compHeight + spacing ||        // 新组件在现有组件下面
                    y + height + spacing <= compY);             // 新组件在现有组件上面

                if (overlap) {
                    return true;
                }
            }
        }
        return false;
    }

    // 检查位置是否在画布边界内
    function isPositionInBounds(x, y, width, height) {
        return (x >= 0 && x + width <= drawingCanvasArea.width && y >= 0 && y + height <= drawingCanvasArea.height);
    }

    // 获取指定半径内的位置点
    function getPositionsInRadius(centerX, centerY, radius, gridSize) {
        var positions = [];
        var steps = Math.ceil(2 * Math.PI * radius / gridSize);

        for (var i = 0; i < steps; i++) {
            var angle = (2 * Math.PI * i) / steps;
            var x = centerX + radius * Math.cos(angle);
            var y = centerY + radius * Math.sin(angle);

            // 对齐到网格
            x = Math.round(x / gridSize) * gridSize;
            y = Math.round(y / gridSize) * gridSize;

            positions.push({
                x: x,
                y: y
            });
        }

        return positions;
    }

    // 清空所有组件
    function clearAllComponents() {
        for (var i = 0; i < quantumComponents.length; i++) {
            quantumComponents[i].destroy();
        }
        quantumComponents = [];
        clearAllConnections();
        customCanvasParam = [];

        // 发出模块数量变化信号
        moduleCountChanged(0);
    }

    // ===================================================================
    // === 连接系统核心逻辑 (Connection System Core Logic) ===
    // ===================================================================

    // --- 自动连接逻辑 (Automatic Connection Logic) ---

    // 根据 parentType 规则自动创建连接
    function createAutomaticConnections(newComponent) {
        // 如果自动连接被禁用，直接返回
        if (disableAutoConnect) {
            console.log("自动连接被禁用，跳过连接创建");
            return;
        }

        console.log("为新组件创建自动连接:", newComponent.componentType, "parentType:", newComponent.parentType);

        // 根据 parentType 规则建立连接
        if (newComponent.parentType === "Input") {
            // Input 连接到 Embedding templates
            connectToComponentsByParentType(newComponent, "Embedding templates");
        } else if (newComponent.parentType === "Embedding templates") {
            // Embedding templates 连接到 Layer templates
            connectToComponentsByParentType(newComponent, "Layer templates");
        } else if (newComponent.parentType === "Layer templates") {
            // Layer templates 连接到 Measurement
            connectToComponentsByParentType(newComponent, "Measurement");
        }

        // 检查是否有其他组件需要连接到新组件
        connectFromComponentsToNewComponent(newComponent);
    }

    // 连接到指定 parentType 的组件
    function connectToComponentsByParentType(fromComponent, targetParentType) {
        for (var i = 0; i < quantumComponents.length; i++) {
            var targetComponent = quantumComponents[i];
            if (targetComponent !== fromComponent && targetComponent.parentType === targetParentType) {
                createConnection(fromComponent, targetComponent);
            }
        }
    }

    // 检查是否有其他组件需要连接到新组件
    function connectFromComponentsToNewComponent(newComponent) {
        if (newComponent.parentType === "Embedding templates") {
            // 检查是否有 Input 组件需要连接到新组件
            connectFromComponentsByParentType(newComponent, "Input");
        } else if (newComponent.parentType === "Layer templates") {
            // 检查是否有 Embedding templates 组件需要连接到新组件
            connectFromComponentsByParentType(newComponent, "Embedding templates");
        } else if (newComponent.parentType === "Measurement") {
            // 检查是否有 Layer templates 组件需要连接到新组件
            connectFromComponentsByParentType(newComponent, "Layer templates");
        }
    }

    // 从指定 parentType 的组件连接到目标组件
    function connectFromComponentsByParentType(toComponent, sourceParentType) {
        for (var i = 0; i < quantumComponents.length; i++) {
            var sourceComponent = quantumComponents[i];
            if (sourceComponent !== toComponent && sourceComponent.parentType === sourceParentType) {
                createConnection(sourceComponent, toComponent);
            }
        }
    }

    // --- 连接创建与绘制 (Connection Creation & Drawing) ---

    // 创建连接
    function createConnection(fromComponent, toComponent) {
        // 检查是否已存在反向连接
        for (var i = 0; i < connections.length; i++) {
            var conn = connections[i];
            if ((conn.from === fromComponent && conn.to === toComponent) || (conn.from === toComponent && conn.to === fromComponent)) {
                console.log("连接已存在");
                return;
            }
        }

        // 计算连接路径
        var path = calculateConnectionPath(fromComponent, toComponent);

        var connection = {
            from: fromComponent,
            to: toComponent,
            path: path,
            id: "conn_" + connections.length
        };

        connections.push(connection);
        connectionCanvas.requestPaint();
        console.log("创建连接:", fromComponent.componentType, "->", toComponent.componentType);
    }

    // 绘制连接线
    function drawConnection(ctx, connection) {
        if (!connection.path || connection.path.length < 2)
            return;

        ctx.strokeStyle = "#FFFFFF";
        ctx.lineWidth = 2;
        ctx.lineCap = "round";
        ctx.lineJoin = "round";

        // 绘制带圆角的路径
        drawRoundedPath(ctx, connection.path, 15); // 15px圆角半径

        // 绘制箭头
        if (connection.path.length >= 2) {
            var lastPoint = connection.path[connection.path.length - 1];
            var secondLastPoint = connection.path[connection.path.length - 2];
            drawArrowHead(ctx, secondLastPoint, lastPoint);
        }
    }

    // 绘制带圆角的路径
    function drawRoundedPath(ctx, points, radius) {
        if (!points || points.length < 2)
            return;

        ctx.beginPath();
        ctx.moveTo(points[0].x, points[0].y);

        for (var i = 1; i < points.length - 1; i++) {
            var p1 = points[i - 1];
            var p2 = points[i];
            var p3 = points[i + 1];

            var d1 = Math.sqrt(Math.pow(p2.x - p1.x, 2) + Math.pow(p2.y - p1.y, 2));
            var d2 = Math.sqrt(Math.pow(p3.x - p2.x, 2) + Math.pow(p3.y - p2.y, 2));

            var r = Math.min(radius, d1 / 2, d2 / 2);

            var x1 = p2.x - r / d1 * (p2.x - p1.x);
            var y1 = p2.y - r / d1 * (p2.y - p1.y);
            var x2 = p2.x + r / d2 * (p3.x - p2.x);
            var y2 = p2.y + r / d2 * (p3.y - p2.y);

            ctx.lineTo(x1, y1);
            ctx.quadraticCurveTo(p2.x, p2.y, x2, y2);
        }

        ctx.lineTo(points[points.length - 1].x, points[points.length - 1].y);
        ctx.stroke();
    }

    // 绘制箭头
    function drawArrowHead(ctx, fromPoint, toPoint) {
        var angle = Math.atan2(toPoint.y - fromPoint.y, toPoint.x - fromPoint.x);
        var arrowLength = 10;
        var arrowAngle = Math.PI / 5;

        ctx.save();
        ctx.strokeStyle = "#FFFFFF"; // 箭头颜色修改为白色
        ctx.lineWidth = 2.5;
        ctx.lineCap = "round";
        ctx.lineJoin = "round";

        ctx.beginPath();
        ctx.moveTo(toPoint.x, toPoint.y);
        ctx.lineTo(toPoint.x - arrowLength * Math.cos(angle - arrowAngle), toPoint.y - arrowLength * Math.sin(angle - arrowAngle));
        ctx.moveTo(toPoint.x, toPoint.y);
        ctx.lineTo(toPoint.x - arrowLength * Math.cos(angle + arrowAngle), toPoint.y - arrowLength * Math.sin(angle + arrowAngle));
        ctx.stroke();
        ctx.restore();
    }

    // --- 核心路径规划算法 (Core Pathfinding Algorithm) ---

    /**
     * @description 计算两个组件之间的最佳连接路径
     * 这是路径规划的入口函数。
     * @param {Object} fromComponent - 起始组件
     * @param {Object} toComponent - 目标组件
     * @returns {Array} - 包含路径点对象的数组
     */
    function calculateConnectionPath(fromComponent, toComponent) {
        // 1. 获取两个组件的所有锚点信息
        var fromAnchors = getComponentAnchors(fromComponent);
        var toAnchors = getComponentAnchors(toComponent);

        // 2. 生成所有可能的锚点组合 (4x4=16种)
        var anchorCombinations = [];
        for (var fromKey in fromAnchors) {
            for (var toKey in toAnchors) {
                anchorCombinations.push({
                    from: fromAnchors[fromKey],
                    to: toAnchors[toKey]
                });
            }
        }

        // 3. 评估每种组合，找到最优路径
        var bestPath = null;
        var bestScore = -Infinity;

        for (var i = 0; i < anchorCombinations.length; i++) {
            var combo = anchorCombinations[i];

            // 为当前组合生成一条符合“垂直进入/退出”规则的路径
            var pathResult = generatePerpendicularPath(combo.from, combo.to, fromComponent, toComponent);

            if (pathResult && pathResult.path) {
                // 为生成的路径打分
                var score = calculatePathScore(pathResult, fromComponent, toComponent);

                // 如果分数更高，则更新最佳路径
                if (score > bestScore) {
                    bestScore = score;
                    bestPath = pathResult.path;
                }
            }
        }

        // 4. 如果没有找到任何有效路径，则生成一条备用路径
        if (!bestPath) {
            console.warn("未能找到最优路径，启用备用路径方案。");
            bestPath = generateFallbackPath(fromAnchors.right, toAnchors.left);
        }

        return bestPath;
    }

    /**
     * @description 为一对给定的锚点生成一条保证“垂直进入/退出”的曼哈顿路径
     * @param {Object} fromAnchor - 起始锚点信息 {point, side}
     * @param {Object} toAnchor - 目标锚点信息 {point, side}
     * @param {Object} fromComponent - 起始组件 (用于避障)
     * @param {Object} toComponent - 目标组件 (用于避障)
     * @returns {Object} - {path, length, waypoints, hasCollision}
     */
    function generatePerpendicularPath(fromAnchor, toAnchor, fromComponent, toComponent) {
        var path = [];
        var approachDistance = 25; // 锚点附近的垂直线段长度

        // 1. 添加路径起点
        path.push(fromAnchor.point);

        // 2. 计算垂直“退出”点
        var exitPoint = getPerpendicularPoint(fromAnchor.point, fromAnchor.side, approachDistance);
        path.push(exitPoint);

        // 3. 计算垂直“进入”点（保持在目标组件外部，避免穿入模块）
        var entryPoint = getPerpendicularPoint(toAnchor.point, toAnchor.side, approachDistance);

        // 4. 计算中间的避障路径
        var intermediatePoints = findIntermediateWaypoints(exitPoint, entryPoint, fromComponent, toComponent);
        path = path.concat(intermediatePoints);

        // 5. 添加“进入”点和终点
        path.push(entryPoint);
        path.push(toAnchor.point);

        // 6. 优化路径，移除冗余拐点
        var optimizedPath = optimizePath(path);

        // 7. 检查最终路径是否有碰撞
        var hasCollision = checkPathCollision(optimizedPath, fromComponent, toComponent);

        return {
            path: optimizedPath,
            length: calculatePathLength(optimizedPath),
            waypoints: optimizedPath.length - 2,
            hasCollision: hasCollision,
            fromSide: fromAnchor.side,
            toSide: toAnchor.side
        };
    }

    /**
     * @description 计算路径的综合评分
     * @param {Object} pathResult - generatePerpendicularPath返回的结果
     * @param {Object} fromComponent - 起始组件
     * @param {Object} toComponent - 目标组件
     * @returns {number} - 路径的综合分数
     */
    function calculatePathScore(pathResult, fromComponent, toComponent) {
        var score = 0;

        // 规则1: 碰撞是不可接受的 (最高优先级)
        if (pathResult.hasCollision) {
            return -10000;
        }

        // 规则2: 路径越短越好
        score += Math.max(0, 1000 - pathResult.length);

        // 规则3: 拐点越少越好
        score += Math.max(0, 500 - pathResult.waypoints * 100);

        // 规则4: 鼓励符合逻辑的连接方向
        // (例如，右边的组件应该从左边连接)
        var fromCenter = {
            x: fromComponent.x + fromComponent.width / 2,
            y: fromComponent.y + fromComponent.height / 2
        };
        var toCenter = {
            x: toComponent.x + toComponent.width / 2,
            y: toComponent.y + toComponent.height / 2
        };
        var dx = toCenter.x - fromCenter.x;
        var dy = toCenter.y - fromCenter.y;

        if (Math.abs(dx) > Math.abs(dy)) {
            // 水平方向为主
            if (dx > 0 && pathResult.fromSide === 'right' && pathResult.toSide === 'left')
                score += 300;
            if (dx < 0 && pathResult.fromSide === 'left' && pathResult.toSide === 'right')
                score += 300;
        } else {
            // 垂直方向为主
            if (dy > 0 && pathResult.fromSide === 'bottom' && pathResult.toSide === 'top')
                score += 300;
            if (dy < 0 && pathResult.fromSide === 'top' && pathResult.toSide === 'bottom')
                score += 300;
        }

        return score;
    }

    /**
     * @description 寻找两个点之间的中间路径点，用于避开障碍物，并确保拐点均匀分布
     * @param {Object} startPoint - 起始点
     * @param {Object} endPoint - 结束点
     * @param {Object} fromComponent - 起始组件
     * @param {Object} toComponent - 目标组件
     * @returns {Array} - 中间路径点数组
     */
    function findIntermediateWaypoints(startPoint, endPoint, fromComponent, toComponent) {
        var waypoints = [];
        var dx = endPoint.x - startPoint.x;
        var dy = endPoint.y - startPoint.y;

        // 策略1: 优先尝试拐点均匀分布的Z形路径
        if (Math.abs(dx) > Math.abs(dy)) {
            // 水平距离为主
            var midX = startPoint.x + dx / 2;
            var p1 = {
                x: midX,
                y: startPoint.y
            };
            var p2 = {
                x: midX,
                y: endPoint.y
            };
            if (!checkPathCollision([startPoint, p1, p2, endPoint], fromComponent, toComponent)) {
                return [p1, p2];
            }
        } else {
            // 垂直距离为主
            var midY = startPoint.y + dy / 2;
            var p1 = {
                x: startPoint.x,
                y: midY
            };
            var p2 = {
                x: endPoint.x,
                y: midY
            };
            if (!checkPathCollision([startPoint, p1, p2, endPoint], fromComponent, toComponent)) {
                return [p1, p2];
            }
        }

        // 策略2: 如果Z形路径碰撞，则尝试L形路径
        var corner1 = {
            x: startPoint.x,
            y: endPoint.y
        };
        if (!checkPathCollision([startPoint, corner1, endPoint], fromComponent, toComponent)) {
            return [corner1];
        }

        var corner2 = {
            x: endPoint.x,
            y: startPoint.y
        };
        if (!checkPathCollision([startPoint, corner2, endPoint], fromComponent, toComponent)) {
            return [corner2];
        }

        // 策略3: 如果所有简单路径都碰撞，返回最初计算的Z形路径（即使它可能碰撞）
        // 评分系统会处理碰撞惩罚
        if (Math.abs(dx) > Math.abs(dy)) {
            var midX = startPoint.x + dx / 2;
            return [
                {
                    x: midX,
                    y: startPoint.y
                },
                {
                    x: midX,
                    y: endPoint.y
                }
            ];
        } else {
            var midY = startPoint.y + dy / 2;
            return [
                {
                    x: startPoint.x,
                    y: midY
                },
                {
                    x: endPoint.x,
                    y: midY
                }
            ];
        }
    }

    // --- 路径规划辅助函数 (Pathfinding Helper Functions) ---

    /**
     * @description 获取组件的四个锚点信息
     * @param {Object} component - 目标组件
     * @returns {Object} - 包含四个锚点信息的对象
     */
    function getComponentAnchors(component) {
        var centerX = component.x + component.width / 2;
        var centerY = component.y + component.height / 2;
        var padding = 8; // 锚点与组件边缘的间距（扩大以避免线条/箭头穿入）

        return {
            top: {
                point: {
                    x: centerX,
                    y: component.y - padding
                },
                side: 'top'
            },
            bottom: {
                point: {
                    x: centerX,
                    y: component.y + component.height + padding
                },
                side: 'bottom'
            },
            left: {
                point: {
                    x: component.x - padding,
                    y: centerY
                },
                side: 'left'
            },
            right: {
                point: {
                    x: component.x + component.width + padding,
                    y: centerY
                },
                side: 'right'
            }
        };
    }

    /**
     * @description 根据锚点位置和方向，计算出垂直于边缘的那个点
     * @param {Object} point - 锚点坐标 {x, y}
     * @param {string} side - 锚点所在边 ('top', 'bottom', 'left', 'right')
     * @param {number} distance - 垂直延伸的距离 (负数表示反向)
     * @returns {Object} - 计算出的新坐标 {x, y}
     */
    function getPerpendicularPoint(point, side, distance) {
        switch (side) {
        case 'top':
            return {
                x: point.x,
                y: point.y - distance
            };
        case 'bottom':
            return {
                x: point.x,
                y: point.y + distance
            };
        case 'left':
            return {
                x: point.x - distance,
                y: point.y
            };
        case 'right':
            return {
                x: point.x + distance,
                y: point.y
            };
        }
        return point;
    }

    /**
     * @description 优化路径，移除共线的冗余点
     * @param {Array} path - 原始路径点数组
     * @returns {Array} - 优化后的路径点数组
     */
    function optimizePath(path) {
        if (path.length <= 2)
            return path;
        var optimized = [path[0]];
        for (var i = 1; i < path.length - 1; i++) {
            var p1 = optimized[optimized.length - 1];
            var p2 = path[i];
            var p3 = path[i + 1];
            // 检查三点是否共线
            var isCollinear = (p1.x === p2.x && p2.x === p3.x) || (p1.y === p2.y && p2.y === p3.y);
            if (!isCollinear) {
                optimized.push(p2);
            }
        }
        optimized.push(path[path.length - 1]);
        return optimized;
    }

    /**
     * @description 检查路径是否与除起始和目标之外的任何组件发生碰撞
     * @param {Array} path - 路径点数组
     * @param {Object} fromComponent - 起始组件
     * @param {Object} toComponent - 目标组件
     * @returns {boolean} - 如果碰撞则返回true
     */
    function checkPathCollision(path, fromComponent, toComponent) {
        for (var i = 0; i < path.length - 1; i++) {
            var p1 = path[i];
            var p2 = path[i + 1];
            for (var j = 0; j < quantumComponents.length; j++) {
                var comp = quantumComponents[j];
                if (comp === fromComponent || comp === toComponent)
                    continue;

                // 为组件创建一个稍大的“安全区”进行碰撞检测
                var safetyMargin = 10;
                var rect = {
                    x: comp.x - safetyMargin,
                    y: comp.y - safetyMargin,
                    width: comp.width + 2 * safetyMargin,
                    height: comp.height + 2 * safetyMargin
                };

                if (lineIntersectsRect(p1, p2, rect)) {
                    return true;
                }
            }
        }
        return false;
    }

    /**
     * @description 检查线段是否与矩形相交
     * @param {Object} p1 - 线段起点
     * @param {Object} p2 - 线段终点
     * @param {Object} rect - 矩形 {x, y, width, height}
     * @returns {boolean} - 如果相交则返回true
     */
    function lineIntersectsRect(p1, p2, rect) {
        // 使用Liang-Barsky算法或简单的边界检查
        var minX = Math.min(p1.x, p2.x);
        var maxX = Math.max(p1.x, p2.x);
        var minY = Math.min(p1.y, p2.y);
        var maxY = Math.max(p1.y, p2.y);

        return rect.x < maxX && rect.x + rect.width > minX && rect.y < maxY && rect.y + rect.height > minY;
    }

    /**
     * @description 计算路径的总长度
     * @param {Array} path - 路径点数组
     * @returns {number} - 路径长度
     */
    function calculatePathLength(path) {
        var length = 0;
        for (var i = 0; i < path.length - 1; i++) {
            var dx = path[i + 1].x - path[i].x;
            var dy = path[i + 1].y - path[i].y;
            length += Math.sqrt(dx * dx + dy * dy);
        }
        return length;
    }

    /**
     * @description 生成一条备用路径，用于无法找到最优路径时
     * @param {Object} fromAnchor - 起始锚点
     * @param {Object} toAnchor - 目标锚点
     * @returns {Array} - 备用路径点数组
     */
    function generateFallbackPath(fromAnchor, toAnchor) {
        var path = [];
        path.push(fromAnchor.point);
        var midX = fromAnchor.point.x + (toAnchor.point.x - fromAnchor.point.x) / 2;
        path.push({
            x: midX,
            y: fromAnchor.point.y
        });
        path.push({
            x: midX,
            y: toAnchor.point.y
        });
        path.push(toAnchor.point);
        return path;
    }

    // --- 连接更新与删除 (Connection Update & Deletion) ---

    // 更新特定组件的所有连接线
    function updateConnectionsForComponent(component) {
        var needsUpdate = false;
        for (var i = 0; i < connections.length; i++) {
            var conn = connections[i];
            if (conn.from === component || conn.to === component) {
                conn.path = calculateConnectionPath(conn.from, conn.to);
                needsUpdate = true;
            }
        }
        if (needsUpdate) {
            connectionCanvas.requestPaint();
        }
    }

    // 删除连接
    function removeConnection(connectionId) {
        for (var i = connections.length - 1; i >= 0; i--) {
            if (connections[i].id === connectionId) {
                connections.splice(i, 1);
                connectionCanvas.requestPaint();
                break;
            }
        }
    }

    // 清空所有连接
    function clearAllConnections() {
        connections = [];
        // exitConnectingMode(); // 移除连接模式相关逻辑
        connectionCanvas.requestPaint();
    }
}
