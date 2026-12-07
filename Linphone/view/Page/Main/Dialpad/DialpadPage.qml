/*
 * Gastecom - pestaña "Teclado" fija (2026-11-11), igual que en iOS
 * (DialpadView.swift) y Android (DialpadViewModel.kt).
 *
 * Campo con el número + el teclado numérico de siempre (NumericPad, el mismo
 * del panel de llamada). Se puede marcar con el ratón o tecleando. Llamar pasa
 * por UtilsCpp.createCall(), así que aplica el bloqueo de emergencias (CNMC)
 * de ToolModel::createCall como cualquier otra llamada.
 */
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls.Basic as Control

import Linphone
import UtilsCpp
import "qrc:/qt/qml/Linphone/view/Control/Tool/Helper/utils.js" as Utils

FocusScope {
	id: mainItem

	function call() {
		var number = numberField.text.trim()
		if (number.length === 0) return
		UtilsCpp.createCall(number)
		numberField.text = ""
	}

	onActiveFocusChanged: if (activeFocus) numberField.forceActiveFocus()

	ColumnLayout {
		anchors.fill: parent
		anchors.margins: Utils.getSizeWithScreenRatio(24)
		spacing: Utils.getSizeWithScreenRatio(16)

		Text {
			text: "Teclado"
			font {
				pixelSize: Typography.h2.pixelSize
				weight: Typography.h2.weight
			}
		}

		Item { Layout.fillHeight: true }

		Control.TextField {
			id: numberField
			Layout.alignment: Qt.AlignHCenter
			Layout.preferredWidth: Utils.getSizeWithScreenRatio(320)
			horizontalAlignment: Text.AlignHCenter
			font.pixelSize: Utils.getSizeWithScreenRatio(28)
			color: DefaultStyle.main2_600
			placeholderText: "Número o extensión"
			placeholderTextColor: DefaultStyle.main2_400
			// Solo lo que se puede marcar: cifras, *, #, + y letras (por si es una URI SIP).
			validator: RegularExpressionValidator { regularExpression: /[0-9*#+a-zA-Z@._\-:]*/ }
			background: Rectangle {
				color: "transparent"
				border.width: 0
				Rectangle {
					anchors.left: parent.left
					anchors.right: parent.right
					anchors.bottom: parent.bottom
					height: 1
					color: DefaultStyle.main2_300
				}
			}
			onAccepted: mainItem.call()
			Keys.onPressed: (event) => {
				if (event.key === Qt.Key_Enter) {
					mainItem.call()
					event.accepted = true
				}
			}
		}

		NumericPad {
			id: numericPad
			Layout.alignment: Qt.AlignHCenter
			Layout.topMargin: Utils.getSizeWithScreenRatio(20)
			lastRowVisible: true
			onButtonPressed: (text) => {
				numberField.insert(numberField.cursorPosition, text)
				numberField.forceActiveFocus()
			}
			onWipe: {
				if (numberField.cursorPosition > 0)
					numberField.remove(numberField.cursorPosition - 1, numberField.cursorPosition)
			}
			onLaunchCall: mainItem.call()
		}

		Item { Layout.fillHeight: true }
	}
}
