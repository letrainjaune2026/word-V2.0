"""Boîtes de dialogue de Word Ultra V2."""

from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QDialogButtonBox,
                               QDoubleSpinBox, QFormLayout, QGridLayout,
                               QHBoxLayout, QLabel, QLineEdit, QMessageBox,
                               QRadioButton, QVBoxLayout)

from . import APP_NAME, APP_VERSION
from .constants import PAGE_SIZES_MM


class PageSetupDialog(QDialog):
    """Mise en page : taille, orientation, marges, en-tête, pied, numérotation."""

    def __init__(self, page_setup, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Mise en page")
        self.setMinimumWidth(380)
        self.page_setup = page_setup

        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.setSpacing(8)

        self.size_combo = QComboBox()
        self.size_combo.addItems(list(PAGE_SIZES_MM.keys()))
        self.size_combo.setCurrentText(page_setup.size_name)
        form.addRow("Taille du papier :", self.size_combo)

        orient = QHBoxLayout()
        self.portrait_radio = QRadioButton("Portrait")
        self.landscape_radio = QRadioButton("Paysage")
        if page_setup.landscape:
            self.landscape_radio.setChecked(True)
        else:
            self.portrait_radio.setChecked(True)
        orient.addWidget(self.portrait_radio)
        orient.addWidget(self.landscape_radio)
        orient.addStretch()
        form.addRow("Orientation :", orient)

        self.margin_spins = {}
        labels = {"top": "Marge haute (mm) :", "bottom": "Marge basse (mm) :",
                  "left": "Marge gauche (mm) :", "right": "Marge droite (mm) :"}
        for key, label in labels.items():
            spin = QDoubleSpinBox()
            spin.setRange(0.0, 100.0)
            spin.setDecimals(1)
            spin.setSingleStep(5.0)
            spin.setValue(page_setup.margins.get(key, 25.0))
            self.margin_spins[key] = spin
            form.addRow(label, spin)

        self.header_edit = QLineEdit(page_setup.header_text)
        self.header_edit.setPlaceholderText("Texte affiché en haut de chaque page")
        form.addRow("En-tête :", self.header_edit)

        self.footer_edit = QLineEdit(page_setup.footer_text)
        self.footer_edit.setPlaceholderText("Texte affiché en bas de chaque page")
        form.addRow("Pied de page :", self.footer_edit)

        self.page_numbers_check = QCheckBox("Numérotation automatique des pages")
        self.page_numbers_check.setChecked(page_setup.page_numbers)
        form.addRow("", self.page_numbers_check)

        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def accept(self):
        left = self.margin_spins["left"].value()
        right = self.margin_spins["right"].value()
        paper_w, paper_h = PAGE_SIZES_MM[self.size_combo.currentText()]
        if self.landscape_radio.isChecked():
            paper_w, paper_h = paper_h, paper_w
        if left + right >= paper_w - 40:
            QMessageBox.warning(self, "Marge en page",
                                "Les marges gauche et droite sont trop grandes "
                                "pour cette taille de papier.")
            return
        top = self.margin_spins["top"].value()
        bottom = self.margin_spins["bottom"].value()
        if top + bottom >= paper_h - 40:
            QMessageBox.warning(self, "Marge en page",
                                "Les marges hautes et basses sont trop grandes "
                                "pour cette taille de papier.")
            return
        self.page_setup.size_name = self.size_combo.currentText()
        self.page_setup.landscape = self.landscape_radio.isChecked()
        for key, spin in self.margin_spins.items():
            self.page_setup.margins[key] = spin.value()
        self.page_setup.header_text = self.header_edit.text()
        self.page_setup.footer_text = self.footer_edit.text()
        self.page_setup.page_numbers = self.page_numbers_check.isChecked()
        super().accept()


class InsertTableDialog(QDialog):
    """Insertion d'un tableau : lignes et colonnes."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Insérer un tableau")
        layout = QVBoxLayout(self)
        grid = QGridLayout()
        grid.addWidget(QLabel("Lignes :"), 0, 0)
        self.rows_spin = QSpinBox()
        self.rows_spin.setRange(1, 100)
        self.rows_spin.setValue(3)
        grid.addWidget(self.rows_spin, 0, 1)
        grid.addWidget(QLabel("Colonnes :"), 1, 0)
        self.cols_spin = QSpinBox()
        self.cols_spin.setRange(1, 20)
        self.cols_spin.setValue(3)
        grid.addWidget(self.cols_spin, 1, 1)
        layout.addLayout(grid)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)


class InsertLinkDialog(QDialog):
    """Insertion d'un lien hypertexte."""

    def __init__(self, selected_text="", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Insérer un lien hypertexte")
        self.setMinimumWidth(380)
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.text_edit = QLineEdit(selected_text)
        self.text_edit.setPlaceholderText("Texte à afficher")
        form.addRow("Texte :", self.text_edit)
        self.url_edit = QLineEdit()
        self.url_edit.setPlaceholderText("https://exemple.com")
        form.addRow("Adresse :", self.url_edit)
        layout.addLayout(form)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self._validate)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _validate(self):
        url = self.url_edit.text().strip()
        if not url:
            QMessageBox.warning(self, "Lien hypertexte",
                                "Veuillez saisir l'adresse du lien.")
            return
        if "://" not in url and not url.startswith("mailto:"):
            url = "https://" + url
            self.url_edit.setText(url)
        self.accept()


def show_about(parent):
    QMessageBox.information(
        parent, f"À propos de {APP_NAME}",
        f"<b>{APP_NAME}</b> version {APP_VERSION}<br><br>"
        "Traitement de texte moderne et léger, alternative libre à "
        "Microsoft Word.<br><br>"
        "Fonctions : ruban complet, pages A4, DOCX, PDF, impression, "
        "tableaux, images, en-têtes et pieds de page, thèmes clair et sombre."
    )
