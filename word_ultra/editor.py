"""Éditeur de document de Word Ultra V2.

QTextEdit spécialisé qui affiche le document sous forme de pages A4
(largeur réelle de la feuille, marges, repères de pagination), gère le
zoom, les listes, les tableaux, les images, les sauts de page et la
table des matières.
"""

import math

from PySide6.QtCore import QSizeF, Qt, QTimer, QUrl
from PySide6.QtGui import (QColor, QFont, QImage, QTextBlockFormat,
                           QTextCharFormat, QTextCursor, QTextDocument,
                           QTextFormat, QTextImageFormat, QTextLength,
                           QTextListFormat, QTextTableFormat)
from PySide6.QtWidgets import QFrame, QTextEdit

from .constants import (BASE_POINT_SIZE, DEFAULT_MARGINS_MM, DEFAULT_PAGE_SIZE,
                        MM_TO_PX, PAGE_SIZES_MM)

TOC_PROPERTY = QTextFormat.UserProperty + 1

_LINE_SPACING_TYPES = {"proportional": 1, "minimum": 2, "fixed": 3}


class PageSetup:
    """Paramètres de mise en page du document."""

    def __init__(self):
        self.size_name = DEFAULT_PAGE_SIZE
        self.landscape = False
        self.margins = dict(DEFAULT_MARGINS_MM)
        self.header_text = ""
        self.footer_text = ""
        self.page_numbers = False

    def paper_size_mm(self):
        """Retourne (largeur, hauteur) en millimètres, orientation incluse."""
        w, h = PAGE_SIZES_MM.get(self.size_name, PAGE_SIZES_MM[DEFAULT_PAGE_SIZE])
        if self.landscape:
            return h, w
        return w, h

    def paper_width_mm(self):
        return self.paper_size_mm()[0]

    def paper_height_mm(self):
        return self.paper_size_mm()[1]

    def content_width_mm(self):
        return self.paper_width_mm() - self.margins["left"] - self.margins["right"]

    def content_height_mm(self):
        return self.paper_height_mm() - self.margins["top"] - self.margins["bottom"]


