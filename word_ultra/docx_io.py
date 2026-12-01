"""Lecture et écriture de fichiers .docx avec python-docx.

- open_docx(path) : convertit un DOCX en HTML pour l'éditeur et renvoie
  la mise en page (taille, marges, orientation), les en-têtes/pieds de
  page et les images extraites.
- save_docx(path, editor) : convertit le document de l'éditeur (QTextDocument)
  en un vrai fichier DOCX (paragraphes, styles, listes, tableaux, images,
  en-têtes/pieds de page, numérotation, sauts de page).
"""

import io
import os

from docx import Document as DocxDocument
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QColor, QImage, QTextCharFormat, QTextFormat

ALIGN_MAP = {
    WD_ALIGN_PARAGRAPH.CENTER: "center",
    WD_ALIGN_PARAGRAPH.RIGHT: "right",
    WD_ALIGN_PARAGRAPH.JUSTIFY: "justify",
    WD_ALIGN_PARAGRAPH.LEFT: "left",
}

_HIGHLIGHT_COLORS = {
    "yellow": "#ffff00", "green": "#00ff00", "cyan": "#00ffff",
    "magenta": "#ff00ff", "blue": "#0000ff", "red": "#ff0000",
    "darkblue": "#00008b", "darkcyan": "#008b8b", "darkgreen": "#006400",
    "darkmagenta": "#8b008b", "darkred": "#8b0000", "darkyellow": "#808000",
    "darkgray": "#a9a9a9", "lightgray": "#d3d3d3", "black": "#000000",
    "white": "#ffffff",
}

# --------------------------------------------------------------------------
# Lecture DOCX -> HTML
# --------------------------------------------------------------------------


