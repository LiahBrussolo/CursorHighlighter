from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QSizePolicy)
from PyQt5.QtCore import Qt, pyqtSignal, QRectF
from PyQt5.QtGui import (QPainter, QColor, QBrush, QLinearGradient,
                          QPen, QFont, QPolygon)
from PyQt5.QtCore import QPoint


# ---------------------------------------------------------------------------
# GradientSquare — saturation (X) × brightness/value (Y) picker
# ---------------------------------------------------------------------------
class GradientSquare(QWidget):
    positionChanged = pyqtSignal(float, float)  # saturation, value

    def __init__(self, parent=None):
        super().__init__(parent)
        self.hue = 210
        self.saturation = 0.6
        self.value = 0.9
        self.setFixedSize(220, 160)
        self.setCursor(Qt.CrossCursor)
        self.setMouseTracking(True)

    def set_hue(self, hue: int):
        self.hue = hue
        self.update()

    def set_sv(self, s: float, v: float):
        self.saturation = s
        self.value = v
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._pick(event.pos())

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.LeftButton:
            self._pick(event.pos())

    def _pick(self, pos):
        s = max(0.0, min(1.0, pos.x() / self.width()))
        v = max(0.0, min(1.0, 1.0 - pos.y() / self.height()))
        self.saturation = s
        self.value = v
        self.positionChanged.emit(s, v)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, False)

        hue_color = QColor.fromHsvF(self.hue / 360.0, 1.0, 1.0)

        # White → hue (horizontal, saturation)
        h_grad = QLinearGradient(0, 0, self.width(), 0)
        h_grad.setColorAt(0, QColor(255, 255, 255))
        h_grad.setColorAt(1, hue_color)
        painter.fillRect(self.rect(), h_grad)

        # Transparent → black (vertical, brightness)
        v_grad = QLinearGradient(0, 0, 0, self.height())
        v_grad.setColorAt(0, QColor(0, 0, 0, 0))
        v_grad.setColorAt(1, QColor(0, 0, 0, 255))
        painter.fillRect(self.rect(), v_grad)

        # Cursor circle
        x = int(self.saturation * self.width())
        y = int((1.0 - self.value) * self.height())

        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QPen(Qt.white, 2))
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(x - 6, y - 6, 12, 12)
        painter.setPen(QPen(QColor(0, 0, 0, 120), 1))
        painter.drawEllipse(x - 7, y - 7, 14, 14)


# ---------------------------------------------------------------------------
# HueSlider — rainbow bar
# ---------------------------------------------------------------------------
class HueSlider(QWidget):
    hueChanged = pyqtSignal(int)  # 0–359

    def __init__(self, parent=None):
        super().__init__(parent)
        self.hue = 210
        self.setFixedSize(220, 20)
        self.setCursor(Qt.PointingHandCursor)

    def set_hue(self, hue: int):
        self.hue = max(0, min(359, hue))
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._pick(event.pos())

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.LeftButton:
            self._pick(event.pos())

    def _pick(self, pos):
        h = max(0, min(359, int(pos.x() / self.width() * 360)))
        self.hue = h
        self.hueChanged.emit(h)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        grad = QLinearGradient(0, 0, self.width(), 0)
        for i in range(7):
            h = i * 60
            grad.setColorAt(i / 6.0, QColor.fromHsv(h % 360, 255, 255))

        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(grad))
        painter.drawRoundedRect(self.rect(), 4, 4)

        # Indicator
        x = int(self.hue / 360.0 * self.width())
        painter.setPen(QPen(Qt.white, 2))
        painter.setBrush(Qt.NoBrush)
        painter.drawRoundedRect(max(2, x - 5), 2, 10, self.height() - 4, 3, 3)
        painter.setPen(QPen(QColor(0, 0, 0, 80), 1))
        painter.drawRoundedRect(max(1, x - 6), 1, 12, self.height() - 2, 4, 4)


