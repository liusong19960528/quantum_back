import QtQuick
import QtQuick.Controls 
import QtQuick.Layouts
import Qt5Compat.GraphicalEffects
import "../../UI/commonUI"
Item
{
    id: fileManagerRoot
    signal checkCustomAlgorithm()
    signal executeApplyDirectly()
    
    function executeApply() 
    {
        fileManagerRoot.executeApplyDirectly()
    }
    
    Column
    {
        anchors.fill:parent
        spacing:0
        Item
        {
            id:titleItem
            width: parent.width
            height: 54  
            RowLayout
            {
                anchors.fill:parent
                anchors.leftMargin:19
                anchors.rightMargin:19
                spacing:10
                Rectangle
                {
                    width: 24
                    height: 24
                    color:closeCodeEditorMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent" 
                    radius: 4
                    Layout.topMargin: 4  
                    Image 
                    {
                        source: "../../image/closeMainWidget.png"
                        width:20
                        height:20
                        anchors.centerIn:parent                                             
                    }
                    MouseArea
                    {
                        id:closeCodeEditorMouse
                        anchors.fill:parent
                        hoverEnabled: true
                        cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                        onClicked:
                        {
                            codeEditorRoot.closeWidget()
                        }
                    }
                }                           
                Text 
                {
                    text: qsTr("custom equation") // 自定义方程
                    color: "#FFF"
                    font.family: "微软雅黑"
                    font.pixelSize: 16
                    font.weight: Font.Bold
                    Layout.alignment: Qt.AlignVCenter
                    Layout.fillWidth: true
                    Layout.maximumWidth: 1000
                }
            }
            Rectangle
            {
                width: parent.width+6
                height: 1
                color:Qt.rgba(255/255,255/255,255/255,0.1)
                anchors.top:titleItem.bottom
            }
        }     
        Item
        {
            width:parent.width
            height:40
            RowLayout
            {
                anchors.fill:parent
                anchors.leftMargin:19
                anchors.rightMargin:10
                spacing:10
                Text
                {
                    text:qsTr("file manager")//文件管理器
                    color:"#FFF"
                    font.family:"微软雅黑"
                    font.pixelSize:14
                    font.weight:Font.Normal
                    Layout.alignment:Qt.AlignVCenter
                    Layout.fillWidth:true
                    Layout.maximumWidth:1000    
                }
                Item
                {
                    Layout.fillWidth:true
                }
                Rectangle
                {
                    width:24
                    height:24
                    color:addFileMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                    radius:4
                    Behavior on color
                    {
                        ColorAnimation
                        {
                            duration: 100
                        }
                    }
                    Image
                    {
                        source: "../../image/add.png"
                        width:16
                        height:16
                        anchors.centerIn:parent                                                                            
                    }
                    MouseArea
                    {
                        id:addFileMouse
                        anchors.fill:parent
                        hoverEnabled: true
                        cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                        ToolTip
                        {
                            visible:addFileMouse.containsMouse
                            delay: 100                                                       
                            y: -addFileTip.height-parent.height*0.5-4
                            x: (parent.width -addFileTip.width)*0.5
                            timeout: 3000
                            background:CustomToolTip
                            {
                                id:addFileTip
                                text:qsTr("add file")//添加文件
                                arrowPosition:2
                                arrowOffset:0
                                arrowSize:6
                                borderColor:Qt.rgba(1,1,1,0.07)
                                backgroundColor: Qt.rgba(0,0,0)
                                textColor: "#FFF"
                            }
                        }
                        onClicked:
                        {
                            var pendingIndex = -1
                            for (var k = 0; k < fileModel.count; k++) {
                                var it = fileModel.get(k)
                                if (it && it.isNew === true) { pendingIndex = k; break }
                            }
                            if (pendingIndex >= 0) {
                                for (var c = 0; c < fileModel.count; c++) fileModel.setProperty(c, 'isSelected', c === pendingIndex)
                                fileListView.currentIndex = pendingIndex
                                fileListView.positionViewAtIndex(pendingIndex, ListView.Center)
                                return
                            }
                            for (var i = 0; i < fileModel.count; i++) {
                                fileModel.setProperty(i, 'isSelected', false)
                            }
                            var newEntry = { fileName: '', filePath: '', imageSource: '../../image/icon-python.png', isSelected: true, isNew: true }
                            fileModel.append(newEntry)
                            var idx = fileModel.count - 1
                            codeEditorRoot.focusNewItem(idx)
                        }
                    }
                }
                Rectangle
                {
                    width:24
                    height:24
                    color:refreshMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                    radius:4
                    Behavior on color
                    {
                        ColorAnimation
                        {
                            duration: 100
                        }
                    }
                    Image
                    {
                        source: "../../image/icon-refresh.png"
                        width:16
                        height:16
                        anchors.centerIn:parent                                             
                    }
                    MouseArea
                    {
                        id:refreshMouse
                        anchors.fill:parent
                        hoverEnabled: true
                        cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                        ToolTip
                        {
                            visible:refreshMouse.containsMouse
                            delay: 100                                                       
                            y: -refreshTip.height-parent.height*0.5-4
                            x: (parent.width -refreshTip.width)*0.5
                            timeout: 3000
                            background:CustomToolTip
                            {
                                id:refreshTip
                                text:qsTr("refresh file")
                                arrowPosition:2
                                arrowOffset:0
                                arrowSize:6
                                borderColor:Qt.rgba(1,1,1,0.07)
                                backgroundColor: Qt.rgba(0,0,0)
                                textColor: "#FFF"
                            }
                        }
                        onClicked:
                        {
                            updateFileModel(codeEditorRoot.algorithmPath)
                        }
                    }
                }
            }
        }
        ListView
        {
            id:fileListView
            width:parent.width -15
            anchors.left:parent.left
            anchors.leftMargin:10
            height:parent.height - titleItem.height - 40 -70 +10
            model:fileModel
            clip:true
            spacing:1
            delegate:Rectangle
            {
                id:fileItem
                width:fileListView.width
                height:36
                radius:6
                property bool hovered: perFileMouse.containsMouse
                property bool selected: isSelected === true
                property bool renaming: false
                property string editedName: fileName                       
                property bool hasRenameFocusedOnce: false
                property bool canRemove: false
                Timer {
                    id: initialTimer
                    interval: 500
                    repeat: false
                    onTriggered: canRemove = true
                }
                Component.onCompleted: {
                    if (isNew === true || fileItem.renaming) {
                        renameInput.forceActiveFocus()
                        renameInput.selectAll()
                    }
                    if (isNew === true) initialTimer.start()
                }
                onVisibleChanged: {
                    if (visible && (isNew === true || fileItem.renaming)) {
                        renameInput.forceActiveFocus()
                        renameInput.selectAll()
                    }
                    if (visible && isNew === true && !initialTimer.running) initialTimer.start()
                }
                function requestFocusForRename() {
                    if (!fileItem.editedName || fileItem.editedName.length === 0) {
                        fileItem.editedName = 'new_file.py'
                        renameInput.text = fileItem.editedName
                    }
                    renameInput.forceActiveFocus()
                    renameInput.selectAll()
                }
                color: hovered && !selected  ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                border.color:selected ? "#0057FF" : "transparent"
                border.width:1
                Behavior on color { ColorAnimation { duration: 100 } }

                function finalizeRename() {
                    var newName = (renameInput.text || "").trim()
                    if (!newName) { renaming = false; return }                           
                    if ((fileName && fileName.toLowerCase().endsWith('.py')) || newName.indexOf('.') === -1) 
                    {
                        if (!newName.toLowerCase().endsWith('.py')) newName = newName + '.py'
                    }
                    var oldPath = filePath
                    var isCreating = !oldPath || oldPath === ''
                    if (isCreating) {
                        var baseDir = codeEditorRoot.algorithmPath
                        var createPath = joinPath(baseDir, newName)
                        if (backend && backend.createPythonFile(createPath)) {
                            fileModel.setProperty(index, 'fileName', newName)
                            fileModel.setProperty(index, 'filePath', createPath)
                            fileModel.setProperty(index, 'isNew', false)
                            backend.setActiveFile(createPath)
                            openFile(createPath)
                        }
                        renaming = false
                        return
                    }
                    var dirEnd = oldPath.lastIndexOf('/')
                    var baseDir = dirEnd > 0 ? oldPath.substring(0, dirEnd) : currentDir
                    var newPath = baseDir + '/' + newName
                    if (backend && backend.renameFile(oldPath, newPath)) {
                        fileModel.setProperty(index, 'fileName', newName)
                        fileModel.setProperty(index, 'filePath', newPath)
                        // 更新已打开的标签
                        for (var i = 0; i < openFiles.length; i++) {
                            if (openFiles[i].path === oldPath) {
                                var f = openFiles[i]
                                f.path = newPath
                                f.title = newName
                                openFiles[i] = f
                            }
                        }
                        openFiles = openFiles.slice(0)
                        if (currentTabIndex >= 0 && openFiles[currentTabIndex] && openFiles[currentTabIndex].path === newPath) {
                            backend.setActiveFile(newPath)
                        }
                    }
                    renaming = false
                }
                
                MouseArea 
                {
                    id: perFileMouse
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: containsMouse ? Qt.PointingHandCursor : Qt.ArrowCursor
                    ToolTip
                    {
                        x: perFileMouse.width
                        y:perFileMouse.height*0.1
                        visible:perFileMouse.containsMouse && !fileItem.renaming && !isNew
                        delay: 200
                        timeout: 3000
                        background: CustomToolTip
                        {                                                                 
                            text: fileName                                    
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
                        for (var i = 0; i < fileModel.count; i++) 
                        {
                            fileModel.setProperty(i, "isSelected", false)
                        }
                        fileModel.setProperty(index, "isSelected", true)
                        fileListView.currentIndex = index
                        if (filePath) {
                            openFile(filePath)
                        }
                    }
                    RowLayout 
                    {
                        anchors.fill: parent
                        anchors.leftMargin: 6
                        anchors.rightMargin: 6
                        spacing: 8
                        Image {
                            source: imageSource
                            width: 16
                            height: 16
                            sourceSize.width: 16
                            sourceSize.height: 16
                            fillMode: Image.PreserveAspectFit
                            smooth: true
                            Layout.alignment: Qt.AlignVCenter
                        }
                        TextField {
                            id: renameInput                                   
                            visible: fileItem.renaming || isNew
                            text: fileItem.editedName
                            property bool isDuplicate: false
                            
                            onTextEdited: {
                                fileItem.editedName = text
                                // 检查文件名是否重复
                                var newName = (text || "").trim()
                                if (!newName) {
                                    isDuplicate = false
                                    return
                                }
                                
                                // 确保文件名以.py结尾
                                if (!newName.toLowerCase().endsWith('.py')) {
                                    newName = newName + '.py'
                                }
                                
                                // 检查是否与现有文件重复
                                isDuplicate = false
                                for (var i = 0; i < fileModel.count; i++) {
                                    var existingItem = fileModel.get(i)
                                    if (existingItem && existingItem.fileName === newName && i !== index) {
                                        isDuplicate = true
                                        break
                                    }
                                }
                            }
                            
                            font.family: "微软雅黑"
                            font.pixelSize: 14
                            color: "#FFF"
                            background: Rectangle { color: Qt.rgba(255/255,255/255,255/255,0.08); radius: 3 }
                            selectByMouse: true
                            selectionColor: Qt.rgba(43/255, 153/255, 255/255, 0.3)
                            selectedTextColor:"#FFF"
                            Layout.alignment: Qt.AlignVCenter
                            Layout.fillWidth: true
                            focus: fileItem.renaming || isNew
                            Keys.onReturnPressed: {
                                var currentName = (renameInput.text || "").trim()
                                if (!currentName) {
                                    if (isNew === true) {
                                        fileModel.remove(index)
                                    } else {
                                        renameInput.text = fileName
                                        fileItem.editedName = fileName
                                        fileItem.renaming = false
                                    }
                                    return
                                }
                                
                                // 确保文件名以.py结尾
                                if (!currentName.toLowerCase().endsWith('.py')) {
                                    currentName = currentName + '.py'
                                }
                                
                                // 检查是否与现有文件重复
                                var hasConflict = false
                                for (var i = 0; i < fileModel.count; i++) {
                                    var existingItem = fileModel.get(i)
                                    if (existingItem && existingItem.fileName === currentName && i !== index) {
                                        hasConflict = true
                                        break
                                    }
                                }
                                
                                if (!hasConflict) {
                                    fileItem.finalizeRename()
                                } else {
                                    if (isNew === true) {
                                        // 新增文件时，如果重复，删除该项
                                        fileModel.remove(index)
                                    } else {
                                        // 重命名时，如果重复，恢复原名
                                        renameInput.text = fileName
                                        fileItem.editedName = fileName
                                        fileItem.renaming = false
                                    }
                                }
                            }
                            Keys.onEnterPressed: {
                                var currentName = (renameInput.text || "").trim()
                                if (!currentName) {
                                    if (isNew === true) {
                                        fileModel.remove(index)
                                    } else {
                                        renameInput.text = fileName
                                        fileItem.editedName = fileName
                                        fileItem.renaming = false
                                    }
                                    return
                                }
                                
                                // 确保文件名以.py结尾
                                if (!currentName.toLowerCase().endsWith('.py')) {
                                    currentName = currentName + '.py'
                                }
                                
                                // 检查是否与现有文件重复
                                var hasConflict = false
                                for (var i = 0; i < fileModel.count; i++) {
                                    var existingItem = fileModel.get(i)
                                    if (existingItem && existingItem.fileName === currentName && i !== index) {
                                        hasConflict = true
                                        break
                                    }
                                }
                                
                                if (!hasConflict) {
                                    fileItem.finalizeRename()
                                } else {
                                    if (isNew === true) {
                                        // 新增文件时，如果重复，删除该项
                                        fileModel.remove(index)
                                    } else {
                                        // 重命名时，如果重复，恢复原名
                                        renameInput.text = fileName
                                        fileItem.editedName = fileName
                                        fileItem.renaming = false
                                    }
                                }
                            }
                            onActiveFocusChanged: {
                                if (activeFocus) {
                                    fileItem.hasRenameFocusedOnce = true
                                } else {
                                    if (isNew === true) {
                                        if (!fileItem.canRemove) {
                                            Qt.callLater(function(){ renameInput.forceActiveFocus(); renameInput.selectAll() })
                                            return
                                        }
                                        var currentName = (renameInput.text || "").trim()
                                        if (!currentName) {
                                            // 新增文件时，如果名称为空，删除该项
                                            fileModel.remove(index)
                                            return
                                        }
                                        
                                        // 确保文件名以.py结尾
                                        if (!currentName.toLowerCase().endsWith('.py')) {
                                            currentName = currentName + '.py'
                                        }
                                        
                                        // 检查是否与现有文件重复
                                        var hasConflict = false
                                        for (var i = 0; i < fileModel.count; i++) {
                                            var existingItem = fileModel.get(i)
                                            if (existingItem && existingItem.fileName === currentName && i !== index) {
                                                hasConflict = true
                                                break
                                            }
                                        }
                                        
                                        if (hasConflict) {
                                            // 新增文件时，如果重复，删除该项
                                            fileModel.remove(index)
                                        } else {
                                            fileItem.finalizeRename()
                                        }
                                    } else if (fileItem.renaming) {
                                        var currentName = (renameInput.text || "").trim()
                                        if (!currentName) {
                                            // 重命名时名称为空，恢复原名
                                            renameInput.text = fileName
                                            fileItem.editedName = fileName
                                            fileItem.renaming = false
                                            return
                                        }
                                        
                                        // 确保文件名以.py结尾
                                        if (!currentName.toLowerCase().endsWith('.py')) {
                                            currentName = currentName + '.py'
                                        }
                                        
                                        // 检查是否与现有文件重复
                                        var hasConflict = false
                                        for (var i = 0; i < fileModel.count; i++) {
                                            var existingItem = fileModel.get(i)
                                            if (existingItem && existingItem.fileName === currentName && i !== index) {
                                                hasConflict = true
                                                break
                                            }
                                        }
                                        
                                        if (hasConflict) {
                                            // 重命名时如果发现重复，恢复到原来的名称
                                            renameInput.text = fileName
                                            fileItem.editedName = fileName
                                            fileItem.renaming = false
                                        } else {
                                            fileItem.finalizeRename()
                                        }
                                    }
                                }
                            }
                        }
                        Text {
                            visible: !fileItem.renaming && !isNew
                            text: fileName
                            color: selected ? "#2B99FF" : "#FFF"
                            font.family: "微软雅黑"
                            font.pixelSize: 14
                            elide: Text.ElideRight
                            verticalAlignment: Text.AlignVCenter
                            Layout.alignment: Qt.AlignVCenter
                            Layout.fillWidth: true
                        }
                        Rectangle
                        {
                            width:24
                            height:24
                            Layout.alignment: Qt.AlignVCenter
                            color:editFileMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                            radius:4
                            visible: perFileMouse.containsMouse && !fileItem.renaming && !isNew && fileName && fileName.toLowerCase().endsWith('.py')
                            Image
                            {
                                source: "../../image/icon-edit.png"
                                width:16
                                height:16
                                anchors.centerIn:parent
                            }
                            MouseArea
                            {
                                id:editFileMouse
                                anchors.fill:parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: {
                                    fileItem.renaming = true
                                    fileItem.editedName = fileName
                                    renameInput.text = fileName
                                    renameInput.forceActiveFocus()
                                    renameInput.selectAll()
                                }
                            }
                        }
                        Rectangle
                        {
                            width:24
                            height:24
                            Layout.alignment: Qt.AlignVCenter
                            color:deleteFileMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.1) : "transparent"
                            radius:4
                            visible: perFileMouse.containsMouse && !fileItem.renaming && !isNew && fileName && fileName.toLowerCase().endsWith('.py')
                            Image
                            {
                                source: "../../image/icon-delete.png"
                                width:16
                                height:16
                                anchors.centerIn:parent
                            }
                            MouseArea
                            {
                                id:deleteFileMouse
                                anchors.fill:parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: {
                                    if (isNew) {
                                        fileModel.remove(index)
                                        return
                                    }
                                    if (!filePath) return
                                    // Show confirmation dialog
                                    deleteConfirmDialog.fileToDelete = filePath
                                    deleteConfirmDialog.fileIndexToDelete = index
                                    deleteConfirmDialog.open()
                                }
                            }
                        }
                    }
                }
            }
            ScrollBar.vertical:ScrollBar
            {
                id:vbar
                hoverEnabled: true
                interactive: true
                policy: ScrollBar.AsNeeded
                width: 10
                background: null
                contentItem: Rectangle {
                    visible: parent.size < 1.0 && parent.policy !== ScrollBar.AlwaysOff
                    color: vbar.pressed ? "#505050" : (vbar.hovered ? Qt.rgba(1, 1, 1, 0.4) : Qt.rgba(1, 1, 1, 0.3))
                    radius: width / 2
                }                        
            }
        }
        Item { height: 10 }
        Rectangle
        {
            width:parent.width -48
            height:36
            color:applyMouse.containsMouse ? "#1A68FF" : "#0057FF"
            anchors.horizontalCenter:parent.horizontalCenter
            radius:6
            scale:applyMouse.containsMouse ? 1.03: 1.0
            Behavior on scale
            {
                NumberAnimation
                {
                    duration: 200
                }
            }
            Behavior on color
            {
                ColorAnimation
                {
                    duration: 200
                }
            }
            Text
            {
                text:qsTr("Apply")
                color:"#FFF"
                font.family:"微软雅黑"
                font.pixelSize:14
                anchors.centerIn:parent
            }
            MouseArea
            {
                id:applyMouse
                anchors.fill:parent
                hoverEnabled:true
                cursorShape:Qt.PointingHandCursor
                onClicked:
                {
                    fileManagerRoot.checkCustomAlgorithm()
                }
            }
        }
    } 
    Timer {
        id: focusDelayTimer
        interval: 50
        repeat: false
        property int targetRow: -1
        onTriggered: {
            if (targetRow < 0 || targetRow >= fileModel.count) return
            for (var i = 0; i < fileModel.count; i++) fileModel.setProperty(i, 'isSelected', i === targetRow)
            fileListView.currentIndex = targetRow
            fileListView.positionViewAtIndex(targetRow, ListView.Center)
            var item = fileListView.itemAtIndex ? fileListView.itemAtIndex(targetRow) : null
            if (item && item.requestFocusForRename) {
                item.requestFocusForRename()
            } else {
                // Retry if still null
                start()
            }
        }
    }

    Connections {
        target: codeEditorRoot
        function onFocusNewItem(row) {
            focusDelayTimer.targetRow = row
            focusDelayTimer.start()
        }
    }

    // 删除文件确认对话框
    Dialog {
        id: deleteConfirmDialog
        parent: codeEditorRoot
        x: (codeEditorRoot.width - width) / 2
        y: (codeEditorRoot.height - height) / 2
        width: 400
        height: 200
        modal: true
        closePolicy: Popup.CloseOnEscape

        property string fileToDelete: ""
        property int fileIndexToDelete: -1

        onAccepted: {
            if (fileToDelete && fileIndexToDelete >= 0) {
                var ok = backend && backend.deleteFile(fileToDelete)
                if (ok) {
                    // Close open tab if this file is open
                    for (var i = 0; i < openFiles.length; i++) {
                        if (openFiles[i].path === fileToDelete) {
                            closeTab(i)
                            break
                        }
                    }
                    fileModel.remove(fileIndexToDelete)
                }
            }
            fileToDelete = ""
            fileIndexToDelete = -1
        }

        onRejected: {
            fileToDelete = ""
            fileIndexToDelete = -1
        }
        background: Rectangle
        {
            Image
            {
                id:deleteBackImg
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
                id: deleteBackMask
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
                source: deleteBackImg
                maskSource: deleteBackMask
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
                anchors.fill:parent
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
                        text: qsTr("Delete File") // 删除文件
                        color: "#FFF"
                        anchors.left:parent.left
                        anchors.leftMargin:32+16
                        anchors.verticalCenter:parent.verticalCenter
                    }
                }
                Text {
                    id: deleteConfirmText
                    text: qsTr("Are you sure you want to delete '%1'? This action cannot be undone.").arg(deleteConfirmDialog.fileToDelete.split('/').pop())
                    font.family: "微软雅黑"
                    font.pixelSize: 14
                    color: "#FFF"
                    wrapMode: Text.Wrap
                    width: parent.width -40
                    anchors.horizontalCenter: parent.horizontalCenter
                    horizontalAlignment: Text.AlignLeft
                }
                Item
                {
                    width: parent.width
                    height: parent.height - 40 - 32 - 10 - 10 -10 - 16 - deleteConfirmText.implicitHeight - 20
                }
                Row {
                    spacing: 20
                    anchors.right:parent.right
                    anchors.rightMargin: 20

                    Rectangle {
                        width: 80
                        height: 32
                        color: deleteCancelMouse.containsMouse ? Qt.rgba(255/255,255/255,255/255,0.15) : "transparent"
                        border.color: Qt.rgba(255/255,255/255,255/255,0.36)
                        border.width: 1
                        radius: 6
                        scale: deleteCancelMouse.containsMouse? 1.02 : 1.0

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
                            text: qsTr("Cancel") // 取消
                            font.family: "微软雅黑"
                            font.pixelSize: 14
                            color: "#FFF"
                            anchors.centerIn: parent
                        }

                        MouseArea {
                            id: deleteCancelMouse
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                deleteConfirmDialog.reject()
                            }
                        }
                    }

                    Rectangle {
                        width: 80
                        height: 32
                        color: deleteConfirmMouse.containsMouse ? "#1A68FF" : "#0057FF"
                        radius: 6
                        scale: deleteConfirmMouse.containsMouse? 1.02 : 1.0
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
                            text: qsTr("Delete") // 删除
                            font.family: "微软雅黑"
                            font.pixelSize: 14
                            color: "#FFF"
                            anchors.centerIn: parent
                        }

                        MouseArea {
                            id: deleteConfirmMouse
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: {
                                deleteConfirmDialog.accept()
                            }
                        }
                    }
                }
            }
        }
    }
}