def _escape(text):
    return (text.replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def _run_html(run, doc, images):
    """Convertit un run python-docx en HTML + gère les images et sauts."""
    html_parts = []
    for child in run._element:
        tag = child.tag
        if tag == qn("w:br"):
            if child.get(qn("w:type")) == "page":
                html_parts.append("{{PAGEBREAK}}")
            else:
                html_parts.append("<br>")
            continue
        if tag == qn("w:tab"):
            html_parts.append("&nbsp;&nbsp;&nbsp;&nbsp;")
            continue
        if tag in (qn("w:t"),):
            html_parts.append(_escape(child.text or ""))
            continue
        if tag == qn("w:drawing") or tag == qn("w:pict"):
            blips = child.findall(".//" + qn("a:blip"))
            for blip in blips:
                rid = blip.get(qn("r:embed")) or blip.get(qn("r:link"))
                if not rid:
                    continue
                try:
                    part = doc.part.related_parts[rid]
                except KeyError:
                    continue
                image = QImage.fromData(part.blob)
                if image.isNull():
                    continue
                name = f"docx_img_{len(images)}.png"
                images.append((name, image))
                width = height = ""
                extent = child.find(".//" + qn("wp:extent"))
                if extent is not None:
                    cx = int(extent.get("cx", "0")) / 9525.0
                    cy = int(extent.get("cy", "0")) / 9525.0
                    if cx > 0:
                        width = f' width="{int(cx)}"'
                    if cy > 0:
                        height = f' height="{int(cy)}"'
                html_parts.append(f'<img src="{name}"{width}{height}>')
            continue
        if tag == qn("w:fldSimple"):
            instr = child.get(qn("w:instr")) or ""
            if "PAGE" in instr.upper():
                html_parts.append("{PAGE}")
            else:
                inner = "".join(t.text or "" for t in child.findall(".//" + qn("w:t")))
                html_parts.append(_escape(inner))
            continue
        # felds complexes (fldChar / instrText)
        if tag == qn("w:instrText") and "PAGE" in (child.text or "").upper():
            html_parts.append("{PAGE}")
            continue
    if not html_parts:
        return ""
    content = "".join(html_parts)
    if content == "":
        return ""

    rpr = run._element.find(qn("w:rPr"))
    styles = []
    font_name = None
    bold = italic = underline = strike = False
    sup = sub = False
    size_pt = None
    color_hex = None
    bg_hex = None
    if rpr is not None:
        fonts = rpr.find(qn("w:rFonts"))
        if fonts is not None:
            font_name = fonts.get(qn("w:ascii")) or fonts.get(qn("w:hAnsi"))
        bold = rpr.find(qn("w:b")) is not None and _is_on(rpr.find(qn("w:b")))
        italic = rpr.find(qn("w:i")) is not None and _is_on(rpr.find(qn("w:i")))
        u = rpr.find(qn("w:u"))
        underline = u is not None and u.get(qn("w:val"), "single") != "none"
        strike = rpr.find(qn("w:strike")) is not None and _is_on(rpr.find(qn("w:strike")))
        vert = rpr.find(qn("w:vertAlign"))
        if vert is not None:
            sup = vert.get(qn("w:val")) == "superscript"
            sub = vert.get(qn("w:val")) == "subscript"
        sz = rpr.find(qn("w:sz"))
        if sz is not None and sz.get(qn("w:val")):
            try:
                size_pt = int(sz.get(qn("w:val"))) / 2.0
            except ValueError:
                pass
        col = rpr.find(qn("w:color"))
        if col is not None:
            val = col.get(qn("w:val"), "")
            if val and val.lower() != "auto":
                color_hex = "#" + val
        hl = rpr.find(qn("w:highlight"))
        if hl is not None:
            bg_hex = _HIGHLIGHT_COLORS.get(hl.get(qn("w:val"), ""))
        shd = rpr.find(qn("w:shd"))
        if shd is not None and not bg_hex:
            fill = shd.get(qn("w:fill"), "")
            if fill and fill.lower() not in ("auto", "ffffff"):
                bg_hex = "#" + fill

    css = []
    if font_name:
        css.append(f"font-family:'{font_name}'")
    if size_pt:
        css.append(f"font-size:{size_pt}pt")
    if bold:
        css.append("font-weight:bold")
    if italic:
        css.append("font-style:italic")
    if underline:
        css.append("text-decoration:underline")
    if strike:
        css.append("text-decoration:line-through")
    if color_hex:
        css.append(f"color:{color_hex}")
    if bg_hex:
        css.append(f"background-color:{bg_hex}")
    if sup:
        css.append("vertical-align:super")
    if sub:
        css.append("vertical-align:sub")

    if css:
        return f'<span style="{";".join(css)}">{content}</span>'
    return content


def _is_on(element):
    val = element.get(qn("w:val"), "true")
    return val.lower() not in ("false", "0", "none", "off")


def _para_list_kind(para):
    """Retourne 'ul', 'ol' ou None selon la numérotation du paragraphe."""
    style_name = (para.style.name or "") if para.style is not None else ""
    low = style_name.lower()
    ppr = para._p.pPr
    has_num = ppr is not None and ppr.find(qn("w:numPr")) is not None
    if not has_num and not low.startswith("list"):
        return None
    if "number" in low:
        return "ol"
    if "bullet" in low:
        return "ul"
    return "ul" if has_num or low.startswith("list") else None


def _para_html(para, doc, images):
    """HTML d'un paragraphe simple.

    Retourne (html, list_kind) ; html vaut None pour un saut de page.
    """
    runs_html = "".join(_run_html(run, doc, images) for run in para.runs)
    if "{{PAGEBREAK}}" in runs_html:
        return None, "pagebreak"
    align = ALIGN_MAP.get(para.alignment)
    css = []
    if align and align != "left":
        css.append(f"text-align:{align}")
    pf = para.paragraph_format
    if pf.left_indent is not None:
        css.append(f"margin-left:{pf.left_indent.pt:.0f}pt")
    if pf.first_line_indent is not None and pf.first_line_indent.pt > 0:
        css.append(f"text-indent:{pf.first_line_indent.pt:.0f}pt")

    style_name = (para.style.name or "") if para.style is not None else ""
    low = style_name.lower()
    for lvl in range(1, 7):
        if low in (f"heading {lvl}", f"titre {lvl}"):
            inner = f'<span style="{";".join(css)}">{runs_html}</span>' if css else runs_html
            return f"<h{lvl}>{inner}</h{lvl}>", None
    if css:
        runs_html = f'<span style="{";".join(css)}">{runs_html}</span>'
    kind = _para_list_kind(para)
    return runs_html, kind


def _cell_html(cell, doc, images):
    paras = []
    for para in cell.paragraphs:
        html, _kind = _para_html(para, doc, images)
        paras.append(html or "<br>")
    return "".join(f"<p>{p}</p>" for p in paras)


def _table_html(table, doc, images):
    rows_html = []
    for row in table.rows:
        cells_html = []
        for cell in row.cells:
            bg = ""
            shd = cell._tc.find(qn("w:tcPr") + "/" + qn("w:shd"))
            tcpr = cell._tc.find(qn("w:tcPr"))
            if tcpr is not None:
                shd = tcpr.find(qn("w:shd"))
                if shd is not None:
                    fill = shd.get(qn("w:fill"), "")
                    if fill and fill.lower() not in ("auto", "ffffff"):
                        bg = f' style="background-color:#{fill}"'
            cells_html.append(f"<td{bg}>{_cell_html(cell, doc, images)}</td>")
        rows_html.append("<tr>" + "".join(cells_html) + "</tr>")
    return ('<table border="1" cellspacing="0" cellpadding="4" width="100%">'
            + "".join(rows_html) + "</table>")


def _body_elements(doc):
    """Itère les paragraphes et tableaux du corps, dans l'ordre."""
    body = doc.element.body
    for child in body:
        if child.tag == qn("w:p"):
            yield ("p", child)
        elif child.tag == qn("w:tbl"):
            yield ("tbl", child)


def open_docx(path):
    """Ouvre un DOCX. Retourne un dict : html, images, layout, header, footer."""
    doc = DocxDocument(path)
    images = []

    # objets python-docx indexés par élément XML pour l'itération ordonnée
    para_by_el = {p._p: p for p in doc.paragraphs}
    table_by_el = {t._tbl: t for t in doc.tables}

    body_html = []
    list_buffer = []
    list_kind = None

    def flush_list():
        nonlocal list_buffer, list_kind
        if list_buffer:
            body_html.append(f"<{list_kind}>" + "".join(f"<li>{item}</li>" for item in list_buffer) + f"</{list_kind}>")
            list_buffer = []
            list_kind = None

    pagebreak_pending = [False]

    for kind, element in _body_elements(doc):
        if kind == "p":
            para = para_by_el.get(element)
            if para is None:
                continue
            if pagebreak_pending[0]:
                body_html.append('<p style="page-break-before:always"></p>')
                pagebreak_pending[0] = False
            html, list_kind_new = _para_html(para, doc, images)
            if html is None:
                pagebreak_pending[0] = True
                continue
            if list_kind_new:
                if list_kind and list_kind_new != list_kind:
                    flush_list()
                list_kind = list_kind_new
                list_buffer.append(html)
            else:
                flush_list()
                if html.strip():
                    body_html.append(f"<p>{html}</p>")
        else:
            flush_list()
            table = table_by_el.get(element)
            if table is not None:
                body_html.append(_table_html(table, doc, images))
    flush_list()

    html = "".join(body_html) or "<p></p>"

    layout = {}
    if doc.sections:
        sec = doc.sections[0]
        try:
            layout["width_mm"] = sec.page_width.mm
            layout["height_mm"] = sec.page_height.mm
        except (TypeError, AttributeError):
            pass
        try:
            layout["margins"] = {
                "top": sec.top_margin.mm, "bottom": sec.bottom_margin.mm,
                "left": sec.left_margin.mm, "right": sec.right_margin.mm,
            }
        except (TypeError, AttributeError):
            pass
        if layout.get("width_mm", 0) and layout["width_mm"] > layout.get("height_mm", 1):
            layout["landscape"] = True

    def section_text(section, part):
        try:
            obj = getattr(section, part)
        except Exception:
            return "", False
        if obj is None or obj.is_linked_to_previous:
            return "", False
        texts = []
        has_page_field = False
        for para in obj.paragraphs:
            xml = para._p.xml
            if "PAGE" in xml.upper() and "fld" in xml.lower():
                has_page_field = True
            texts.append(para.text.strip())
        joined = "\n".join(t for t in texts if t)
        return joined, has_page_field

    header, _hf = section_text(doc.sections[0], "header")
    footer, f_page = section_text(doc.sections[0], "footer")

    return {
        "html": html,
        "images": images,
        "layout": layout,
        "header": header,
        "footer": footer,
        "page_numbers": f_page,
    }


# --------------------------------------------------------------------------
# Écriture QTextDocument -> DOCX
# --------------------------------------------------------------------------


def _cm_from_px(px):
    from docx.shared import Cm
    return Cm(px * 2.54 / 96.0)


def _alignment_to_docx(qt_alignment):
    a = int(qt_alignment) & 0x0F
    if a == int(Qt.AlignHCenter):
        return WD_ALIGN_PARAGRAPH.CENTER
    if a == int(Qt.AlignRight):
        return WD_ALIGN_PARAGRAPH.RIGHT
    if a == int(Qt.AlignJustify):
        return WD_ALIGN_PARAGRAPH.JUSTIFY
    return WD_ALIGN_PARAGRAPH.LEFT


from PySide6.QtGui import QTextListFormat

_LIST_STYLE_MAP = {
    QTextListFormat.Style.ListDisc.value: "List Bullet",
    QTextListFormat.Style.ListCircle.value: "List Bullet 2",
    QTextListFormat.Style.ListSquare.value: "List Bullet 3",
    QTextListFormat.Style.ListDecimal.value: "List Number",
    QTextListFormat.Style.ListLowerAlpha.value: "List Number",
    QTextListFormat.Style.ListUpperAlpha.value: "List Number",
    QTextListFormat.Style.ListLowerRoman.value: "List Number 2",
    QTextListFormat.Style.ListUpperRoman.value: "List Number 2",
}


def _iter_frame_items(frame):
    """Itère (is_table, objet) dans l'ordre : QTextTable ou QTextBlock."""
    it = frame.begin()
    while not it.atEnd():
        table = it.currentFrame()
        if table is not None:
            yield True, table
        else:
            block = it.currentBlock()
            if block.isValid():
                yield False, block
        it += 1


def _add_runs(paragraph, block, editor, default_font):
    """Ajoute les runs (texte mis en forme, images) au paragraphe python-docx."""
    block_char_font = block.charFormat().font()

    frag = block.begin()
    while not frag.atEnd():
        fragment = frag.fragment()
        fmt = fragment.charFormat()
        text = fragment.text()
        if fmt.isImageFormat():
            image_fmt = fmt.toImageFormat()
            name = image_fmt.name()
            image = editor.image_resources.get(name)
            if image is None:
                resource = editor.document().resource(
                    QTextDocument.ImageResource, QUrl(name))
                if isinstance(resource, QImage) and not resource.isNull():
                    image = resource
            if image is not None and not image.isNull():
                buf = io.BytesIO()
                image.save(buf, "PNG")
                width_px = image_fmt.width() or image.width()
                try:
                    run = paragraph.add_run()
                    run.add_picture(io.BytesIO(buf.getvalue()),
                                    width=_cm_from_px(width_px))
                except Exception:
                    pass
            frag += 1
            continue
        if not text:
            frag += 1
            continue

        run = paragraph.add_run(text)
        font = fmt.font()

        family = font.family() or block_char_font.family() or default_font.family()
        if family:
            run.font.name = family
            from docx.oxml import OxmlElement
            rpr = run._element.get_or_add_rPr()
            rfonts = rpr.find(qn("w:rFonts"))
            if rfonts is None:
                rfonts = OxmlElement("w:rFonts")
                rpr.append(rfonts)
            rfonts.set(qn("w:ascii"), family)
            rfonts.set(qn("w:hAnsi"), family)

        size = font.pointSizeF()
        if size <= 0:
            size = block_char_font.pointSizeF()
        if size <= 0:
            size = default_font.pointSizeF()
        if size > 0:
            run.font.size = Pt(size)

        run.font.bold = font.bold() or block_char_font.bold()
        run.font.italic = font.italic() or block_char_font.italic()
        run.font.underline = font.underline() or block_char_font.underline()
        run.font.strike = font.strikeOut() or block_char_font.strikeOut()

        va = fmt.verticalAlignment()
        if va == QTextCharFormat.VerticalAlignment.AlignSuperScript:
            run.font.superscript = True
        elif va == QTextCharFormat.VerticalAlignment.AlignSubScript:
            run.font.subscript = True

        color = fmt.foreground()
        if color.isOpaque() and color.color() != QColor(0, 0, 0):
            qc = color.color()
            run.font.color.rgb = RGBColor(qc.red(), qc.green(), qc.blue())

        bg = fmt.background()
        if bg.isOpaque() and bg.color() != QColor(255, 255, 255):
            qc = bg.color()
            from docx.oxml import OxmlElement
            rpr = run._element.get_or_add_rPr()
            shd = OxmlElement("w:shd")
            shd.set(qn("w:val"), "clear")
            shd.set(qn("w:fill"), f"{qc.red():02x}{qc.green():02x}{qc.blue():02x}")
            rpr.append(shd)
        frag += 1


def _add_page_field(paragraph):
    """Ajoute un champ PAGE (numéro de page automatique) à un paragraphe."""
    from docx.oxml import OxmlElement
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), " PAGE ")
    run_el = OxmlElement("w:r")
    t_el = OxmlElement("w:t")
    t_el.text = "1"
    run_el.append(t_el)
    fld.append(run_el)
    paragraph._p.append(fld)


