/*
右侧代码区
*/
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../common"
import "../menu"

Item {
    id: rightCodePanel

    // 当前显示的代码内容
    property string currentCode: ""
    // 当前文件名
    property string currentFileName: ""
    // 当前显示的计算结果图片列表
    property var resultImageList: []
    // 结果图片强制刷新token（变更即强制重载图片）
    property int imageRefreshToken: 0
    // 当前选中的tab索引
    property int currentTabIndex: 0
    // 当前文件夹类型
    property string currentSubfolder: "qdeeponet"
    // 可用的Python文件列表
    property var availableFiles: []
    // 是否显示文件选择器（只有生成代码后才显示）
    property bool showFileSelector: false
    // 当前展开的tab ID（只能有一个展开）
    property string expandedTabId: "code"
    // 代码运行状态
    property bool isCodeRunning: false
    // 打开结果图的重试计数
    property int _openImageRetryCount: 0
    // 防止文本绑定循环的标志
    property bool _updatingTextFromCode: false
    // 当前是否为模板模式（用于控制result tab的显示）
    property bool isTemplateMode: true

    // 搜索功能相关属性
    property bool searchPanelVisible: false
    property string searchText: ""
    property var searchResults: []
    property int currentSearchResultIndex: -1

    // 信号：tab展开状态改变
    signal tabToggled(string tabId, bool expanded)

    //

    // Tab配置数据模型 - 支持多个tab
    property var _allTabsData: [
        {
            id: "code",
            title: LanguageManager.codeArea,
            icon: "qrc:/image/icon-daima@2x.png",
            statusText: "",
            copyTooltip: LanguageManager.copyCode,
            expanded: true  // 默认展开
        },
        {
            id: "result",
            title: LanguageManager.resultArea,
            icon: "qrc:/image/icon-jieguo@2x.png",
            statusText: "",
            copyTooltip: LanguageManager.copyResult,
            expanded: false  // 默认收起
        }
    ]

    // 当前显示的tabs（根据模式动态更新）
    property var tabsData: _allTabsData

    // 监听tabsData变化
    onTabsDataChanged: {
    }

    // 监听模板模式变化
    onIsTemplateModeChanged: {
        // 更新tabsData：自定义模式只显示代码区，模板模式显示所有
        // 使用 slice() 创建新数组，确保触发属性变更通知
        if (isTemplateMode) {
            tabsData = _allTabsData.slice();
        } else {
            tabsData = [_allTabsData[0]];
        }

        // 如果切换到自定义模式，并且当前展开的是result tab，则自动切换到code tab
        if (!isTemplateMode && expandedTabId === "result") {
            expandedTabId = "code";
        }
    }

    // 监听语言变化，更新tabsData
    Connections {
        target: LanguageManager
        function onLanguageChanged() {
            updateTabsDataLanguage();
        }
    }

    // 搜索代码
    function searchInCode() {
        if (!searchText) {
            searchResults = [];
            currentSearchResultIndex = -1;
            textArea.deselect();
            return;
        }

        var results = [];
        var text = textArea.text.toLowerCase();
        var search = searchText.toLowerCase();
        var index = text.indexOf(search);
        while (index !== -1) {
            results.push({
                start: index,
                end: index + search.length
            });
            index = text.indexOf(search, index + 1);
        }
        searchResults = results;
        currentSearchResultIndex = searchResults.length > 0 ? 0 : -1;
        highlightCurrentSearchResult();
    }

    // 更新tabsData语言的函数
    function updateTabsDataLanguage() {
        _allTabsData = [
            {
                id: "code",
                title: LanguageManager.codeArea,
                icon: "qrc:/image/icon-daima@2x.png",
                statusText: _allTabsData[0].statusText,
                copyTooltip: LanguageManager.copyCode,
                expanded: _allTabsData[0].expanded
            },
            {
                id: "result",
                title: LanguageManager.resultArea,
                icon: "qrc:/image/icon-jieguo@2x.png",
                statusText: _allTabsData[1].statusText,
                copyTooltip: LanguageManager.copyResult,
                expanded: _allTabsData[1].expanded
            }
        ];
        // 更新tabsData显示（根据当前模式）
        // 使用 slice() 创建新数组，确保触发属性变更通知
        if (isTemplateMode) {
            tabsData = _allTabsData.slice();
        } else {
            tabsData = [_allTabsData[0]];
        }
    }

    // 获取当前tab配置
    readonly property var currentTab: tabsData[currentTabIndex] || tabsData[0]

    // 公开方法：设置代码内容
    function setCode(code, fileName) {
        currentCode = code || "";
        // 确保只存储文件名，不存储完整路径
        if (fileName) {
            var extractedName = (fileName || "").split(/[\\/]/).pop();
            currentFileName = extractedName || fileName;
        } else {
            currentFileName = "";
        }
    }

    // 公开方法：从文件路径加载文件内容
    function loadFileFromPath(filePath, fileName) {
        if (typeof backend !== 'undefined' && filePath) {
            try {
                var content = backend.read_file_content(filePath);
                setCode(content, fileName || (filePath || "").split(/[\\/]/).pop());

                if (expandedTabId !== "code") {
                    expandedTabId = "code";
                    tabToggled("code", true);
                }
            } catch (error) {
                console.error("加载文件失败:", error);
                setCode("// 文件加载失败: " + error, fileName || "error.txt");
            }
        }
    }

    // 运行完成后自动打开最新结果图片的定时器（处理保存与扫描的时序差）
    Timer {
        id: openImageTimer
        interval: 400
        repeat: false
        onTriggered: {
            if (resultImageList.length > 0 && typeof backend !== 'undefined' && backend.open_file_with_default_app) {
                try {
                    backend.open_file_with_default_app(resultImageList[0]);
                } catch (e) {
                }
            } else if (_openImageRetryCount > 0) {
                _openImageRetryCount = _openImageRetryCount - 1;
                start();
            }
        }
    }

    // 公开方法：刷新结果图片列表
    function refreshResultImages() {
        if (typeof backend !== 'undefined') {
            var currentTaskName = backend.get_current_task_name();
            if (currentTaskName) {
                var images = backend.get_result_images(currentTaskName);
                resultImageList = images || [];
                // 递增token以强制QML Image重新加载（避免文件被系统/驱动缓存）
                imageRefreshToken = imageRefreshToken + 1;
            } else {
                resultImageList = [];
                imageRefreshToken = imageRefreshToken + 1;
            }
        }
    }

    // 公开方法：清空代码
    function clearCode() {
        currentCode = "";
        currentFileName = "";
        showFileSelector = false;  // 清空时隐藏文件选择器
        resultImageList = [];  // 清空结果图片列表
    }

    // 刷新文件列表
    function refreshFileList() {
        if (typeof backend !== 'undefined') {
            var files = backend.get_python_files_in_subfolder(currentSubfolder);
            availableFiles = files || [];
        }
    }

    // 加载选中的文件
    function loadSelectedFile(fileInfo) {
        if (typeof backend !== 'undefined' && fileInfo && fileInfo.path) {
            var content = backend.read_file_content(fileInfo.path);
            setCode(content, fileInfo.name);
        }
    }

    // 切换子文件夹
    function switchSubfolder(subfolder) {
        currentSubfolder = subfolder;
        refreshFileList();
    }

    // 根据类型设置子文件夹（qDeepOnet -> qdeeponet，自定义 -> custom）
    function setSubfolderByType(typeStr) {
        if (typeStr === "qDeepOnet") {
            switchSubfolder("qdeeponet");
        } else if (typeStr === "custom") {
            switchSubfolder("custom");
        }
    }

    // 运行当前文件
    function runCurrentFile() {
        if (typeof backend !== 'undefined' && currentFileName) {
            // 设置运行状态
            isCodeRunning = true;

            // 获取当前任务的工作路径
            var currentTaskName = backend.get_current_task_name();
            if (currentTaskName) {
                // 调用后端运行代码（后端会自动清空控制台并在线程中执行）
                backend.run_code_with_file_name(currentTaskName, currentFileName);
            } else {
                console.error("没有选中的任务");
                isCodeRunning = false;  // 出错时重置状态
            }
        } else {
            console.error("没有可运行的文件或后端不可用");
        }
    }

    // 停止当前运行的代码
    function stopCurrentRun() {
        if (typeof backend !== 'undefined') {
            backend.stop_current_run();
            // 状态会在后端信号中重置
        }
    }

    // 公开方法：切换tab
    function switchTab(index) {
        if (index >= 0 && index < tabsData.length) {
            currentTabIndex = index;
        }
    }

    // 公开方法：根据tab ID切换
    function switchTabById(tabId) {
        for (var i = 0; i < tabsData.length; i++) {
            if (tabsData[i].id === tabId) {
                switchTab(i);
                break;
            }
        }
    }

    // 获取当前tab对应的内容
    function getCurrentContent() {
        switch (expandedTabId) {
        case "code":
            return currentCode || LanguageManager.noCodeGenerated;
        case "result":
            // 结果区显示图片，不需要文本内容
            return "";
        default:
            return "// 未知内容类型";
        }
    }

    // 获取当前tab对应的内容用于复制
    function getCurrentContentForCopy() {
        switch (expandedTabId) {
        case "code":
            return currentCode;
        case "result":
            return resultImageList.length > 0 ? resultImageList.join("\n") : "";  // 返回图片路径列表
        default:
            return "";
        }
    }

    // 跳转到下一个搜索结果
    function goToNextSearchResult() {
        if (searchResults.length > 0) {
            currentSearchResultIndex = (currentSearchResultIndex + 1) % searchResults.length;
            highlightCurrentSearchResult();
        }
    }

    // 跳转到上一个搜索结果
    function goToPreviousSearchResult() {
        if (searchResults.length > 0) {
            currentSearchResultIndex = (currentSearchResultIndex - 1 + searchResults.length) % searchResults.length;
            highlightCurrentSearchResult();
        }
    }

    // 高亮当前搜索结果
    function highlightCurrentSearchResult() {
        if (currentSearchResultIndex !== -1 && searchResults.length > 0) {
            var result = searchResults[currentSearchResultIndex];

            // 选中当前匹配并确保焦点
            textArea.forceActiveFocus();
            textArea.select(result.start, result.end);
            textArea.cursorPosition = result.end;

            // 计算矩形并滚动到可视区域
            var startRect = textArea.positionToRectangle(result.start);
            var endRect = textArea.positionToRectangle(result.end);
            var rectWidth = Math.max(1, endRect.x - startRect.x);
            var rect = {
                x: startRect.x,
                y: startRect.y,
                width: rectWidth,
                height: startRect.height
            };

            var targetX = rect.x + textArea.x;
            var targetY = rect.y + textArea.y;

            var vx = codeEditor.contentX;
            var vy = codeEditor.contentY;
            var vw = codeEditor.width;
            var vh = codeEditor.height;

            if (targetX < vx) {
                codeEditor.contentX = Math.max(0, targetX - 12);
            } else if (targetX + rect.width > vx + vw) {
                codeEditor.contentX = Math.min(codeEditor.contentWidth - vw, targetX + rect.width - vw + 12);
            }

            if (targetY < vy) {
                codeEditor.contentY = Math.max(0, targetY - 8);
            } else if (targetY + rect.height > vy + vh) {
                codeEditor.contentY = Math.min(codeEditor.contentHeight - vh, targetY + rect.height - vh + 8);
            }
        } else {
            // 无结果时取消选区
            textArea.deselect();
        }
    }

    Row {
        anchors.fill: parent
        spacing: 0

        // 主内容区域
        Rectangle {
            id: mainContent
            width: expandedTabId !== "" ? (parent.width - 35) : 0  // 根据展开状态调整宽度
            height: parent.height
            color: Qt.rgba(9 / 255, 12 / 255, 20 / 255, 0.7)
            visible: expandedTabId !== ""

            Behavior on width {
                NumberAnimation {
                    duration: 300
                    easing.type: Easing.OutCubic
                }
            }

            // 头部区域
            Rectangle {
                id: header
                width: parent.width
                height: 56
                color: Qt.rgba(1, 1, 1, 0.05)

                RowLayout {
                    anchors.fill: parent
                    spacing: 0

                    // 左侧标题
                    Label {
                        text: {
                            var tab = tabsData.find(function (item) {
                                return item.id === expandedTabId;
                            });
                            return tab ? tab.title : "未知区域";
                        }
                        color: "white"
                        font {
                            family: LanguageManager.fontFamily
                            pixelSize: 16
                        }
                        Layout.leftMargin: 16
                        elide: Text.ElideRight
                        Layout.maximumWidth: 120
                    }

                    Item {
                        Layout.fillHeight: true
                        Layout.preferredWidth: 8
                        visible: expandedTabId === "code"  // 只在代码区显示
                    }

                    // 读写状态标签（改为"可编辑"）
                    Label {
                        text: LanguageManager.editable
                        color: "#1890FF"
                        Layout.preferredWidth: 48
                        Layout.preferredHeight: 20
                        font {
                            family: LanguageManager.fontFamily
                            pixelSize: 12
                        }
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                        visible: expandedTabId === "code"
                        background: Rectangle {
                            color: Qt.rgba(24 / 255, 144 / 255, 255 / 255, 0.25)
                            radius: 2
                        }
                    }

                    Item {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                    }

                    // 当前文件名显示（仅在代码tab且有文件时显示）
                    Rectangle {
                        Layout.preferredWidth: Math.min(Math.max(100, fileNameDisplayText.implicitWidth + 24), parent.width * 0.4)
                        Layout.maximumWidth: 280  // 设置最大宽度，可以显示常规长度文件名，避免挤占按钮空间
                        Layout.preferredHeight: 32
                        color: "transparent"
                        visible: expandedTabId === "code" && currentFileName

                        Text {
                            id: fileNameDisplayText
                            text: currentFileName || ""
                            color: "#FFFFFF"
                            font {
                                family: LanguageManager.fontFamily
                                pixelSize: 14
                                weight: Font.Normal
                            }
                            anchors.left: parent.left
                            anchors.leftMargin: 12
                            anchors.right: parent.right
                            anchors.rightMargin: 12
                            anchors.verticalCenter: parent.verticalCenter
                            elide: Text.ElideMiddle  // 使用中间省略，保留文件扩展名
                            maximumLineCount: 1
                            wrapMode: Text.NoWrap
                        }
                    }

                    // 文件名/状态显示（结果tab用）
                    Rectangle {
                        Layout.preferredWidth: 120
                        Layout.preferredHeight: 32
                        color: "transparent"
                        visible: expandedTabId === "result"
                    }

                    Item {
                        Layout.preferredWidth: 8
                        Layout.fillHeight: true
                    }

                    Rectangle {
                        Layout.preferredHeight: 16
                        Layout.preferredWidth: 1
                        color: "white"
                        opacity: 0.3
                        visible: expandedTabId === "code"  // 只在代码区显示分隔线
                    }

                    Item {
                        Layout.preferredWidth: 16
                        Layout.fillHeight: true
                        visible: expandedTabId === "code"  // 只在代码区显示
                    }

                    Rectangle {
                        id: copyButton
                        Layout.preferredWidth: 32
                        Layout.minimumWidth: 32
                        Layout.preferredHeight: 32
                        color: "transparent"
                        radius: 4
                        visible: expandedTabId === "code"  // 只在代码区显示

                        Rectangle {
                            id: centerSquare
                            width: 16
                            height: 16
                            anchors.centerIn: parent
                            color: copyMouseArea.containsMouse ? Qt.rgba(1, 1, 1, 0.1) : "transparent"
                            radius: 2

                            Image {
                                source: "qrc:/image/copy.png"
                                anchors.centerIn: parent
                                width: 16
                                height: 16
                            }
                        }

                        MouseArea {
                            id: copyMouseArea
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor

                            ToolTip.visible: containsMouse
                            ToolTip.text: currentTab.copyTooltip

                            onClicked: {
                                // 复制内容到剪贴板
                                var textToCopy = getCurrentContentForCopy();
                                if (textToCopy && textToCopy.length > 0) {
                                    // 通过后端复制到系统剪贴板
                                    if (typeof backend !== 'undefined' && backend.copy_to_clipboard) {
                                        backend.copy_to_clipboard(textToCopy);
                                    } else {
                                    }
                                } else {
                                }
                            }
                        }
                    }

                    Item {
                        Layout.preferredWidth: 8
                        Layout.fillHeight: true
                        visible: expandedTabId === "code"  // 只在代码区显示
                    }

                    // 运行按钮（仅在代码tab显示）
                    Rectangle {
                        id: runButton
                        Layout.preferredWidth: 32
                        Layout.minimumWidth: 32
                        Layout.preferredHeight: 32
                        color: "transparent"
                        radius: 4
                        visible: expandedTabId === "code" && currentFileName

                        Rectangle {
                            id: runCenterSquare
                            width: 16
                            height: 16
                            anchors.centerIn: parent
                            color: runMouseArea.containsMouse ? Qt.rgba(1, 1, 1, 0.1) : "transparent"
                            radius: 2

                            Image {
                                source: isCodeRunning ? "qrc:/image/icon-stop@2x.png" : "qrc:/image/icon-run@2x.png"
                                anchors.centerIn: parent
                                width: 16
                                height: 16
                            }
                        }

                        MouseArea {
                            id: runMouseArea
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor

                            ToolTip.visible: containsMouse
                            ToolTip.text: isCodeRunning ? "停止运行" : "运行代码"

                            onClicked: {
                                if (isCodeRunning) {
                                    // 停止当前运行
                                    stopCurrentRun();
                                } else {
                                    // 运行当前选中的文件
                                    runCurrentFile();
                                }
                            }
                        }
                    }
                }
            }

            // 主体内容区
            Rectangle {
                id: content
                width: parent.width
                height: parent.height - header.height
                anchors.top: header.bottom
                color: "transparent"

                // 根据当前展开的tab显示不同内容
                StackLayout {
                    anchors.fill: parent
                    currentIndex: expandedTabId === "result" ? 1 : 0

                    // 代码区内容
                    Item {
                        // 添加拖动选择时自动滚动的定时器
                        Timer {
                            id: autoScrollTimer
                            interval: 50
                            repeat: true
                            property int scrollDirection: 0  // -1: 左, 1: 右, 0: 不滚动
                            property int scrollSpeed: 20
                            onTriggered: {
                                if (scrollDirection !== 0) {
                                    var newContentX = codeEditor.contentX + (scrollDirection * scrollSpeed);
                                    // 限制在有效范围内
                                    newContentX = Math.max(0, Math.min(newContentX, codeEditor.contentWidth - codeEditor.width));
                                    codeEditor.contentX = newContentX;
                                }
                            }
                        }

                        // 搜索面板
                        Rectangle {
                            id: searchPanel
                            width: Math.min(parent.width, searchPanelContent.implicitWidth + 20) // 自适应内容宽度
                            height: 40
                            color: "#333"
                            visible: searchPanelVisible
                            anchors.top: parent.top
                            anchors.left: parent.left
                            anchors.leftMargin: 10
                            radius: 4
                            z: 1 // 确保搜索面板在最上层

                            Row {
                                id: searchPanelContent
                                anchors.fill: parent
                                anchors.leftMargin: 10
                                anchors.rightMargin: 10
                                spacing: 8
                                height: parent.height

                                TextField {
                                    id: searchField
                                    width: 160 // 缩短输入框长度，避免过长
                                    height: 30
                                    color: "white"
                                    background: Rectangle {
                                        color: "#555"
                                        radius: 3
                                    }
                                    placeholderText: "搜索"
                                    onTextChanged: {
                                        searchText = text;
                                        if (text === "") {
                                            searchResults = [];
                                            currentSearchResultIndex = -1;
                                            textArea.deselect();
                                        }
                                    }
                                    Keys.onEnterPressed: searchInCode()
                                    Keys.onReturnPressed: searchInCode()
                                    Keys.onPressed: event => {
                                        if (event.key === Qt.Key_Escape) {
                                            searchPanelVisible = false;
                                            event.accepted = true;
                                        }
                                    }
                                }

                                Text {
                                    text: searchResults.length > 0 ? (currentSearchResultIndex + 1) + "/" + searchResults.length : (searchText ? "0/0" : "")
                                    color: "white"
                                    verticalAlignment: Text.AlignVCenter
                                }

                                Text {
                                    text: "\u25B2" // Up arrow
                                    color: "white"
                                    font.pixelSize: 16
                                    MouseArea {
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        cursorShape: Qt.PointingHandCursor
                                        onClicked: goToPreviousSearchResult()
                                    }
                                }

                                Text {
                                    text: "\u25BC" // Down arrow
                                    color: "white"
                                    font.pixelSize: 16
                                    MouseArea {
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        cursorShape: Qt.PointingHandCursor
                                        onClicked: goToNextSearchResult()
                                    }
                                }

                                // 关闭叉号，作为 Row 的最后一个元素，防止与箭头重叠
                                Text {
                                    text: "\u00D7" // Close X
                                    color: "white"
                                    font.pixelSize: 18
                                    MouseArea {
                                        anchors.fill: parent
                                        cursorShape: Qt.PointingHandCursor
                                        onClicked: {
                                            searchPanelVisible = false;
                                            searchResults = [];
                                            searchText = "";
                                            textArea.deselect();
                                        }
                                    }
                                }
                            }
                        }

                        Row {
                            id: codeRow
                            width: parent.width
                            y: searchPanel.visible ? searchPanel.height : 0
                            height: parent.height - 8 - (searchPanel.visible ? searchPanel.height : 0)
                            spacing: 0

                            // 行号区
                            Rectangle {
                                id: lineNumbers
                                width: 32
                                height: parent.height
                                color: Qt.rgba(1, 1, 1, 0.05)
                                clip: true

                                Column {
                                    width: parent.width
                                    y: 16 - codeEditor.contentY
                                    leftPadding: 4
                                    rightPadding: 4
                                    spacing: 0

                                    Repeater {
                                        // 根据实际内容高度计算行号数量，确保行号不会有上限
                                        model: Math.max(1, Math.ceil((codeEditor.contentHeight - 32) / 24))

                                        Label {
                                            text: index + 1
                                            width: lineNumbers.width - 8
                                            height: 24  // 与代码行高一致
                                            color: Qt.rgba(1, 1, 1, 0.7)
                                            font {
                                                family: LanguageManager.fontFamily
                                                pixelSize: 14
                                            }
                                            horizontalAlignment: Text.AlignRight
                                            verticalAlignment: Text.AlignTop
                                        }
                                    }
                                }
                            }

                            // 可编辑代码文本区（QML TextArea + QSyntaxHighlighter）
                            Flickable {
                                id: codeEditor
                                width: parent.width - lineNumbers.width
                                height: parent.height
                                contentWidth: Math.max(width, textArea.contentWidth + 24)
                                contentHeight: Math.max(height, textArea.contentHeight + 32)
                                clip: true
                                boundsBehavior: Flickable.StopAtBounds
                                flickableDirection: Flickable.HorizontalAndVerticalFlick

                                // 检测鼠标悬停以显示水平滚动条
                                MouseArea {
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    acceptedButtons: Qt.NoButton
                                    propagateComposedEvents: true
                                    onEntered: {
                                        if (horizontalScrollBar) {
                                            horizontalScrollBar.hoverOnScrollArea = true;
                                        }
                                    }
                                    onExited: {
                                        if (horizontalScrollBar) {
                                            horizontalScrollBar.hoverOnScrollArea = false;
                                        }
                                    }
                                    onPositionChanged: function (mouse) {
                                        // 检测鼠标是否在边缘，启动自动滚动
                                        if (mouse.buttons & Qt.LeftButton) {
                                            var edgeThreshold = 30;  // 边缘触发区域（像素）

                                            if (mouse.x < edgeThreshold) {
                                                // 左边缘，向左滚动
                                                autoScrollTimer.scrollDirection = -1;
                                                autoScrollTimer.scrollSpeed = Math.max(10, (edgeThreshold - mouse.x) / 2);
                                                if (!autoScrollTimer.running) {
                                                    autoScrollTimer.start();
                                                }
                                            } else if (mouse.x > codeEditor.width - edgeThreshold) {
                                                // 右边缘，向右滚动
                                                autoScrollTimer.scrollDirection = 1;
                                                autoScrollTimer.scrollSpeed = Math.max(10, (mouse.x - (codeEditor.width - edgeThreshold)) / 2);
                                                if (!autoScrollTimer.running) {
                                                    autoScrollTimer.start();
                                                }
                                            } else {
                                                // 不在边缘，停止滚动
                                                autoScrollTimer.scrollDirection = 0;
                                                autoScrollTimer.stop();
                                            }
                                        } else {
                                            // 没有按下鼠标左键，停止滚动
                                            autoScrollTimer.scrollDirection = 0;
                                            autoScrollTimer.stop();
                                        }
                                    }
                                    onReleased: {
                                        // 鼠标释放时停止自动滚动
                                        autoScrollTimer.scrollDirection = 0;
                                        autoScrollTimer.stop();
                                    }
                                }

                                TextArea {
                                    id: textArea
                                    width: Math.max(codeEditor.width - 24, contentWidth + 24)
                                    height: Math.max(parent.height, contentHeight + 32)
                                    anchors.top: parent.top
                                    anchors.topMargin: 16
                                    anchors.left: parent.left
                                    anchors.leftMargin: 12
                                    wrapMode: Text.NoWrap
                                    color: Qt.rgba(1, 1, 1, 0.85)
                                    selectByMouse: true
                                    persistentSelection: true
                                    font.family: LanguageManager.fontFamily
                                    font.pixelSize: 14
                                    // 固定行高以便行号对齐
                                    // 注意：TextArea没有直接的 lineHeightMode，使用样式行距近似
                                    padding: 0
                                    background: Rectangle {
                                        color: "transparent"
                                    }

                                    // 将当前编辑内容写回状态
                                    onTextChanged: {
                                        if (expandedTabId === "code" && !_updatingTextFromCode) {
                                            currentCode = text;
                                        }
                                    }

                                    // 监听 currentCode 变化，更新 TextArea
                                    Connections {
                                        target: rightCodePanel
                                        function onCurrentCodeChanged() {
                                            if (expandedTabId === "code" && textArea.text !== currentCode) {
                                                _updatingTextFromCode = true;
                                                textArea.text = currentCode;
                                                _updatingTextFromCode = false;
                                            }
                                        }
                                        function onExpandedTabIdChanged() {
                                            if (expandedTabId === "code") {
                                                _updatingTextFromCode = true;
                                                textArea.text = getCurrentContent();
                                                _updatingTextFromCode = false;
                                            }
                                        }
                                    }

                                    Component.onCompleted: {
                                        // 将 Python 高亮器附加到该 TextArea 文档
                                        try {
                                            if (typeof backend !== 'undefined' && backend.attach_python_highlighter) {
                                                backend.attach_python_highlighter(textDocument);
                                            }
                                        } catch (e) {
                                        }

                                        // 设置选区样式到 contentItem（TextEdit），保证高亮可见
                                        if (textArea.contentItem) {}

                                        // 初始加载内容
                                        _updatingTextFromCode = true;
                                        textArea.text = getCurrentContent();
                                        _updatingTextFromCode = false;
                                    }

                                    // 保存快捷键 Ctrl+S
                                    Keys.onPressed: event => {
                                        if (event.modifiers & Qt.ControlModifier && (event.key === Qt.Key_S)) {
                                            event.accepted = true;
                                            if (typeof backend !== 'undefined' && backend.save_code_to_file && currentFileName) {
                                                // 依据当前文件名推断子文件夹
                                                var sub = currentSubfolder || "";
                                                var ok = backend.save_code_to_file(currentFileName, textArea.text, sub);
                                                if (!ok) {
                                                }
                                            } else {
                                            }
                                        } else if (event.modifiers & Qt.ControlModifier && event.key === Qt.Key_F) {
                                            event.accepted = true;
                                            searchPanelVisible = true;
                                            searchField.forceActiveFocus();
                                        }
                                    }
                                }

                                // 全部匹配的可视高亮叠加层（不拦截鼠标）
                                Item {
                                    id: searchHighlights
                                    anchors.top: textArea.top
                                    anchors.left: textArea.left
                                    width: textArea.width
                                    height: textArea.height
                                    visible: searchResults.length > 0
                                    enabled: false
                                    z: textArea.z + 1

                                    Repeater {
                                        model: searchResults
                                        Rectangle {
                                            // 计算每个匹配的矩形位置与大小
                                            readonly property var startRect: textArea.positionToRectangle(modelData.start)
                                            readonly property var endRect: textArea.positionToRectangle(modelData.end)
                                            x: startRect.x
                                            y: startRect.y
                                            width: Math.max(1, endRect.x - startRect.x)
                                            height: startRect.height
                                            color: "#ffeb3b"
                                            opacity: 0.35
                                            radius: 2
                                        }
                                    }
                                }
                            }
                        }

                        // 水平滚动条 - 悬停时显示（放在Row外面，固定在底部）
                        HorizontalScrollBar {
                            id: horizontalScrollBar
                            scrollView: codeEditor
                            barHeight: 6
                            barRadius: 3
                            barColor: Qt.rgba(1, 1, 1, 0.3)
                            autoHide: true
                            anchors.left: parent.left
                            anchors.leftMargin: 32  // 对齐代码区（跳过行号）
                            anchors.right: parent.right
                            anchors.bottom: parent.bottom
                            anchors.bottomMargin: 1
                        }

                        // 代码区滚动条
                        VerticalScrollBar {
                            scrollView: codeEditor
                            barWidth: 6
                            barRadius: 3
                            barColor: Qt.rgba(1, 1, 1, 0.3)
                            autoHide: true
                            anchors.right: parent.right
                            anchors.rightMargin: 2
                            anchors.top: parent.top
                            anchors.bottom: parent.bottom
                        }
                    }

                    // 结果区内容 - 多图片网格显示
                    Item {
                        // 图片网格容器
                        ScrollView {
                            id: imageGridScrollView
                            anchors.fill: parent
                            anchors.margins: 15
                            clip: true
                            visible: resultImageList.length > 0

                            // 启用垂直滚动条
                            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
                            ScrollBar.vertical.policy: ScrollBar.AsNeeded

                            // 使用GridView显示图片网格
                            GridView {
                                id: imageGrid
                                width: parent.width
                                // 确保宽度变化时重新计算布局
                                onWidthChanged: {
                                    // 强制重新计算cellWidth
                                    Qt.callLater(function () {
                                        imageGrid.forceLayout();
                                    });
                                }
                                // 平滑缩放：图片大小随容器线性增长，避免跳跃式变化
                                cellWidth: {
                                    var availableWidth = width - 24; // 减去左右边距
                                    var containerWidth = availableWidth;

                                    // 定义缩放参数
                                    var minCellWidth = 200;  // 最小单元格宽度
                                    var maxCellWidth = 500;  // 最大单元格宽度

                                    // 使用更温和的缩放算法：基于容器宽度百分比
                                    var targetCellWidth;
                                    if (containerWidth <= 300) {
                                        // 超小容器：单列，使用容器宽度
                                        targetCellWidth = containerWidth;
                                    } else {
                                        // 计算理想的单元格宽度，随容器宽度线性增长
                                        // 当容器为400px时，单元格约200px (2列)
                                        // 当容器为800px时，单元格约266px (3列)
                                        // 当容器为1200px时，单元格约300px (4列)
                                        var scaleFactor = 0.35 + (containerWidth - 300) * 0.0001; // 缓慢增长
                                        targetCellWidth = containerWidth * scaleFactor;
                                    }

                                    // 限制在合理范围内
                                    targetCellWidth = Math.max(minCellWidth, Math.min(maxCellWidth, targetCellWidth));

                                    // 计算列数并返回实际单元格宽度
                                    var columns = Math.max(1, Math.floor(containerWidth / targetCellWidth));
                                    return Math.floor(containerWidth / columns);
                                }
                                cellHeight: cellWidth * 0.8 + 50  // 保持4:5比例，为文件名预留空间
                                model: resultImageList

                                delegate: Rectangle {
                                    width: imageGrid.cellWidth - 4  // 进一步减少间距，让图片更大
                                    height: imageGrid.cellHeight - 4
                                    color: "transparent"  // 透明背景，不显示容器背景
                                    radius: 8
                                    // 移除边框样式
                                    border.width: 0
                                    border.color: "transparent"

                                    // 悬停时轻微缩放效果作为反馈
                                    scale: imageMouseArea.containsMouse ? 1.02 : 1.0

                                    Behavior on scale {
                                        NumberAnimation {
                                            duration: 200
                                            easing.type: Easing.OutCubic
                                        }
                                    }

                                    Column {
                                        anchors.fill: parent
                                        anchors.margins: 6  // 减少内边距，让图片占用更多空间
                                        spacing: 6

                                        // 图片显示区域
                                        Rectangle {
                                            width: parent.width
                                            height: parent.height - 40  // 优化文件名空间分配
                                            color: "transparent"
                                            radius: 6
                                            clip: true

                                            Image {
                                                id: gridImage
                                                anchors.fill: parent
                                                anchors.margins: 0  // 移除边距，让图片完全填满容器
                                                source: modelData ? ("file:///" + modelData.replace(/\\/g, "/") + "?t=" + imageRefreshToken) : ""
                                                fillMode: Image.PreserveAspectFit  // 保持比例，填满容器
                                                smooth: true
                                                antialiasing: true
                                                mipmap: true
                                                cache: false  // 禁用缓存以确保文件更新后能立即加载最新内容

                                                // 加载状态指示
                                                Rectangle {
                                                    anchors.fill: parent
                                                    color: Qt.rgba(0, 0, 0, 0.3)
                                                    visible: gridImage.status === Image.Loading
                                                    radius: 6

                                                    Text {
                                                        anchors.centerIn: parent
                                                        text: "加载中..."
                                                        color: "white"
                                                        font {
                                                            family: LanguageManager.fontFamily
                                                            pixelSize: 12
                                                        }
                                                    }
                                                }

                                                // 错误状态指示
                                                Rectangle {
                                                    anchors.fill: parent
                                                    color: Qt.rgba(1, 0, 0, 0.1)
                                                    visible: gridImage.status === Image.Error
                                                    radius: 6

                                                    Text {
                                                        anchors.centerIn: parent
                                                        text: "加载失败"
                                                        color: Qt.rgba(1, 0, 0, 0.8)
                                                        font {
                                                            family: LanguageManager.fontFamily
                                                            pixelSize: 12
                                                        }
                                                    }
                                                }
                                            }
                                        }

                                        // 图片文件名
                                        Text {
                                            width: parent.width
                                            height: 34  // 优化高度分配
                                            text: {
                                                if (!modelData)
                                                    return "";
                                                var fileName = (modelData || "").split(/[\\/]/).pop();
                                                return fileName || "未知文件";
                                            }
                                            color: Qt.rgba(1, 1, 1, 0.9)
                                            font {
                                                family: LanguageManager.fontFamily
                                                pixelSize: 11  // 稍微减小字体
                                                weight: Font.Medium
                                            }
                                            horizontalAlignment: Text.AlignHCenter
                                            verticalAlignment: Text.AlignVCenter
                                            wrapMode: Text.WordWrap
                                            elide: Text.ElideMiddle
                                            maximumLineCount: 2
                                        }
                                    }

                                    // 鼠标交互
                                    MouseArea {
                                        id: imageMouseArea
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        cursorShape: Qt.PointingHandCursor

                                        onClicked: {
                                            // 点击图片时刷新结果图片列表，确保显示最新内容
                                            if (typeof refreshResultImages === 'function') {
                                                refreshResultImages();
                                            }
                                        }

                                        onDoubleClicked: {
                                            // 双击打开图片
                                            if (typeof backend !== 'undefined' && modelData) {
                                                backend.open_file_with_default_app(modelData);
                                            }
                                        }
                                    }

                                    // 移除边框动画，已替换为缩放效果
                                }
                            }
                        }

                        // 无图片时的占位提示
                        Text {
                            text: LanguageManager.noResultImages
                            color: Qt.rgba(1, 1, 1, 0.4)
                            font {
                                family: LanguageManager.fontFamily
                                pixelSize: 16
                            }
                            anchors.centerIn: parent
                            horizontalAlignment: Text.AlignHCenter
                            verticalAlignment: Text.AlignVCenter
                            width: Math.min(implicitWidth, parent.width - 40)
                            height: implicitHeight
                            wrapMode: Text.WordWrap
                            lineHeight: 1.4
                            visible: resultImageList.length === 0
                        }

                        // 图片数量统计
                        Rectangle {
                            visible: resultImageList.length > 0
                            width: 120
                            height: 28
                            color: Qt.rgba(0, 0, 0, 0.6)
                            radius: 14
                            anchors.top: parent.top
                            anchors.right: parent.right
                            anchors.margins: 20

                            Text {
                                anchors.centerIn: parent
                                text: resultImageList.length + " " + LanguageManager.images
                                color: "white"
                                font {
                                    family: LanguageManager.fontFamily
                                    pixelSize: 12
                                }
                            }
                        }
                    }
                }
            }
        }

        // 右侧Tab栏
        Rectangle {
            id: tabBar
            width: 35
            height: parent.height
            color: Qt.rgba(9 / 255, 12 / 255, 20 / 255, 0.9)

            // 左侧阴影边框
            Rectangle {
                width: 1
                height: parent.height
                anchors.left: parent.left
                color: Qt.rgba(255, 255, 255, 0.1)
            }

            // 使用ListView实现动态Tab列表，便于扩展
            ListView {
                anchors.fill: parent
                anchors.topMargin: 20
                model: tabsData
                spacing: 0
                interactive: false  // 禁用滚动

                delegate: Rectangle {
                    id: tabButton
                    width: parent.width
                    height: 50
                    color: modelData.id === expandedTabId ? Qt.rgba(255, 255, 255, 0.1) : "transparent"

                    property bool isActive: modelData.id === expandedTabId
                    property bool isHovered: mouseArea.containsMouse

                    Image {
                        source: modelData.icon
                        width: 16
                        height: 16
                        anchors.centerIn: parent
                        opacity: tabButton.isActive ? 1.0 : (tabButton.isHovered ? 0.8 : 0.6)

                        Behavior on opacity {
                            NumberAnimation {
                                duration: 200
                            }
                        }
                    }

                    MouseArea {
                        id: mouseArea
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor

                        onClicked: {
                            var tabId = modelData.id;
                            // 如果点击的是当前展开的tab，则收起；否则展开此tab
                            if (expandedTabId === tabId) {
                                expandedTabId = "";
                                tabToggled(tabId, false);
                            } else {
                                expandedTabId = tabId;
                                tabToggled(tabId, true);

                                // 如果切换到结果区，立即刷新图片列表
                                if (tabId === "result") {
                                    refreshResultImages();
                                }
                            }
                        }
                    }

                    Behavior on color {
                        ColorAnimation {
                            duration: 200
                        }
                    }
                }
            }
        }
    }

    // 后端信号连接
    Connections {
        target: typeof backend !== 'undefined' ? backend : null

        // 监听代码生成完成信号
        function onCode_generated(msgType, code, fileName) {
            if (msgType === 0) {
            // 成功
            setCode(code, fileName);

            // 显示文件选择器
                showFileSelector = true;

                // 按文件名推断当前子文件夹
                if (fileName === "dynamic_quantum_nn.py") {
                    switchSubfolder("custom");
                } else if (fileName === "qDeepONet_pl.py") {
                    switchSubfolder("qdeeponet");
                }

                // 自动刷新文件列表
                refreshFileList();

                // 切换到代码tab
                switchTab(0);
        } else {
            // 错误
            setCode("// 代码生成错误:\n// " + code, "error.txt");
            // 错误情况下不显示文件选择器
                showFileSelector = false;
            }
        }

        // 监听数据集代码生成完成信号
        function onDataset_code_generated(msgType, code, fileName) {
            if (msgType === 0) {
            // 成功
            setCode(code, fileName);

            // 显示文件选择器
                showFileSelector = true;

                // 切换到qdeeponet子文件夹
                switchSubfolder("qdeeponet");

                // 自动刷新文件列表
                refreshFileList();

                // 切换到代码tab并展开
                if (expandedTabId !== "code") {
                    expandedTabId = "code";
                    tabToggled("code", true);
                }

            // 自动运行生成的数据集代码
            runCurrentFile();
        } else {
            // 错误
            setCode("# 数据集代码生成错误:\n# " + code, "error.txt");
            showFileSelector = false;
            }
        }
        function onLoad_task_data(configJson) {
            clearCode();
            if (!configJson || configJson.length === 0) {
                showFileSelector = false;
                refreshFileList();
                return;
            }
            try {
                var config = JSON.parse(configJson);
                var cfgType = (config.parameters && config.parameters.type) ? config.parameters.type : (config.type ? config.type : "");
                setSubfolderByType(cfgType);
                if (config.code_file_path_list && config.code_file_path_list.length > 0) {
                    var firstPath = config.code_file_path_list[0];
                    var content = backend.read_file_content(firstPath);
                    var filePath = firstPath;
                    var fileName = (filePath || "").split(/[\\/]/).pop();
                    setCode(content, fileName);
                    showFileSelector = true;
                    switchTab(0);
                } else {
                    showFileSelector = false;
                }
            } catch (e) {
                showFileSelector = false;
            }
            refreshFileList();
            refreshResultImages();
        }

        // 监听消息提示信号
        function onShow_msg_info(msgType, msgInfo) {
        }

        // 监听电路图片更新信号（暂时不在结果区显示量子线路图）
        function onCircuit_image_updated(imagePath) {
        // 暂时不展示量子线路图circuit.png，结果区保持空白
        }

        // 监听代码运行完成信号，自动刷新结果图片
        function onSignal_calc_info_text(msgType, message) {
            // 监听运行完成或失败的消息，重置运行状态
            if (message.includes("Code execution completed") || message.includes("Code execution failed") || message.includes("Code execution stopped")) {
                isCodeRunning = false;

                // 如果代码运行完成，刷新结果图片列表
                if (message.includes("Code execution completed")) {
                    refreshResultImages();

                    // 只有在运行 display_ 开头的文件时才自动打开图片
                    // 这些是模板网络的显示脚本
                    if (currentFileName && currentFileName.startsWith("display_")) {
                        // 延迟并重试打开，避免图片扫描与保存的时序竞争
                        _openImageRetryCount = 5;
                        openImageTimer.start();
                    }
                }
            }
        }
    }

    // 组件初始化完成后的处理
    Component.onCompleted: {
        // 可以在这里设置初始代码或连接其他信号

        // 根据初始模式设置tabsData
        // 使用 slice() 创建新数组，确保触发属性变更通知
        if (isTemplateMode) {
            tabsData = _allTabsData.slice();
        } else {
            tabsData = [_allTabsData[0]];
        }

        // 初始化时刷新结果图片列表
        refreshResultImages();
    }
}
