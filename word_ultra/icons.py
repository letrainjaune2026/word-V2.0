"""Icônes vectorielles dessinées à l'exécution avec QPainter.

Aucun fichier image externe n'est nécessaire : chaque icône est générée
dans un QPixmap puis mise en cache. La couleur s'adapte au thème.
"""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (QBrush, QColor, QFont, QIcon, QPainter, QPainterPath,
                           QPen, QPixmap, QPolygonF)

_CACHE = {}


def _L(x1, y1, x2, y2):
    return [QPointF(x1, y1), QPointF(x2, y2)]


def _lines(p, segs):
    for seg in segs:
        p.drawPolyline(QPolygonF(seg))


def _arrow(p, tip, dx, dy):
    p.drawPolyline(QPolygonF([QPointF(tip.x() - dx, tip.y() - dy), tip,
                              QPointF(tip.x() - dx, tip.y() + dy)]))


def _draw(name, p, r):
    """Dessine l'icône *name* dans le rectangle r."""
    x, y, w, h = r.x(), r.y(), r.width(), r.height()
    c = x + w / 2.0
    m = y + h / 2.0

    def page(rx=8.0, ry=3.0, rw=16.0, rh=26.0):
        p.drawRect(QRectF(x + rx, y + ry, rw, rh))

    if name == "new":
        page()
        _lines(p, [_L(x + 13, y + 3, x + 13, y + 9), _L(x + 13, y + 9, x + 24, y + 9)])
        _lines(p, [_L(x + 12, y + 16, x + 20, y + 16), _L(x + 16, y + 12, x + 16, y + 20)])
    elif name == "open":
        p.drawRect(QRectF(x + 4, y + 11, 20, 13))
        p.drawPolyline(QPolygonF(_L(x + 4, y + 11, x + 8, y + 6) + [QPointF(x + 15, y + 6), QPointF(x + 17, y + 11)]))
    elif name == "save":
        p.drawRect(QRectF(x + 6, y + 6, 20, 20))
        p.drawRect(QRectF(x + 11, y + 6, 10, 7))
        p.drawRect(QRectF(x + 10, y + 17, 12, 9))
    elif name == "save_as":
        p.drawRect(QRectF(x + 5, y + 5, 17, 17))
        p.drawRect(QRectF(x + 9, y + 5, 9, 6))
        p.drawRect(QRectF(x + 8, y + 15, 11, 7))
        p.drawLine(x + 18, y + 22, x + 27, y + 13)
        p.drawPolyline(QPolygonF([QPointF(x + 25, y + 11), QPointF(x + 29, y + 15)]))
    elif name == "print":
        p.drawRect(QRectF(x + 6, y + 13, 20, 9))
        p.drawRect(QRectF(x + 10, y + 5, 12, 8))
        p.drawRect(QRectF(x + 9, y + 22, 14, 6))
        p.drawPoint(x + 23, y + 16)
    elif name == "pdf":
        page(7.0, 3.0, 15.0, 26.0)
        f = QFont(p.font().family(), 7, QFont.Bold)
        p.setFont(f)
        p.drawText(QRectF(x + 7, y + 10, 15, 14), Qt.AlignCenter, "PDF")
    elif name == "undo":
        p.drawArc(QRectF(x + 8, y + 9, 16, 16), 0, 180 * 16)
        p.drawLine(x + 8, y + 17, x + 8, y + 11)
        _arrow(p, QPointF(x + 8, y + 8), 4, 4)
        p.drawLine(x + 8, y + 8, x + 16, y + 8)
    elif name == "redo":
        p.drawArc(QRectF(x + 8, y + 9, 16, 16), 0, 180 * 16)
        p.drawLine(x + 24, y + 17, x + 24, y + 11)
        _arrow(p, QPointF(x + 24, y + 8), 4, -4)
        p.drawLine(x + 24, y + 8, x + 16, y + 8)
    elif name == "copy":
        p.drawRect(QRectF(x + 10, y + 9, 14, 18))
        p.drawRect(QRectF(x + 6, y + 4, 14, 18))
    elif name == "cut":
        p.drawEllipse(QRectF(x + 5, y + 20, 8, 8))
        p.drawEllipse(QRectF(x + 19, y + 20, 8, 8))
        p.drawLine(x + 11, y + 20, x + 21, y + 5)
        p.drawLine(x + 21, y + 20, x + 11, y + 5)
    elif name == "paste":
        p.drawRect(QRectF(x + 7, y + 6, 18, 22))
        p.drawRect(QRectF(x + 12, y + 3, 8, 6))
        _lines(p, [_L(x + 11, y + 14, x + 21, y + 14), _L(x + 11, y + 18, x + 21, y + 18),
                   _L(x + 11, y + 22, x + 17, y + 22)])
    elif name == "bold":
        f = QFont(p.font().family(), 14, QFont.Black)
        p.setFont(f)
        p.drawText(r, Qt.AlignCenter, "B")
    elif name == "italic":
        f = QFont(p.font().family(), 14)
        f.setItalic(True)
        p.setFont(f)
        p.drawText(r, Qt.AlignCenter, "I")
    elif name == "underline":
        f = QFont(p.font().family(), 14)
        p.setFont(f)
        p.drawText(QRectF(x, y - 2, w, h - 6), Qt.AlignCenter, "U")
        p.drawLine(x + 7, y + 25, x + 25, y + 25)
    elif name == "strike":
        f = QFont(p.font().family(), 14)
        p.setFont(f)
        p.drawText(r, Qt.AlignCenter, "S")
        p.drawLine(x + 5, y + 16, x + 27, y + 16)
    elif name == "clear_format":
        f = QFont(p.font().family(), 13)
        p.setFont(f)
        p.drawText(QRectF(x, y, w - 6, h), Qt.AlignCenter, "A")
        p.drawLine(x + 17, y + 8, x + 27, y + 24)
        p.drawLine(x + 27, y + 8, x + 17, y + 24)
    elif name == "color":
        f = QFont(p.font().family(), 13)
        p.setFont(f)
        p.drawText(QRectF(x, y, w, h - 8), Qt.AlignCenter, "A")
        p.fillRect(QRectF(x + 6, y + 23, 20, 6), QColor("#e03131"))
    elif name == "highlight":
        p.save()
        p.setBrush(QBrush(QColor("#ffe066")))
        p.drawRoundedRect(QRectF(x + 8, y + 12, 14, 8), 2, 2)
        p.restore()
        p.drawLine(x + 5, y + 22, x + 22, y + 22)
        p.drawLine(x + 18, y + 12, x + 26, y + 5)
    elif name in ("align_left", "align_center", "align_right", "align_justify"):
        p.drawLine(x + 5, y + 7, x + 27, y + 7)
        if name == "align_left":
            p.drawLine(x + 5, y + 13, x + 20, y + 13)
            p.drawLine(x + 5, y + 19, x + 27, y + 19)
            p.drawLine(x + 5, y + 25, x + 20, y + 25)
        elif name == "align_center":
            p.drawLine(x + 8, y + 13, x + 24, y + 13)
            p.drawLine(x + 5, y + 19, x + 27, y + 19)
            p.drawLine(x + 8, y + 25, x + 24, y + 25)
        elif name == "align_right":
            p.drawLine(x + 12, y + 13, x + 27, y + 13)
            p.drawLine(x + 5, y + 19, x + 27, y + 19)
            p.drawLine(x + 12, y + 25, x + 27, y + 25)
        else:
            p.drawLine(x + 5, y + 13, x + 27, y + 13)
            p.drawLine(x + 5, y + 19, x + 27, y + 19)
            p.drawLine(x + 5, y + 25, x + 27, y + 25)
    elif name == "list_bullet":
        for i, dy in enumerate((7, 15, 23)):
            p.drawEllipse(QRectF(x + 6, y + dy - 2, 4, 4))
            p.drawLine(x + 14, y + dy, x + 27, y + dy)
    elif name == "list_number":
        f = QFont(p.font().family(), 6)
        p.setFont(f)
        for i, (dy, t) in enumerate(((9, "1"), (17, "2"), (25, "3"))):
            p.drawText(QRectF(x + 3, y + dy - 7, 8, 10), Qt.AlignCenter, t)
            p.drawLine(x + 14, y + dy - 2, x + 27, y + dy - 2)
    elif name == "line_spacing":
        p.drawLine(x + 8, y + 6, x + 26, y + 6)
        p.drawLine(x + 8, y + 16, x + 26, y + 16)
        p.drawLine(x + 8, y + 26, x + 26, y + 26)
        _arrow(p, QPointF(x + 4, y + 26), 3, 3)
        p.drawLine(x + 4, y + 8, x + 4, y + 24)
    elif name == "indent_inc":
        p.drawLine(x + 12, y + 6, x + 27, y + 6)
        p.drawLine(x + 12, y + 13, x + 27, y + 13)
        p.drawLine(x + 12, y + 20, x + 27, y + 20)
        p.drawLine(x + 12, y + 27, x + 27, y + 27)
        _arrow(p, QPointF(x + 9, y + 16), 4, 4)
        p.drawLine(x + 4, y + 10, x + 9, y + 16)
        p.drawLine(x + 4, y + 22, x + 9, y + 16)
    elif name == "indent_dec":
        p.drawLine(x + 12, y + 6, x + 27, y + 6)
        p.drawLine(x + 12, y + 13, x + 27, y + 13)
        p.drawLine(x + 12, y + 20, x + 27, y + 20)
        p.drawLine(x + 12, y + 27, x + 27, y + 27)
        _arrow(p, QPointF(x + 4, y + 16), 4, -4)
        p.drawLine(x + 9, y + 10, x + 4, y + 16)
        p.drawLine(x + 9, y + 22, x + 4, y + 16)
    elif name == "table":
        p.drawRect(QRectF(x + 4, y + 6, 24, 20))
        p.drawLine(x + 12, y + 6, x + 12, y + 26)
        p.drawLine(x + 20, y + 6, x + 20, y + 26)
        p.drawLine(x + 4, y + 13, x + 28, y + 13)
        p.drawLine(x + 4, y + 20, x + 28, y + 20)
    elif name == "image":
        p.drawRect(QRectF(x + 4, y + 6, 24, 20))
        p.drawEllipse(QRectF(x + 8, y + 9, 5, 5))
        p.drawPolyline(QPolygonF([QPointF(x + 5, y + 24), QPointF(x + 13, y + 15),
                                  QPointF(x + 18, y + 20), QPointF(x + 22, y + 16),
                                  QPointF(x + 28, y + 24)]))
    elif name == "shape":
        p.drawRect(QRectF(x + 4, y + 8, 14, 12))
        p.drawEllipse(QRectF(x + 14, y + 12, 13, 13))
    elif name == "link":
        p.drawRoundedRect(QRectF(x + 4, y + 12, 10, 8), 3, 3)
        p.drawRoundedRect(QRectF(x + 18, y + 12, 10, 8), 3, 3)
        p.drawLine(x + 12, y + 16, x + 20, y + 16)
    elif name == "date":
        p.drawRect(QRectF(x + 5, y + 7, 22, 20))
        p.drawLine(x + 5, y + 13, x + 27, y + 13)
        p.drawLine(x + 11, y + 4, x + 11, y + 9)
        p.drawLine(x + 21, y + 4, x + 21, y + 9)
        for dx in (10, 16, 22):
            p.drawPoint(x + dx, y + 18)
            p.drawPoint(x + dx, y + 23)
    elif name == "page_break":
        p.drawRect(QRectF(x + 7, y + 3, 10, 10))
        p.drawRect(QRectF(x + 7, y + 19, 10, 10))
        pen = p.pen()
        pen.setStyle(Qt.DashLine)
        p.setPen(pen)
        p.drawLine(x + 3, y + 16, x + 29, y + 16)
        pen.setStyle(Qt.SolidLine)
        p.setPen(pen)
        _arrow(p, QPointF(x + 12, y + 14), 3, 3)
        p.drawLine(x + 12, y + 18, x + 12, y + 14)
        _arrow(p, QPointF(x + 20, y + 18), 3, -3)
        p.drawLine(x + 20, y + 14, x + 20, y + 18)
    elif name == "header":
        p.drawRect(QRectF(x + 8, y + 3, 16, 26))
        p.drawLine(x + 8, y + 9, x + 24, y + 9)
        p.drawLine(x + 10, y + 15, x + 22, y + 15)
        p.drawLine(x + 10, y + 20, x + 22, y + 20)
    elif name == "footer":
        p.drawRect(QRectF(x + 8, y + 3, 16, 26))
        p.drawLine(x + 8, y + 23, x + 24, y + 23)
        p.drawLine(x + 10, y + 11, x + 22, y + 11)
        p.drawLine(x + 10, y + 16, x + 22, y + 16)
    elif name == "margins":
        p.drawRect(QRectF(x + 6, y + 3, 20, 26))
        pen = p.pen()
        pen.setStyle(Qt.DashLine)
        p.setPen(pen)
        p.drawRect(QRectF(x + 10, y + 8, 12, 16))
    elif name == "orientation":
        p.drawRect(QRectF(x + 9, y + 4, 14, 20))
        p.drawArc(QRectF(x + 5, y + 12, 22, 18), 30 * 16, 200 * 16)
        _arrow(p, QPointF(x + 25, y + 25), 4, 0)
    elif name == "page_size":
        p.drawRect(QRectF(x + 4, y + 6, 14, 20))
        p.drawRect(QRectF(x + 12, y + 10, 14, 16))
    elif name == "toc":
        p.drawLine(x + 5, y + 6, x + 27, y + 6)
        p.drawLine(x + 9, y + 12, x + 27, y + 12)
        p.drawLine(x + 9, y + 18, x + 27, y + 18)
        p.drawLine(x + 13, y + 24, x + 27, y + 24)
        for dy in (6, 12, 18, 24):
            p.drawPoint(x + 5, y + dy - 1)
    elif name == "dark":
        p.save()
        p.setBrush(QBrush(p.pen().color()))
        path = QPainterPath()
        path.moveTo(x + 20, y + 5)
        path.arcTo(QRectF(x + 8, y + 5, 18, 22), 60, 240)
        path.arcTo(QRectF(x + 6, y + 10, 14, 14), 200, 220)
        p.drawPath(path)
        p.restore()
    elif name == "light":
        p.drawEllipse(QRectF(x + 11, y + 11, 10, 10))
        for a in range(0, 360, 45):
            rad = a * 3.14159265 / 180.0
            x1 = c + 8.5 * _cos(rad)
            y1 = m + 8.5 * _sin(rad)
            x2 = c + 12.5 * _cos(rad)
            y2 = m + 12.5 * _sin(rad)
            p.drawLine(QPointF(x1, y1), QPointF(x2, y2))
    elif name == "zoom_in" or name == "zoom_out":
        p.drawEllipse(QRectF(x + 6, y + 6, 14, 14))
        p.drawLine(x + 18, y + 18, x + 27, y + 27)
        p.drawLine(x + 9, y + 13, x + 17, y + 13)
        if name == "zoom_in":
            p.drawLine(x + 13, y + 9, x + 13, y + 17)
    elif name == "zoom_reset":
        p.drawEllipse(QRectF(x + 6, y + 6, 14, 14))
        p.drawLine(x + 18, y + 18, x + 27, y + 27)
        p.drawText(QRectF(x + 6, y + 6, 14, 14), Qt.AlignCenter, "1")
    elif name == "fullscreen":
        for cx, cy, dx, dy in ((5, 5, 1, 1), (27, 5, -1, 1), (5, 27, 1, -1), (27, 27, -1, -1)):
            p.drawPolyline(QPolygonF([QPointF(cx + dx * 5, cy), QPointF(cx, cy),
                                      QPointF(cx, cy + dy * 5)]))
    elif name == "exit":
        p.drawRect(QRectF(x + 6, y + 5, 12, 22))
        p.drawLine(x + 18, y + 16, x + 28, y + 16)
        _arrow(p, QPointF(x + 28, y + 16), 5, -5)
        _arrow(p, QPointF(x + 28, y + 16), 5, 5)
    elif name == "about":
        p.drawEllipse(QRectF(x + 6, y + 6, 20, 20))
        f = QFont(p.font().family(), 11, QFont.Bold)
        p.setFont(f)
        p.drawText(r, Qt.AlignCenter, "i")
    elif name == "template":
        page(7.0, 3.0, 18.0, 26.0)
        _lines(p, [_L(x + 11, y + 9, x + 21, y + 9), _L(x + 11, y + 14, x + 21, y + 14),
                   _L(x + 11, y + 19, x + 21, y + 19)])
        p.drawLine(x + 11, y + 24, x + 17, y + 24)
    elif name == "app":
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(QColor("#1f6fd6")))
        p.drawRoundedRect(r, 6, 6)
        p.setPen(QPen(QColor("white"), 2))
        f = QFont(p.font().family(), 13, QFont.Black)
        p.setFont(f)
        p.drawText(r, Qt.AlignCenter, "W")


def _cos(v):
    import math
    return math.cos(v)


def _sin(v):
    import math
    return math.sin(v)


def icon(name, color="#3c3c3c", size=32):
    """Retourne une QIcon dessinée avec la couleur demandée (mise en cache)."""
    key = (name, color, size)
    if key in _CACHE:
        return _CACHE[key]
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing, True)
    p.setPen(QPen(QColor(color), 1.7))
    r = QRectF(0, 0, size, size).adjusted(1, 1, -1, -1)
    _draw(name, p, r)
    p.end()
    ic = QIcon(pm)
    _CACHE[key] = ic
    return ic


def swatch_icon(hex_color, size=16):
    """Petit carré de couleur pour les menus (couleur du texte, surlignage)."""
    key = ("swatch", hex_color, size)
    if key in _CACHE:
        return _CACHE[key]
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setPen(QPen(QColor("#808080"), 1))
    p.setBrush(QBrush(QColor(hex_color)))
    p.drawRect(2, 2, size - 5, size - 5)
    p.end()
    ic = QIcon(pm)
    _CACHE[key] = ic
    return ic
