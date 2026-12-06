import QtQuick

Rectangle {
    property int stage
    color: "#0a101c"

    Image {
        anchors.fill: parent
        source: "file:///usr/share/backgrounds/IndraOS/fundo-kde.png"
        fillMode: Image.PreserveAspectCrop
    }
    Image {
        anchors.centerIn: parent
        width: Math.min(parent.width, parent.height) * 0.18
        height: width
        fillMode: Image.PreserveAspectFit
        source: "file:///usr/share/indraos/avatar.png"
        smooth: true
    }
}