def _fill_docx_cell(cell, qt_cell, editor, default_font):
    paragraphs = []
    it = qt_cell.begin()
    while not it.atEnd():
        block = it.currentBlock()
        if block.isValid():
            paragraphs.append(block)
        it += 1
    if not paragraphs:
        paragraphs = [qt_cell.firstCursorPosition().block()]

    first = True
    for block in paragraphs:
        para = cell.paragraphs[0] if first else cell.add_paragraph()
        first = False
        bf = block.blockFormat()
        para.alignment = _alignment_to_docx(bf.alignment())
        level = bf.headingLevel()
        if level:
            try:
                para.style = cell.part.document.styles[f"Heading {level}"]
            except (KeyError, AttributeError):
                pass
        _add_runs(para, block, editor, default_font)


def _fill_docx_table(docx_table, qt_table, editor, default_font):
    for r in range(qt_table.rows()):
        for c in range(qt_table.columns()):
            if r < len(docx_table.rows) and c < len(docx_table.rows[r].cells):
                qt_cell = qt_table.cellAt(r, c)
                cell = docx_table.rows[r].cells[c]
                bg = qt_cell.format().backgroundColor()
                if bg.isValid() and bg != QColor(255, 255, 255):
                    from docx.oxml import OxmlElement
                    tcpr = cell._tc.get_or_add_tcPr()
                    shd = OxmlElement("w:shd")
                    shd.set(qn("w:val"), "clear")
                    shd.set(qn("w:fill"),
                            f"{bg.red():02x}{bg.green():02x}{bg.blue():02x}")
                    tcpr.append(shd)
                _fill_docx_cell(cell, qt_cell, editor, default_font)


