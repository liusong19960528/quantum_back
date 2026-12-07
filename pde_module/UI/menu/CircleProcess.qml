import QtQuick
import QtQuick.Controls

Item {
    id: root
    width: 250
    height: 250
    
    property real value: 0       // 进度值 0-100
    property int lineWidth: 20    // 圆环宽度
    property color backgroundColor: "#e6e6e6" // 背景颜色
    property color progressColor: "#0057FF"   // 进度条颜色
    
    // 计算进度角度（0-100 转换为 0-359.9 度）
    function calculateAngle(value) {
        return Math.min(value * 3.6, 359.9)
    }

    // 背景圆环
    Canvas {
        id: backgroundCanvas
        anchors.fill: parent
        
        onPaint: {
            var ctx = getContext("2d")
            ctx.reset()
            
            // 绘制背景圆环
            ctx.beginPath()
            ctx.strokeStyle = Qt.rgba(255/255,255/255,255/255,0.3)
            ctx.lineWidth = root.lineWidth
            ctx.arc(width/2, height/2, width/2 - root.lineWidth, 0, Math.PI * 2)
            ctx.stroke()
        }
    }

    // 进度圆环
    Canvas {
        id: progressCanvas
        anchors.fill: parent
        
        onPaint: {
            var ctx = getContext("2d")
            ctx.reset()
            
            // 计算起始角度（从顶部开始）
            var startAngle = -Math.PI/2
            var endAngle = startAngle + (calculateAngle(value) * Math.PI / 180)
            
            // 绘制进度弧线
            ctx.beginPath()
            ctx.strokeStyle = progressColor
            ctx.lineWidth = root.lineWidth
            ctx.arc(width/2, height/2, width/2 - root.lineWidth, 
                   startAngle, endAngle)
            ctx.stroke()
        }
    }

    // 百分比文字
    Text {
        anchors.centerIn: parent
        text: Math.round(value) + "%"
        font.pixelSize: 40
        color: "#FFF"
    }

    // 值变化时重绘
    onValueChanged: 
    {             
        progressCanvas.requestPaint()
    }
    
    // 动画效果（可选）
    Behavior on value {
        NumberAnimation { duration: 500 }
    }
}