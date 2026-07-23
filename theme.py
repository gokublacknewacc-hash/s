from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication

ACCENTS = {
    "blue": "#4f8cff",
    "purple": "#9b6cff",
    "green": "#32d583",
    "orange": "#ff9f43",
    "red": "#ff5c5c",
}

def apply_theme(app: QApplication, accent="blue", scale=1.0):
    a = ACCENTS.get(accent, ACCENTS["blue"])
    app.setStyleSheet(f"""
    QWidget {{ background:#101318; color:#e8ecf1; font-size:{int(14*scale)}px; }}
    QMainWindow {{ background:#0c0f14; }}
    QFrame#Card {{ background:#171c24; border:1px solid #252c37; border-radius:{int(14*scale)}px; }}
    QPushButton {{ background:#202734; border:1px solid #303949; border-radius:{int(9*scale)}px; padding:8px 14px; }}
    QPushButton:hover {{ border-color:{a}; }}
    QPushButton#Emergency {{ background:#b42318; border:none; font-weight:700; }}
    QPushButton#Emergency:hover {{ background:#d92d20; }}
    QLineEdit, QSpinBox, QComboBox {{ background:#0e1218; border:1px solid #303949; border-radius:8px; padding:7px; }}
    QTabWidget::pane {{ border:1px solid #252c37; border-radius:10px; }}
    QTabBar::tab {{ padding:9px 14px; }}
    QTabBar::tab:selected {{ color:{a}; border-bottom:2px solid {a}; }}
    QCheckBox::indicator:checked {{ background:{a}; }}
    """)
