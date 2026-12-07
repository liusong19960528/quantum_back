/*
文件浏览器组件 - VSCode 风格
支持文件夹层级显示、展开折叠功能
*/
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../common"

Item {
    id: fileCanvas

    // 对外属性
    property string currentTaskPath: ""
    property bool showHiddenFiles: false

    // 信号
    signal fileClicked(string filePath, string fileName)
    signal folderClicked(string folderPath, string folderName)
    signal fileDoubleClicked(string filePath, string fileName)

    // 文件树数据模型
    ListModel {
        id: fileTreeModel
    }

    // 根据文件类型获取图标
    function getFileIcon(fileType, isDirectory, expanded) {
        if (isDirectory) {
            // 文件夹图标根据展开状态变化
            return expanded ? "qrc:/image/openFile.png" : "qrc:/image/icon-folder@2x.png";
        }

        switch (fileType) {
        case "Python":
            return "qrc:/image/icon-python@2x.png";
        case "JSON":
            return "qrc:/image/icon-json@2x.png";
        case "PyTorch Model":
            return "qrc:/image/icon-unknown@2x.png";
        case "NumPy Archive":
        case "NumPy Array":
            return "qrc:/image/icon-unknown@2x.png";
        case "Text":
            return "qrc:/image/icon-text@2x.png";
        case "Markdown":
            return "qrc:/image/icon-Markdown@2x.png";
        case "YAML":
            return "qrc:/image/icon-unknown@2x.png";
        case "Image":
        case "PNG":
        case "JPG":
        case "JPEG":
            return "qrc:/image/icon-picture@2x.png";
        case "PDF":
            return "qrc:/image/icon-pdf@2x.png";
        case "CSV":
            return "qrc:/image/icon-text@2x.png";
        case "Log":
            return "qrc:/image/icon-text@2x.png";
        default:
            return "qrc:/image/icon-unknown@2x.png";
        }
    }

    // 存储完整的树结构
    property var fullTreeData: ({})
    property var expandedFolders: new Set()

    // 构建文件树结构
    function buildFileTree(files) {
        fileTreeModel.clear();
        fullTreeData = {};

        // 创建所有必要的父目录
        var allPaths = new Set();

        // 首先收集所有路径，包括中间目录
        for (var i = 0; i < files.length; i++) {
            var file = files[i];
            // 统一使用正斜杠作为路径分隔符
            var normalizedFileName = file.fileName.replace(/\\/g, '/');
            var pathParts = normalizedFileName.split('/');

            // 添加当前文件/目录
            allPaths.add(normalizedFileName);

            // 添加所有父目录路径
            for (var j = 1; j < pathParts.length; j++) {
                var parentPath = pathParts.slice(0, j).join('/');
                allPaths.add(parentPath);
            }
        }

        // 按路径深度排序
        var sortedPaths = Array.from(allPaths).sort(function (a, b) {
            var depthA = a.split('/').length;
            var depthB = b.split('/').length;
            if (depthA !== depthB) {
                return depthA - depthB;
            }
            return a.localeCompare(b);
        });

        // 构建树结构
        for (var k = 0; k < sortedPaths.length; k++) {
            var currentPath = sortedPaths[k];
            // 兼容Windows和Unix路径分隔符
            var normalizedPath = currentPath.replace(/\\/g, '/');
            var pathParts = normalizedPath.split('/');
            var level = pathParts.length - 1;
            var displayName = pathParts[pathParts.length - 1];


            // 获取父目录路径
            var parentPath = "";
            if (level > 0) {
                parentPath = pathParts.slice(0, -1).join('/');
            }

            // 查找对应的文件信息
            var fileInfo = null;
            for (var m = 0; m < files.length; m++) {
                var normalizedFileNameForMatch = files[m].fileName.replace(/\\/g, '/');
                if (normalizedFileNameForMatch === currentPath) {
                    fileInfo = files[m];
                    break;
                }
            }

            // 如果找不到文件信息，说明这是一个中间目录
            var isDirectory = fileInfo ? fileInfo.isDirectory : true;
            var fileType = fileInfo ? fileInfo.fileType : "Directory";
            var fullPath = fileInfo ? fileInfo.fullPath : currentPath;
            var fileSize = fileInfo ? fileInfo.fileSize : "";
            var lastModified = fileInfo ? fileInfo.lastModified : "";

            fullTreeData[currentPath] = {
                name: displayName,
                fullPath: fullPath,
                relativePath: currentPath,
                parentPath: parentPath,
                isDirectory: isDirectory,
                fileType: fileType,
                fileSize: fileSize,
                lastModified: lastModified,
                level: level,
                expanded: isDirectory ? expandedFolders.has(currentPath) : false,
                children: []
            };
        }

        // 建立父子关系
        for (var path in fullTreeData) {
            var item = fullTreeData[path];
            if (item.parentPath && fullTreeData[item.parentPath]) {
                fullTreeData[item.parentPath].children.push(path);
            }
        }

        // 对每个目录的子项进行排序（按名称排序，不再强制文件夹优先）
        for (var dirPath in fullTreeData) {
            var dir = fullTreeData[dirPath];
            if (dir.isDirectory && dir.children.length > 0) {
                dir.children.sort(function (a, b) {
                    var itemA = fullTreeData[a];
                    var itemB = fullTreeData[b];
                    // 按名称排序
                    return itemA.name.localeCompare(itemB.name);
                });
            }
        }

        // 构建显示列表
        buildDisplayList();
    }

    // 构建用于显示的扁平列表
    function buildDisplayList() {
        fileTreeModel.clear();

        // 获取根级项目
        var rootItems = [];
        for (var path in fullTreeData) {
            var item = fullTreeData[path];
            if (!item.parentPath) {
                rootItems.push(path);
            }
        }

        // 对根级项目排序
        rootItems.sort(function (a, b) {
            var itemA = fullTreeData[a];
            var itemB = fullTreeData[b];

            // 文件夹优先
            if (itemA.isDirectory && !itemB.isDirectory)
                return -1;
            if (!itemA.isDirectory && itemB.isDirectory)
                return 1;

            // 同类型按名称排序
            return itemA.name.localeCompare(itemB.name);
        });

        // 递归添加项目到显示列表
        for (var i = 0; i < rootItems.length; i++) {
            addItemToDisplayList(rootItems[i], 0);
        }
    }

    // 递归添加项目到显示列表
    function addItemToDisplayList(itemPath, level) {
        var item = fullTreeData[itemPath];
        if (!item)
            return;

        // 添加当前项目
        fileTreeModel.append({
            name: item.name,
            fullPath: item.fullPath,
            relativePath: item.relativePath,
            isDirectory: item.isDirectory,
            fileType: item.fileType,
            fileSize: item.fileSize,
            lastModified: item.lastModified,
            level: level,
            expanded: item.expanded,
            hasChildren: item.children.length > 0,
            itemPath: itemPath
        });

        // 如果是展开的目录，添加子项
        if (item.isDirectory && item.expanded && item.children.length > 0) {
            for (var i = 0; i < item.children.length; i++) {
                addItemToDisplayList(item.children[i], level + 1);
            }
        } else if (item.isDirectory && item.children.length > 0) {
        }
    }

    // 切换目录展开/折叠状态
    function toggleDirectory(index) {
        var displayItem = fileTreeModel.get(index);
        if (!displayItem.isDirectory)
            return;

        var itemPath = displayItem.itemPath;
        var treeItem = fullTreeData[itemPath];
        if (!treeItem)
            return;

        // 更新展开状态
        treeItem.expanded = !treeItem.expanded;

        // 更新展开文件夹集合
        if (treeItem.expanded) {
            expandedFolders.add(itemPath);
        } else {
            expandedFolders.delete(itemPath);
        }

        // 重新构建显示列表
        buildDisplayList();
    }

    // 刷新文件树显示
    function refreshFileTree() {
        if (typeof backend !== 'undefined') {
            try {
                var files = backend.get_current_task_files();
                buildFileTree(files);
            } catch (error) {
                console.error("刷新文件树失败:", error);
                fileTreeModel.clear();
            }
        }
    }

    // 清空文件树显示
    function clearFileTree() {
        try {
            fileTreeModel.clear();
            fullTreeData = {};
            expandedFolders = new Set();
        } catch (e) {
            console.error("清空文件树失败:", e);
        }
    }

    // 主界面布局
    Column {
        anchors.fill: parent
        spacing: 0

        // 标题栏
        Rectangle {
            width: parent.width
            height: 32
            color: Qt.rgba(1, 1, 1, 0.05)
            border.color: Qt.rgba(1, 1, 1, 0.1)

            Row {
                anchors.left: parent.left
                anchors.leftMargin: 12
                anchors.verticalCenter: parent.verticalCenter
                spacing: 8

                Image {
                    width: 16
                    height: 16
                    source: "qrc:/image/icon-folder-white@2x.png"
                    anchors.verticalCenter: parent.verticalCenter
                }

                Text {
                    id: fileExplorerTitle
                    text: LanguageManager.fileSystemExplorer
                    color: "#FFF"
                    font {
                        family: "微软雅黑"
                        pixelSize: 12
                        weight: Font.Medium
                    }
                    anchors.verticalCenter: parent.verticalCenter
                }
            }

            // 刷新按钮
            Rectangle {
                width: 24
                height: 24
                anchors.right: parent.right
                anchors.rightMargin: 8
                anchors.verticalCenter: parent.verticalCenter
                radius: 4
                color: refreshMouse.containsMouse ? Qt.rgba(1, 1, 1, 0.1) : "transparent"

                Image {
                    width: 14
                    height: 14
                    anchors.centerIn: parent
                    source: "qrc:/image/icon-refresh@2x.png"
                }

                MouseArea {
                    id: refreshMouse
                    anchors.fill: parent
                    hoverEnabled: true
                    onClicked: refreshFileTree()
                }
            }
        }

        // 文件列表
        Rectangle {
            width: parent.width
            height: parent.height - 32
            color: "transparent"

            Flickable {
                id: fileTreeView
                anchors.fill: parent
                contentHeight: fileTreeColumn.implicitHeight
                boundsBehavior: Flickable.StopAtBounds
                clip: true

                Column {
                    id: fileTreeColumn
                    width: fileTreeView.width

                    Repeater {
                        model: fileTreeModel
                        delegate: Rectangle {
                            id: fileItem
                            width: fileTreeColumn.width
                            height: visible ? 28 : 0
                            color: fileItemMouse.containsMouse ? Qt.rgba(1, 1, 1, 0.08) : "transparent"

                            Row {
                                anchors.left: parent.left
                                anchors.leftMargin: 8 + (level * 16) + (isDirectory ? 0 : 8) // 文件比文件夹多缩进8px
                                anchors.verticalCenter: parent.verticalCenter
                                anchors.right: parent.right
                                anchors.rightMargin: 8
                                spacing: 2 // 减小间距

                                // 展开/折叠箭头区域（仅文件夹显示）
                                Rectangle {
                                    id: expandArrow
                                    width: isDirectory ? 14 : 0
                                    height: 16
                                    color: "transparent"
                                    visible: isDirectory
                                    z: 1

                                    Image {
                                        width: 10
                                        height: 10
                                        anchors.centerIn: parent
                                        source: "qrc:/image/rpush.png"
                                        rotation: expanded ? 90 : 0
                                        visible: isDirectory

                                        Behavior on rotation {
                                            NumberAnimation {
                                                duration: 150
                                            }
                                        }
                                    }

                                    MouseArea {
                                        anchors.fill: parent
                                        onPressed: function (mouse) {
                                            mouse.accepted = true;
                                        }
                                        onClicked: {
                                            if (isDirectory) {
                                                toggleDirectory(index);
                                            }
                                        }
                                    }
                                }

                                // 文件/文件夹图标
                                Image {
                                    id: itemIcon
                                    width: 16
                                    height: 16
                                    source: getFileIcon(fileType, isDirectory, expanded)
                                }

                                // 文件/文件夹名称
                                Text {
                                    text: name
                                    color: "#FFF"
                                    font {
                                        family: "微软雅黑"
                                        pixelSize: 12
                                    }
                                    elide: Text.ElideRight
                                    width: Math.max(100, parent.width - 60) // 动态宽度，为文件大小留空间
                                }
                            }

                            // 文件大小（仅文件显示）
                            Text {
                                text: fileSize
                                color: Qt.rgba(1, 1, 1, 0.6)
                                font {
                                    family: "微软雅黑"
                                    pixelSize: 10
                                }
                                anchors.right: parent.right
                                anchors.rightMargin: 8
                                anchors.verticalCenter: parent.verticalCenter
                                visible: !isDirectory && fileSize !== ""
                            }

                            MouseArea {
                                id: fileItemMouse
                                anchors.fill: parent
                                hoverEnabled: true
                                acceptedButtons: Qt.LeftButton | Qt.RightButton

                                onClicked: function (mouse) {
                                    if (mouse.button === Qt.LeftButton) {
                                        if (isDirectory) {
                                            toggleDirectory(index);
                                            if (typeof fullPath !== 'undefined' && fullPath) {
                                                folderClicked(fullPath, name);
                                            } else if (typeof relativePath !== 'undefined' && relativePath) {
                                                folderClicked(relativePath, name);
                                            }
                                        } else {
                                            fileClicked(fullPath, name);
                                        }
                                    }
                                }

                                onDoubleClicked: {
                                    if (!isDirectory) {
                                        // 双击打开文件
                                        fileDoubleClicked(fullPath, name);
                                    }
                                }
                            }
                        }
                    }
                }

                // 滚动条
                VerticalScrollBar {
                    anchors.right: parent.right
                    anchors.rightMargin: 2
                    anchors.top: parent.top
                    height: parent.height
                    scrollView: fileTreeView
                    autoHide: true
                }
            }
        }
    }

    // 监听语言变化
    Connections {
        target: LanguageManager
        function onLanguageChanged() {
            fileExplorerTitle.text = LanguageManager.fileSystemExplorer;
        }
    }

    // 组件初始化
    Component.onCompleted: {
        refreshFileTree();
    }

    // 当任务路径改变时刷新
    onCurrentTaskPathChanged: {
        refreshFileTree();
    }
}