def save_docx(path, editor, page_setup, default_font):
    """Enregistre le document de l'éditeur au format DOCX."""
    doc = DocxDocument()

    normal = doc.styles["Normal"]
    normal.font.name = default_font.family()
    normal.font.size = Pt(default_font.pointSizeF() or 11)

    sec = doc.sections[0]
    width_mm = page_setup.paper_width_mm()
    height_mm = page_setup.paper_height_mm()
    sec.orientation = (WD_ORIENT.LANDSCAPE if page_setup.landscape
                       else WD_ORIENT.PORTRAIT)
    sec.page_width = Mm(width_mm)
    sec.page_height = Mm(height_mm)
    sec.top_margin = Mm(page_setup.margins["top"])
    sec.bottom_margin = Mm(page_setup.margins["bottom"])
    sec.left_margin = Mm(page_setup.margins["left"])
    sec.right_margin = Mm(page_setup.margins["right"])

    header_text = (page_setup.header_text or "").strip()
    footer_text = (page_setup.footer_text or "").strip()

    if header_text:
        sec.header.is_linked_to_previous = False
        hp = sec.header.paragraphs[0]
        hp.text = header_text
        hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in hp.runs:
            run.font.size = Pt(9)

    if footer_text or page_setup.page_numbers:
        sec.footer.is_linked_to_previous = False
        fp = sec.footer.paragraphs[0]
        fp.text = footer_text
        fp.alignment = (WD_ALIGN_PARAGRAPH.CENTER if not footer_text
                        else WD_ALIGN_PARAGRAPH.LEFT)
        for run in fp.runs:
            run.font.size = Pt(9)
        if page_setup.page_numbers:
            _add_page_field(fp)

    pending_break = [False]

    def make_paragraph(block):
        para = doc.add_paragraph()
        bf = block.blockFormat()
        para.alignment = _alignment_to_docx(bf.alignment())
        level = bf.headingLevel()
        if level:
            try:
                para.style = doc.styles[f"Heading {level}"]
            except KeyError:
                pass
        if pending_break[0]:
            para.paragraph_format.page_break_before = True
            pending_break[0] = False
        if bf.pageBreakPolicy() & QTextFormat.PageBreakFlag.PageBreak_AlwaysAfter:
            pending_break[0] = True
        indent = bf.indent()
        if indent:
            para.paragraph_format.left_indent = _cm_from_px(indent * 36.0)
        lh = bf.lineHeight()
        lh_type = bf.lineHeightType()
        if lh > 0 and lh_type == 1:
            para.paragraph_format.line_spacing = lh / 100.0
        elif lh > 0 and lh_type in (2, 3):
            para.paragraph_format.line_spacing = Pt(lh * 0.75)
        text_list = block.textList()
        if text_list is not None:
            style_name = _LIST_STYLE_MAP.get(text_list.format().style().value,
                                             "List Bullet")
            try:
                para.style = doc.styles[style_name]
            except KeyError:
                pass
        _add_runs(para, block, editor, default_font)
        return para

    for is_table, obj in _iter_frame_items(editor.document().rootFrame()):
        if is_table:
            qt_table = obj
            docx_table = doc.add_table(rows=qt_table.rows(),
                                       cols=qt_table.columns())
            try:
                docx_table.style = "Table Grid"
            except KeyError:
                pass
            _fill_docx_table(docx_table, qt_table, editor, default_font)
            if pending_break[0]:
                pass
        else:
            block = obj
            text = block.text()
            if (not text.strip() and block.blockFormat().headingLevel() == 0
                    and not _block_has_image(block) and block.textList() is None):
                if pending_break[0] or block.length() > 1:
                    make_paragraph(block)
                continue
            make_paragraph(block)

    try:
        doc.save(path)
    except PermissionError as exc:
        raise PermissionError(
            f"Le fichier est verrouillé (ouvert dans Word ?) : {exc}") from exc
    except OSError as exc:
        raise OSError(f"Impossible d'enregistrer {path} : {exc}") from exc
    return path


def _block_has_image(block):
    frag = block.begin()
    while not frag.atEnd():
        if frag.fragment().charFormat().isImageFormat():
            return True
        frag += 1
    return False


