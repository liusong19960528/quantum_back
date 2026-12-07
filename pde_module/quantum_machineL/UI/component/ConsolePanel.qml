/*
控制台面板组件 - 可在模板和自定义模式间共用
*/
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../menu" as Menu
import "../common"

Rectangle {
    id: consolePanel
    color: Qt.rgba(0, 0, 0, 0.6)

    property string consoleOutput: ""
    property bool isTemplate: false
    // 参数面板数据模型
    property var paramModel: []
    // 当前参数面板显示的组件标题
    property string currentParamTitle: ""

    // 进度条相关属性
    property bool hasActiveProgress: false
    property string lastProgressMessage: ""
    property int messageCount: 0

    // 当参数值在面板中被修改时对外通知（index: 参数序号，name: 参数名，value: 新值）
    signal paramValueChanged(int index, string name, var value)
    // 更新参数列表
    function updateParams(title, paramsArray) {
        try {
            currentParamTitle = title || "--";
            paramTitle.text = currentParamTitle + " " + LanguageManager.parameterSettings;
            var newParams = [];
            if (paramsArray && paramsArray.length > 0) {
                for (var i = 0; i < paramsArray.length; i++) {
                    var p = paramsArray[i] || {};
                    newParams.push({
                        "titleName": p.name || "--",
                        "value": p.value !== undefined ? p.value : "",
                        "operateType": p.operateType,
                        "operateIcon": p.operateIcon || "",
                        "comboxModel": p.menuList || [],
                        "msgTip": p.msgTip || "",
                        "regex": p.regex || ""
                    });
                }
            }
            paramModel = newParams;
            Qt.callLater(function () {
                paramFlickable.contentHeight = paramContent.height;
            });
        } catch (e) {
        }
    }

    // Tab 数据模型
    ListModel {
        id: tabModel
        ListElement {
            title: "控制台"
            key: "console"
        }
        ListElement {
            title: "参数设置"
            key: "param"
        }
    }

    // 更新 Tab 标题的语言
    function updateTabLanguage() {
        tabModel.set(0, {
            title: LanguageManager.consoleTab,
            key: "console"
        });
        tabModel.set(1, {
            title: LanguageManager.parameterSettings,
            key: "param"
        });
    }

    // 监听语言变化
    Connections {
        target: LanguageManager
        function onLanguageChanged() {
            updateTabLanguage();
            // 更新参数面板标题
            if (currentParamTitle) {
                paramTitle.text = currentParamTitle + " " + LanguageManager.parameterSettings;
            }
        }
    }

    // 初始化时设置语言
    Component.onCompleted: {
        updateTabLanguage();
    }

    // 当前选中的 Tab 索引
    property int currentTabIndex: 0

    // 防抖定时器 - 限制进度条更新频率
    Timer {
        id: progressUpdateTimer
        interval: 50  // 50ms 更新一次，避免过于频繁
        repeat: false
        onTriggered: {
            if (hasActiveProgress && lastProgressMessage) {
                updateProgressInPlace(lastProgressMessage);
            }
        }
    }

    // Tab页栏
    Rectangle {
        id: consoleTabBar
        width: parent.width
        height: 36
        color: Qt.rgba(255, 255, 255, 0)
        anchors.top: parent.top

        // 动态生成 Tab 按钮
        Row {
            anchors.fill: parent
            spacing: 0

            Repeater {
                model: tabModel

                Rectangle {
                    id: tabItem
                    width: 120
                    height: 36
                    visible: !(isTemplate && index === 1)
                    color: Qt.rgba(255, 255, 255, 0)

                    // 点击切换 Tab
                    MouseArea {
                        anchors.fill: parent
                        onClicked: {
                            currentTabIndex = index;
                        }
                    }

                    Text {
                        text: model.title
                        color: "white"
                        font {
                            family: "微软雅黑"
                            pixelSize: 16
                        }
                        anchors.centerIn: parent
                    }

                    // 底部指示线 - 选中状态
                    Rectangle {
                        width: 64
                        height: 2
                        color: "#0057FF"
                        anchors.bottom: parent.bottom
                        anchors.horizontalCenter: parent.horizontalCenter
                        visible: index === currentTabIndex
                    }

                    // 选中状态的底部指示线
                    Rectangle {
                        width: parent.width
                        height: 2
                        color: "#0078d7"
                        anchors.bottom: parent.bottom
                        visible: index === currentTabIndex
                    }
                }
            }
        }

        // Tab栏底部分割线
        Rectangle {
            width: parent.width
            height: 1
            color: Qt.rgba(255, 255, 255, 0.1)
            anchors.bottom: parent.bottom
        }
    }

    // 内容区域 - 使用 StackLayout 实现切换
    Rectangle {
        id: contentArea
        width: parent.width - 48
        height: parent.height - consoleTabBar.height - 24
        anchors {
            top: consoleTabBar.bottom
            topMargin: 12
            left: parent.left
            leftMargin: 24
        }
        color: Qt.rgba(255, 255, 255, 0.05)
        radius: 12

        StackLayout {
            id: contentStack
            anchors.fill: parent
            anchors.margins: 12
            currentIndex: currentTabIndex

            Item {
                Flickable {
                    id: consoleFlickable
                    anchors.fill: parent
                    contentWidth: parent.width
                    contentHeight: (consoleTextArea.contentItem ? consoleTextArea.contentItem.contentHeight : consoleTextArea.implicitHeight) + 8
                    clip: true
                    
                    // Mac 触控板优化配置
                    boundsBehavior: Flickable.StopAtBounds
                    flickableDirection: Flickable.VerticalFlick
                    interactive: true
                    
                    // 启用平滑的像素级滚动（Mac 触控板友好）
                    pixelAligned: false

                    TextArea {
                        id: consoleTextArea
                        width: parent.width
                        text: consoleOutput
                        textFormat: Text.RichText
                        readOnly: true
                        selectByMouse: true
                        wrapMode: Text.Wrap
                        color: "white"
                        font {
                            family: "Consolas"
                            pixelSize: 14
                        }
                        background: Rectangle {
                            color: "transparent"
                        }
                        // Ctrl+C 用于复制（默认行为）
                        // 使用 Ctrl+Shift+C 或 Esc 来中止当前运行
                        Keys.onPressed: function (event) {
                            // Ctrl+Shift+C 停止运行
                            if ((event.modifiers & Qt.ControlModifier) && (event.modifiers & Qt.ShiftModifier) && event.key === Qt.Key_C) {
                                if (typeof backend !== 'undefined' && typeof backend.stop_current_run === 'function') {
                                    backend.stop_current_run();
                                    event.accepted = true;
                                }
                            } else
                            // Esc 也可以停止运行
                            if (event.key === Qt.Key_Escape) {
                                if (typeof backend !== 'undefined' && typeof backend.stop_current_run === 'function') {
                                    backend.stop_current_run();
                                    event.accepted = true;
                                }
                            }
                        }
                        onTextChanged: {
                            consoleFlickable.contentHeight = (consoleTextArea.contentItem ? consoleTextArea.contentItem.contentHeight : consoleTextArea.implicitHeight) + 8;
                            // 自动滚动到底部
                            Qt.callLater(function () {
                                consoleFlickable.contentY = Math.max(0, consoleFlickable.contentHeight - consoleFlickable.height);
                            });
                        }
                    }
                }

                // 自定义滚动条 - 与RightPyCode.qml保持一致的样式，并启用自动隐藏
                VerticalScrollBar {
                    scrollView: consoleFlickable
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

            Flickable {
                id: paramFlickable
                contentWidth: parent.width
                contentHeight: paramContent.height
                clip: true

                Item {
                    id: paramContent
                    width: parent.width
                    // 跟随列的隐式高度，最小 200
                    height: Math.max(paramColumn.implicitHeight + 24, 200)
                    Column {
                        id: paramColumn
                        width: parent.width
                        spacing: 10
                        leftPadding: 16
                        rightPadding: 16
                        topPadding: 10
                        bottomPadding: 10
                        Text {
                            id: paramTitle
                            text: paramTitle.text
                            font.pixelSize: 14
                            color: "#FFFFFF"
                            font.family: LanguageManager.fontFamily
                        }
                        Rectangle {
                            width: parent.width - 32
                            height: 1
                            color: "#FFFFFF"
                            anchors.horizontalCenter: parent.horizontalCenter
                            opacity: 0.1
                        }
                        // 参数列表
                        Flow {
                            width: parent.width - 32
                            anchors.horizontalCenter: parent.horizontalCenter
                            height: paramContent.height - 100
                            spacing: width * 0.04
                            Repeater {
                                model: consolePanel.paramModel
                                delegate: Menu.ParamInfo {
                                    width: (parent.width) * 0.48
                                    height: 56
                                    titleName: modelData.titleName
                                    value: modelData.value
                                    operateType: modelData.operateType
                                    operateIcon: modelData.operateIcon
                                    comboxModel: modelData.operateType === "comboBox" ? modelData.comboxModel : []
                                    regex: modelData.regex
                                    msgTip: modelData.msgTip
                                    valueHeight: 32
                                    titlePixelSize: 14
                                    onCurValueChanged: function (v) {
                                        if (paramModel[index].value !== v) {
                                            paramModel[index].value = v;
                                            consolePanel.paramValueChanged(index, modelData.titleName, v);
                                        }
                                    }
                                }
                            }
                        }
                    }
                    onHeightChanged: {
                        paramFlickable.contentHeight = paramContent.height;
                    }
                }
            }
        }
    }

    // 公开方法：清空控制台
    function clearConsole() {
        consoleOutput = "";
        hasActiveProgress = false;
        lastProgressMessage = "";
        messageCount = 0;
    }

    onParamModelChanged: {
    }

    // 检测是否为进度条消息
    function isProgressMessage(message) {
        // 检测进度条特征：包含进度条字符和百分比
        return (message.indexOf("█") !== -1 || message.indexOf("Progress:") !== -1 || (message.indexOf("|") !== -1 && message.indexOf("%") !== -1 && message.indexOf("/") !== -1));
    }

    // 原地更新进度条
    function updateProgressInPlace(message) {
        var timestamp = new Date().toLocaleTimeString();
        var formattedMessage = "[" + timestamp + "] " + message;
        var htmlFormattedMessage = '<p id="progress-line" style="margin: 0; margin-bottom: 8px; line-height: 20px; color: #FFFFFF;">' + formattedMessage.replace(/</g, '&lt;').replace(/>/g, '&gt;') + '</p>';

        if (consoleOutput.length === 0) {
            consoleOutput = htmlFormattedMessage;
        } else {
            // 查找最后一个进度条行并替换
            var lastProgressIndex = consoleOutput.lastIndexOf('<p id="progress-line"');
            if (lastProgressIndex !== -1 && hasActiveProgress) {
                // 找到结束标签
                var endTagIndex = consoleOutput.indexOf('</p>', lastProgressIndex);
                if (endTagIndex !== -1) {
                    // 替换最后的进度条行
                    consoleOutput = consoleOutput.substring(0, lastProgressIndex) + htmlFormattedMessage;
                } else {
                    consoleOutput += htmlFormattedMessage;
                }
            } else {
                // 没有找到进度条行，追加新行
                consoleOutput += htmlFormattedMessage;
            }
        }

        // 限制滚动频率 - 每10次更新才滚动一次
        messageCount++;
        if (messageCount % 10 === 0) {
            Qt.callLater(function () {
                if (consoleTextArea) {
                    consoleTextArea.cursorPosition = consoleTextArea.length;
                }
            });
        }
    }

    // 公开方法：添加消息到控制台
    function addMessage(message) {
        // 点击运行后或有输出时，主动切换到"计算信息"标签
        currentTabIndex = 0;

        // 检测是否为进度条消息
        if (isProgressMessage(message)) {
            hasActiveProgress = true;
            lastProgressMessage = message;

            // 使用防抖定时器，避免过于频繁的更新
            if (!progressUpdateTimer.running) {
                progressUpdateTimer.start();
            }
            return;
        }

        // 非进度条消息：如果之前有进度条，标记为完成
        if (hasActiveProgress) {
            hasActiveProgress = false;
            lastProgressMessage = "";
        }

        var timestamp = new Date().toLocaleTimeString();
        var formattedMessage = "[" + timestamp + "] " + message;

        // 使用富文本格式，通过HTML样式设置行距
        var htmlFormattedMessage = '<p style="margin: 0; margin-bottom: 8px; line-height: 20px; color: #FFFFFF;">' + formattedMessage.replace(/</g, '&lt;').replace(/>/g, '&gt;') + '</p>';

        // 直接添加到控制台输出
        if (consoleOutput.length === 0) {
            consoleOutput = htmlFormattedMessage;
        } else {
            consoleOutput += htmlFormattedMessage;
        }

        // 自动滚动到底部
        Qt.callLater(function () {
            if (consoleTextArea) {
                consoleTextArea.cursorPosition = consoleTextArea.length;
            }
        });
    }

    // 连接后端信号，接收运行输出
    Connections {
        target: typeof backend !== 'undefined' ? backend : null
        enabled: consolePanel.visible

        // 监听清空控制台信号
        function onClear_console() {
            clearConsole();
            // 清空时也切到“计算信息”标签
            currentTabIndex = 0;
        }

        // 监听运行输出信号
        function onSignal_calc_info_text(msgType, message) {
            addMessage(message);
        }
    }
}