# ---------------------------------------------------------------------------
# ColorPreview — small round swatch
# ---------------------------------------------------------------------------
class ColorPreview(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.color = QColor(0, 150, 255)
        self.setFixedSize(28, 28)

    def set_color(self, color: QColor):
        self.color = color
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QPen(QColor(120, 120, 140), 1))
        painter.setBrush(QBrush(self.color))
        painter.drawEllipse(self.rect().adjusted(1, 1, -1, -1))


# ---------------------------------------------------------------------------
# ColorPickerWidget — full picker (square + hue + hex + preview)
# ---------------------------------------------------------------------------
class ColorPickerWidget(QWidget):
    colorChanged = pyqtSignal(QColor)

    def __init__(self, initial: QColor = None, parent=None):
        super().__init__(parent)
        self.color = QColor(initial) if initial else QColor(0, 150, 255)
        self._h = 0
        self._s = 0.0
        self._v = 0.0
        self._update_hsv()
        self._build_ui()
        self._updating = False

    def _update_hsv(self):
        h, s, v, _ = self.color.getHsvF()
        self._h = max(0, int(h * 360)) if h >= 0 else 0
        self._s = max(0.0, min(1.0, s))
        self._v = max(0.0, min(1.0, v))

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(6)
        layout.setContentsMargins(0, 0, 0, 0)

        self.gradient_sq = GradientSquare()
        self.gradient_sq.set_hue(self._h)
        self.gradient_sq.set_sv(self._s, self._v)
        self.gradient_sq.positionChanged.connect(self._on_sv)
        layout.addWidget(self.gradient_sq)

        self.hue_slider = HueSlider()
        self.hue_slider.set_hue(self._h)
        self.hue_slider.hueChanged.connect(self._on_hue)
        layout.addWidget(self.hue_slider)

        # Bottom row: preview + # + hex input
        row = QHBoxLayout()
        row.setSpacing(6)

        self.preview = ColorPreview()
        self.preview.set_color(self.color)
        row.addWidget(self.preview)

        hash_lbl = QLabel("#")
        hash_lbl.setFixedWidth(10)
        hash_lbl.setStyleSheet("color: #aaa; font-size: 13px;")
        row.addWidget(hash_lbl)

        self.hex_input = QLineEdit()
        self.hex_input.setMaxLength(6)
        self.hex_input.setFixedWidth(72)
        self.hex_input.setText(self.color.name()[1:].upper())
        self.hex_input.editingFinished.connect(self._on_hex)
        row.addWidget(self.hex_input)
        row.addStretch()
        layout.addLayout(row)

    def _on_hue(self, hue: int):
        if self._updating:
            return
        self._h = hue
        self.gradient_sq.set_hue(hue)
        self._emit()

    def _on_sv(self, s: float, v: float):
        if self._updating:
            return
        self._s = s
        self._v = v
        self._emit()

    def _on_hex(self):
        text = self.hex_input.text().strip().lstrip('#')
        if len(text) != 6:
            return
        try:
            r = int(text[0:2], 16)
            g = int(text[2:4], 16)
            b = int(text[4:6], 16)
        except ValueError:
            return
        self._updating = True
        self.color = QColor(r, g, b)
        self._update_hsv()
        self.gradient_sq.set_hue(self._h)
        self.gradient_sq.set_sv(self._s, self._v)
        self.hue_slider.set_hue(self._h)
        self.preview.set_color(self.color)
        self._updating = False
        self.colorChanged.emit(self.color)

    def _emit(self):
        h_f = self._h / 360.0
        self.color = QColor.fromHsvF(h_f, self._s, self._v)
        self.preview.set_color(self.color)
        self._updating = True
        self.hex_input.setText(self.color.name()[1:].upper())
        self._updating = False
        self.colorChanged.emit(self.color)

    def set_color(self, color: QColor):
        self._updating = True
        self.color = QColor(color)
        self._update_hsv()
        self.gradient_sq.set_hue(self._h)
        self.gradient_sq.set_sv(self._s, self._v)
        self.hue_slider.set_hue(self._h)
        self.preview.set_color(self.color)
        self.hex_input.setText(self.color.name()[1:].upper())
        self._updating = False
