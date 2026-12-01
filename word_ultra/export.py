"""Export et impression pour Word Ultra V2.

- export_pdf(path, editor) : génère un vrai PDF paginé (QPdfWriter) avec
  en-tête, pied de page et numérotation automatiques.
- print_document(printer, editor) : imprime sur une QPrinter (imprimante
  physique ou PDF) avec la même pagination.
- export_html(path, editor) / export_text(path, editor).
"""

import math
import os

from PySide6.QtCore import QMarginsF, QRectF, QSizeF, Qt, QUrl
from PySide6.QtGui import QFont, QPageLayout, QPageSize, QPainter
from PySide6.QtPrintSupport import QPrinter

MM_PER_INCH = 25.4


def _prepare(doc, content_w, content_h):
    old_page_size = doc.pageSize()
    old_text_width = doc.textWidth()
    doc.setPageSize(QSizeF(content_w, content_h))
    doc.setTextWidth(content_w)
    return old_page_size, old_text_width


def _restore(doc, old_page_size, old_text_width):
    doc.setPageSize(old_page_size)
    doc.setTextWidth(old_text_width)


def _draw_headers_footers(painter, page_setup, page_index, page_count,
                          content_w, content_h, top_px, bottom_px):
    """Dessine en-tête, pied de page et numéro de page pour une page."""
    header = (page_setup.header_text or "").strip()
    footer = (page_setup.footer_text or "").strip()
    if not header and not footer and not page_setup.page_numbers:
        return

    font = QFont(painter.font())
    font.setPointSizeF(9)
    painter.save()
    painter.setFont(font)
    painter.setPen(Qt.black)

    if header:
        rect = QRectF(0, -top_px + 2, content_w, top_px - 6)
        painter.drawText(rect, Qt.AlignHCenter | Qt.AlignVCenter, header)

    if footer or page_setup.page_numbers:
        rect = QRectF(0, content_h + 4, content_w, bottom_px - 8)
        if footer and page_setup.page_numbers:
            painter.drawText(rect, Qt.AlignLeft | Qt.AlignVCenter, footer)
            painter.drawText(rect, Qt.AlignRight | Qt.AlignVCenter,
                             f"Page {page_index + 1} sur {page_count}")
        elif footer:
            painter.drawText(rect, Qt.AlignLeft | Qt.AlignVCenter, footer)
        else:
            painter.drawText(rect, Qt.AlignHCenter | Qt.AlignVCenter,
                             f"Page {page_index + 1} sur {page_count}")
    painter.restore()


def render_to_device(device, editor):
    """Rend le document paginé sur un QPagedPaintDevice (PDF ou imprimante)."""
    ps = editor.page_setup
    resolution = device.resolution()
    px_per_mm = resolution / MM_PER_INCH

    paper_w = ps.paper_width_mm() * px_per_mm
    paper_h = ps.paper_height_mm() * px_per_mm
    left = ps.margins["left"] * px_per_mm
    right = ps.margins["right"] * px_per_mm
    top = ps.margins["top"] * px_per_mm
    bottom = ps.margins["bottom"] * px_per_mm
    content_w = max(60.0, paper_w - left - right)
    content_h = max(60.0, paper_h - top - bottom)

    doc = editor.document()
    old_page_size, old_text_width = _prepare(doc, content_w, content_h)
    try:
        total_height = doc.size().height()
        page_count = doc.documentLayout().pageCount()
        if page_count < 1:
            page_count = max(1, int(math.ceil(total_height / content_h)))

        painter = QPainter()
        if not painter.begin(device):
            raise OSError("Impossible de démarrer le rendu (périphérique occupé ?)")
        painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
        try:
            for i in range(page_count):
                if i > 0:
                    device.newPage()
                painter.save()
                painter.translate(0, -i * content_h)
                painter.setClipRect(QRectF(0, i * content_h, content_w, content_h))
                doc.drawContents(painter)
                painter.restore()
                _draw_headers_footers(painter, ps, i, page_count,
                                      content_w, content_h, top, bottom)
        finally:
            painter.end()
    finally:
        _restore(doc, old_page_size, old_text_width)
    return page_count


def export_pdf(path, editor):
    """Exporte le document en PDF paginé. Retourne le nombre de pages."""
    from PySide6.QtGui import QPdfWriter

    ps = editor.page_setup
    writer = QPdfWriter(path)
    writer.setResolution(96)
    page_size = QPageSize(QSizeF(ps.paper_width_mm(), ps.paper_height_mm()),
                          QPageSize.Millimeter)
    writer.setPageSize(page_size)
    writer.setPageMargins(QMarginsF(ps.margins["left"], ps.margins["top"],
                                    ps.margins["right"], ps.margins["bottom"]),
                          QPageLayout.Millimeter)
    pages = render_to_device(writer, editor)
    return pages


def print_document(printer, editor):
    """Imprime le document sur la QPrinter donnée (déjà configurée)."""
    ps = editor.page_setup
    printer.setResolution(96)
    printer.setPageSize(QPageSize(QSizeF(ps.paper_width_mm(),
                                         ps.paper_height_mm()),
                                  QPageSize.Millimeter))
    printer.setPageMargins(QMarginsF(ps.margins["left"], ps.margins["top"],
                                     ps.margins["right"], ps.margins["bottom"]),
                           QPageLayout.Millimeter)
    return render_to_device(printer, editor)


def export_html(path, editor):
    """Exporte le document au format HTML (fichier autonome)."""
    html = editor.document().toHtml()
    body_start = html.lower().find("<body")
    if body_start >= 0:
        body_start = html.find(">", body_start) + 1
        body_end = html.lower().rfind("</body>")
        body = html[body_start:body_end] if body_end > body_start else html
    else:
        body = html

    images = []
    for name, image in editor.image_resources.items():
        from PySide6.QtCore import QBuffer, QIODevice
        import base64
        buf = QBuffer()
        buf.open(QIODevice.WriteOnly)
        image.save(buf, "PNG")
        images.append(f'<meta name="wu-image-{name}" '
                      f'content="data:image/png;base64,{bytes(buf.data()).hex()}">')

    page = (
        "<!DOCTYPE html>\n<html lang=\"fr\">\n<head>\n<meta charset=\"utf-8\">\n"
        f"<title>Document - Word Ultra V2</title>\n{chr(10).join(images)}\n"
        "<style>body{max-width:21cm;margin:2cm auto;font-family:Calibri,Arial,"
        "sans-serif;} table{border-collapse:collapse;} td,th{border:1px solid "
        "#888;padding:4px;}</style>\n</head>\n<body>\n"
        f"{body}\n</body>\n</html>\n"
    )
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(page)
    return path


def export_text(path, editor):
    """Exporte le document en texte brut."""
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(editor.toPlainText())
    return path
