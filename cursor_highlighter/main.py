import sys
import os
import ctypes
import subprocess
from PyQt5.QtWidgets import QApplication, QSystemTrayIcon, QMenu, QAction
from PyQt5.QtGui import (QIcon, QPixmap, QPainter, QColor, QBrush, QPen,
                          QRadialGradient, QPolygon)
from PyQt5.QtCore import Qt, QPoint

from highlighter import HighlighterWindow
from settings_panel import SettingsPanel

# --------------------------------------------------------------------------
# Single-instance lock — exit immediately if already running
# --------------------------------------------------------------------------
_mutex = ctypes.windll.kernel32.CreateMutexW(None, False, "CursorHighlighterSingleInstance")
if ctypes.windll.kernel32.GetLastError() == 183:   # ERROR_ALREADY_EXISTS
    sys.exit(0)

# --------------------------------------------------------------------------
# No console window — if launched via python.exe, restart with pythonw.exe
# --------------------------------------------------------------------------
_exe = sys.executable
if os.path.basename(_exe).lower() == "python.exe":
    _pythonw = os.path.join(os.path.dirname(_exe), "pythonw.exe")
    if os.path.exists(_pythonw):
        # Release the mutex so the new instance can acquire it
        ctypes.windll.kernel32.ReleaseMutex(_mutex)
        ctypes.windll.kernel32.CloseHandle(_mutex)
        subprocess.Popen([_pythonw] + sys.argv,
                         cwd=os.path.dirname(os.path.abspath(__file__)))
        sys.exit(0)

# Taskbar icon identity
ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("cursorhighlighter.app")


def _build_icon() -> QIcon:
    size = 64
    px = QPixmap(size, size)
    px.fill(Qt.white)

    p = QPainter(px)
    p.setRenderHint(QPainter.Antialiasing)

    cx = cy = size // 2
    r = 20

    grad = QRadialGradient(cx, cy, r)
    grad.setColorAt(0.00, QColor(0, 120, 255, 0))
    grad.setColorAt(0.60, QColor(0, 120, 255, 0))
    grad.setColorAt(1.00, QColor(0, 120, 255, 80))
    p.setBrush(QBrush(grad))
    p.setPen(Qt.NoPen)
    p.drawEllipse(cx - r, cy - r, r * 2, r * 2)

    p.setPen(QPen(QColor(0, 120, 255), 2))
    p.setBrush(Qt.NoBrush)
    p.drawEllipse(cx - r + 1, cy - r + 1, (r - 1) * 2, (r - 1) * 2)

    arrow = [
        QPoint(cx - 5, cy - 7), QPoint(cx - 5, cy + 5),
        QPoint(cx - 1, cy + 1), QPoint(cx + 2, cy + 6),
        QPoint(cx + 4, cy + 5), QPoint(cx + 1, cy),
        QPoint(cx + 4, cy),
    ]
    p.setPen(QPen(Qt.black, 1))
    p.setBrush(QBrush(Qt.white))
    p.drawPolygon(QPolygon(arrow))
    p.end()
    return QIcon(px)


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setApplicationName("Cursor Highlighter")

    icon = _build_icon()
    app.setWindowIcon(icon)

    highlighter = HighlighterWindow()
    settings = SettingsPanel(highlighter, app)
    settings.setWindowIcon(icon)

    tray = QSystemTrayIcon(icon, app)
    tray.setToolTip("Cursor Highlighter")

    menu = QMenu()
    menu.setStyleSheet(
        "QMenu { background:#1a1a2e; color:#d8d8e8; border:1px solid #3a3a5a; }"
        "QMenu::item { padding: 6px 20px; }"
        "QMenu::item:selected { background:#2a2a5a; }"
        "QMenu::separator { background:#2a2a42; height:1px; margin:4px 8px; }"
    )
    act_settings = QAction("Settings", app)
    act_settings.triggered.connect(settings.show_and_raise)
    act_quit = QAction("Quit", app)
    act_quit.triggered.connect(app.quit)

    menu.addAction(act_settings)
    menu.addSeparator()
    menu.addAction(act_quit)

    tray.setContextMenu(menu)
    tray.activated.connect(
        lambda reason: settings.show_and_raise()
        if reason == QSystemTrayIcon.DoubleClick else None
    )
    tray.show()

    highlighter.show()
    settings.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
