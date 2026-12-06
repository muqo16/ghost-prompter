"""
Drawn application icon (ghost mark) used for the window, taskbar and tray.
Drawn with QPainter so no image file has to ship with the project.
"""

from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QPainterPath, QColor, QLinearGradient, QPen

import theme


def make_app_icon() -> QIcon:
    size = 256
    pm = QPixmap(size, size)
    pm.fill(Qt.GlobalColor.transparent)

    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)

    # Rounded dark tile with a thin cyan rim
    tile = QPainterPath()
    tile.addRoundedRect(QRectF(8, 8, size - 16, size - 16), 56, 56)
    p.fillPath(tile, QColor(theme.BG))
    p.setPen(QPen(QColor(theme.ACCENT), 6))
    p.drawPath(tile)

    # Ghost body: round head, straight sides, wavy hem
    body = QPainterPath()
    body.moveTo(54, 214)
    body.lineTo(54, 128)
    body.arcTo(QRectF(54, 42, 148, 172), 180, -180)
    body.lineTo(202, 214)
    xs = [202, 176, 150, 128, 102, 80, 54]
    for i, x in enumerate(xs[1:]):
        body.lineTo(x, 236 if i % 2 == 0 else 200)
    body.closeSubpath()

    grad = QLinearGradient(0, 40, 0, 240)
    grad.setColorAt(0.0, QColor(theme.ACCENT))
    grad.setColorAt(1.0, QColor(theme.ACCENT_2))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(grad)
    p.drawPath(body)

    # Eyes
    p.setBrush(QColor(theme.BG))
    p.drawEllipse(QRectF(94, 118, 26, 34))
    p.drawEllipse(QRectF(138, 118, 26, 34))
    p.end()

    return QIcon(pm)


# --- Vector UI icons (drawn, so they never depend on font glyph coverage) -----
from PyQt6.QtCore import QPointF, QSize
from PyQt6.QtGui import QPen, QBrush, QPolygonF
from PyQt6.QtCore import QPoint  # noqa: F401  (kept for callers)


def _pen(color: QColor, width: float = 2.0) -> QPen:
    pen = QPen(color, width)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    return pen


def _draw_ui(p: QPainter, name: str, c: QColor) -> None:
    """Draws one icon on a 24x24 grid. Painter is already scaled."""
    p.setPen(_pen(c))
    p.setBrush(Qt.BrushStyle.NoBrush)

    if name == "gear":
        p.drawEllipse(QPointF(12, 12), 3.5, 3.5)
        import math
        for i in range(8):
            a = math.radians(i * 45)
            p.drawLine(QPointF(12 + 6.5 * math.cos(a), 12 + 6.5 * math.sin(a)),
                       QPointF(12 + 9.5 * math.cos(a), 12 + 9.5 * math.sin(a)))
        p.drawEllipse(QPointF(12, 12), 6.5, 6.5)
    elif name == "pause":
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(c))
        p.drawRoundedRect(QRectF(6, 5, 4, 14), 1, 1)
        p.drawRoundedRect(QRectF(14, 5, 4, 14), 1, 1)
    elif name == "play":
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(c))
        p.drawPolygon(QPolygonF([QPointF(7, 4.5), QPointF(20, 12), QPointF(7, 19.5)]))
    elif name == "reset":
        import math
        p.drawArc(QRectF(4.5, 4.5, 15, 15), 60 * 16, 290 * 16)
        # arrow head at the start of the arc
        tip = QPointF(12 + 7.5 * math.cos(math.radians(60)), 12 - 7.5 * math.sin(math.radians(60)))
        p.drawLine(tip, QPointF(tip.x() + 3.5, tip.y() - 0.5))
        p.drawLine(tip, QPointF(tip.x() - 0.5, tip.y() - 3.8))
    elif name == "mirror":
        p.drawLine(QPointF(12, 3), QPointF(12, 21))
        p.setPen(_pen(c, 1.6))
        p.setBrush(QBrush(c))
        p.drawPolygon(QPolygonF([QPointF(10, 7), QPointF(3, 17), QPointF(10, 17)]))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPolygon(QPolygonF([QPointF(14, 7), QPointF(21, 17), QPointF(14, 17)]))
    elif name == "pin":
        p.drawEllipse(QPointF(12, 7.5), 4, 4)
        p.drawLine(QPointF(12, 11.5), QPointF(12, 21))
    elif name == "minimize":
        p.drawLine(QPointF(5, 18), QPointF(19, 18))
    elif name == "maximize":
        p.drawRoundedRect(QRectF(5, 5, 14, 14), 2, 2)
    elif name == "restore":
        p.drawRoundedRect(QRectF(8, 4.5, 11.5, 11.5), 2, 2)
        p.drawLine(QPointF(4.5, 9), QPointF(4.5, 19.5))
        p.drawLine(QPointF(4.5, 19.5), QPointF(15, 19.5))
    elif name == "close":
        p.drawLine(QPointF(6, 6), QPointF(18, 18))
        p.drawLine(QPointF(18, 6), QPointF(6, 18))
    elif name == "fit":
        for (x, y, dx, dy) in ((4, 4, 1, 1), (20, 4, -1, 1), (4, 20, 1, -1), (20, 20, -1, -1)):
            p.drawLine(QPointF(x, y + dy * 5), QPointF(x, y))
            p.drawLine(QPointF(x, y), QPointF(x + dx * 5, y))
    elif name == "font_minus" or name == "font_plus":
        # A glyph built from strokes, with a small + or - sign
        p.drawLine(QPointF(2.5, 20), QPointF(8, 6))
        p.drawLine(QPointF(8, 6), QPointF(13.5, 20))
        p.drawLine(QPointF(4.5, 14), QPointF(11.5, 14))
        p.drawLine(QPointF(16, 8), QPointF(22, 8))
        if name == "font_plus":
            p.drawLine(QPointF(19, 5), QPointF(19, 11))
    elif name == "gauge":
        p.drawArc(QRectF(3, 4, 18, 18), 0, 180 * 16)
        p.drawLine(QPointF(12, 13), QPointF(17, 8))
        p.setBrush(QBrush(c))
        p.drawEllipse(QPointF(12, 13), 1.8, 1.8)


def ui_icon(name: str, color: str = None, size: int = 24) -> QIcon:
    """Vector icon for a button. name: gear, pause, play, reset, mirror, pin, ..."""
    c = QColor(color or theme.TEXT_SOFT)
    pm = QPixmap(size * 2, size * 2)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    p.scale(size * 2 / 24.0, size * 2 / 24.0)
    _draw_ui(p, name, c)
    p.end()
    return QIcon(pm)
