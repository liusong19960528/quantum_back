import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../common"

Popup {
    id: customMenu
    property var menuItemModel: []
    property color backGroundColor: "#000000"
    property color borderColor: Qt.rgba(1, 1, 1, 0.2)
    property int borderRadius: 6
    property color textColor: "#FFFFFF"
    property color textHoverColor: "#FFFFFF"
    property color menuBackgroundColor: "#000000"
    property color menuItemHoverColor: Qt.rgba(1, 1, 1, 0.1)
    property color separatorColor: "#4A5568"
    property int fontSize: 14
    property int menuItemHeight: 40
    property int menuItemWidth: 0
    property int separatorHeight: 1

    property int currentIndex: -1
    property var currentActiveSubMenu: null
    property bool isKeyNavigating: false

    signal itemClicked(string itemText, string operateType)

    height: menuContent.implicitHeight + padding * 2
    width: Math.max(200 + 8, menuContent.maxItemWidth + 8)
    modal: false
    closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside
    padding: 4
    focus: true

    onClosed: {
        if (currentActiveSubMenu) {
            currentActiveSubMenu.close();
            currentActiveSubMenu = null;
        }
        currentIndex = -1;
        isKeyNavigating = false;
        for (let i = 0; i < menuContent.children.length; i++) {
            const child = menuContent.children[i];
            if (child.objectName === "menuItemInfo") {
                child.setHighlighted(false);
            }
        }
    }

    background: Rectangle {
        color: backGroundColor
        border.color: borderColor
        border.width: 1
        radius: borderRadius
    }

    function navigateUp() {
        if (menuItemModel.length === 0)
            return;
        do {
            currentIndex = currentIndex <= 0 ? menuItemModel.length - 1 : currentIndex - 1;
        } while (menuItemModel[currentIndex].separator)

        updateHighlight();
    }

    function navigateDown() {
        if (menuItemModel.length === 0)
            return;
        do {
            currentIndex = currentIndex >= menuItemModel.length - 1 ? 0 : currentIndex + 1;
        } while (menuItemModel[currentIndex].separator)

        updateHighlight();
    }

    function updateHighlight() {
        for (let i = 0; i < menuContent.children.length; i++) {
            const child = menuContent.children[i];
            if (child.objectName === "menuItemInfo") {
                child.setHighlighted(i === currentIndex);
            }
        }
    }

    function openSubMenu(index) {
        if (index < 0 || index >= menuContent.children.length)
            return;
        const menuItem = menuContent.children[index];
        if (menuItem.objectName === "menuItemInfo") {
            menuItem.openSubMenu();
        }
    }
    MenuContent {
        id: menuContent
    }

    component MenuContent: Column {
        id: menuContentCol
        property real maxItemWidth: 200

        Repeater {
            model: customMenu.menuItemModel
            delegate: MenuItem {
                id: menuItemInfo
                objectName: "menuItemInfo"

                width: customMenu.menuItemWidth !== 0 ? customMenu.menuItemWidth - 8 : Math.max(200, menuContent.maxItemWidth)
                height: modelData.separator ? customMenu.separatorHeight : customMenu.menuItemHeight
                itemIndex: index

                Component.onCompleted: {
                    menuContentCol.updateMaxWidth();
                }
            }
        }

        function updateMaxWidth() {
            let max = 0;
            for (let i = 0; i < children.length; ++i) {
                const child = children[i];
                if (child.objectName === "menuItemInfo" && !child.isSeparator) {
                    child.calculateImplicitWidth();
                    max = Math.max(max, child.implicitWidth);
                }
            }
            menuContentCol.maxItemWidth = max;
        }
    }

    component MenuItem: Item {
        id: menuItem

        property int itemIndex: -1
        property bool isHighlighted: false
        property bool isSeparator: modelData.separator || false

        Rectangle {
            visible: isSeparator
            width: parent.width
            height: parent.height
            color: "transparent"

            Rectangle {
                anchors.centerIn: parent
                width: parent.width - 24
                height: 1
                color: customMenu.separatorColor
            }
        }

        Rectangle {
            id: menuItemRect
            visible: !isSeparator
            width: parent.width
            height: parent.height
            color: {
                if (isHighlighted)
                    return customMenu.menuItemHoverColor;
                if (menuItemMouse.containsMouse && !customMenu.isKeyNavigating)
                    return customMenu.menuItemHoverColor;
                return "transparent";
            }
            radius: 4

            RowLayout {
                anchors.fill: parent
                anchors.leftMargin: 12
                anchors.rightMargin: 12
                spacing: 8

                Text {
                    id: menuItemText
                    text: modelData.itemText || ""
                    font.pixelSize: customMenu.fontSize
                    color: customMenu.textColor
                    elide: Text.ElideRight
                    font.family: LanguageManager.fontFamily
                    Layout.fillWidth: true
                    Layout.maximumWidth: 1000
                }

                Image {
                    id: menuItemIcon
                    width: 14
                    height: 14
                    visible: modelData.subMenu || false
                    source: "qrc:/image/rpush.png"
                }
            }
        }

        MouseArea {
            id: menuItemMouse
            anchors.fill: parent
            hoverEnabled: true
            enabled: !isSeparator

            onClicked: mouse => {
                if (!modelData.subMenu) {
                    customMenu.itemClicked(modelData.itemText, modelData.operateType);
                    customMenu.close();
                }
            }

            onEntered: {
                if (!customMenu.isKeyNavigating) {
                    customMenu.currentIndex = itemIndex;
                    customMenu.updateHighlight();
                }

                if (modelData.subMenu) {
                    openSubMenu();
                } else {
                    closeOtherSubMenus();
                }
            }

            onPositionChanged: {
                customMenu.isKeyNavigating = false;
            }
        }

        function openSubMenu() {
            closeOtherSubMenus();

            const component = Qt.createComponent("./CustomMenu.qml");
            if (component.status === Component.Ready) {
                const newSubMenu = component.createObject(menuItem, {
                    "x": menuItem.width - 4,
                    "y": 4,
                    "closePolicy": Popup.NoAutoClose,
                    "menuItemModel": modelData.subMenuModel
                });

                newSubMenu.itemClicked.connect((itemText, operateType) => {
                    customMenu.itemClicked(itemText, operateType);
                    customMenu.close();
                });

                newSubMenu.closed.connect(() => {
                    if (customMenu.currentActiveSubMenu === newSubMenu) {
                        customMenu.currentActiveSubMenu = null;
                    }
                    newSubMenu.destroy();
                });

                newSubMenu.open();
                customMenu.currentActiveSubMenu = newSubMenu;
            }
        }

        function closeOtherSubMenus() {
            if (customMenu.currentActiveSubMenu) {
                customMenu.currentActiveSubMenu.close();
                customMenu.currentActiveSubMenu = null;
            }
        }

        function setHighlighted(highlighted) {
            isHighlighted = highlighted;
        }

        function calculateImplicitWidth() {
            if (isSeparator) {
                implicitWidth = 100;
                return;
            }
            implicitWidth = menuItemText.implicitWidth + (menuItemIcon.visible ? menuItemIcon.width : 0) + 20 + 8;
        }
    }
}
