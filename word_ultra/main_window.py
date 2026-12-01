"""Fenêtre principale de Word Ultra V2 : ruban, actions, barre d'état."""

import os

from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtGui import (QAction, QColor, QColorConstants, QFont,
                           QFontDatabase, QIcon, QKeySequence,
                           QTextListFormat, QTextTableFormat)
from PySide6.QtPrintSupport import QPrintDialog, QPrinter
from PySide6.QtWidgets import (QApplication, QColorDialog, QFileDialog,
                               QComboBox, QFontComboBox, QLabel, QMainWindow, QMenu,
                               QMessageBox, QToolBar, QVBoxLayout, QWidget)

from . import APP_NAME, APP_VERSION, icons, theme
from . import docx_io, export
from .constants import (FONT_CANDIDATES, FONT_SIZES, OPEN_FILTER, PDF_FILTER,
                        SAVE_FILTER)
from .dialogs import (InsertLinkDialog, InsertTableDialog, PageSetupDialog,
                      show_about)
from .editor import Editor, PageSetup
from .ribbon import Ribbon, make_button, make_menu_button
from .templates import TEMPLATES


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.dark_mode = False
        self.current_path = None
        self._updating_ui = False
        self._icon_buttons = []

        self.default_font = self._pick_default_font()
        self.page_setup = PageSetup()

        self.editor = Editor()
        self.editor.document().setDefaultFont(self.default_font)
        self.editor.apply_page_setup(self.page_setup)

        self._build_ui()
        self._build_connections()

        self._count_timer = QTimer(self)
        self._count_timer.setSingleShot(True)
        self._count_timer.setInterval(300)
        self._count_timer.timeout.connect(self._update_stats)

        self._suppress_confirm = True
        self.new_document(None)
        self._suppress_confirm = False
        self.resize(1200, 800)

    # ------------------------------------------------------------------
    # Initialisation
    # ------------------------------------------------------------------
    def _pick_default_font(self):
        families = set(QFontDatabase.families())
        for name in FONT_CANDIDATES:
            if name in families:
                return QFont(name, 11)
        return QFont(QFontDatabase.systemFont(QFontDatabase.GeneralFont).family(), 11)

    def _icon(self, name):
        return icons.icon(name, theme.icon_color(self.dark_mode))

    def _reg(self, btn, icon_name):
        self._icon_buttons.append((btn, icon_name))
        return btn

    def _build_ui(self):
        self.setWindowTitle(f"Document1 — {APP_NAME}")
        self.setWindowIcon(icons.icon("app", "#1f6fd6", 64))

        # Barre d'accès rapide -------------------------------------------
        self.quick_bar = QToolBar("Barre d'accès rapide")
        self.quick_bar.setMovable(False)
        self.quick_bar.setIconSize(QSize(20, 20))
        self.addToolBar(self.quick_bar)
        self._build_quick_bar()

        # Ruban -----------------------------------------------------------
        self.ribbon = Ribbon()
        self._build_file_tab()
        self._build_home_tab()
        self._build_insert_tab()
        self._build_layout_tab()
        self._build_references_tab()
        self._build_view_tab()
        self._build_shortcuts()

        # Zone centrale ----------------------------------------------------
        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.ribbon)
        layout.addWidget(self.editor)
        self.setCentralWidget(central)

        # Barre d'état ------------------------------------------------------
        self.page_label = QLabel("Page 1 / 1")
        self.words_label = QLabel("Mots : 0")
        self.chars_label = QLabel("Caractères : 0")
        self.zoom_label = QLabel("Zoom : 100 %")
        for label in (self.page_label, self.words_label, self.chars_label,
                      self.zoom_label):
            self.statusBar().addPermanentWidget(label)
        self.statusBar().showMessage("Prêt")

    def _build_connections(self):
        ed = self.editor
        ed.textChanged.connect(self._on_text_changed)
        ed.cursorPositionChanged.connect(self._sync_format_ui)
        ed.selectionChanged.connect(self._sync_format_ui)
        ed.document().modificationChanged.connect(lambda _m: self._update_title())
        ed.document().undoAvailable.connect(self.undo_btn.setEnabled)
        ed.document().redoAvailable.connect(self.redo_btn.setEnabled)
        ed.setContextMenuPolicy(Qt.CustomContextMenu)
        ed.customContextMenuRequested.connect(self._editor_context_menu)

    # ------------------------------------------------------------------
    # Construction du ruban
    # ------------------------------------------------------------------
    def _act(self, text, icon_name, slot, shortcut=None, checkable=False,
             enabled=True):
        action = QAction(self._icon(icon_name), text, self)
        action.triggered.connect(slot)
        if shortcut:
            action.setShortcut(QKeySequence(shortcut))
        action.setCheckable(checkable)
        action.setEnabled(enabled)
        self.addAction(action)
        return action

    def _build_file_tab(self):
        page = self.ribbon.add_tab("Fichier")
        g = page.add_group("Documents")

        new_menu = QMenu(self)
        for name, _html, tip in TEMPLATES:
            action = new_menu.addAction(name)
            action.setToolTip(tip)
            action.triggered.connect(lambda _c=False, n=name: self.new_document(n))
        new_btn = make_menu_button("Nouveau", "new", theme.icon_color(False),
                                   new_menu, "Créer un nouveau document "
                                   "(page vierge ou modèle)")
        g.addWidget(self._reg(new_btn, "new"))

        open_btn = make_button("Ouvrir", "open", theme.icon_color(False),
                               self.open_file, "Ouvrir un document DOCX, HTML ou TXT")
        g.addWidget(self._reg(open_btn, "open"))

        save_btn = make_button("Enregistrer", "save", theme.icon_color(False),
                               self.save_file, "Enregistrer le document courant")
        g.addWidget(self._reg(save_btn, "save"))

        saveas_btn = make_button("Enregistrer sous", "save_as",
                                 theme.icon_color(False), self.save_file_as,
                                 "Enregistrer le document sous un autre nom")
        g.addWidget(self._reg(saveas_btn, "save_as"))

        g2 = page.add_group("Exporter et imprimer")
        pdf_btn = make_button("Exporter en PDF", "pdf", theme.icon_color(False),
                              self.export_pdf, "Exporter le document au format PDF")
        g2.addWidget(self._reg(pdf_btn, "pdf"))
        print_btn = make_button("Imprimer", "print", theme.icon_color(False),
                                self.print_document, "Imprimer le document (Ctrl+P)")
        g2.addWidget(self._reg(print_btn, "print"))

        g3 = page.add_group("Application")
        about_btn = make_button("À propos", "about", theme.icon_color(False),
                                lambda: show_about(self), "Informations sur Word Ultra V2")
        g3.addWidget(self._reg(about_btn, "about"))
        quit_btn = make_button("Quitter", "exit", theme.icon_color(False),
                               self.close, "Fermer Word Ultra V2")
        g3.addWidget(self._reg(quit_btn, "exit"))

    def _build_home_tab(self):
        page = self.ribbon.add_tab("Accueil")
        ic = theme.icon_color(False)

        g = page.add_group("Presse-papiers")
        paste_btn = make_button("Coller", "paste", ic, self.editor.paste,
                                "Coller (Ctrl+V)")
        g.addWidget(self._reg(paste_btn, "paste"))
        cut_btn = make_button("Couper", "cut", ic, self.editor.cut, "Couper (Ctrl+X)")
        g.addWidget(self._reg(cut_btn, "cut"))
        copy_btn = make_button("Copier", "copy", ic, self.editor.copy, "Copier (Ctrl+C)")
        g.addWidget(self._reg(copy_btn, "copy"))

        g = page.add_group("Police")
        self.font_combo = QFontComboBox()
        self.font_combo.setFixedWidth(150)
        self.font_combo.setCurrentFont(self.default_font)
        self.font_combo.currentFontChanged.connect(self._on_font_changed)
        g.addWidget(self.font_combo)

        self.size_combo = QComboBox()
        self.size_combo.setEditable(True)
        self.size_combo.setFixedWidth(62)
        self.size_combo.addItems([str(s) for s in FONT_SIZES])
        self.size_combo.setCurrentText("11")
        self.size_combo.activated.connect(self._on_size_changed)
        self.size_combo.lineEdit().returnPressed.connect(self._on_size_changed)
        g.addWidget(self.size_combo)

        self.bold_btn = make_button("Gras", "bold", ic, self.editor.toggle_bold,
                                    "Gras (Ctrl+B)", checkable=True)
        g.addWidget(self._reg(self.bold_btn, "bold"))
        self.italic_btn = make_button("Italique", "italic", ic,
                                      lambda: self.editor.setFontItalic(self.italic_btn.isChecked()),
                                      "Italique (Ctrl+I)", checkable=True)
        g.addWidget(self._reg(self.italic_btn, "italic"))
        self.underline_btn = make_button("Souligné", "underline", ic,
                                         self._toggle_underline,
                                         "Souligné (Ctrl+U)", checkable=True)
        g.addWidget(self._reg(self.underline_btn, "underline"))
        self.strike_btn = make_button("Barré", "strike", ic, self.editor.toggle_strike,
                                      "Barré", checkable=True)
        g.addWidget(self._reg(self.strike_btn, "strike"))

        self.color_btn = make_menu_button("Couleur", "color", ic,
                                          self._build_color_menu(), "Couleur du texte")
        g.addWidget(self._reg(self.color_btn, "color"))
        self.highlight_btn = make_menu_button("Surlignage", "highlight", ic,
                                              self._build_highlight_menu(),
                                              "Couleur de surlignage")
        g.addWidget(self._reg(self.highlight_btn, "highlight"))
        clear_btn = make_button("Effacer", "clear_format", ic,
                                self.editor.clear_formatting,
                                "Effacer la mise en forme")
        g.addWidget(self._reg(clear_btn, "clear_format"))

        g = page.add_group("Paragraphe")
        self.bullet_btn = make_button("Liste à puces", "list_bullet", ic,
                                      lambda: self.editor.toggle_list(
                                          QTextListFormat.Style.ListDisc),
                                      "Liste à puces")
        g.addWidget(self._reg(self.bullet_btn, "list_bullet"))
        self.number_btn = make_button("Liste numérotée", "list_number", ic,
                                      lambda: self.editor.toggle_list(
                                          QTextListFormat.Style.ListDecimal),
                                      "Liste numérotée")
        g.addWidget(self._reg(self.number_btn, "list_number"))

        self.align_left_btn = make_button("Aligner à gauche", "align_left", ic,
                                          lambda: self.editor.setAlignment(Qt.AlignLeft),
                                          "Aligner à gauche (Ctrl+L)", checkable=True)
        self.align_center_btn = make_button("Centrer", "align_center", ic,
                                            lambda: self.editor.setAlignment(Qt.AlignHCenter),
                                            "Centrer (Ctrl+E)", checkable=True)
        self.align_right_btn = make_button("Aligner à droite", "align_right", ic,
                                           lambda: self.editor.setAlignment(Qt.AlignRight),
                                           "Aligner à droite (Ctrl+R)", checkable=True)
        self.align_justify_btn = make_button("Justifier", "align_justify", ic,
                                             lambda: self.editor.setAlignment(Qt.AlignJustify),
                                             "Justifier (Ctrl+J)", checkable=True)
        for btn, name in ((self.align_left_btn, "align_left"),
                          (self.align_center_btn, "align_center"),
                          (self.align_right_btn, "align_right"),
                          (self.align_justify_btn, "align_justify")):
            g.addWidget(self._reg(btn, name))

        spacing_menu = QMenu(self)
        for pct in (100, 115, 150, 200):
            action = spacing_menu.addAction(f"Interligne {pct / 100:.2f}")
            action.triggered.connect(
                lambda _c=False, p=pct: self.editor.set_line_spacing(p))
        spacing_btn = make_menu_button("Interligne", "line_spacing", ic,
                                       spacing_menu, "Interligne du paragraphe")
        g.addWidget(self._reg(spacing_btn, "line_spacing"))

        indent_inc_btn = make_button("Retrait +", "indent_inc", ic,
                                     lambda: self.editor.change_indent(24),
                                     "Augmenter le retrait")
        g.addWidget(self._reg(indent_inc_btn, "indent_inc"))
        indent_dec_btn = make_button("Retrait -", "indent_dec", ic,
                                     lambda: self.editor.change_indent(-24),
                                     "Diminuer le retrait")
        g.addWidget(self._reg(indent_dec_btn, "indent_dec"))

        g = page.add_group("Styles")
        self.style_buttons = {}
        for label, level, name in (("Normal", 0, "template"),
                                   ("Titre 1", 1, "header"),
                                   ("Titre 2", 2, "header"),
                                   ("Titre 3", 3, "header")):
            btn = make_button(label, name, ic, lambda _c=False, lv=level:
                              self.editor.apply_heading(lv),
                              f"Appliquer le style {label}", checkable=True)
            self.style_buttons[level] = btn
            g.addWidget(self._reg(btn, name))

        g = page.add_group("Annuler")
        self.undo_btn = make_button("Annuler", "undo", ic, self.editor.undo,
                                    "Annuler (Ctrl+Z)")
        self.undo_btn.setEnabled(False)
        g.addWidget(self._reg(self.undo_btn, "undo"))
        self.redo_btn = make_button("Rétablir", "redo", ic, self.editor.redo,
                                    "Rétablir (Ctrl+Y)")
        self.redo_btn.setEnabled(False)
        g.addWidget(self._reg(self.redo_btn, "redo"))

    def _build_insert_tab(self):
        page = self.ribbon.add_tab("Insertion")
        ic = theme.icon_color(False)

        g = page.add_group("Pages")
        brk_btn = make_button("Saut de page", "page_break", ic,
                              self._insert_page_break,
                              "Insérer/retirer un saut de page après le paragraphe")
        g.addWidget(self._reg(brk_btn, "page_break"))

        g = page.add_group("Tableaux")
        table_btn = make_button("Tableau", "table", ic, self._insert_table,
                                "Insérer un tableau")
        g.addWidget(self._reg(table_btn, "table"))

        g = page.add_group("Illustrations")
        img_btn = make_button("Image", "image", ic, self._insert_image,
                              "Insérer une image (PNG, JPG...)")
        g.addWidget(self._reg(img_btn, "image"))
        shape_btn = make_button("Forme", "shape", ic, self.editor.insert_shape,
                                "Insérer un encadré coloré")
        g.addWidget(self._reg(shape_btn, "shape"))

        g = page.add_group("Liens")
        link_btn = make_button("Lien hypertexte", "link", ic, self._insert_link,
                               "Insérer un lien hypertexte")
        g.addWidget(self._reg(link_btn, "link"))

        g = page.add_group("Texte")
        date_btn = make_button("Date du jour", "date", ic,
                               lambda: self.editor.insert_date(True),
                               "Insérer la date du jour")
        g.addWidget(self._reg(date_btn, "date"))
        header_btn = make_button("En-tête et pied", "header", ic,
                                 self.open_page_setup,
                                 "Définir en-tête, pied de page et numérotation")
        g.addWidget(self._reg(header_btn, "header"))

    def _build_layout_tab(self):
        page = self.ribbon.add_tab("Mise en page")
        ic = theme.icon_color(False)

        g = page.add_group("Orientation")
        self.portrait_btn = make_button("Portrait", "page_size", ic,
                                        lambda: self._set_orientation(False),
                                        "Orientation portrait", checkable=True)
        g.addWidget(self._reg(self.portrait_btn, "page_size"))
        self.landscape_btn = make_button("Paysage", "orientation", ic,
                                         lambda: self._set_orientation(True),
                                         "Orientation paysage", checkable=True)
        g.addWidget(self._reg(self.landscape_btn, "orientation"))

        g = page.add_group("Mise en page")
        setup_btn = make_button("Marges et papier", "margins", ic,
                                self.open_page_setup,
                                "Taille du papier, marges, en-tête, pied de page")
        g.addWidget(self._reg(setup_btn, "margins"))

        g = page.add_group("En-tête et pied de page")
        self.page_numbers_btn = make_button("Numérotation", "footer", ic,
                                            self._toggle_page_numbers,
                                            "Numérotation automatique des pages",
                                            checkable=True)
        g.addWidget(self._reg(self.page_numbers_btn, "footer"))

    def _build_references_tab(self):
        page = self.ribbon.add_tab("Références")
        ic = theme.icon_color(False)

        g = page.add_group("Table des matières")
        toc_btn = make_button("Insérer la table", "toc", ic, self._insert_toc,
                              "Générer la table des matières à partir des titres")
        g.addWidget(self._reg(toc_btn, "toc"))
        toc_upd_btn = make_button("Mettre à jour", "toc", ic, self._update_toc,
                                  "Régénérer la table des matières existante")
        g.addWidget(self._reg(toc_upd_btn, "toc"))

    def _build_view_tab(self):
        page = self.ribbon.add_tab("Affichage")
        ic = theme.icon_color(False)

        g = page.add_group("Thème")
        self.theme_btn = make_button("Mode sombre", "dark", ic,
                                     self.toggle_theme, "Basculer clair / sombre",
                                     checkable=True)
        g.addWidget(self._reg(self.theme_btn, "dark"))

        g = page.add_group("Zoom")
        zout_btn = make_button("Zoom -", "zoom_out", ic,
                               lambda: self._change_zoom(-1), "Réduire le zoom")
        g.addWidget(self._reg(zout_btn, "zoom_out"))
        zreset_btn = make_button("100 %", "zoom_reset", ic, self._reset_zoom,
                                 "Réinitialiser le zoom")
        g.addWidget(self._reg(zreset_btn, "zoom_reset"))
        zin_btn = make_button("Zoom +", "zoom_in", ic,
                              lambda: self._change_zoom(1), "Augmenter le zoom")
        g.addWidget(self._reg(zin_btn, "zoom_in"))

        g = page.add_group("Interface")
        self.fullscreen_btn = make_button("Plein écran", "fullscreen", ic,
                                          self.toggle_fullscreen,
                                          "Basculer le plein écran (F11)",
                                          checkable=True)
        g.addWidget(self._reg(self.fullscreen_btn, "fullscreen"))

    # ------------------------------------------------------------------
    # Barre d'accès rapide et raccourcis
    # ------------------------------------------------------------------
    def _build_quick_bar(self):
        """Barre d'accès rapide : actions les plus courantes."""
        actions = [
            ("new", "Nouveau document", self.new_dialog, "Ctrl+N"),
            ("open", "Ouvrir un document", self.open_file, "Ctrl+O"),
            ("save", "Enregistrer", self.save_file, "Ctrl+S"),
            ("print", "Imprimer", self.print_document, "Ctrl+P"),
            ("pdf", "Exporter en PDF", self.export_pdf, None),
        ]
        for icon_name, tip, slot, shortcut in actions:
            action = QAction(self._icon(icon_name), tip, self)
            action.setToolTip(tip)
            action.triggered.connect(slot)
            if shortcut:
                action.setShortcut(QKeySequence(shortcut))
            self.quick_bar.addAction(action)
            self._icon_buttons.append((action, icon_name))
        self.quick_bar.addSeparator()
        self.quick_undo = QAction(self._icon("undo"), "Annuler", self)
        self.quick_undo.triggered.connect(self.editor.undo)
        self.quick_redo = QAction(self._icon("redo"), "Rétablir", self)
        self.quick_redo.triggered.connect(self.editor.redo)
        self._icon_buttons.extend([(self.quick_undo, "undo"),
                                   (self.quick_redo, "redo")])
        self.quick_bar.addAction(self.quick_undo)
        self.quick_bar.addAction(self.quick_redo)

    def new_dialog(self):
        """Menu contextuel de création (page vierge ou modèle)."""
        menu = QMenu(self)
        for name, _html, tip in TEMPLATES:
            action = menu.addAction(name)
            action.setToolTip(tip)
            action.triggered.connect(lambda _c=False, n=name: self.new_document(n))
        menu.exec(self.cursor().pos())

    def _build_shortcuts(self):
        """Raccourcis clavier supplémentaires."""
        shortcuts = [
            ("Ctrl+E", lambda: self.editor.setAlignment(Qt.AlignHCenter)),
            ("Ctrl+L", lambda: self.editor.setAlignment(Qt.AlignLeft)),
            ("Ctrl+R", lambda: self.editor.setAlignment(Qt.AlignRight)),
            ("Ctrl+J", lambda: self.editor.setAlignment(Qt.AlignJustify)),
            ("F11", self.toggle_fullscreen),
            ("Ctrl+Shift+S", self.save_file_as),
            ("Ctrl+Y", self.editor.redo),
            ("Ctrl+Shift+Z", self.editor.redo),
        ]
        for key, slot in shortcuts:
            action = QAction(self)
            action.setShortcut(QKeySequence(key))
            action.triggered.connect(slot)
            self.addAction(action)

    # ------------------------------------------------------------------
    # Menus de couleurs
    # ------------------------------------------------------------------
    def _build_color_menu(self):
        menu = QMenu(self)
        colors = [("Noir", "#000000"), ("Rouge", "#c92a2a"), ("Vert", "#2b8a3e"),
                  ("Bleu", "#1f6fd6"), ("Violet", "#6741d9"), ("Orange", "#e8590c"),
                  ("Brun", "#6f4e37"), ("Gris", "#666666")]
        for label, hex_color in colors:
            action = QAction(icons.swatch_icon(hex_color), label, self)
            action.triggered.connect(lambda _c=False, h=hex_color:
                                     self.editor.apply_text_color(QColor(h)))
            menu.addAction(action)
        menu.addSeparator()
        other = QAction("Autres couleurs…", self)
        other.triggered.connect(self._pick_custom_color)
        menu.addAction(other)
        return menu

    def _build_highlight_menu(self):
        menu = QMenu(self)
        colors = [("Jaune", "#ffff00"), ("Vert clair", "#b2f2bb"),
                  ("Bleu clair", "#a5d8ff"), ("Rose", "#fcc2d7"),
                  ("Orange", "#ffd8a8"), ("Gris clair", "#dee2e6")]
        for label, hex_color in colors:
            action = QAction(icons.swatch_icon(hex_color), label, self)
            action.triggered.connect(lambda _c=False, h=hex_color:
                                     self.editor.apply_highlight(QColor(h)))
            menu.addAction(action)
        menu.addSeparator()
        none_action = QAction("Aucun surlignage", self)
        none_action.triggered.connect(
            lambda: self.editor.apply_highlight(Qt.transparent))
        menu.addAction(none_action)
        return menu

    def _pick_custom_color(self):
        color = QColorDialog.getColor(self.editor.textColor(), self,
                                      "Couleur du texte")
        if color.isValid():
            self.editor.apply_text_color(color)

    # ------------------------------------------------------------------
    # Actions Fichier
    # ------------------------------------------------------------------
    def new_document(self, template_name):
        if not self._confirm_discard():
            return
        html = "<p><br></p>"
        if template_name:
            for name, tpl_html, _tip in TEMPLATES:
                if name == template_name:
                    html = tpl_html
                    break
        self.editor.new_document(html)
        self.current_path = None
        self._update_title()
        self.statusBar().showMessage(f"Nouveau document « {template_name or 'Page vierge'} » créé", 4000)

    def _confirm_discard(self):
        if self._suppress_confirm:
            return True
        if not self.editor.document().isModified():
            return True
        answer = QMessageBox.question(
            self, "Modifications non enregistrées",
            "Le document contient des modifications non enregistrées.\n"
            "Voulez-vous les enregistrer ?",
            QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel)
        if answer == QMessageBox.Save:
            return self.save_file()
        return answer == QMessageBox.Discard

    def open_file(self):
        if not self._confirm_discard():
            return
        path, _f = QFileDialog.getOpenFileName(self, "Ouvrir un document",
                                               os.getcwd(), OPEN_FILTER)
        if not path:
            return False
        try:
            suffix = os.path.splitext(path)[1].lower()
            if suffix == ".docx":
                self._open_docx(path)
            elif suffix in (".html", ".htm"):
                with open(path, "r", encoding="utf-8", errors="replace") as fh:
                    self.editor.load_html(fh.read())
                self.page_setup = PageSetup()
                self.editor.apply_page_setup(self.page_setup)
            elif suffix == ".txt":
                with open(path, "r", encoding="utf-8", errors="replace") as fh:
                    self.editor.load_html("<p>" + fh.read()
                                          .replace("&", "&amp;")
                                          .replace("<", "&lt;")
                                          .replace("\n", "<br>") + "</p>")
                self.page_setup = PageSetup()
                self.editor.apply_page_setup(self.page_setup)
            else:
                raise ValueError("Format de fichier non pris en charge.")
        except Exception as exc:
            QMessageBox.critical(self, "Ouverture",
                                 f"Impossible d'ouvrir le document :\n{exc}")
            return False
        self.current_path = path
        self._update_title()
        self._update_stats()
        self.statusBar().showMessage(f"Document ouvert : {os.path.basename(path)}", 4000)
        return True

    def _open_docx(self, path):
        data = docx_io.open_docx(path)
        for name, image in data["images"]:
            self.editor.image_resources[name] = image
        layout = data.get("layout") or {}
        setup = PageSetup()
        width = layout.get("width_mm")
        height = layout.get("height_mm")
        if width and height:
            from .constants import PAGE_SIZES_MM
            for size_name, (w, h) in PAGE_SIZES_MM.items():
                if (abs(width - w) < 1.5 and abs(height - h) < 1.5):
                    setup.size_name = size_name
                    setup.landscape = False
                    break
                if (abs(width - h) < 1.5 and abs(height - w) < 1.5):
                    setup.size_name = size_name
                    setup.landscape = True
                    break
            else:
                if width > height:
                    setup.landscape = True
        margins = layout.get("margins")
        if margins:
            for key in setup.margins:
                value = margins.get(key)
                if value is not None and 0 < value < 100:
                    setup.margins[key] = round(value, 1)
        setup.header_text = data.get("header", "")
        setup.footer_text = data.get("footer", "")
        setup.page_numbers = data.get("page_numbers", False)
        self.page_setup = setup
        self.editor.apply_page_setup(setup)
        self.editor.load_html(data["html"])
        self._sync_page_ui()

    def save_file(self):
        if not self.current_path:
            return self.save_file_as()
        try:
            self._save_to(self.current_path)
        except Exception as exc:
            QMessageBox.critical(self, "Enregistrement",
                                 f"Impossible d'enregistrer :\n{exc}")
            return False
        self.editor.document().setModified(False)
        self._update_title()
        self.statusBar().showMessage(
            f"Document enregistré : {os.path.basename(self.current_path)}", 4000)
        return True

    def save_file_as(self):
        suggested = os.path.join(os.getcwd(), "Document1.docx")
        if self.current_path:
            suggested = self.current_path
        path, selected_filter = QFileDialog.getSaveFileName(
            self, "Enregistrer sous", suggested, SAVE_FILTER, "Document Word (*.docx)")
        if not path:
            return False
        suffix = os.path.splitext(path)[1].lower()
        if not suffix:
            suffix = ".docx" if "docx" in selected_filter else ".html"
            path += suffix
        try:
            self._save_to(path)
        except Exception as exc:
            QMessageBox.critical(self, "Enregistrement",
                                 f"Impossible d'enregistrer :\n{exc}")
            return False
        self.current_path = path
        self.editor.document().setModified(False)
        self._update_title()
        self.statusBar().showMessage(
            f"Document enregistré : {os.path.basename(path)}", 4000)
        return True

    def _save_to(self, path):
        suffix = os.path.splitext(path)[1].lower()
        if suffix == ".docx":
            docx_io.save_docx(path, self.editor, self.page_setup, self.default_font)
        elif suffix in (".html", ".htm"):
            export.export_html(path, self.editor)
        elif suffix == ".txt":
            export.export_text(path, self.editor)
        else:
            raise ValueError("Format non pris en charge : " + suffix)

    def export_pdf(self):
        suggested = "Document1.pdf"
        if self.current_path:
            suggested = os.path.splitext(self.current_path)[0] + ".pdf"
        path, _f = QFileDialog.getSaveFileName(self, "Exporter en PDF",
                                               suggested, PDF_FILTER)
        if not path:
            return
        if os.path.splitext(path)[1].lower() != ".pdf":
            path += ".pdf"
        try:
            pages = export.export_pdf(path, self.editor)
        except Exception as exc:
            QMessageBox.critical(self, "Export PDF",
                                 f"Échec de l'export PDF :\n{exc}")
            return
        self.statusBar().showMessage(
            f"PDF exporté : {os.path.basename(path)} ({pages} page(s))", 6000)

    def print_document(self):
        printer = QPrinter(QPrinter.HighResolution)
        dialog = QPrintDialog(printer, self)
        dialog.setWindowTitle("Imprimer")
        if dialog.exec() != QPrintDialog.Accepted:
            return
        try:
            pages = export.print_document(printer, self.editor)
        except Exception as exc:
            QMessageBox.critical(self, "Impression",
                                 f"Échec de l'impression :\n{exc}")
            return
        self.statusBar().showMessage(f"Impression envoyée ({pages} page(s))", 6000)

    # ------------------------------------------------------------------
    # Actions Insertion
    # ------------------------------------------------------------------
    def _insert_table(self):
        dialog = InsertTableDialog(self)
        if dialog.exec() == InsertTableDialog.Accepted:
            self.editor.insert_table(dialog.rows_spin.value(),
                                     dialog.cols_spin.value())

    def _insert_image(self):
        path, _f = QFileDialog.getOpenFileName(
            self, "Insérer une image", os.getcwd(),
            "Images (*.png *.jpg *.jpeg *.bmp *.gif *.webp);;Tous les fichiers (*)")
        if not path:
            return
        try:
            self.editor.insert_image(path)
        except Exception as exc:
            QMessageBox.critical(self, "Image", f"Impossible d'insérer l'image :\n{exc}")

    def _insert_link(self):
        cursor = self.editor.textCursor()
        selected = cursor.selectedText()
        dialog = InsertLinkDialog(selected, self)
        if dialog.exec() == InsertLinkDialog.Accepted:
            self.editor.insert_hyperlink(dialog.text_edit.text(),
                                         dialog.url_edit.text())

    def _insert_page_break(self):
        removed = self.editor.toggle_page_break()
        state = "retiré" if removed else "inséré"
        self.statusBar().showMessage(f"Saut de page {state}", 3000)

    # ------------------------------------------------------------------
    # Actions Mise en page
    # ------------------------------------------------------------------
    def open_page_setup(self):
        dialog = PageSetupDialog(self.page_setup, self)
        if dialog.exec() == PageSetupDialog.Accepted:
            self.editor.apply_page_setup(self.page_setup)
            self._sync_page_ui()

    def _set_orientation(self, landscape):
        self.page_setup.landscape = landscape
        self.editor.apply_page_setup(self.page_setup)
        self._sync_page_ui()

    def _toggle_page_numbers(self):
        self.page_setup.page_numbers = self.page_numbers_btn.isChecked()
        self.statusBar().showMessage(
            "Numérotation des pages " +
            ("activée" if self.page_setup.page_numbers else "désactivée") +
            " (visible à l'impression et en PDF)", 5000)

    def _sync_page_ui(self):
        self._updating_ui = True
        self.portrait_btn.setChecked(not self.page_setup.landscape)
        self.landscape_btn.setChecked(self.page_setup.landscape)
        self.page_numbers_btn.setChecked(self.page_setup.page_numbers)
        self._updating_ui = False

    # ------------------------------------------------------------------
    # Références
    # ------------------------------------------------------------------
    def _insert_toc(self):
        if self.editor.has_toc():
            self._update_toc()
            return
        entries = self.editor.collect_headings()
        if not entries:
            QMessageBox.information(
                self, "Table des matières",
                "Aucun titre trouvé.\nAppliquez les styles Titre 1 à 3 "
                "(onglet Accueil) puis réessayez.")
            return
        self.editor.insert_toc(entries)
        self.statusBar().showMessage(
            "Table des matières insérée (sans numéros de page)", 4000)

    def _update_toc(self):
        if not self.editor.has_toc():
            self._insert_toc()
            return
        entries = self.editor.collect_headings()
        self.editor.replace_toc(entries)
        self.statusBar().showMessage("Table des matières mise à jour", 4000)

    # ------------------------------------------------------------------
    # Affichage
    # ------------------------------------------------------------------
    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.theme_btn.setChecked(self.dark_mode)
        app = QApplication.instance()
        app.setStyleSheet(theme.DARK_QSS if self.dark_mode else theme.LIGHT_QSS)
        self.editor.set_gutter_color("#3a3a3a" if self.dark_mode else "#9c9c9c")
        color = theme.icon_color(self.dark_mode)
        for btn, name in self._icon_buttons:
            btn.setIcon(icons.icon(name, color))
        self.theme_btn.setText("Mode clair" if self.dark_mode else "Mode sombre")

    def _change_zoom(self, steps):
        if steps > 0:
            self.editor.zoomIn(steps)
        else:
            self.editor.zoomOut(-steps)
        self._update_zoom_label()

    def _reset_zoom(self):
        current = self.editor.document().defaultFont().pointSizeF()
        diff = int(round(current - self.editor._base_point_size))
        if diff > 0:
            self.editor.zoomOut(diff)
        elif diff < 0:
            self.editor.zoomIn(-diff)
        self._update_zoom_label()

    def toggle_fullscreen(self):
        if self.fullscreen_btn.isChecked():
            self.showFullScreen()
        else:
            self.showNormal()

    # ------------------------------------------------------------------
    # Mise en forme : gestionnaires
    # ------------------------------------------------------------------
    def _toggle_underline(self):
        self.editor.setFontUnderline(self.underline_btn.isChecked())

    def _on_font_changed(self, font):
        if self._updating_ui:
            return
        self.editor.apply_font_family(font.family())

    def _on_size_changed(self):
        if self._updating_ui:
            return
        self.editor.apply_font_size(self.size_combo.currentText())
        self.editor.setFocus()

    # ------------------------------------------------------------------
    # Synchronisation interface <-> curseur
    # ------------------------------------------------------------------
    def _sync_format_ui(self):
        if self._updating_ui:
            return
        self._updating_ui = True
        try:
            fmt = self.editor.currentCharFormat()
            font = fmt.font()
            family = font.family() or self.default_font.family()
            index = self.font_combo.findText(family)
            if index >= 0:
                self.font_combo.setCurrentIndex(index)
            else:
                self.font_combo.setEditText(family)

            size = fmt.fontPointSize()
            if size <= 0:
                size = self.default_font.pointSizeF()
            self.size_combo.setEditText(str(int(round(size))))

            self.bold_btn.setChecked(fmt.fontWeight() > QFont.Normal)
            self.italic_btn.setChecked(fmt.fontItalic())
            self.underline_btn.setChecked(fmt.fontUnderline())
            self.strike_btn.setChecked(fmt.fontStrikeOut())

            align = self.editor.alignment()
            self.align_left_btn.setChecked(bool(align & Qt.AlignLeft))
            self.align_center_btn.setChecked(bool(align & Qt.AlignHCenter))
            self.align_right_btn.setChecked(bool(align & Qt.AlignRight))
            self.align_justify_btn.setChecked(bool(align & Qt.AlignJustify))

            level = self.editor.textCursor().blockFormat().headingLevel()
            for lv, btn in self.style_buttons.items():
                btn.setChecked(lv == level)

            self.page_label.setText(
                f"Page {self.editor.current_page()} / {self.editor.page_count()}")
        finally:
            self._updating_ui = False

    # ------------------------------------------------------------------
    # Statistiques
    # ------------------------------------------------------------------
    def _on_text_changed(self):
        self._count_timer.start()

    def _update_stats(self):
        words = self.editor.word_count()
        chars = self.editor.char_count()
        self.words_label.setText(f"Mots : {words}")
        self.chars_label.setText(f"Caractères : {chars}")
        self.page_label.setText(
            f"Page {self.editor.current_page()} / {self.editor.page_count()}")
        self._update_zoom_label()

    def _update_zoom_label(self):
        self.zoom_label.setText(f"Zoom : {self.editor.zoom_percent()} %")

    # ------------------------------------------------------------------
    # Menu contextuel de l'éditeur
    # ------------------------------------------------------------------
    def _editor_context_menu(self, pos):
        menu = self.editor.createStandardContextMenu()
        table = self.editor.textCursor().currentTable()
        if table is not None:
            cursor = self.editor.textCursor()
            cell = table.cellAt(cursor)
            menu.addSeparator()
            menu.addAction(self._ctx_action(menu, "Insérer une ligne au-dessus",
                                            lambda: table.insertRows(cell.row(), 1)))
            menu.addAction(self._ctx_action(menu, "Insérer une ligne en dessous",
                                            lambda: table.insertRows(cell.row() + 1, 1)))
            menu.addAction(self._ctx_action(menu, "Insérer une colonne à gauche",
                                            lambda: table.insertColumns(cell.column(), 1)))
            menu.addAction(self._ctx_action(menu, "Insérer une colonne à droite",
                                            lambda: table.insertColumns(cell.column() + 1, 1)))
            menu.addSeparator()
            menu.addAction(self._ctx_action(menu, "Supprimer la ligne",
                                            lambda: table.removeRows(cell.row(), 1)))
            menu.addAction(self._ctx_action(menu, "Supprimer la colonne",
                                            lambda: table.removeColumns(cell.column(), 1)))
        menu.exec(self.editor.viewport().mapToGlobal(pos))

    @staticmethod
    def _ctx_action(menu, text, callback):
        action = QAction(text, menu)
        action.triggered.connect(callback)
        return action

    # ------------------------------------------------------------------
    # Titre et fermeture
    # ------------------------------------------------------------------
    def _update_title(self):
        if self.current_path:
            name = os.path.basename(self.current_path)
        else:
            name = "Document1"
        star = "*" if self.editor.document().isModified() else ""
        self.setWindowTitle(f"{name}{star} — {APP_NAME}")

    def closeEvent(self, event):
        if self._confirm_discard():
            event.accept()
        else:
            event.ignore()
