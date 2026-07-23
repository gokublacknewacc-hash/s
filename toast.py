from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QLabel

class Toast(QLabel):
    def __init__(self, parent, message, kind="info"):
        super().__init__(message, parent)
        self.setObjectName("Toast")
        self.setStyleSheet("QLabel#Toast { background:#202734; border:1px solid #3b4657; border-radius:10px; padding:10px 16px; }")
        self.adjustSize()
        self.show()
        QTimer.singleShot(2500, self.deleteLater)
