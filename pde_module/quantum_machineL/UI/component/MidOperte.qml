/*
中间画布区域 - 包含任务栏、工具栏和根据模式动态切换的画布组件
*/
import QtQuick
import QtQuick.Controls
import "../menu"
import "../common"

Item {
    id: midOperateRoot

    // 引用左侧参数栏，用于获取当前模式和参数
    property var leftParam: null
    // 引用右侧代码区，用于切换展示文件
    property var rightPyCode: null

    // 监听右侧代码区的运行状态变化
    Connections {
        target: rightPyCode
        function onIsCodeRunningChanged() {
            if (rightPyCode) {
                isCodeRunning = rightPyCode.isCodeRunning;
            }
        }
    }

    // 添加全局点击监听，用于完成重命名
    MouseArea {
        anchors.fill: parent
        enabled: isRenaming
        propagateComposedEvents: true
        onClicked: function (mouse) {
            var taskBarPos = mapToItem(taskBar, mouse.x, mouse.y);
            if (taskBarPos.y < 0 || taskBarPos.y >= taskBar.height) {
                finishTaskRename("");
            } else {
                mouse.accepted = false;
            }
        }
    }

    // 根据模式返回当前应该显示的画布组件
    readonly property bool isTemplateMode: leftParam ? leftParam.selctedTemplate : true

    // 公共属性
    property string currentTaskName: ""
    property bool hasTask: false
    property int currentTaskIndex: -1
    property bool isRenaming: false
    property int renamingTaskIndex: -1
    property string currentEditText: ""

    // 辅助属性：用于强制更新canGenerate
    property int customModuleCount: 0

    // 计算生成按钮是否可用
    readonly property bool canGenerate: {
        if (!hasTask)
            return false;
        if (isTemplateMode) {
            return true; // 模板模式下只需要有任务即可
        } else {
            // 自定义模式下需要至少4个模块
            return customModuleCount >= 4;
        }
    }

    // 在模板模式下，点击"训练/推理"后等待代码生成完成再运行对应脚本
    property string pendingRunFileName: ""

    // 代码运行状态标记
    property bool isCodeRunning: false

    // 公共信号
    signal taskCreated(string taskName, string folderPath)
    signal taskRemoved(int index)
    signal taskSwitched(int index)
    signal generateCodeRequested(string paramJson)

    // 重命名相关函数
    function startTaskRename() {
        var currentTaskName = backend.get_current_task_name();
        if (currentTaskName === "") {
            return;
        }
        isRenaming = true;
        renamingTaskIndex = currentTaskIndex;
        currentEditText = currentTaskName;
    }

    function finishTaskRename(newName) {
        if (newName === "") {
            newName = currentEditText;
        }

        if (newName && newName.trim() !== "") {
            var success = backend.rename_current_task(newName.trim());
            if (success) {
                loadTasks();
            }
        }
        isRenaming = false;
        renamingTaskIndex = -1;
        currentEditText = "";
    }

    function cancelTaskRename() {
        isRenaming = false;
        renamingTaskIndex = -1;
        currentEditText = "";
    }

    // 任务栏区域
    Rectangle {
        id: taskBar
        width: parent.width
        height: 28
        color: "transparent"

        Rectangle {
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            height: 1
            color: Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.1)
        }

        // 工具栏内容
        Row {
            anchors.left: parent.left
            anchors.leftMargin: 0
            anchors.verticalCenter: parent.verticalCenter
            spacing: 6

            // 任务列表显示
            ListView {
                id: taskListView
                width: contentWidth > 0 ? Math.min(contentWidth, parent.parent.width - 150) : 0
                height: 28
                orientation: ListView.Horizontal
                clip: true
                spacing: 0

                model: ListModel {
                    id: taskModel
                }

                delegate: Rectangle {
                    id: taskDelegate
                    required property int index
                    required property var model
                    width: (isRenaming && index === renamingTaskIndex) ? Math.max(taskEditInput.implicitWidth + 30, 120) : taskText.implicitWidth + closeImg.width + 35
                    height: 28
                    color: index === currentTaskIndex ? Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.2) : "transparent"
                    border.color: Qt.rgba(255 / 255, 255 / 255, 255 / 255, 0.1)
                    border.width: 1

                    // 正常显示的文本
                    Text {
                        id: taskText
                        text: model.name
                        color: "#FFFFFF"
                        font.pixelSize: 12
                        font.weight: Font.Medium
                        anchors.left: parent.left
                        anchors.leftMargin: 12
                        anchors.verticalCenter: parent.verticalCenter
                        elide: Text.ElideRight
                        maximumLineCount: 1
                        visible: !(isRenaming && index === renamingTaskIndex)
                    }

                    // 编辑模式的输入框
                    Rectangle {
                        id: editContainer
                        anchors.left: parent.left
                        anchors.leftMargin: 8
                        anchors.right: closeImg.left
                        anchors.rightMargin: 8
                        anchors.verticalCenter: parent.verticalCenter
                        height: 20
                        color: Qt.rgba(255, 255, 255, 0)
                        border.color: Qt.rgba(255, 255, 255, 0)
                        border.width: 1
                        radius: 2
                        visible: isRenaming && index === renamingTaskIndex

                        TextInput {
                            id: taskEditInput
                            anchors.fill: parent
                            anchors.margins: 4
                            text: model.name
                            color: "#FFFFFF"
                            font.pixelSize: 12
                            font.weight: Font.Medium
                            selectionColor: Qt.rgba(100, 149, 237, 0.3)
                            selectByMouse: true
                            clip: true

                            onTextChanged: {
                                currentEditText = text;
                            }

                            Component.onCompleted: {
                                if (isRenaming && index === renamingTaskIndex) {
                                    Qt.callLater(function () {
                                        forceActiveFocus();
                                        selectAll();
                                    });
                                }
                            }

                            onActiveFocusChanged: {
                                if (activeFocus && isRenaming && index === renamingTaskIndex) {
                                    selectAll();
                                }
                            }

                            Keys.onPressed: function (event) {
                                if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter) {
                                    finishTaskRename(text);
                                    event.accepted = true;
                                } else if (event.key === Qt.Key_Escape) {
                                    cancelTaskRename();
                                    event.accepted = true;
                                }
                            }
                        }
                    }

                    MouseArea {
                        anchors.fill: parent
                        anchors.rightMargin: closeImg.width + 8
                        enabled: !(isRenaming && index === renamingTaskIndex)
                        onClicked: {
                            if (!(isRenaming && index === renamingTaskIndex)) {
                                backend.set_current_task_index(index);
                                currentTaskIndex = index;
                                taskListView.currentIndex = index;
                                midOperateRoot.taskSwitched(index);
                            }
                        }
                    }

                    Image {
                        id: closeImg
                        source: "qrc:/image/close2.png"
                        width: 12
                        height: 12
                        anchors.right: parent.right
                        anchors.rightMargin: 8
                        anchors.verticalCenter: parent.verticalCenter

                        MouseArea {
                            anchors.fill: parent
                            onClicked: {
                                var taskIndex = index;  // 捕获当前任务索引
                                if (isRenaming && taskIndex === renamingTaskIndex) {
                                    cancelTaskRename();
                                } else {
                                    backend.close_task(taskIndex);
                                    loadTasks();
                                    midOperateRoot.taskRemoved(taskIndex);
                                }
                            }
                        }
                    }

                    // 监听重命名状态变化
                    Connections {
                        target: midOperateRoot
                        function onIsRenamingChanged() {
                            if (isRenaming && index === renamingTaskIndex && taskEditInput.visible) {
                                taskEditInput.forceActiveFocus();
                                taskEditInput.selectAll();
                            }
                        }
                    }
                }

                ScrollBar.horizontal: ScrollBar {
                    policy: ScrollBar.AsNeeded
                    visible: taskListView.contentWidth > taskListView.width
                    height: 3
                    anchors.bottom: parent.bottom
                }

                onCurrentIndexChanged: {
                    if (currentIndex >= 0) {
                        positionViewAtIndex(currentIndex, ListView.Contain);
                    }
                }
            }

            // 加号按钮 - 创建任务
            Rectangle {
                id: addTaskBtn
                width: 28
                height: 28
                color: "transparent"

                Image {
                    source: "qrc:/image/add2.png"
                    fillMode: Image.PreserveAspectFit
                    width: 12
                    height: 12
                    anchors.centerIn: parent
                    scale: addTaskMouse.containsMouse ? 1.1 : 1.0
                }

                MouseArea {
                    id: addTaskMouse
                    anchors.fill: parent
                    hoverEnabled: true
                    onClicked: {
                        createTaskDialog.open();
                    }
                }
            }
        }
    }

    // 工具区域
    Rectangle {
        id: toolArea
        anchors {
            top: taskBar.bottom
            left: parent.left
            right: parent.right
        }
        height: 48
        color: Qt.rgba(0, 0, 0, 0.2)

        // 操作按钮（右对齐，包含：训练、推理、查看代码）
        Row {
            id: actionButtonsRow
            anchors {
                right: parent.right
                rightMargin: 20
                verticalCenter: parent.verticalCenter
            }
            spacing: 10

            // 训练按钮（仅模板模式）
            Rectangle {
                id: trainButton
                width: 60
                height: 30
                color: (isTemplateMode && canGenerate) ? "#0057FF" : Qt.rgba(87, 87, 87, 0.6)
                radius: 6
                visible: isTemplateMode

                Text {
                    text: LanguageManager.train
                    color: (isTemplateMode && canGenerate && !isCodeRunning) ? "white" : Qt.rgba(255, 255, 255, 0.5)
                    font.pixelSize: 12
                    anchors.centerIn: parent
                }

                MouseArea {
                    anchors.fill: parent
                    hoverEnabled: true
                    enabled: isTemplateMode && canGenerate && !isCodeRunning
                    onClicked: {
                        // 先生成代码，再运行 train.py
                        var paramJson = midOperateRoot.leftParam ? midOperateRoot.leftParam.collectParameters() : "";
                        if (paramJson && paramJson.length > 0) {
                            generateCodeRequested(paramJson);
                            pendingRunFileName = "train.py";
                            if (typeof backend !== 'undefined') {
                                backend.generate_code_with_path(paramJson);
                            } else {
                                console.error("后端接口不可用");
                            }
                        } else {
                            console.error("参数收集失败");
                        }
                    }
                    onPressed: {
                        parent.color = "#004ACC";
                    }
                    onReleased: {
                        parent.color = "#0057FF";
                    }
                    onEntered: {
                        parent.color = "#1A6BFF";
                    }
                    onExited: {
                        parent.color = "#0057FF";
                    }
                }
            }

            // 推理按钮（仅模板模式）
            Rectangle {
                id: inferButton
                width: 60
                height: 30
                color: (isTemplateMode && canGenerate) ? "#0057FF" : Qt.rgba(87, 87, 87, 0.6)
                radius: 6
                visible: isTemplateMode

                Text {
                    text: LanguageManager.inference
                    color: (isTemplateMode && canGenerate && !isCodeRunning) ? "white" : Qt.rgba(255, 255, 255, 0.5)
                    font.pixelSize: 12
                    anchors.centerIn: parent
                }

                MouseArea {
                    anchors.fill: parent
                    hoverEnabled: true
                    enabled: isTemplateMode && canGenerate && !isCodeRunning
                    onClicked: {
                        // 先生成代码，再运行 display_{model_name}.py
                        var paramJson = midOperateRoot.leftParam ? midOperateRoot.leftParam.collectParameters() : "";
                        if (paramJson && paramJson.length > 0) {
                            generateCodeRequested(paramJson);
                            // 动态确定要运行的展示脚本名
                            try {
                                var cfg = JSON.parse(paramJson);
                                var modelName = (cfg && (cfg.formula_type || cfg.formulaType)) ? (cfg.formula_type || cfg.formulaType) : "";
                                if (modelName && modelName.length > 0) {
                                    pendingRunFileName = "display_" + modelName + ".py";
                                } else {
                                    console.error("缺少 formula_type，取消自动运行");
                                    pendingRunFileName = "";
                                }
                            } catch (e) {
                                console.error("解析参数失败，取消自动运行:", e);
                                pendingRunFileName = "";
                            }
                            if (typeof backend !== 'undefined') {
                                backend.generate_code_with_path(paramJson);
                            } else {
                                console.error("后端接口不可用");
                            }
                        } else {
                            console.error("参数收集失败");
                        }
                    }
                    onPressed: {
                        parent.color = "#004ACC";
                    }
                    onReleased: {
                        parent.color = "#0057FF";
                    }
                    onEntered: {
                        parent.color = "#1A6BFF";
                    }
                    onExited: {
                        parent.color = "#0057FF";
                    }
                }
            }

            // 查看电路按钮（仅模板模式）
            Rectangle {
                id: actionButton
                width: 70
                height: 30
                color: (isTemplateMode && canGenerate) ? "#0057FF" : Qt.rgba(87, 87, 87, 0.6)
                radius: 6
                visible: isTemplateMode

                Text {
                    text: LanguageManager.viewCircuit
                    color: (isTemplateMode && canGenerate && !isCodeRunning) ? "white" : Qt.rgba(255, 255, 255, 0.5)
                    font.pixelSize: 12
                    anchors.centerIn: parent
                }

                MouseArea {
                    anchors.fill: parent
                    hoverEnabled: true
                    enabled: isTemplateMode && canGenerate && !isCodeRunning
                    onClicked: {
                        // 先生成代码，再运行 qDeepONet_pl.py
                        var paramJson = midOperateRoot.leftParam ? midOperateRoot.leftParam.collectParameters() : "";
                        if (paramJson && paramJson.length > 0) {
                            generateCodeRequested(paramJson);
                            pendingRunFileName = "qDeepONet_pl.py";
                            if (typeof backend !== 'undefined') {
                                backend.generate_code_with_path(paramJson);
                            } else {
                                console.error("后端接口不可用");
                            }
                        } else {
                            console.error("参数收集失败");
                        }
                    }
                    onPressed: {
                        parent.color = "#004ACC";
                    }
                    onReleased: {
                        parent.color = "#0057FF";
                    }
                    onEntered: {
                        parent.color = "#1A6BFF";
                    }
                    onExited: {
                        parent.color = "#0057FF";
                    }
                }
            }
        }
    }

    // 画布内容区域
    Item {
        id: contentArea
        anchors {
            top: toolArea.bottom
            left: parent.left
            right: parent.right
            bottom: parent.bottom
        }

        // 模板模式画布
        TemplateCanvas {
            id: templateCanvas
            anchors.fill: parent
            visible: isTemplateMode
            leftParam: midOperateRoot.leftParam
        }

        // 自定义模式画布
        CustomCanvas {
            id: customCanvas
            anchors.fill: parent
            visible: !isTemplateMode
            leftParam: midOperateRoot.leftParam

            // 当组件创建完成时建立与LeftParam的双向连接
            Component.onCompleted: {
                if (midOperateRoot.leftParam) {
                    midOperateRoot.leftParam.customCanvas = customCanvas;
                }
            }

            // 监听leftParam属性变化
            onLeftParamChanged: {
                if (leftParam) {
                    leftParam.customCanvas = customCanvas;
                }
            }
        }
    }

    // 监听左侧参数栏公式类型变更，切换公式区域图片
    Connections {
        target: leftParam
        function onFormulaTypeChanged(formulaType) {
            var map = {
                "Antiderivative operator": "qrc:/image/Antiderivative operator.png",
                "Diffusion-reaction (D-R) System": "qrc:/image/Diffusion-reaction (D-R) System.png",
                "Homogeneous ODE": "qrc:/image/Homogeneous ODE.png",
                "Nonlinear ODE": "qrc:/image/Nonlinear ODE.png",
                "Advection": "qrc:/image/Advection.png",
                "Burgers": "qrc:/image/Burgers.png",
                "Heat": "qrc:/image/Heat.png"
            };
            var src = map[formulaType] || "";
            if (templateCanvas && typeof templateCanvas.updateFormulaImage === 'function') {
                templateCanvas.updateFormulaImage(src);
            }
        }
    }

    // 监听代码生成完成后，自动运行待执行脚本（仅模板模式）
    Connections {
        target: typeof backend !== 'undefined' ? backend : null
        function onCode_generated(msgType, code, fileName) {
            if (!isTemplateMode)
                return;
            if (pendingRunFileName === "")
                return;
            if (msgType === 0) {
                // 生成完成后，切换右侧代码区到对应文件
                try {
                    if (rightPyCode && typeof rightPyCode.loadFileFromPath === 'function') {
                        var taskDir = backend.get_current_task_folder();
                        if (taskDir && taskDir.length > 0) {
                            var subfolder = "qdeeponet";
                            var sep = (taskDir.endsWith("/") || taskDir.endsWith("\\")) ? "" : "/";
                            var targetPath = taskDir + sep + subfolder + "/" + pendingRunFileName;
                            rightPyCode.loadFileFromPath(targetPath, pendingRunFileName);
                        }
                    }
                } catch (e) {
                }
                var taskName = backend.get_current_task_name();
                if (taskName && typeof backend.run_code_with_file_name === 'function') {
                    // 同步更新运行状态
                    isCodeRunning = true;
                    if (rightPyCode) {
                        rightPyCode.isCodeRunning = true;
                    }
                    backend.run_code_with_file_name(taskName, pendingRunFileName);
                }
            } else {
                console.error("代码生成失败，取消自动运行:", pendingRunFileName);
            }
            pendingRunFileName = "";
        }
    }

    // 监听自定义画布模块数量变化
    Connections {
        target: customCanvas
        function onModuleCountChanged(count) {
            customModuleCount = count;
        }
    }

    // 创建任务对话框
    CreateTaskDialog {
        id: createTaskDialog

        onSave: function (taskName, folderPath) {
            backend.create_task(taskName, folderPath);

            loadTasks();
            currentTaskIndex = taskModel.count - 1;
            taskListView.currentIndex = currentTaskIndex;
            taskCreated(taskName, folderPath);
        }
    }

    // 询问是否打开已存在任务的对话框
    Dialog {
        id: openExistingDialog
        modal: true
        dim: true
        Overlay.modal: Rectangle {
            color: "#80000000"
            MouseArea {
                anchors.fill: parent
                hoverEnabled: true
                acceptedButtons: Qt.AllButtons
                onPressed: {}
            }
        }
        closePolicy: Popup.NoAutoClose
        standardButtons: Dialog.NoButton
        width: 420
        height: 200
        padding: 0

        property string taskName: ""
        property string taskPath: ""

        x: (parent ? (parent.width - width) / 2 : 0)
        y: (parent ? (parent.height - height) / 2 : 0)

        Rectangle {
            anchors.fill: parent
            color: "transparent"
            Image {
                anchors.fill: parent
                source: "qrc:/image/background.png"
                fillMode: Image.Pad
            }

            Rectangle {
                anchors.fill: parent
                border.color: Qt.rgba(1, 1, 1, 0.3)
                border.width: 1
                color: Qt.rgba(9 / 255, 12 / 255, 20 / 255, 0.6)

                Column {
                    width: parent.width
                    Rectangle {
                        height: 56
                        width: parent.width
                        topLeftRadius: 20
                        topRightRadius: 20
                        color: Qt.rgba(1, 1, 1, 0.05)

                        Label {
                            text: LanguageManager.taskExists
                            font.bold: true
                            color: "white"
                            font {
                                family: "PingFang SC"
                                pixelSize: 16
                            }
                            anchors.centerIn: parent
                        }

                        Image {
                            id: closeImg
                            width: 16
                            height: 16
                            anchors {
                                right: parent.right
                                rightMargin: 30
                                verticalCenter: parent.verticalCenter
                            }
                            source: "qrc:/image/close.png"
                            fillMode: Image.Stretch
                        }
                        MouseArea {
                            anchors.fill: closeImg
                            onClicked: {
                                openExistingDialog.close();
                            }
                        }

                        Rectangle {
                            anchors.bottom: parent.bottom
                            width: parent.width
                            height: 1
                            color: Qt.rgba(1, 1, 1, 0.1)
                        }
                    }

                    Item {
                        width: parent.width
                        height: 144

                        Label {
                            id: messageText
                            text: LanguageManager.tr("任务 '" + openExistingDialog.taskName + "' 已存在。\n是否打开已存在的任务？", "Task '" + openExistingDialog.taskName + "' already exists.\nOpen existing task?")
                            color: "white"
                            font {
                                family: "PingFang SC"
                                pixelSize: 14
                            }
                            wrapMode: Text.WordWrap
                            horizontalAlignment: Text.AlignHCenter
                            anchors {
                                top: parent.top
                                topMargin: 30
                                left: parent.left
                                right: parent.right
                                leftMargin: 24
                                rightMargin: 24
                            }
                        }

                        Row {
                            spacing: 16
                            anchors {
                                bottom: parent.bottom
                                bottomMargin: 24
                                right: parent.right
                                rightMargin: 24
                            }

                            Button {
                                width: 65
                                height: 32
                                text: LanguageManager.cancel
                                flat: true
                                background: Rectangle {
                                    border.color: Qt.rgba(1, 1, 1, 0.3)
                                    border.width: 1
                                    color: "transparent"
                                    radius: 6
                                }
                                contentItem: Text {
                                    text: parent.text
                                    color: "white"
                                    font {
                                        family: "PingFang SC"
                                        pixelSize: 14
                                    }
                                    horizontalAlignment: Text.AlignHCenter
                                    verticalAlignment: Text.AlignVCenter
                                }
                                onClicked: {
                                    openExistingDialog.close();
                                }
                            }

                            Button {
                                width: 65
                                height: 32
                                text: LanguageManager.confirm
                                flat: true
                                background: Rectangle {
                                    color: parent.down ? "#0066cc" : "#0078d7"
                                    radius: 6
                                }
                                contentItem: Text {
                                    text: parent.text
                                    color: "white"
                                    font {
                                        family: "PingFang SC"
                                        pixelSize: 14
                                    }
                                    horizontalAlignment: Text.AlignHCenter
                                    verticalAlignment: Text.AlignVCenter
                                }
                                onClicked: {
                                    backend.open_existing_task(openExistingDialog.taskName, openExistingDialog.taskPath);
                                    loadTasks();
                                    openExistingDialog.close();
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    // 连接后端信号
    Connections {
        target: backend
        function onAsk_open_existing_task(taskName, taskPath) {
            openExistingDialog.taskName = taskName;
            openExistingDialog.taskPath = taskPath;
            openExistingDialog.open();
        }
        function onOpen_task_info(taskName, taskPath) {
            loadTasks();
            // 打开任务后，同时加载模板与自定义两种模式的数据
            refreshAllFromTask();
        }

        // 监听代码运行状态变化
        function onSignal_calc_info_text(msgType, message) {
            // 监听运行完成或失败的消息，重置运行状态
            if (message.includes("Code execution completed") || message.includes("Code execution failed") || message.includes("Code execution stopped")) {
                isCodeRunning = false;
            }
        }
        function onLoad_task_data(configJson) {
            // 任务配置加载完成后，若为自定义模式，将配置中的模块恢复到自定义画布
            try {
                if (!configJson || configJson.length === 0) {
                    // 若无配置，则自定义画布清空，右侧代码区的清空由其自身处理
                    if (customCanvas && typeof customCanvas.clearAllComponents === 'function') {
                        customCanvas.clearAllComponents();
                    }
                    return;
                }
                var cfg = JSON.parse(configJson);
                var isCustom = cfg && cfg.parameters && cfg.parameters.type === 'custom';
                if (isCustom && customCanvas && typeof customCanvas.loadFromTaskConfig === 'function') {
                    customCanvas.loadFromTaskConfig(configJson);
                }
            } catch (e) {
            }
        }
        function onCircuit_image_updated(imagePath) {
            // 只有在模板模式下才更新图片
            if (isTemplateMode && templateCanvas) {
                if (imagePath && imagePath.length > 0) {
                    templateCanvas.updateCircuitImage(imagePath);
                } else {
                    templateCanvas.clearCircuitImage();
                }
            }
        }
    }

    // 公共方法
    function openCreateTaskDialog() {
        createTaskDialog.open();
    }

    function loadTasks() {
        var tasks = backend.get_current_session_tasks();
        taskModel.clear();
        for (var i = 0; i < tasks.length; ++i) {
            taskModel.append(tasks[i]);
        }
        var currentName = backend.get_current_task_name();
        currentTaskIndex = -1;
        for (i = 0; i < taskModel.count; ++i) {
            if (taskModel.get(i).name === currentName) {
                currentTaskIndex = i;
                taskListView.currentIndex = i;
                break;
            }
        }
        if (currentTaskIndex === -1) {
            taskListView.currentIndex = -1;
        }

        // 更新hasTask状态
        hasTask = taskModel.count > 0;

        // 切换任务后，同时尝试加载模板与自定义两种模式数据
        if (hasTask) {
            refreshAllFromTask();
        } else {
            // 当没有任务时，恢复到初始状态
            resetToInitialState();
        }
    }

    // 同时加载模板与自定义任务配置（右侧代码和画布/图片）
    function refreshAllFromTask() {
        try {
            if (typeof backend !== 'undefined') {
                // 仅加载当前模式，避免不同模式的配置互相覆盖（例如右侧代码区被错误覆盖）
                backend.load_task_config_by_mode_slot(isTemplateMode);
            }
        } catch (e) {
        }
    }

    // 恢复到初始状态（当关闭最后一个任务时）
    function resetToInitialState() {

        try {
            // 1. 清空左侧参数面板
            if (leftParam && typeof leftParam.resetToDefaults === 'function') {
                leftParam.resetToDefaults();
            }

            // 2. 清空模板画布
            if (templateCanvas) {
                if (typeof templateCanvas.clearCircuitImage === 'function') {
                    templateCanvas.clearCircuitImage();
                }
                if (typeof templateCanvas.clearConsole === 'function') {
                    templateCanvas.clearConsole();
                }
            }

            // 3. 清空自定义画布
            if (customCanvas && typeof customCanvas.clearAllComponents === 'function') {
                customCanvas.clearAllComponents();
            }

            // 4. 清空右侧代码区
            if (rightPyCode && typeof rightPyCode.clearCode === 'function') {
                rightPyCode.clearCode();
            }

            // 5. 重置运行状态
            isCodeRunning = false;
            pendingRunFileName = "";

        } catch (e) {
            console.error("恢复初始状态失败:", e);
        }
    }

    function clearConsole() {
        if (isTemplateMode) {
            templateCanvas.clearConsole();
        } else {
            customCanvas.clearConsole();
        }
    }

    // 同步画布状态到主组件（现在不需要了，因为任务管理都在这里）
    function syncCanvasState() {
    // 任务管理现在统一在 MidOperte 中，不再需要同步
    }

    // 监听画布切换，同步状态
    onIsTemplateModeChanged:
    // 画布切换时不需要同步状态了
    {}

    Component.onCompleted: {
        loadTasks();
    }
}