class Editor(QTextEdit):
    """Zone d'édition paginée avec rendu de type page de papier."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.NoFrame)
        self.setAcceptRichText(True)
        self.setLineWrapMode(QTextEdit.FixedPixelWidth)
        self.setCursorWidth(2)
        self.document().setDocumentMargin(0)

        self.page_setup = PageSetup()
        self.image_resources = {}
        self._img_counter = 0

        self._gutter = 0
        self._paper_w = 0
        self._content_w = 0
        self._content_h = 0
        self._margins_px = (0, 0, 0, 0)
        self._h_margins = 0
        self._gutter_color = QColor("#9c9c9c")
        self._base_point_size = BASE_POINT_SIZE
        self._zoom_steps = 0
        self._break_positions = []

        self._relayout_timer = QTimer(self)
        self._relayout_timer.setSingleShot(True)
        self._relayout_timer.setInterval(0)
        self._relayout_timer.timeout.connect(self._relayout)
        self.textChanged.connect(self._update_break_markers)

        self._relayout()

    # ------------------------------------------------------------------
    # Mise en page et rendu
    # ------------------------------------------------------------------
    def _relayout(self):
        ps = self.page_setup
        paper_w = max(120, round(ps.paper_width_mm() * MM_TO_PX))
        paper_h = max(120, round(ps.paper_height_mm() * MM_TO_PX))
        left = round(ps.margins["left"] * MM_TO_PX)
        right = round(ps.margins["right"] * MM_TO_PX)
        top = round(ps.margins["top"] * MM_TO_PX)
        bottom = round(ps.margins["bottom"] * MM_TO_PX)
        content_w = max(60, paper_w - left - right)
        content_h = max(60, paper_h - top - bottom)

        avail = self.viewport().width() + self._h_margins
        gutter = max(0, (avail - paper_w) // 2)
        self._gutter = gutter
        self._paper_w = paper_w
        self._content_w = content_w
        self._content_h = content_h
        self._margins_px = (left, top, right, bottom)
        self.setViewportMargins(gutter + left, top, gutter + right, bottom)
        self._h_margins = 2 * gutter + left + right
        self.setLineWrapColumnOrWidth(content_w)
        self.document().setPageSize(QSizeF(content_w, content_h))
        self._update_break_markers()
        self.viewport().update()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._relayout_timer.start()

    def set_gutter_color(self, color):
        self._gutter_color = QColor(color)
        self.update()

    def apply_page_setup(self, setup):
        self.page_setup = setup
        self._relayout()
        self.viewport().update()

    def paintEvent(self, event):
        super().paintEvent(event)
        from PySide6.QtGui import QPainter, QPen

        p = QPainter(self.viewport())
        p.setRenderHint(QPainter.Antialiasing, False)
        scroll = self.verticalScrollBar().value()
        vh = self.viewport().height()
        vw = self.viewport().width()
        ch = self._content_h

        if ch > 0:
            line_pen = QPen(self._gutter_color, 1, Qt.DashLine)
            text_pen = QPen(QColor(self._gutter_color).darker(130), 1)
            k0 = max(1, int(scroll // ch))
            k1 = int((scroll + vh) // ch) + 1
            for k in range(k0, k1 + 1):
                y = k * ch - scroll
                if 0 <= y <= vh:
                    p.setPen(line_pen)
                    p.drawLine(0, y, vw, y)
                    label = f"Page {k + 1}"
                    p.setPen(text_pen)
                    f = p.font()
                    f.setPointSize(8)
                    p.setFont(f)
                    rect_y = min(max(y + 3, 2), vh - 14)
                    p.drawText(0, rect_y, vw, 12, Qt.AlignHCenter, label)
            p.setPen(text_pen)
            for pos in self._break_positions:
                y = pos - scroll
                if 0 < y < vh:
                    p.drawLine(0, y, vw, y)
                    p.drawLine(0, y + 2, vw, y + 2)
                    f = p.font()
                    f.setPointSize(8)
                    f.setItalic(True)
                    p.setFont(f)
                    p.drawText(6, y + 4, vw - 12, 12, Qt.AlignLeft, "Saut de page")
        p.end()

    def _update_break_markers(self):
        positions = []
        lay = self.document().documentLayout()
        block = self.document().firstBlock()
        flag = QTextFormat.PageBreakFlag.PageBreak_AlwaysAfter
        while block.isValid():
            if block.blockFormat().pageBreakPolicy() & flag:
                positions.append(lay.blockBoundingRect(block).bottom() + 6)
            block = block.next()
        self._break_positions = positions

    # ------------------------------------------------------------------
    # Documents
    # ------------------------------------------------------------------
    def load_html(self, html):
        """Remplace le contenu par *html* (utilisé à l'ouverture)."""
        self.clear()
        self.image_resources = {}
        self.setHtml(html)
        self.document().setModified(False)

    def new_document(self, html):
        self.load_html(html)
        self.document().clearUndoRedoStacks()

    # ------------------------------------------------------------------
    # Informations
    # ------------------------------------------------------------------
    def word_count(self):
        import re
        return len(re.findall(r"[\w'’\-]+", self.toPlainText(), re.UNICODE))

    def char_count(self):
        return len(self.toPlainText())

    def page_count(self):
        pc = self.document().documentLayout().pageCount()
        return max(1, pc)

    def current_page(self):
        if self._content_h <= 0:
            return 1
        y = self.document().documentLayout().blockBoundingRect(
            self.textCursor().block()).top()
        return max(1, int(y // self._content_h) + 1)

    def zoom_percent(self):
        size = self.document().defaultFont().pointSizeF()
        if size <= 0:
            size = self._base_point_size
        return int(round(100.0 * size / self._base_point_size))

    # ------------------------------------------------------------------
    # Mise en forme de caractères
    # ------------------------------------------------------------------
    def apply_font_family(self, family):
        self.setFontFamily(family)

    def apply_font_size(self, points):
        try:
            value = float(points)
        except (TypeError, ValueError):
            return
        if value > 0:
            self.setFontPointSize(value)

    def toggle_bold(self):
        fmt = self.currentCharFormat()
        self.setFontWeight(QFont.Normal if fmt.fontWeight() > QFont.Normal else QFont.Bold)

    def is_bold(self):
        return self.currentCharFormat().fontWeight() > QFont.Normal

    def is_italic(self):
        return self.currentCharFormat().fontItalic()

    def is_underline(self):
        return self.currentCharFormat().fontUnderline()

    def is_strike(self):
        return self.currentCharFormat().fontStrikeOut()

    def toggle_strike(self):
        fmt = self.currentCharFormat()
        fmt.setFontStrikeOut(not fmt.fontStrikeOut())
        self.mergeCurrentCharFormat(fmt)

    def apply_text_color(self, color):
        fmt = QTextCharFormat()
        fmt.setForeground(color)
        self.mergeCurrentCharFormat(fmt)

    def apply_highlight(self, color):
        fmt = QTextCharFormat()
        fmt.setBackground(color)
        self.mergeCurrentCharFormat(fmt)

    def clear_formatting(self):
        cursor = self.textCursor()
        if not cursor.hasSelection():
            cursor.select(QTextCursor.BlockUnderCursor)
        fmt = QTextCharFormat()
        base = self.document().defaultFont()
        fmt.setFontFamily(base.family())
        fmt.setFontPointSize(base.pointSizeF())
        fmt.setFontWeight(QFont.Normal)
        fmt.setFontItalic(False)
        fmt.setFontUnderline(False)
        fmt.setFontStrikeOut(False)
        fmt.setForeground(Qt.black)
        fmt.setBackground(Qt.transparent)
        cursor.setCharFormat(fmt)
        bf = QTextBlockFormat()
        bf.setAlignment(Qt.AlignLeft)
        cursor.setBlockFormat(bf)

    # ------------------------------------------------------------------
    # Paragraphes
    # ------------------------------------------------------------------
    def set_line_spacing(self, percent):
        cursor = self.textCursor()
        blocks = self._selected_blocks(cursor)
        for block in blocks:
            bf = QTextBlockFormat(block.blockFormat())
            bf.setLineHeight(float(percent), _LINE_SPACING_TYPES["proportional"])
            sel = QTextCursor(block)
            sel.setBlockFormat(bf)

    def change_indent(self, delta_px=24):
        cursor = self.textCursor()
        blocks = self._selected_blocks(cursor)
        for block in blocks:
            bf = QTextBlockFormat(block.blockFormat())
            bf.setIndent(max(0, bf.indent() + (1 if delta_px > 0 else -1)))
            sel = QTextCursor(block)
            sel.setBlockFormat(bf)

    def _selected_blocks(self, cursor):
        doc = self.document()
        if cursor.hasSelection():
            start = doc.findBlock(cursor.selectionStart())
            end = doc.findBlock(cursor.selectionEnd())
        else:
            start = end = cursor.block()
        blocks = []
        block = start
        while True:
            blocks.append(block)
            if block == end:
                break
            block = block.next()
            if not block.isValid():
                break
        return blocks

    # ------------------------------------------------------------------
    # Listes
    # ------------------------------------------------------------------
    def toggle_list(self, style):
        cursor = self.textCursor()
        current = cursor.currentList()
        if current is not None and current.format().style() == style:
            for block in self._selected_blocks(cursor):
                bf = QTextBlockFormat(block.blockFormat())
                bf.setObjectIndex(-1)
                sel = QTextCursor(block)
                sel.setBlockFormat(bf)
            return
        fmt = QTextListFormat()
        fmt.setStyle(style)
        fmt.setIndent(1)
        if current is not None:
            fmt.setIndent(current.format().indent())
        cursor.createList(fmt)

    # ------------------------------------------------------------------
    # Titres / styles
    # ------------------------------------------------------------------
    _HEADING_SIZES = {0: 11.0, 1: 20.0, 2: 16.0, 3: 14.0, 4: 12.0, 5: 11.0, 6: 11.0}

    def apply_heading(self, level):
        cursor = self.textCursor()
        blocks = self._selected_blocks(cursor)
        for block in blocks:
            bf = QTextBlockFormat(block.blockFormat())
            bf.setHeadingLevel(level)
            sel = QTextCursor(block)
            sel.setBlockFormat(bf)
            bcf = QTextCharFormat()
            font = QFont(self.document().defaultFont())
            if level:
                font.setPointSizeF(self._HEADING_SIZES.get(level, 11.0))
                font.setBold(True)
            else:
                font.setPointSizeF(self._base_point_size)
                font.setBold(False)
            bcf.setFont(font)
            sel.setBlockCharFormat(bcf)

    # ------------------------------------------------------------------
    # Insertions
    # ------------------------------------------------------------------
    def insert_image(self, path):
        image = QImage(path)
        if image.isNull():
            raise ValueError(f"Image illisible : {path}")
        self._img_counter += 1
        name = f"wu_img_{self._img_counter}.png"
        self.image_resources[name] = image
        fmt = QTextImageFormat()
        fmt.setName(name)
        width = image.width()
        if width > self._content_w:
            ratio = self._content_w / float(width)
            fmt.setWidth(self._content_w)
            fmt.setHeight(int(image.height() * ratio))
        cursor = self.textCursor()
        cursor.insertImage(fmt)
        self.setTextCursor(cursor)

    def insert_table(self, rows, cols):
        rows = max(1, int(rows))
        cols = max(1, int(cols))
        fmt = QTextTableFormat()
        fmt.setAlignment(Qt.AlignLeft)
        fmt.setBorder(1)
        fmt.setBorderBrush(Qt.black)
        fmt.setBorderStyle(QTextTableFormat.BorderStyle_Solid)
        fmt.setCellPadding(4)
        fmt.setCellSpacing(0)
        fmt.setColumnWidthConstraints([QTextLength(QTextLength.PercentageLength,
                                                   100.0 / cols)] * cols)
        cursor = self.textCursor()
        table = cursor.insertTable(rows, cols, fmt)
        self.setTextCursor(table.cellAt(0, 0).firstCursorPosition())

    def insert_shape(self):
        fmt = QTextTableFormat()
        fmt.setBorder(2)
        fmt.setBorderBrush(QColor("#1f6fd6"))
        fmt.setBorderStyle(QTextTableFormat.BorderStyle_Solid)
        fmt.setCellPadding(12)
        fmt.setCellSpacing(0)
        fmt.setAlignment(Qt.AlignCenter)
        fmt.setColumnWidthConstraints([QTextLength(QTextLength.PercentageLength, 60.0)])
        cursor = self.textCursor()
        table = cursor.insertTable(1, 1, fmt)
        cell_fmt = table.cellFormat()
        cell_fmt.setBackgroundColor(QColor("#dbe9fb"))
        table.setCellFormat(cell_fmt)
        cell = table.cellAt(0, 0)
        cell.firstCursorPosition().insertText("Forme : cliquez ici pour taper votre texte.")
        self.setTextCursor(cell.firstCursorPosition())

    def insert_hyperlink(self, text, url):
        text = (text or "").strip() or url
        safe_url = url.replace('"', "%22")
        safe_text = text.replace("<", "&lt;").replace(">", "&gt;")
        self.textCursor().insertHtml(f'<a href="{safe_url}">{safe_text}</a>')

    def insert_date(self, long_format=True):
        from datetime import datetime
        from locale import LC_TIME, format_string, setlocale
        try:
            setlocale(LC_TIME, "fr_FR.UTF-8")
        except Exception:
            pass
        if long_format:
            try:
                text = datetime.now().strftime("%A %d %B %Y")
            except Exception:
                text = datetime.now().strftime("%d/%m/%Y")
            text = text.capitalize()
        else:
            text = datetime.now().strftime("%d/%m/%Y")
        self.textCursor().insertText(text)

    def toggle_page_break(self):
        """Ajoute ou retire un saut de page après le paragraphe courant."""
        cursor = self.textCursor()
        flag = QTextFormat.PageBreakFlag.PageBreak_AlwaysAfter
        blocks = self._selected_blocks(cursor)
        block = blocks[-1]
        bf = QTextBlockFormat(block.blockFormat())
        if bf.pageBreakPolicy() & flag:
            bf.setPageBreakPolicy(QTextFormat.PageBreakFlag.PageBreak_Auto)
            removed = True
        else:
            bf.setPageBreakPolicy(flag)
            removed = False
        sel = QTextCursor(block)
        sel.setBlockFormat(bf)
        return removed

    # ------------------------------------------------------------------
    # Table des matières
    # ------------------------------------------------------------------
    def collect_headings(self):
        """Retourne [(niveau, texte)] des titres du document (niveaux 1-3)."""
        result = []
        block = self.document().firstBlock()
        while block.isValid():
            level = block.blockFormat().headingLevel()
            if 1 <= level <= 3 and block.text().strip():
                result.append((level, block.text().strip()))
            block = block.next()
        return result

    def insert_toc(self, entries):
        """Insère une table des matières (marquée pour mise à jour)."""
        cursor = self.textCursor()
        cursor.beginEditBlock()
        title_fmt = QTextBlockFormat()
        title_fmt.setProperty(TOC_PROPERTY, 1)
        title_fmt.setTopMargin(6)
        title_fmt.setBottomMargin(6)
        cursor.setBlockFormat(title_fmt)
        title_char = QTextCharFormat()
        title_font = QFont(self.document().defaultFont())
        title_font.setPointSizeF(16)
        title_font.setBold(True)
        title_char.setFont(title_font)
        cursor.setBlockCharFormat(title_char)
        cursor.insertText("Table des matières")
        for level, text in entries:
            bf = QTextBlockFormat()
            bf.setProperty(TOC_PROPERTY, 1)
            bf.setIndent(level - 1)
            bf.setTopMargin(2)
            cursor.insertBlock(bf)
            char_fmt = QTextCharFormat()
            font = QFont(self.document().defaultFont())
            font.setPointSizeF(self._base_point_size)
            font.setBold(False)
            char_fmt.setFont(font)
            cursor.setBlockCharFormat(char_fmt)
            cursor.insertText(text)
        cursor.endEditBlock()

    def _toc_blocks(self):
        blocks = []
        block = self.document().firstBlock()
        while block.isValid():
            if block.blockFormat().property(TOC_PROPERTY) == 1:
                blocks.append(block)
            block = block.next()
        return blocks

    def has_toc(self):
        return bool(self._toc_blocks())

    def replace_toc(self, entries):
        """Supprime l'ancienne table des matières puis insère la nouvelle."""
        blocks = self._toc_blocks()
        if blocks:
            cursor = self.textCursor()
            cursor.beginEditBlock()
            first = blocks[0]
            last = blocks[-1]
            cursor.setPosition(first.position())
            cursor.setPosition(last.position() + last.length() - 1,
                               QTextCursor.KeepAnchor)
            cursor.removeSelectedText()
            cursor.endEditBlock()
        if entries:
            self.insert_toc(entries)
