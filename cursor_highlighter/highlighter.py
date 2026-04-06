import math
from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import Qt, QTimer, QObject, pyqtSignal
from PyQt5.QtGui import QPainter, QColor, QRadialGradient, QPen, QBrush
import win32api
import win32con
import win32gui
from pynput import mouse


class _MouseSignaler(QObject):
    clicked = pyqtSignal()


class HighlighterWindow(QWidget):
    PADDING = 50  # space around circle so border doesn't clip

    def __init__(self):
        super().__init__()

        # Visual properties (matched by settings panel defaults)
        self.hl_color = QColor(0, 150, 255)
        self.hl_size = 80       # diameter in px
        self.hl_opacity = 0.85  # 0.0–1.0
        self.hl_border = 3.0    # px

        # Enabled state
        self._enabled = True

        # Click animation state
        self._anim_phase = 0      # 0=idle 1=shrink 2=grow
        self._anim_progress = 0.0
        self._current_size = float(self.hl_size)

        # Thread-safe bridge for pynput → Qt
        self._signaler = _MouseSignaler()
        self._signaler.clicked.connect(self._start_click_anim)

        self._setup_window()
        self._setup_timers()
        self._setup_mouse_hook()

    # ------------------------------------------------------------------
    # Setup
    # ------------------------------------------------------------------
    def _setup_window(self):
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint |
            Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_NoSystemBackground)
        self._resize_to_fit()

    def showEvent(self, event):
        super().showEvent(event)
        # HWND is valid after first show
        self._make_click_through()

    def _make_click_through(self):
        hwnd = int(self.winId())
        style = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
        win32gui.SetWindowLong(
            hwnd, win32con.GWL_EXSTYLE,
            style | win32con.WS_EX_TRANSPARENT
        )

    def _resize_to_fit(self):
        side = self.hl_size + self.PADDING * 2
        self.setFixedSize(side, side)

    def _setup_timers(self):
        self._follow_timer = QTimer(self)
        self._follow_timer.timeout.connect(self._follow_cursor)
        self._follow_timer.start(8)  # ~120 fps

        self._anim_timer = QTimer(self)
        self._anim_timer.timeout.connect(self._tick_anim)

    def _setup_mouse_hook(self):
        self._listener = mouse.Listener(on_click=self._on_raw_click)
        self._listener.daemon = True
        self._listener.start()

    # ------------------------------------------------------------------
    # Cursor following
    # ------------------------------------------------------------------
    def _follow_cursor(self):
        x, y = win32api.GetCursorPos()
        half = self.width() // 2
        self.move(x - half, y - half)

    # ------------------------------------------------------------------
    # Mouse click → animation
    # ------------------------------------------------------------------
    def _on_raw_click(self, x, y, button, pressed):
        if pressed:
            self._signaler.clicked.emit()

    def _start_click_anim(self):
        if self._anim_phase == 0:
            self._anim_phase = 1
            self._anim_progress = 0.0
            self._anim_timer.start(16)  # ~60 fps

    def _tick_anim(self):
        if self._anim_phase == 1:          # shrinking
            self._anim_progress += 0.14
            if self._anim_progress >= 1.0:
                self._anim_progress = 1.0
                self._anim_phase = 2
                # tiny pause at minimum size
                self._anim_timer.stop()
                QTimer.singleShot(60, self._resume_grow)
            scale = 1.0 - 0.22 * self._anim_progress
        elif self._anim_phase == 2:        # growing back
            self._anim_progress += 0.10
            if self._anim_progress >= 1.0:
                self._anim_progress = 1.0
                self._anim_phase = 0
                self._anim_timer.stop()
                self._current_size = float(self.hl_size)
                self.update()
                return
            t = self._anim_progress
            # ease-out: fast then slow
            scale = 0.78 + 0.22 * (1 - (1 - t) ** 2)
        else:
            return
        self._current_size = max(1.0, self.hl_size * scale)
        self.update()

    def _resume_grow(self):
        if self._anim_phase == 2:
            self._anim_progress = 0.0
            self._anim_timer.start(16)

    # ------------------------------------------------------------------
    # Drawing
    # ------------------------------------------------------------------
    def paintEvent(self, event):
        if not self._enabled:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        cx = cy = w // 2
        r = self._current_size / 2.0

        if r <= 0:
            return

        painter.setOpacity(self.hl_opacity)

        # --- Radial gradient: glow ring whose width tracks border thickness ---
        c = self.hl_color
        glow_width = self.hl_border * 4          # glow is 4× the border width
        t0 = max(0.0, (r - glow_width) / r)     # where coloring begins (normalised)
        t_mid = t0 + (1.0 - t0) * 0.5

        grad = QRadialGradient(cx, cy, r)
        grad.setColorAt(0.00,  QColor(c.red(), c.green(), c.blue(), 0))
        grad.setColorAt(t0,    QColor(c.red(), c.green(), c.blue(), 0))
        grad.setColorAt(t_mid, QColor(c.red(), c.green(), c.blue(), 110))
        grad.setColorAt(1.00,  QColor(c.red(), c.green(), c.blue(), 160))

        painter.setBrush(QBrush(grad))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(int(cx - r), int(cy - r), int(r * 2), int(r * 2))

        # --- Border circle ---
        if self.hl_border > 0:
            pen = QPen(self.hl_color, self.hl_border)
            pen.setStyle(Qt.SolidLine)
            painter.setPen(pen)
            painter.setBrush(Qt.NoBrush)
            b = self.hl_border / 2.0
            painter.drawEllipse(
                int(cx - r + b), int(cy - r + b),
                int(r * 2 - self.hl_border), int(r * 2 - self.hl_border)
            )

    # ------------------------------------------------------------------
    # Public setters (called from settings panel)
    # ------------------------------------------------------------------
    def set_color(self, color: QColor):
        self.hl_color = color
        self.update()

    def set_size(self, size: int):
        self.hl_size = int(size)
        if self._anim_phase == 0:
            self._current_size = float(self.hl_size)
        self._resize_to_fit()
        self.update()

    def set_opacity(self, opacity: float):
        self.hl_opacity = opacity
        self.update()

    def set_border(self, thickness: float):
        self.hl_border = thickness
        self.update()

    def set_enabled(self, enabled: bool):
        self._enabled = enabled
        if enabled:
            self._follow_timer.start(8)
        else:
            self._follow_timer.stop()
        self.update()

    def closeEvent(self, event):
        self._listener.stop()
        event.accept()
