/*
    GNUTUX OS — Plasma login splash (black and gold), installed into the
    org.gnutux.* global themes by files/scripts/branding.sh.
    Plasma sets "stage" from 1 to 6 while the session starts.
    SPDX-License-Identifier: GPL-2.0-or-later
*/

import QtQuick

Rectangle {
    id: root
    color: "black"

    property int stage

    onStageChanged: {
        if (stage == 2) {
            fadeIn.running = true;
        }
    }

    Image {
        anchors.fill: parent
        source: "images/background.png"
        fillMode: Image.PreserveAspectCrop
        asynchronous: true
    }

    Item {
        id: content
        anchors.fill: parent
        opacity: 0

        Column {
            anchors.centerIn: parent
            spacing: Math.round(root.height * 0.03)

            Image {
                id: logo
                anchors.horizontalCenter: parent.horizontalCenter
                readonly property int size: Math.round(Math.min(root.width, root.height) * 0.2)
                source: "images/logo.png"
                sourceSize.width: size
                sourceSize.height: size
                asynchronous: true
            }

            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: "GNUTUX OS"
                color: "#f2c230"
                font.family: "Noto Sans"
                font.bold: true
                font.pixelSize: Math.round(logo.size * 0.28)
            }

            Rectangle {
                id: track
                anchors.horizontalCenter: parent.horizontalCenter
                width: Math.round(logo.size * 1.6)
                height: Math.max(4, Math.round(logo.size * 0.03))
                radius: height / 2
                color: "#33ffffff"

                Rectangle {
                    height: parent.height
                    radius: parent.radius
                    color: "#d9aa2a"
                    width: parent.width * Math.min(1, Math.max(root.stage, 1) / 6)
                    Behavior on width {
                        NumberAnimation { duration: 400; easing.type: Easing.OutCubic }
                    }
                }
            }
        }
    }

    OpacityAnimator {
        id: fadeIn
        target: content
        from: 0
        to: 1
        duration: 600
        easing.type: Easing.InOutQuad
    }
}
