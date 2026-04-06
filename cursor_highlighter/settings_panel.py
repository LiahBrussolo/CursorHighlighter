import json
import math
import os
import sys
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QFrame, QMenu, QAction)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import (QPainter, QColor, QBrush, QPen, QFont,
                          QRadialGradient, QPolygon, QPainterPath)

from wheel_widget import SliderControl
from color_picker_widget import ColorPickerWidget

# When running as a PyInstaller bundle, write settings next to the .exe.
# When running from source, write settings next to this file.
if getattr(sys, 'frozen', False):
    SETTINGS_FILE = os.path.join(os.path.dirname(sys.executable), "settings.json")
else:
    SETTINGS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json")

DARK_STYLE = """
QWidget {
    background-color: #12121e;
    color: #d8d8e8;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 12px;
}
QLabel#section {
    color: #8888aa;
    font-size: 11px;
    letter-spacing: 1px;
}
QFrame#divider {
    background: #2a2a42;
    max-height: 1px;
    min-height: 1px;
}
QLineEdit {
    background: #1a2a4a;
    color: #e0e0e0;
    border: 1px solid #3a5a8f;
    border-radius: 4px;
    padding: 2px 4px;
    font-family: 'Consolas', monospace;
    font-size: 12px;
}
"""

LIGHT_STYLE = """
QWidget {
    background-color: #f0f0f8;
    color: #1a1a30;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 12px;
}
QLabel#section {
    color: #6666aa;
    font-size: 11px;
    letter-spacing: 1px;
}
QFrame#divider {
    background: #c4c4dc;
    max-height: 1px;
    min-height: 1px;
}
QLineEdit {
    background: #e4e4f4;
    color: #1a1a30;
    border: 1px solid #9090c0;
    border-radius: 4px;
    padding: 2px 4px;
    font-family: 'Consolas', monospace;
    font-size: 12px;
}
"""


# ---------------------------------------------------------------------------
# Theme toggle button (sun = go to light, moon = go to dark)
# ---------------------------------------------------------------------------
class ThemeButton(QWidget):
    clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.is_dark = True          # current mode
        self.setFixedSize(28, 28)
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip("Toggle light / dark mode")

    def set_dark(self, is_dark: bool):
        self.is_dark = is_dark
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        cx = self.width() // 2
        cy = self.height() // 2
        if self.is_dark:
            self._draw_sun(painter, cx, cy)
        else:
            self._draw_moon(painter, cx, cy)

    def _draw_sun(self, painter, cx, cy):
        color = QColor(240, 190, 50)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(color))
        painter.drawEllipse(cx - 5, cy - 5, 10, 10)

        pen = QPen(color, 1.8)
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)
        for i in range(8):
            angle = math.radians(i * 45)
            x1 = cx + 7  * math.cos(angle)
            y1 = cy + 7  * math.sin(angle)
            x2 = cx + 11 * math.cos(angle)
            y2 = cy + 11 * math.sin(angle)
            painter.drawLine(int(x1), int(y1), int(x2), int(y2))

    def _draw_moon(self, painter, cx, cy):
        full = QPainterPath()
        full.addEllipse(cx - 7, cy - 7, 14, 14)
        cut = QPainterPath()
        cut.addEllipse(cx - 2, cy - 10, 13, 13)
        crescent = full.subtracted(cut)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(QColor(80, 100, 200)))
        painter.drawPath(crescent)


