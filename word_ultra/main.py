"""Point d'entrée de Word Ultra V2."""

import sys

from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtWidgets import QApplication

from . import APP_NAME, ORG_NAME, theme
from .constants import FONT_CANDIDATES
from .main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setOrganizationName(ORG_NAME)
    app.setStyle("Fusion")

    families = set(QFontDatabase.families())
    family = next((name for name in FONT_CANDIDATES if name in families), None)
    if family is None:
        family = QFontDatabase.systemFont(QFontDatabase.GeneralFont).family()
    app.setFont(QFont(family, 10))

    theme.apply(app, dark=False)

    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
