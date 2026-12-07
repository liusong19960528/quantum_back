import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../../UI/commonUI"
Item {
    signal curValueChanged(string valueInfo)
    signal previewLatex()
    property string titleName: "--"
    property string operateType: "textInput"
    property string operateIcon: "--"
    property string msgTip: ""
    property int titleSpacing: 8
    property string value: "--"
    property int valueHeight: 32
    property int titlePixelSize: 14
    property int titleFontWeight: Font.Normal
    property string placeholder: ""
    property string regex: ""
    property bool forceError: false 
    property string latexImagePath: ""

    ColumnLayout {
        anchors.fill: parent
        spacing: titleSpacing
        Item
        {
            Layout.fillWidth: true
            height:titleNameText.implicitHeight        
            Text 
            {
                id:titleNameText
                text: titleName
                color: "#FFFFFF"
                font {
                    family: "微软雅黑"
                    pixelSize: titlePixelSize
                    weight: titleFontWeight
                } 
                anchors.left:parent.left              
            }
            Rectangle
            {
                visible: operateType === "latexDisplay"
                width:24
                height:24
                anchors.right:parent.right
                anchors.verticalCenter:parent.verticalCenter
                color:previewLatexMouse.containsMouse? Qt.rgba(1,1,1,0.1) : "transparent"
                radius: 4
                Image
                {
                    width:14
                    height:14
                    anchors.centerIn:parent
                    source:"../../image/icon-preview.png"
                }
                MouseArea
                {
                    id:previewLatexMouse
                    anchors.fill:parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor                   
                    onClicked: {
                        previewLatex()    
                    }
                }
            }
        }       
        Loader {
            Layout.fillWidth: true
            height: valueHeight
            sourceComponent: operateType === "textInput" ? inputComponnet : displayComponent
        }
        Item {
            Layout.fillHeight: true
        }
    }

    Component {
        id: inputComponnet
        Rectangle {
            property bool inputError: false
            anchors.fill: parent
            radius: 6
            color: Qt.rgba(1, 1, 1, 0.1)
            border.color: if(inputError || forceError)
            {             
                return "#FF4D4F"
            }
            else
            {
                return input.activeFocus ?"#0057FF" :"transparent"
            }
            border.width: 1
            TextField {
                id: input
                text: value
                color: "#FFF"
                font {
                    family: "微软雅黑"
                    pixelSize: 14
                    weight: Font.Normal
                }
                placeholderText: placeholder
                placeholderTextColor: Qt.rgba(255/255,255/255,255/255,0.3)
                anchors {
                    fill: parent
                    leftMargin: 12
                    rightMargin: 12
                }
                verticalAlignment: Text.AlignVCenter
                background: Rectangle {
                    color: "transparent"
                }
                onTextChanged: {
                    // 当用户开始输入时，清除强制错误状态
                    if (forceError && input.text.length > 0) {
                        forceError = false;
                    }
                    
                    if (regex) {
                        var re = new RegExp(regex);
                        if (re.test(input.text)) {
                            input.color = "#FFF";
                            inputError = false;
                        } else {
                            input.color = "#ff4444";
                            inputError = true;
                        }
                    }                   
                    if (input.text !== value) {
                        curValueChanged(input.text);
                    }
                }
            }
            Text {
                text: msgTip
                visible: msgTip !== "" && inputError
                color: "#FF4D4F"
                font {
                    family: "微软雅黑"
                    pixelSize: 12
                    weight: Font.Medium
                }
                anchors.top: parent.bottom
                anchors.topMargin: 0
                anchors.left: parent.left
            }
        }
    }  
    Component {
        id: displayComponent
        Rectangle {
            radius: 6
            color: Qt.rgba(1, 1, 1, 0.1)      
            ScrollView {
                id: scrollView
                anchors.fill: parent
                anchors.margins: 2
                
                wheelEnabled: false
                ScrollBar.vertical.policy: ScrollBar.AlwaysOff
                ScrollBar.horizontal.policy: ScrollBar.AsNeeded
                contentWidth: latexImageContainer.width
                              
                Item {
                    id: latexImageContainer                
                    width: Math.max(latexImage.implicitWidth, scrollView.width)
                    height: scrollView.height                 
                    Image {
                        id: latexImage
                        source: latexImagePath ? "file:///" + latexImagePath : ""
                        visible: latexImagePath !== ""
                        asynchronous: true
                        antialiasing: false
                        smooth: false
                        cache: true                        
                        anchors.centerIn: parent
                    }
                }
            }                   
        }
    }
     
    function updateLatexImage(filePath, optionType)
    {      
        latexImagePath = filePath
    }
    function initValueInfo()
    {
        value = ""
        forceError = false
    }       
}