# ---------------------------------------------------------------------------
# On/off toggle switch
# ---------------------------------------------------------------------------
class ToggleSwitch(QWidget):
    toggled = pyqtSignal(bool)

    W, H = 44, 24

    def __init__(self, parent=None):
        super().__init__(parent)
        self.checked = True
        self._is_dark = True
        self.setFixedSize(self.W, self.H)
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip("Enable / disable highlighter")

    def set_theme(self, is_dark: bool):
        self._is_dark = is_dark
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.checked = not self.checked
            self.toggled.emit(self.checked)
            self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        if self.checked:
            bg = QColor(52, 199, 89)
        else:
            bg = QColor(80, 80, 105) if self._is_dark else QColor(180, 180, 200)

        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(bg))
        painter.drawRoundedRect(0, 0, self.W, self.H, self.H // 2, self.H // 2)

        R = self.H // 2 - 3
        cx = (self.W - self.H // 2 - R) if self.checked else (self.H // 2 - R + self.H // 2 - self.H // 2)
        # simplified: thumb left-edge
        tx = (self.W - 3 - R * 2) if self.checked else 3
        ty = self.H // 2 - R

        painter.setBrush(QBrush(Qt.white))
        painter.drawEllipse(tx, ty, R * 2, R * 2)


# ---------------------------------------------------------------------------
# Mini preview
# ---------------------------------------------------------------------------
class HighlighterPreview(QWidget):
    def __init__(self, hl, parent=None):
        super().__init__(parent)
        self.hl = hl
        self._is_dark = True
        self.setFixedSize(110, 110)
        self.setStyleSheet("background: transparent;")

    def set_theme(self, is_dark: bool):
        self._is_dark = is_dark
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        cx = cy = self.width() // 2
        r = cx - 12

        painter.setOpacity(self.hl.hl_opacity)

        c = self.hl.hl_color
        border_scaled = max(0.5, self.hl.hl_border * r / max(self.hl.hl_size / 2, 1))
        glow_width = border_scaled * 4
        t0 = max(0.0, (r - glow_width) / r)
        t_mid = t0 + (1.0 - t0) * 0.5

        grad = QRadialGradient(cx, cy, r)
        grad.setColorAt(0.00,  QColor(c.red(), c.green(), c.blue(), 0))
        grad.setColorAt(t0,    QColor(c.red(), c.green(), c.blue(), 0))
        grad.setColorAt(t_mid, QColor(c.red(), c.green(), c.blue(), 110))
        grad.setColorAt(1.00,  QColor(c.red(), c.green(), c.blue(), 160))
        painter.setBrush(QBrush(grad))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(cx - r, cy - r, r * 2, r * 2)

        if self.hl.hl_border > 0:
            b = border_scaled / 2
            painter.setPen(QPen(self.hl.hl_color, border_scaled))
            painter.setBrush(Qt.NoBrush)
            painter.drawEllipse(
                int(cx - r + b), int(cy - r + b),
                int(r * 2 - border_scaled), int(r * 2 - border_scaled)
            )

        painter.setOpacity(1.0)
        pts = [
            QPolygon([
                *[c for pt in [
                    (cx - 5, cy - 7), (cx - 5, cy + 5), (cx - 2, cy + 2),
                    (cx + 1, cy + 6), (cx + 4, cy + 5), (cx + 1, cy),
                    (cx + 4, cy),
                ] for c in pt]
            ])
        ]
        painter.setPen(QPen(Qt.black, 1))
        painter.setBrush(QBrush(Qt.white))
        from PyQt5.QtCore import QPoint
        painter.drawPolygon(QPolygon([
            QPoint(cx - 5, cy - 7), QPoint(cx - 5, cy + 5),
            QPoint(cx - 2, cy + 2), QPoint(cx + 1, cy + 6),
            QPoint(cx + 4, cy + 5), QPoint(cx + 1, cy),
            QPoint(cx + 4, cy),
        ]))


# ---------------------------------------------------------------------------
# Favorite color button
# ---------------------------------------------------------------------------
class FavoriteButton(QWidget):
    def __init__(self, index: int, parent=None):
        super().__init__(parent)
        self.index = index
        self.color = None
        self._is_dark = True
        self.setFixedSize(34, 34)
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip(
            f"Slot {index + 1}\n"
            "Left-click: Apply\n"
            "Right-click: Save current color"
        )
        self._on_load = None
        self._on_save = None
        self._on_clear = None

    def set_callbacks(self, on_load, on_save, on_clear):
        self._on_load = on_load
        self._on_save = on_save
        self._on_clear = on_clear

    def set_color(self, color):
        self.color = QColor(color) if color else None
        self.update()

    def set_theme(self, is_dark: bool):
        self._is_dark = is_dark
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            if self.color:
                self._on_load(self.index)   # filled → apply color
            else:
                self._on_save(self.index)   # empty → save current color
        elif event.button() == Qt.RightButton and self.color:
            menu = QMenu(self)
            if self._is_dark:
                menu.setStyleSheet(
                    "QMenu { background:#1a1a2e; color:#d8d8e8; border:1px solid #3a3a5a; }"
                    "QMenu::item:selected { background:#2a2a5a; }"
                )
            else:
                menu.setStyleSheet(
                    "QMenu { background:#f0f0f8; color:#1a1a30; border:1px solid #9090c0; }"
                    "QMenu::item:selected { background:#d0d0ee; }"
                )
            clear_act = QAction("Clear slot", self)
            clear_act.triggered.connect(lambda: self._on_clear(self.index))
            menu.addAction(clear_act)
            menu.exec_(event.globalPos())

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        rect = self.rect().adjusted(2, 2, -2, -2)
        if self.color:
            painter.setBrush(QBrush(self.color))
            painter.setPen(QPen(QColor(180, 180, 200), 1))
            painter.drawRoundedRect(rect, 5, 5)
        else:
            empty_bg = QColor(30, 30, 48) if self._is_dark else QColor(220, 220, 236)
            empty_border = QColor(60, 60, 90) if self._is_dark else QColor(160, 160, 200)
            plus_color = QColor(70, 70, 100) if self._is_dark else QColor(130, 130, 170)
            painter.setBrush(QBrush(empty_bg))
            painter.setPen(QPen(empty_border, 1, Qt.DashLine))
            painter.drawRoundedRect(rect, 5, 5)
            painter.setPen(QPen(plus_color))
            painter.setFont(QFont("Segoe UI", 14))
            painter.drawText(rect, Qt.AlignCenter, "+")


# ---------------------------------------------------------------------------
# Main settings panel
# ---------------------------------------------------------------------------
class SettingsPanel(QWidget):
    def __init__(self, highlighter, app=None):
        super().__init__()
        self.hl = highlighter
        self._app = app
        self.favorites = [None] * 5
        self._is_dark = True

        self.setWindowTitle("Cursor Highlighter")
        self.setWindowFlags(Qt.Window | Qt.WindowCloseButtonHint | Qt.WindowMinimizeButtonHint)
        self.setStyleSheet(DARK_STYLE)
        self.setFixedWidth(340)

        self._build_ui()
        self._load_settings()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(16, 14, 16, 16)
        outer.setSpacing(12)

        # Title row: [spacer] [title] [theme button]
        title_row = QHBoxLayout()
        spacer = QWidget()
        spacer.setFixedSize(28, 28)
        title = QLabel("Cursor Highlighter")
        title.setFont(QFont("Segoe UI", 13, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        self.theme_btn = ThemeButton()
        self.theme_btn.set_dark(self._is_dark)
        self.theme_btn.clicked.connect(self._toggle_theme)
        title_row.addWidget(spacer)
        title_row.addWidget(title, 1)
        title_row.addWidget(self.theme_btn)
        outer.addLayout(title_row)

        # Highlighter on/off toggle row
        toggle_row = QHBoxLayout()
        toggle_row.setSpacing(8)
        toggle_lbl = QLabel("Highlighter")
        toggle_lbl.setStyleSheet("font-size: 11px;")
        self.toggle_switch = ToggleSwitch()
        self.toggle_switch.toggled.connect(self._on_toggle)
        toggle_row.addStretch()
        toggle_row.addWidget(toggle_lbl)
        toggle_row.addWidget(self.toggle_switch)
        toggle_row.addStretch()
        outer.addLayout(toggle_row)

        # Preview
        self.preview = HighlighterPreview(self.hl)
        outer.addWidget(self.preview, alignment=Qt.AlignCenter)

        outer.addWidget(self._divider())

        # Appearance
        lbl_ctrl = QLabel("APPEARANCE")
        lbl_ctrl.setObjectName("section")
        outer.addWidget(lbl_ctrl)

        self.w_opacity = SliderControl("Opacity %", 5, 100, 85, step=1)
        self.w_size    = SliderControl("Size",      20, 200, 80, step=1)
        self.w_border  = SliderControl("Border",     0,  20,  3, step=0.5)

        self.w_opacity.valueChanged.connect(self._on_opacity)
        self.w_size.valueChanged.connect(self._on_size)
        self.w_border.valueChanged.connect(self._on_border)

        sliders = QVBoxLayout()
        sliders.setSpacing(4)
        sliders.setContentsMargins(0, 0, 0, 0)
        sliders.addWidget(self.w_opacity)
        sliders.addWidget(self.w_size)
        sliders.addWidget(self.w_border)
        outer.addLayout(sliders)

        outer.addWidget(self._divider())

        # Color
        lbl_color = QLabel("COLOR")
        lbl_color.setObjectName("section")
        outer.addWidget(lbl_color)

        self.color_picker = ColorPickerWidget(QColor(0, 150, 255))
        self.color_picker.colorChanged.connect(self._on_color)
        outer.addWidget(self.color_picker)

        # Favorites
        fav_row = QHBoxLayout()
        fav_row.setSpacing(6)
        fav_row.setContentsMargins(0, 4, 0, 0)
        fav_lbl = QLabel("Favorites:")
        fav_lbl.setStyleSheet("color: #8888aa; font-size: 11px;")
        fav_row.addWidget(fav_lbl)

        self.fav_buttons = []
        for i in range(5):
            btn = FavoriteButton(i)
            btn.set_callbacks(
                on_load=self._load_favorite,
                on_save=self._save_favorite,
                on_clear=self._clear_favorite,
            )
            self.fav_buttons.append(btn)
            fav_row.addWidget(btn)

        fav_row.addStretch()
        outer.addLayout(fav_row)
        outer.addStretch()

    def _divider(self):
        f = QFrame()
        f.setObjectName("divider")
        f.setFrameShape(QFrame.HLine)
        return f

    # ------------------------------------------------------------------
    # Slots
    # ------------------------------------------------------------------
    def _on_opacity(self, val: float):
        self.hl.set_opacity(val / 100.0)
        self.preview.update()
        self._save_settings()

    def _on_size(self, val: float):
        self.hl.set_size(int(val))
        self.preview.update()
        self._save_settings()

    def _on_border(self, val: float):
        self.hl.set_border(val)
        self.preview.update()
        self._save_settings()

    def _on_color(self, color: QColor):
        self.hl.set_color(color)
        self.preview.update()
        self._save_settings()

    def _on_toggle(self, enabled: bool):
        self.hl.set_enabled(enabled)
        self._save_settings()

    def _toggle_theme(self):
        self._is_dark = not self._is_dark
        self.setStyleSheet(DARK_STYLE if self._is_dark else LIGHT_STYLE)
        self.theme_btn.set_dark(self._is_dark)
        self.toggle_switch.set_theme(self._is_dark)
        self.preview.set_theme(self._is_dark)
        for btn in self.fav_buttons:
            btn.set_theme(self._is_dark)
        for slider in (self.w_opacity, self.w_size, self.w_border):
            slider.set_theme(self._is_dark)
        self._save_settings()

    def _save_favorite(self, index: int):
        self.favorites[index] = QColor(self.hl.hl_color)
        self.fav_buttons[index].set_color(self.favorites[index])
        self._save_settings()

    def _clear_favorite(self, index: int):
        self.favorites[index] = None
        self.fav_buttons[index].set_color(None)
        self._save_settings()

    def _load_favorite(self, index: int):
        c = self.favorites[index]
        if c:
            self.color_picker.set_color(c)
            self._on_color(c)

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------
    def _save_settings(self):
        data = {
            "color": self.hl.hl_color.name(),
            "size": self.hl.hl_size,
            "opacity": round(self.hl.hl_opacity * 100),
            "border": self.hl.hl_border,
            "dark": self._is_dark,
            "enabled": self.toggle_switch.checked,
            "favorites": [c.name() if c else None for c in self.favorites],
        }
        with open(SETTINGS_FILE, "w") as f:
            json.dump(data, f, indent=2)

    def _load_settings(self):
        if not os.path.exists(SETTINGS_FILE):
            return
        with open(SETTINGS_FILE) as f:
            data = json.load(f)

        color   = QColor(data.get("color", "#0096ff"))
        size    = int(data.get("size", 80))
        opacity = float(data.get("opacity", 85))
        border  = float(data.get("border", 3.0))
        is_dark = bool(data.get("dark", True))
        enabled = bool(data.get("enabled", True))

        self.hl.set_color(color)
        self.hl.set_size(size)
        self.hl.set_opacity(opacity / 100.0)
        self.hl.set_border(border)
        self.hl.set_enabled(enabled)

        self.color_picker.set_color(color)
        self.w_opacity.set_value(opacity)
        self.w_size.set_value(size)
        self.w_border.set_value(border)

        self.toggle_switch.checked = enabled
        self.toggle_switch.update()

        if is_dark != self._is_dark:
            self._toggle_theme()   # applies stylesheet + propagates theme

        for i, hex_str in enumerate(data.get("favorites", [])):
            if i >= 5:
                break
            c = QColor(hex_str) if hex_str else None
            self.favorites[i] = c
            self.fav_buttons[i].set_color(c)

        self.preview.update()

    # ------------------------------------------------------------------
    # Window management
    # ------------------------------------------------------------------
    def show_and_raise(self):
        self.show()
        self.raise_()
        self.activateWindow()

    def closeEvent(self, event):
        if self._app:
            self._app.quit()
        event.accept()
