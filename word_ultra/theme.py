"""Thèmes clair et sombre de Word Ultra V2 (feuilles de style Qt)."""

LIGHT_QSS = """
* { font-size: 10pt; }
QMainWindow, QDialog { background: #f3f3f3; }
QMenuBar { background: #f3f3f3; }
QToolBar {
    background: #f3f3f3; border: none; border-bottom: 1px solid #d0d0d0;
    padding: 2px; spacing: 2px;
}
QToolButton {
    background: transparent; border: 1px solid transparent;
    border-radius: 4px; padding: 3px 6px; color: #1f1f1f;
}
QToolButton:hover { background: #e2eefc; border-color: #9ec7f0; }
QToolButton:pressed, QToolButton:checked {
    background: #cfe4fb; border-color: #6fa8dc;
}
QToolButton::menu-indicator { image: none; }
QComboBox, QDoubleSpinBox, QSpinBox, QLineEdit {
    background: #ffffff; border: 1px solid #c6c6c6; border-radius: 3px;
    padding: 2px 4px; color: #1f1f1f; min-height: 20px;
}
QComboBox:hover, QDoubleSpinBox:hover, QSpinBox:hover, QLineEdit:hover {
    border-color: #6fa8dc;
}
QComboBox::drop-down { border: none; width: 18px; }
QMenu { background: #ffffff; border: 1px solid #c6c6c6; color: #1f1f1f; }
QMenu::item { padding: 5px 26px 5px 10px; }
QMenu::item:selected { background: #cfe4fb; }
QMenu::separator { height: 1px; background: #d9d9d9; margin: 3px 6px; }
QTabBar::tab {
    background: #ececec; color: #444444; padding: 6px 18px;
    border: 1px solid #d0d0d0; border-bottom: none;
    border-top-left-radius: 4px; border-top-right-radius: 4px;
}
QTabBar::tab:selected { background: #ffffff; color: #1f6fd6; font-weight: bold; }
QTabBar::tab:hover { background: #e2eefc; }
QStatusBar { background: #ececec; color: #444444; border-top: 1px solid #d0d0d0; }
QStatusBar QLabel { padding: 0 8px; }
QPushButton {
    background: #ffffff; border: 1px solid #c6c6c6; border-radius: 3px;
    padding: 5px 14px; color: #1f1f1f;
}
QPushButton:hover { background: #e2eefc; border-color: #6fa8dc; }
QPushButton:default { background: #1f6fd6; color: white; border-color: #1a5cb5; }
QPushButton:default:hover { background: #3d84e0; }
QGroupBox { border: 1px solid #d0d0d0; border-radius: 4px; margin-top: 8px; }
QGroupBox::title { subcontrol-origin: margin; left: 8px; padding: 0 4px; }
QScrollBar:vertical { background: #f3f3f3; width: 12px; }
QScrollBar::handle:vertical { background: #c4c4c4; min-height: 30px; border-radius: 5px; }
QScrollBar::handle:vertical:hover { background: #9e9e9e; }
QScrollBar:horizontal { background: #f3f3f3; height: 12px; }
QScrollBar::handle:horizontal { background: #c4c4c4; min-width: 30px; border-radius: 5px; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; width: 0; }
QToolTip { background: #ffffff; color: #1f1f1f; border: 1px solid #c6c6c6; padding: 3px; }
"""

DARK_QSS = """
* { font-size: 10pt; }
QMainWindow, QDialog { background: #262626; }
QMenuBar { background: #262626; color: #dddddd; }
QToolBar {
    background: #2b2b2b; border: none; border-bottom: 1px solid #1a1a1a;
    padding: 2px; spacing: 2px;
}
QToolButton {
    background: transparent; border: 1px solid transparent;
    border-radius: 4px; padding: 3px 6px; color: #e4e4e4;
}
QToolButton:hover { background: #3a4c63; border-color: #52708f; }
QToolButton:pressed, QToolButton:checked {
    background: #46608a; border-color: #6f93bd;
}
QToolButton::menu-indicator { image: none; }
QComboBox, QDoubleSpinBox, QSpinBox, QLineEdit {
    background: #1f1f1f; border: 1px solid #454545; border-radius: 3px;
    padding: 2px 4px; color: #e4e4e4; min-height: 20px;
}
QComboBox:hover, QDoubleSpinBox:hover, QSpinBox:hover, QLineEdit:hover {
    border-color: #6f93bd;
}
QComboBox QAbstractItemView {
    background: #1f1f1f; color: #e4e4e4; selection-background-color: #46608a;
}
QComboBox::drop-down { border: none; width: 18px; }
QMenu { background: #1f1f1f; border: 1px solid #454545; color: #e4e4e4; }
QMenu::item { padding: 5px 26px 5px 10px; }
QMenu::item:selected { background: #46608a; }
QMenu::separator { height: 1px; background: #454545; margin: 3px 6px; }
QTabBar::tab {
    background: #303030; color: #aaaaaa; padding: 6px 18px;
    border: 1px solid #1a1a1a; border-bottom: none;
    border-top-left-radius: 4px; border-top-right-radius: 4px;
}
QTabBar::tab:selected { background: #262626; color: #6fa8dc; font-weight: bold; }
QTabBar::tab:hover { background: #3a4c63; color: #e4e4e4; }
QStatusBar { background: #303030; color: #bbbbbb; border-top: 1px solid #1a1a1a; }
QStatusBar QLabel { padding: 0 8px; }
QPushButton {
    background: #3a3a3a; border: 1px solid #555555; border-radius: 3px;
    padding: 5px 14px; color: #e4e4e4;
}
QPushButton:hover { background: #4a4a4a; border-color: #6f93bd; }
QPushButton:default { background: #1f6fd6; color: white; border-color: #1a5cb5; }
QGroupBox { border: 1px solid #454545; border-radius: 4px; margin-top: 8px; color: #dddddd; }
QGroupBox::title { subcontrol-origin: margin; left: 8px; padding: 0 4px; }
QScrollBar:vertical { background: #262626; width: 12px; }
QScrollBar::handle:vertical { background: #4d4d4d; min-height: 30px; border-radius: 5px; }
QScrollBar::handle:vertical:hover { background: #6a6a6a; }
QScrollBar:horizontal { background: #262626; height: 12px; }
QScrollBar::handle:horizontal { background: #4d4d4d; min-width: 30px; border-radius: 5px; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; width: 0; }
QToolTip { background: #1f1f1f; color: #e4e4e4; border: 1px solid #555555; padding: 3px; }
"""


def icon_color(dark):
    """Couleur des icônes du ruban selon le thème."""
    return "#e4e4e4" if dark else "#3c3c3c"


def status_fg(dark):
    return "#bbbbbb" if dark else "#444444"


def apply(app, dark=False):
    """Applique le thème choisi à l'application."""
    app.setStyleSheet(DARK_QSS if dark else LIGHT_QSS)
