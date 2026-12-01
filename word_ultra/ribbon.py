"""Ruban de Word Ultra V2 : onglets + groupes de boutons façon Office."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QComboBox, QFontComboBox, QFrame, QHBoxLayout,
                               QLabel, QMenu, QStackedWidget, QTabBar,
                               QToolButton, QVBoxLayout, QWidget)

from . import icons

BUTTON_HEIGHT = 62


class Group(QFrame):
    """Groupe du ruban : boutons alignés avec un titre dessous."""

    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.StyledPanel)
        self.setFrameShadow(QFrame.Raised)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 2, 6, 2)
        layout.setSpacing(2)
        self.content = QWidget(self)
        self.content_layout = QHBoxLayout(self.content)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(4)
        layout.addWidget(self.content)
        caption = QLabel(title, self)
        caption.setAlignment(Qt.AlignCenter)
        caption.setStyleSheet("color: gray; font-size: 8pt; border: none;")
        layout.addWidget(caption)


class RibbonPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout_box = QHBoxLayout(self)
        self.layout_box.setContentsMargins(4, 2, 4, 2)
        self.layout_box.setSpacing(4)
        self.layout_box.addStretch()
        self._groups = []

    def add_group(self, title):
        group = Group(title, self)
        self.layout_box.insertWidget(self.layout_box.count() - 1, group)
        self._groups.append(group)
        return group.content_layout


class Ribbon(QWidget):
    """Ruban : barre d'onglets + pages empilées."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.tab_bar = QTabBar(self)
        self.tab_bar.setExpanding(False)
        self.tab_bar.setDocumentMode(True)
        self.stack = QStackedWidget(self)
        layout.addWidget(self.tab_bar)
        layout.addWidget(self.stack)
        self.tab_bar.currentChanged.connect(self.stack.setCurrentIndex)

    def add_tab(self, title):
        page = RibbonPage(self)
        self.stack.addWidget(page)
        self.tab_bar.addTab(title)
        return page


def make_button(text, icon_name, color, callback=None, tip=None,
                checkable=False, parent=None):
    """Crée un bouton du ruban (icône au-dessus du texte)."""
    btn = QToolButton(parent)
    btn.setText(text)
    btn.setIcon(icons.icon(icon_name, color))
    btn.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
    btn.setMinimumHeight(BUTTON_HEIGHT)
    btn.setCheckable(checkable)
    if callback is not None:
        btn.clicked.connect(callback)
    if tip:
        btn.setToolTip(tip)
    return btn


def make_menu_button(text, icon_name, color, menu, tip=None, parent=None):
    """Bouton du ruban qui ouvre un menu déroulant."""
    btn = make_button(text, icon_name, color, None, tip, parent=parent)
    btn.setMenu(menu)
    btn.setPopupMode(QToolButton.InstantPopup)
    return btn


def make_combo(combo, width, tip=None):
    combo.setFixedWidth(width)
    if tip:
        combo.setToolTip(tip)
    return combo
