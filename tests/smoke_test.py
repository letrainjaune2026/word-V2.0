"""Tests fonctionnels de Word Ultra V2.

Lancement : python tests/smoke_test.py
Ces tests s'exécutent sans interface visible (plateforme offscreen sur
Linux, normale ailleurs) et vérifient les fonctions principales :
édition, mise en forme, listes, tableaux, images, TDM, DOCX aller-retour,
PDF, impression vers PDF, HTML, thèmes et mise en page.
"""

import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtGui import QColor, QImage, QPainter, QTextListFormat
from PySide6.QtWidgets import QApplication

from word_ultra import docx_io, export
from word_ultra.main_window import MainWindow

PASSED = []
FAILED = []


def check(name, condition, detail=""):
    if condition:
        PASSED.append(name)
        print(f"  [OK]   {name}")
    else:
        FAILED.append((name, detail))
        print(f"  [FAIL] {name} {detail}")


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    win = MainWindow()
    win.show()
    app.processEvents()

    ed = win.editor

    # -- saisie et comptage -------------------------------------------
    ed.setPlainText("Bonjour le monde\nDeuxième paragraphe de test")
    app.processEvents()
    check("comptage de mots", ed.word_count() == 7, str(ed.word_count()))
    check("comptage de caractères", ed.char_count() > 30)

    # -- mise en forme de caractères -----------------------------------
    cursor = ed.textCursor()
    cursor.setPosition(0)
    cursor.setPosition(7, cursor.MoveMode.KeepAnchor)
    ed.setTextCursor(cursor)
    ed.setFontWeight(700)
    check("gras appliqué", ed.currentCharFormat().fontWeight() > 500)
    ed.setFontItalic(True)
    check("italique appliqué", ed.currentCharFormat().fontItalic())
    ed.setFontUnderline(True)
    check("souligné appliqué", ed.currentCharFormat().fontUnderline())
    ed.toggle_strike()
    check("barré appliqué", ed.currentCharFormat().fontStrikeOut())
    ed.apply_text_color(QColor("#c92a2a"))
    check("couleur appliquée",
          ed.currentCharFormat().foreground().color().name() == "#c92a2a")
    ed.apply_highlight(QColor("#ffff00"))
    check("surlignage appliqué",
          ed.currentCharFormat().background().color().name() == "#ffff00")
    ed.clear_formatting()
    check("effacement mise en forme",
          ed.currentCharFormat().fontWeight() <= 500)

    # -- undo / redo -----------------------------------------------------
    cursor.clearSelection()
    ed.setTextCursor(cursor)
    ed.textCursor().insertText("XYZ")
    check("annuler disponible", ed.document().isUndoAvailable())
    ed.undo()
    check("annuler fonctionne", "XYZ" not in ed.toPlainText())
    ed.redo()
    check("rétablir fonctionne", "XYZ" in ed.toPlainText())

    # -- alignements et paragraphes --------------------------------------
    ed.selectAll()
    from PySide6.QtCore import Qt
    ed.setAlignment(Qt.AlignJustify)
    check("alignement justifié", ed.alignment() == Qt.AlignJustify)
    ed.set_line_spacing(150)
    check("interligne 1,5",
          ed.textCursor().blockFormat().lineHeight() == 150)
    ed.change_indent(24)
    check("retrait augmenté", ed.textCursor().blockFormat().indent() == 1)

    # -- listes -----------------------------------------------------------
    ed.setPlainText("Item un\nItem deux\nItem trois")
    ed.selectAll()
    ed.toggle_list(QTextListFormat.Style.ListDisc)
    liste = ed.textCursor().currentList()
    check("liste à puces créée", liste is not None
          and liste.count() == 3, f"count={liste.count() if liste else 0}")
    ed.toggle_list(QTextListFormat.Style.ListDisc)
    check("liste retirée", ed.textCursor().currentList() is None)

    # -- titres et TDM -----------------------------------------------------
    ed.setPlainText("Introduction\nTexte du chapitre\nConclusion")
    cursor = ed.textCursor()
    cursor.setPosition(0)
    cursor.setPosition(12, cursor.MoveMode.KeepAnchor)
    ed.setTextCursor(cursor)
    ed.apply_heading(1)
    heads = ed.collect_headings()
    check("titre collecté", heads == [(1, "Introduction")], str(heads))
    cursor.movePosition(cursor.MoveOperation.End)
    ed.setTextCursor(cursor)
    ed.insert_toc(heads)
    check("TDM insérée", ed.has_toc())
    ed.replace_toc(heads)
    check("TDM mise à jour", ed.has_toc())

    # -- tableaux -----------------------------------------------------------
    ed.setPlainText("Avant tableau")
    ed.textCursor().movePosition(ed.textCursor().MoveOperation.End)
    ed.insert_table(3, 4)
    table = ed.textCursor().currentTable()
    check("tableau inséré", table is not None)
    check("dimensions tableau", table.rows() == 3 and table.columns() == 4)
    table.cellAt(1, 2).firstCursorPosition().insertText("cellule")
    check("contenu cellule", "cellule" in table.cellAt(1, 2).firstCursorPosition()
          .block().text())

    # -- image ---------------------------------------------------------------
    img = QImage(320, 200, QImage.Format_RGB32)
    img.fill(QColor("#1f6fd6"))
    painter = QPainter(img)
    painter.end()
    tmp_img = os.path.join(tempfile.gettempdir(), "wu_test_img.png")
    img.save(tmp_img)
    ed.textCursor().movePosition(ed.textCursor().MoveOperation.End)
    ed.insert_image(tmp_img)
    check("image insérée", len(ed.image_resources) == 1)

    # -- lien et date ---------------------------------------------------------
    ed.textCursor().movePosition(ed.textCursor().MoveOperation.End)
    ed.insert_hyperlink("Site web", "https://exemple.org")
    check("lien inséré", "exemple.org" in ed.toHtml())
    ed.insert_date(False)
    check("date insérée", "/" in ed.toPlainText())

    # -- saut de page -----------------------------------------------------------
    before = len(ed._break_positions)
    removed_first = ed.toggle_page_break()
    check("saut de page inséré", not removed_first
          and len(ed._break_positions) == before + 1)
    removed_second = ed.toggle_page_break()
    check("saut de page retiré", removed_second)

    # -- enregistrement DOCX ------------------------------------------------------
    ed.setPlainText("")
    ed.setHtml("<h1>Titre principal</h1><p>Un paragraphe avec du "
               "<b>gras</b> et de l'<i>italique</i>.</p>"
               "<p style='text-align:center'>Centré</p>"
               "<ul><li>Puce 1</li><li>Puce 2</li></ul>")
    ed.document().setModified(True)
    tmp_docx = os.path.join(tempfile.gettempdir(), "wu_test.docx")
    if os.path.exists(tmp_docx):
        os.remove(tmp_docx)
    docx_io.save_docx(tmp_docx, ed, win.page_setup, win.default_font)
    check("DOCX écrit", os.path.exists(tmp_docx) and os.path.getsize(tmp_docx) > 5000)

    # -- réouverture DOCX -----------------------------------------------------------
    data = docx_io.open_docx(tmp_docx)
    check("DOCX relu : titre", "<h1>" in data["html"], data["html"][:80])
    check("DOCX relu : gras", "font-weight:bold" in data["html"])
    check("DOCX relu : italique", "font-style:italic" in data["html"])
    check("DOCX relu : centré", "text-align:center" in data["html"])
    check("DOCX relu : puces", "<ul>" in data["html"])

    ed.image_resources.clear()
    ed.load_html(data["html"])
    check("recharge HTML dans l'éditeur", "Titre principal" in ed.toPlainText())

    # -- export PDF -------------------------------------------------------------------
    tmp_pdf = os.path.join(tempfile.gettempdir(), "wu_test.pdf")
    if os.path.exists(tmp_pdf):
        os.remove(tmp_pdf)
    pages = export.export_pdf(tmp_pdf, ed)
    check("PDF exporté", os.path.exists(tmp_pdf)
          and os.path.getsize(tmp_pdf) > 1000)
    check("PDF paginé", pages >= 1, f"pages={pages}")
    with open(tmp_pdf, "rb") as fh:
        head = fh.read(5)
    check("signature PDF", head == b"%PDF-")

    # -- impression vers PDF ------------------------------------------------------------
    tmp_print = os.path.join(tempfile.gettempdir(), "wu_test_print.pdf")
    if os.path.exists(tmp_print):
        os.remove(tmp_print)
    from PySide6.QtPrintSupport import QPrinter
    printer = QPrinter(QPrinter.HighResolution)
    printer.setOutputFileName(tmp_print)
    printer.setOutputFormat(QPrinter.PdfFormat)
    export.print_document(printer, ed)
    check("impression (PDF) générée", os.path.exists(tmp_print)
          and os.path.getsize(tmp_print) > 1000)

    # -- export HTML et TXT ----------------------------------------------------------------
    tmp_html = os.path.join(tempfile.gettempdir(), "wu_test.html")
    export.export_html(tmp_html, ed)
    check("HTML exporté", os.path.exists(tmp_html)
          and "<body" in open(tmp_html, encoding="utf-8").read())
    tmp_txt = os.path.join(tempfile.gettempdir(), "wu_test.txt")
    export.export_text(tmp_txt, ed)
    check("TXT exporté", os.path.exists(tmp_txt))

    # -- ouverture HTML dans la fenêtre ---------------------------------------------------
    ed.load_html(open(tmp_html, encoding="utf-8").read())
    check("HTML rechargé", "Titre principal" in ed.toPlainText())

    # -- mise en page ------------------------------------------------------------------------
    win.page_setup.landscape = True
    win.page_setup.margins["left"] = 15.0
    ed.apply_page_setup(win.page_setup)
    check("orientation paysage",
          win.page_setup.paper_width_mm() > win.page_setup.paper_height_mm())
    check("marges appliquées", ed._margins_px[0] > 0)
    win.page_setup.page_numbers = True
    win.page_setup.header_text = "En-tête de test"
    win.page_setup.footer_text = "Pied de test"
    tmp_pdf2 = os.path.join(tempfile.gettempdir(), "wu_test2.pdf")
    export.export_pdf(tmp_pdf2, ed)
    check("PDF avec en-tête/pied", os.path.exists(tmp_pdf2))

    # -- thème ---------------------------------------------------------------------------------
    win.toggle_theme()
    app.processEvents()
    check("bascule mode sombre", win.dark_mode)
    win.toggle_theme()
    app.processEvents()
    check("retour mode clair", not win.dark_mode)

    # -- zoom ------------------------------------------------------------------------------------
    zoom0 = ed.zoom_percent()
    ed.zoomIn(1)
    check("zoom avant", ed.zoom_percent() > zoom0)
    ed.zoomOut(1)
    check("zoom arrière", abs(ed.zoom_percent() - zoom0) <= 2)

    # -- modèles ------------------------------------------------------------------------------------
    from word_ultra.templates import TEMPLATES
    for name, html, _tip in TEMPLATES:
        ed.new_document(html)
        app.processEvents()
        check(f"modèle « {name} »", len(ed.toPlainText()) > 0 or name == "Page vierge")

    # -- détection modifications ----------------------------------------------------------------------
    ed.new_document("<p>Test</p>")
    app.processEvents()
    check("document propre au départ", not ed.document().isModified())
    ed.textCursor().insertText("x")
    check("modification détectée", ed.document().isModified())

    # ---------------------------------------------------------------------------------------------
    print()
    print(f"Résultat : {len(PASSED)} réussis, {len(FAILED)} échoués")
    if FAILED:
        for name, detail in FAILED:
            print(f"  ÉCHEC : {name} {detail}")
        sys.exit(1)
    print("TOUS LES TESTS SONT PASSÉS")


if __name__ == "__main__":
    main()
