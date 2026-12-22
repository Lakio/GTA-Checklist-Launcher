"""Démarrage du launcher."""

import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QIcon, QPalette
from PySide6.QtWidgets import QApplication

from . import APP_NAME
from .ui import LauncherWindow


def resource(rel: str) -> Path:
    """Fichier fourni avec l'appli (dans l'exe PyInstaller ou à côté des sources)."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base / rel


def apply_theme(app: QApplication) -> None:
    """Même thème sombre que la checklist GTASA."""
    app.setStyle("Fusion")
    p = QPalette()
    colors = {
        QPalette.Window: "#1f2329", QPalette.WindowText: "#e6e6e6",
        QPalette.Base: "#16191d", QPalette.AlternateBase: "#1c2025",
        QPalette.Text: "#e6e6e6", QPalette.Button: "#2a2f36", QPalette.ButtonText: "#e6e6e6",
        QPalette.ToolTipBase: "#2a2f36", QPalette.ToolTipText: "#f0f0f0",
        QPalette.Highlight: "#3d6b4f", QPalette.HighlightedText: "#ffffff",
        QPalette.PlaceholderText: "#7d8590", QPalette.Link: "#6fcf97",
    }
    for role, color in colors.items():
        p.setColor(role, QColor(color))
    app.setPalette(p)
    app.setStyleSheet("""
        QToolTip { border: 1px solid #3a4049; padding: 4px; }
        QLineEdit { border: 1px solid #3a4049; border-radius: 4px; padding: 5px 8px;
                    background: #16191d; }
        QScrollBar:vertical { background: transparent; width: 10px; margin: 0; }
        QScrollBar::handle:vertical { background: #3a4049; border-radius: 5px; min-height: 40px; }
        QScrollBar::handle:vertical:hover { background: #4b525c; }
        QScrollBar::add-line, QScrollBar::sub-line { height: 0; }
        QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }
        QScrollArea, QScrollArea > QWidget > QWidget { background: transparent; }
        QLabel#appTitle { font-size: 22pt; font-weight: 700; color: #f2f2f2; }
        QLabel#appSubtitle { color: #8b949e; }
        QLabel#eraTitle { color: #8b949e; font-size: 9pt; font-weight: 700;
                          letter-spacing: 2px; }
        QLabel#cardTitle { font-size: 12.5pt; font-weight: 700; color: #f2f2f2;
                           background: transparent; }
        QLabel#cardMeta { color: #9aa4af; font-size: 8.5pt; background: transparent; }
        QLabel#cardSummary { color: #c3c9d0; font-size: 9pt; background: transparent; }
        QLabel#cardStatus { background: transparent; }
        QLabel#cardLast { color: #1f2329; background: #e6e6e6; border-radius: 3px;
                          padding: 1px 6px; font-size: 8pt; font-weight: 600; }
    """)


def main() -> int:
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setWindowIcon(QIcon(str(resource("assets/icon.ico"))))
    apply_theme(app)
    win = LauncherWindow()
    win.show()
    return app.exec()
