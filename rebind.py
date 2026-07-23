from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLineEdit, QPushButton
from app.core.keys import normalize_key_name

class RebindWidget(QWidget):
    changed = Signal(str)

    def __init__(self, value="SPACE", parent=None):
        super().__init__(parent)
        self.waiting = False
        self.edit = QLineEdit(normalize_key_name(value))
        self.edit.setReadOnly(True)
        self.button = QPushButton("Rebind")
        self.button.clicked.connect(self.begin)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0,0,0,0)
        layout.addWidget(self.edit)
        layout.addWidget(self.button)
        self.setFocusPolicy(Qt.StrongFocus)

    def begin(self):
        self.waiting = True
        self.edit.setText("Press any key...")
        self.button.setText("Press a key...")
        self.setFocus()
        self.grabKeyboard()

    def keyPressEvent(self, event):
        if not self.waiting:
            return super().keyPressEvent(event)
        if event.key() in (Qt.Key_Shift, Qt.Key_Control, Qt.Key_Alt, Qt.Key_Meta):
            return
        key = self._name(event)
        if not key:
            return
        self.waiting = False
        self.releaseKeyboard()
        self.edit.setText(key)
        self.button.setText("Rebind")
        self.changed.emit(key)

    def _name(self, event):
        k = event.key()
        special = {
            Qt.Key_Space:"SPACE", Qt.Key_Return:"ENTER", Qt.Key_Enter:"ENTER",
            Qt.Key_Escape:"ESC", Qt.Key_Tab:"TAB", Qt.Key_Backspace:"BACKSPACE",
            Qt.Key_Delete:"DELETE", Qt.Key_Insert:"INSERT",
            Qt.Key_Left:"LEFT", Qt.Key_Right:"RIGHT", Qt.Key_Up:"UP", Qt.Key_Down:"DOWN",
        }
        if k in special: return special[k]
        if Qt.Key_A <= k <= Qt.Key_Z: return chr(k)
        if Qt.Key_0 <= k <= Qt.Key_9: return chr(k)
        if Qt.Key_F1 <= k <= Qt.Key_F24: return f"F{k - Qt.Key_F1 + 1}"
        return event.text().upper() if event.text() else None

    def value(self):
        return self.edit.text()
