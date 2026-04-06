from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import Qt, pyqtSignal, QRectF
from PyQt5.QtGui import QPainter, QColor, QPen, QBrush, QFont


class SliderControl(QWidget):
    valueChanged = pyqtSignal(float)

    _TRACK_H = 4
    _HANDLE_R = 7
    _LABEL_H = 18
    _PAD = 0   # horizontal padding (parent provides margins)

    def __init__(self, label: str, min_val: float, max_val: float,
                 initial: float, step: float = 1.0, parent=None):
        super().__init__(parent)
        self.label_text = label
        self.min_val = float(min_val)
        self.max_val = float(max_val)
        self.value = float(initial)
        self.step = float(step)
        self._dragging = False
        self._is_dark = True
        self.setFixedHeight(self._LABEL_H + self._HANDLE_R * 2 + 10)
        self.setCursor(Qt.PointingHandCursor)

    # ------------------------------------------------------------------
    # Geometry helpers
    # ------------------------------------------------------------------
    def _tx(self) -> float:
        return self._PAD + self._HANDLE_R

    def _tw(self) -> float:
        return max(1.0, self.width() - 2.0 * (self._PAD + self._HANDLE_R))

    def _ty(self) -> float:
        return self._LABEL_H + self._HANDLE_R + 4

    def _normalized(self) -> float:
        return (self.value - self.min_val) / (self.max_val - self.min_val)

    def _handle_x(self) -> float:
        return self._tx() + self._normalized() * self._tw()

    def _x_to_value(self, x: int) -> float:
        n = max(0.0, min(1.0, (x - self._tx()) / self._tw()))
        return self.min_val + n * (self.max_val - self.min_val)

    # ------------------------------------------------------------------
    # Events
    # ------------------------------------------------------------------
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._dragging = True
            self._set_value(self._x_to_value(event.x()))

    def mouseMoveEvent(self, event):
        if self._dragging:
            self._set_value(self._x_to_value(event.x()))

    def mouseReleaseEvent(self, event):
        self._dragging = False

    def wheelEvent(self, event):
        delta = event.angleDelta().y() / 120.0
        self._set_value(self.value + delta * self.step)

    # ------------------------------------------------------------------
    # Value
    # ------------------------------------------------------------------
    def _set_value(self, val: float):
        val = max(self.min_val, min(self.max_val, val))
        if abs(val - self.value) > 1e-9:
            self.value = val
            self.valueChanged.emit(self.value)
            self.update()

    def set_value(self, val: float):
        self._set_value(val)

    def set_theme(self, is_dark: bool):
        self._is_dark = is_dark
        self.update()

    # ------------------------------------------------------------------
    # Paint
    # ------------------------------------------------------------------
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        tx = self._tx()
        tw = self._tw()
        ty = self._ty()
        hx = self._handle_x()
        R = self._HANDLE_R

        if self._is_dark:
            col_label  = QColor(140, 140, 165)
            col_value  = QColor(215, 215, 230)
            col_track  = QColor(38, 38, 60)
            col_fill   = QColor(255, 255, 255)
            col_handle = QColor(255, 255, 255)
            col_border = QColor(200, 200, 210)
        else:
            col_label  = QColor(100, 100, 140)
            col_value  = QColor(20, 20, 40)
            col_track  = QColor(195, 195, 215)
            col_fill   = QColor(20, 20, 40)
            col_handle = QColor(20, 20, 40)
            col_border = QColor(80, 80, 120)

        # Label — left
        painter.setPen(QPen(col_label))
        painter.setFont(QFont("Segoe UI", 8))
        painter.drawText(0, 0, w // 2, self._LABEL_H,
                         Qt.AlignLeft | Qt.AlignVCenter, self.label_text)

        # Value — right
        val_str = str(int(round(self.value))) if self.step >= 1 else f"{self.value:.1f}"
        font = QFont("Segoe UI", 8)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QPen(col_value))
        painter.drawText(w // 2, 0, w // 2, self._LABEL_H,
                         Qt.AlignRight | Qt.AlignVCenter, val_str)

        # Track background
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(col_track))
        painter.drawRoundedRect(
            QRectF(tx, ty - self._TRACK_H / 2, tw, self._TRACK_H), 2, 2)

        # Track fill
        fill_w = hx - tx
        if fill_w > 1:
            painter.setBrush(QBrush(col_fill))
            painter.drawRoundedRect(
                QRectF(tx, ty - self._TRACK_H / 2, fill_w, self._TRACK_H), 2, 2)

        # Handle
        painter.setBrush(QBrush(col_handle))
        painter.setPen(QPen(col_border, 1.5))
        painter.drawEllipse(QRectF(hx - R, ty - R, R * 2, R * 2))
