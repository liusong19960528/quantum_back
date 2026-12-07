import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import "../menu"
import "../common"

Item {
    id: headerOperateItem
    property var midOperte: null
    property var dynamicBaseDialog: null
    property var recentTasksList: []

    // 更新最近任务列表
    function updateRecentTasks() {
        recentTasksList = backend.get_recent_tasks_list();
        updateFileMenuModel();
    }

    // 更新文件菜单模型
    function updateFileMenuModel() {
        var recentSubMenu = [];

        if (recentTasksList.length === 0) {
            recentSubMenu.push({
                itemText: LanguageManager.noRecentTasks,
                operateType: "noRecentTasks",
                itemType: "menuItem",
                subMenu: false,
                subMenuModel: [],
                enabled: false
            });
        } else {
            for (var i = 0; i < recentTasksList.length; i++) {
                recentSubMenu.push({
                    itemText: recentTasksList[i].name + " " + "<font color='#66FFFFFF'>" + recentTasksList[i].path + "</font>",
                    operateType: "openRecentTask",
                    itemType: "menuItem",
                    subMenu: false,
                    subMenuModel: [],
                    taskData: recentTasksList[i]  // 存储任务数据
                });
            }
        }

        // 创建新的菜单模型数组
        var newMenuModel = [
            {
                itemText: LanguageManager.newTask,
                operateType: "newTask",
                itemType: "menuItem",
                subMenu: false,
                subMenuModel: []
            },
            {
                itemText: LanguageManager.saveAs,
                operateType: "saveAs",
                itemType: "menuItem",
                subMenu: false,
                subMenuModel: []
            },
            {
                itemText: LanguageManager.open,
                operateType: "open",
                itemType: "menuItem",
                subMenu: false,
                subMenuModel: []
            },
            {
                itemText: LanguageManager.recentOpen,
                operateType: "recentOpen",
                itemType: "menuItem",
                subMenu: true,
                subMenuModel: recentSubMenu
            },
            {
                itemText: LanguageManager.rename,
                operateType: "rename",
                itemType: "menuItem",
                subMenu: false,
                subMenuModel: []
            }
        ];

        // 更新菜单模型
        fileMenuModel = newMenuModel;
    }

    property var fileMenuModel: []

    property var helpMenuModel: [
        {
            itemText: LanguageManager.helpDoc,
            operateType: "help",
            itemType: "menuItem",
            subMenu: false,
            subMenuModel: []
        }
    ]

    // 监听语言变化，更新菜单
    Connections {
        target: LanguageManager
        function onLanguageChanged() {
            updateFileMenuModel();
            helpMenuModel = [
                {
                    itemText: LanguageManager.helpDoc,
                    operateType: "help",
                    itemType: "menuItem",
                    subMenu: false,
                    subMenuModel: []
                }
            ];
        }
    }
    Row {
        anchors.fill: parent
        leftPadding: 20
        Image {
            width: 48
            height: 48
            source: "qrc:/image/logo.png"
            fillMode: Image.PreserveAspectFit
            anchors.verticalCenter: parent.verticalCenter
            visible: false
        }
        Text {
            id: title
            text: LanguageManager.unitarylabTitle
            font.pixelSize: 20
            font.weight: Font.Medium
            color: "#FFFFFF"
            anchors.verticalCenter: parent.verticalCenter
        }
        Item {
            id: spaceItem_01
            width: 40
            height: parent.height
        }
        Rectangle {
            id: fileMenuBtn
            property bool isMenuOpened: false
            width: 80
            height: 40
            anchors.verticalCenter: parent.verticalCenter
            color: (fileMenuBtnMouse.containsMouse || fileMenu.visible) ? Qt.rgba(1, 1, 1, 0.1) : "transparent"
            radius: 4
            Text {
                text: LanguageManager.fileMenu
                anchors.centerIn: parent
                color: "#FFF"
                font.pixelSize: 16
                font.weight: Font.Medium
            }
            MouseArea {
                id: fileMenuBtnMouse
                anchors.fill: parent
                hoverEnabled: true
                onClicked: {
                    fileMenuBtn.isMenuOpened = !fileMenuBtn.isMenuOpened;
                    // 打开菜单前更新最近任务列表
                    updateRecentTasks();
                    fileMenu.open();
                }
            }
            CustomMenu {
                id: fileMenu
                x: 0
                y: fileMenuBtn.height
                menuItemModel: fileMenuModel

                // 确保菜单关闭时重置状态
                onClosed: {
                    fileMenuBtn.isMenuOpened = false;
                }

                onItemClicked: (itemText, operateType) => {
                    if (operateType === "newTask") {
                        if (headerOperateItem.midOperte) {
                            headerOperateItem.midOperte.openCreateTaskDialog();
                        }
                    } else if (operateType === "saveAs") {
                        saveAsFolderDialog.open();
                    } else if (operateType === "open") {
                        taskPathDialog.open();
                    } else if (operateType === "rename") {
                        // 触发重命名模式
                        var currentTaskName = backend.get_current_task_name();
                        if (currentTaskName === "") {
                            showMsg(2, LanguageManager.noActiveTask);
                        } else if (headerOperateItem.midOperte) {
                            headerOperateItem.midOperte.startTaskRename();
                        }
                    } else if (operateType === "openRecentTask") {
                        // 打开最近任务
                        // itemText格式为: "任务名 <font color='#66FFFFFF'>路径</font>"
                        // 需要提取出任务名称
                        var taskName = itemText.split(" <font")[0]; // 提取任务名称部分
                        for (var i = 0; i < recentTasksList.length; i++) {
                            if (recentTasksList[i].name === taskName) {
                                // 先检查任务文件夹是否存在
                                var taskExists = backend.check_task_exists(recentTasksList[i].name, recentTasksList[i].path);
                                if (taskExists) {
                                    // 任务存在，直接打开
                                    backend.open_existing_task(recentTasksList[i].name, recentTasksList[i].path);
                                } else {
                                    // 任务不存在，弹出确认对话框
                                    taskNotExistDialog.taskName = recentTasksList[i].name;
                                    taskNotExistDialog.taskPath = recentTasksList[i].path;
                                    taskNotExistDialog.open();
                                }
                                break;
                            }
                        }
                    }
                    fileMenu.close();
                }
            }
        }
        Rectangle {
            id: configMenuBtn
            width: 80
            height: 40
            anchors.verticalCenter: parent.verticalCenter
            color: configMenuBtnMouse.containsMouse ? Qt.rgba(1, 1, 1, 0.1) : "transparent"
            radius: 4
            Text {
                text: LanguageManager.settingsMenu
                anchors.centerIn: parent
                color: "#FFF"
                font.pixelSize: 16
                font.weight: Font.Medium
            }
            MouseArea {
                id: configMenuBtnMouse
                anchors.fill: parent
                hoverEnabled: true
                onClicked: {
                    loadDynamicBaseDialog();
                }
            }
        }
        Rectangle {
            id: helpMenuBtn
            property bool isMenuOpened: false
            width: 80
            height: 40
            anchors.verticalCenter: parent.verticalCenter
            color: (helpMenuBtnMouse.containsMouse || helpMenu.visible) ? Qt.rgba(1, 1, 1, 0.1) : "transparent"
            radius: 4
            Text {
                text: LanguageManager.helpMenu
                anchors.centerIn: parent
                color: "#FFF"
                font.pixelSize: 16
                font.weight: Font.Medium
            }
            MouseArea {
                id: helpMenuBtnMouse
                anchors.fill: parent
                hoverEnabled: true
                onClicked: {
                    helpMenuBtn.isMenuOpened = !helpMenuBtn.isMenuOpened;
                    helpMenu.open();
                }
            }
            CustomMenu {
                id: helpMenu
                x: 0
                y: helpMenuBtn.height
                menuItemModel: helpMenuModel
                onItemClicked: (itemText, operateType) => {
                    if (operateType === "help") {
                        backend.open_help_doc();
                    }
                }
            }
        }
    }

    FolderDialog {
        id: saveAsFolderDialog
        title: LanguageManager.selectSaveLocation
        currentFolder: "file:///"

        onAccepted: {
            const selectedFolderPath = selectedFolder.toString().replace("file:///", "");
            const currentTaskFolder = backend.get_current_task_folder();
            if (currentTaskFolder === "") {
                showMsg(2, LanguageManager.noActiveTask);
                return;
            }
            const success = backend.save_folder_as(currentTaskFolder, selectedFolderPath);
            if (!success) {}
        }
        onRejected: {}
    }
    FolderDialog {
        id: taskPathDialog
        title: "请选择要操作的任务文件夹"
        onAccepted: {
            var selectedFolderPath = taskPathDialog.selectedFolder.toString();
            if (Qt.platform.os === "windows") {
                selectedFolderPath = selectedFolderPath.replace(/^file:\/\/+/, "");
            }
            var parts = selectedFolderPath.split('/');
            var folderName = "";
            for (var i = parts.length - 1; i >= 0; i--) {
                if (parts[i] !== "") {
                    folderName = parts[i];
                    break;
                }
            }
            selectedFolderPath = "";
            for (i = 0; i < parts.length - 1; i++) {
                if (i === parts.length - 2) {
                    selectedFolderPath += parts[i];
                } else {
                    selectedFolderPath += parts[i] + "/";
                }
            }
            backend.open_existing_task(folderName, selectedFolderPath);
        }
    }

    function loadDynamicBaseDialog() {
        if (dynamicBaseDialog) {
            dynamicBaseDialog.close();
            dynamicBaseDialog.destroy();
        }

        let component = Qt.createComponent("qrc:/UI/menu/BaseDialog.qml");
        if (component.status === Component.Ready) {
            dynamicBaseDialog = component.createObject(headerOperateItem.parent, {
                isShowMask: true
            });

            if (dynamicBaseDialog) {
                dynamicBaseDialog.closeCurDialog.connect(onBaseDialogClosed);
                dynamicBaseDialog.save.connect(onBaseDialogSave);
                dynamicBaseDialog.open();
                dynamicBaseDialog.createPythonEnvironment();
            }
        } else if (component.status === Component.Error) {
            console.error("创建BaseDialog失败:", component.errorString());
        }
    }

    function onBaseDialogClosed() {
        if (dynamicBaseDialog) {
            dynamicBaseDialog.destroy();
            dynamicBaseDialog = null;
        }
    }

    function onBaseDialogSave(taskName, dir) {
        onBaseDialogClosed();
    }

    // 任务不存在确认对话框
    TaskNotExistDialog {
        id: taskNotExistDialog
        midOperateRef: headerOperateItem.midOperte
        onRecreateTask: {
            // 触发创建任务
            if (headerOperateItem.midOperte) {
                headerOperateItem.midOperte.openCreateTaskDialog();
            }
        }
    }

    Connections {
        target: backend
        function onTask_changed() {
            // 当任务发生变化时更新最近任务列表
            // 但是延迟一下，确保当前操作完成
            Qt.callLater(function () {
                if (!fileMenu.visible) {
                    updateRecentTasks();
                }
            });
        }
    }

    Component.onCompleted: {
        // 初始化菜单模型
        updateRecentTasks();
    }
}
