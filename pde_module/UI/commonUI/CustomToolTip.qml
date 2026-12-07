import QtQuick
import QtQuick.Controls
Item {
    id: root
    width: bubble.width
    height: bubble.height
    transformOrigin: Item.Center
    opacity: 0
    scale: 0.95

    property string text: "暂无提示信息"
    property color backgroundColor: "#333333"
    property color textColor: "white"
    property int borderRadius: 4
    property int borderWidth: 1
    property color borderColor: "transparent"

    // 三角指示器位置 (0: 上, 1: 右, 2: 下, 3: 左)
    property int arrowPosition: 0
    property int arrowOffset: 20
    property int arrowSize: 10

    // 弹出/收起动画（基于可见性）
    states: [
        State {
            name: "shown"
            when: root.visible
            PropertyChanges { target: root; opacity: 1; scale: 1 }
        },
        State {
            name: "hidden"
            when: !root.visible
            PropertyChanges { target: root; opacity: 0; scale: 0.95 }
        }
    ]

    transitions: [
        Transition {
            from: "hidden"; to: "shown"
            ParallelAnimation {
                NumberAnimation { target: root; property: "opacity"; duration: 140; easing.type: Easing.OutQuad }
                NumberAnimation { target: root; property: "scale"; duration: 160; easing.type: Easing.OutBack }
            }
        },
        Transition {
            from: "shown"; to: "hidden"
            ParallelAnimation {
                NumberAnimation { target: root; property: "opacity"; duration: 100; easing.type: Easing.InQuad }
                NumberAnimation { target: root; property: "scale"; duration: 100; easing.type: Easing.InQuad }
            }
        }
    ]

    Rectangle {
        id: bubble
        width: Math.min(bubbleContent.implicitWidth + 10, 300)
        height: bubbleContent.implicitHeight + 10
        color: backgroundColor
        radius: borderRadius
        border.width: borderWidth
        border.color: borderColor        
        // 气泡内容
        Text {
            id: bubbleContent
            anchors.centerIn: parent
            text: root.text
            color: textColor
            width: parent.width
            font.pixelSize: 14
            wrapMode: Text.Wrap
            horizontalAlignment: Text.AlignLeft
            padding: 5
            leftPadding: 10
        }

        // 三角指示器
        Canvas {
            id: arrow
            width: arrowSize * 2
            height: arrowSize * 2
            contextType: "2d"

            onPaint: {
                var ctx = getContext("2d")
                ctx.reset()
                ctx.fillStyle = backgroundColor
                ctx.strokeStyle = borderColor
                ctx.lineWidth = borderWidth

                ctx.beginPath()

                switch(arrowPosition) {
                case 0: // 上
                    ctx.moveTo(arrowSize, 0)
                    ctx.lineTo(0, arrowSize)
                    ctx.lineTo(arrowSize * 2, arrowSize)
                    break
                case 1: // 右
                    ctx.moveTo(arrowSize, 0)
                    ctx.lineTo(0, arrowSize)
                    ctx.lineTo(arrowSize, arrowSize * 2)
                    break
                case 2: // 下
                    ctx.moveTo(0, 0)
                    ctx.lineTo(arrowSize, arrowSize)
                    ctx.lineTo(arrowSize * 2, 0)
                    break
                case 3: // 左
                    ctx.moveTo(0, arrowSize)
                    ctx.lineTo(arrowSize, 0)
                    ctx.lineTo(arrowSize, arrowSize * 2)
                    break
                }

                ctx.closePath()
                ctx.fill()
                ctx.stroke()
            }
        }

        // 根据箭头位置调整位置
        states: [
            State {
                name: "top"
                when: arrowPosition === 0
                PropertyChanges {
                    target: arrow
                    anchors.bottom: parent.top
                    anchors.bottomMargin: -arrowSize
                    anchors.horizontalCenterOffset: arrowOffset
                    anchors.horizontalCenter: parent.horizontalCenter
                    rotation: 0
                }
            },
            State {
                name: "right"
                when: arrowPosition === 1
                PropertyChanges {
                    target: arrow
                    anchors.left: parent.right
                    anchors.leftMargin: -arrowSize
                    anchors.verticalCenterOffset: arrowOffset
                    anchors.verticalCenter: parent.verticalCenter
                    rotation: 180
                }
            },
            State {
                name: "bottom"
                when: arrowPosition === 2
                PropertyChanges {
                    target: arrow
                    anchors.top: parent.bottom
                    anchors.topMargin:-1
                    anchors.horizontalCenterOffset: arrowOffset
                    anchors.horizontalCenter: parent.horizontalCenter
                    rotation: 0
                }
            },
            State {
                name: "left"
                when: arrowPosition === 3
                PropertyChanges {
                    target: arrow
                    anchors.right: parent.left
                    anchors.rightMargin: -arrowSize-1
                    anchors.verticalCenterOffset: arrowOffset
                    anchors.verticalCenter: parent.verticalCenter
                    rotation: 0
                }
            }
        ]
        
    }  
}
