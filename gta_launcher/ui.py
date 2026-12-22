"""Fenêtre du launcher : une carte par jeu, groupées par époque."""

import os
from pathlib import Path

from PySide6.QtCore import QEvent, Qt, Signal
from PySide6.QtGui import QAction, QColor, QCursor
from PySide6.QtWidgets import (QCheckBox, QFileDialog, QFrame, QGridLayout, QHBoxLayout,
                               QLabel, QLineEdit, QMainWindow, QMenu, QMessageBox,
                               QScrollArea, QSizePolicy, QVBoxLayout, QWidget)

from . import APP_NAME, __version__
from .games import ERAS, GAMES, Game
from .locator import find_target, launch, load_settings, save_settings

CARD_MIN_WIDTH = 290


def _mix(color: str, alpha: float) -> str:
    c = QColor(color)
    return f"rgba({c.red()}, {c.green()}, {c.blue()}, {alpha})"


class GameCard(QFrame):
    clicked = Signal(object)
    menu_requested = Signal(object)

    def __init__(self, game: Game):
        super().__init__()
        self.game = game
        self.target: Path | None = None
        self.setObjectName("card")
        self.setCursor(QCursor(Qt.PointingHandCursor))
        self.setMinimumWidth(CARD_MIN_WIDTH)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 12, 14, 12)
        lay.setSpacing(4)
        title = QLabel(game.title)
        title.setObjectName("cardTitle")
        title.setWordWrap(True)
        meta = QLabel(f"{game.year}  ·  {game.platforms}")
        meta.setObjectName("cardMeta")
        meta.setWordWrap(True)
        summary = QLabel(game.summary)
        summary.setObjectName("cardSummary")
        summary.setWordWrap(True)
        summary.setMinimumHeight(48)
        summary.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.status = QLabel()
        self.status.setObjectName("cardStatus")
        self.last = QLabel("Dernière partie")
        self.last.setObjectName("cardLast")
        self.last.hide()
        bottom = QHBoxLayout()
        bottom.addWidget(self.status)
        bottom.addStretch(1)
        bottom.addWidget(self.last)
        for w in (title, meta, summary):
            lay.addWidget(w)
        lay.addStretch(1)
        lay.addLayout(bottom)
        self.set_state(None, False)

    def set_state(self, target: Path | None, is_last: bool) -> None:
        self.target = target
        accent = self.game.color
        ready = target is not None
        self.setProperty("ready", ready)
        self.status.setText("▶  Lancer la checklist" if ready else "Checklist à venir")
        self.status.setStyleSheet(
            f"color: {QColor(accent).lighter(125).name()}; font-weight: 600;"
            if ready else "color: #6b7280;")
        self.last.setVisible(is_last)
        self.setToolTip(str(target) if ready else
                        f"Aucune checklist trouvée (dossier attendu : {self.game.folder})")
        self.setStyleSheet(f"""
            QFrame#card {{
                background: {_mix(accent, 0.10) if ready else '#1a1d22'};
                border: 1px solid {_mix(accent, 0.55) if ready else '#2a2f36'};
                border-left: 4px solid {accent if ready else _mix(accent, 0.35)};
                border-radius: 8px;
            }}
            QFrame#card:hover {{
                background: {_mix(accent, 0.20) if ready else '#20242a'};
                border-color: {accent if ready else '#3a4049'};
            }}
        """)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.rect().contains(event.position().toPoint()):
            self.clicked.emit(self)
        super().mouseReleaseEvent(event)

    def contextMenuEvent(self, event):
        self.menu_requested.emit(self)


class EraSection(QWidget):
    """Titre d'époque et grille de cartes dont le nombre de colonnes suit la largeur."""

    def __init__(self, title: str, cards: list[GameCard]):
        super().__init__()
        self.cards = cards
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)
        head = QLabel(title.upper())
        head.setObjectName("eraTitle")
        lay.addWidget(head)
        self.grid = QGridLayout()
        self.grid.setSpacing(10)
        lay.addLayout(self.grid)
        self.columns = 0

    def relayout(self, width: int, visible: set[str]) -> None:
        shown = [c for c in self.cards if c.game.code in visible]
        self.setVisible(bool(shown))
        cols = max(1, (width + 10) // (CARD_MIN_WIDTH + 10))
        for c in self.cards:
            self.grid.removeWidget(c)
            c.setVisible(c in shown)
        for i, card in enumerate(shown):
            self.grid.addWidget(card, i // cols, i % cols)
        for col in range(max(cols, self.columns)):
            self.grid.setColumnStretch(col, 1 if col < cols else 0)
            # colonnes vides gardées pour qu'une carte seule ne prenne pas toute la largeur
            self.grid.setColumnMinimumWidth(col, CARD_MIN_WIDTH if col < cols else 0)
        self.columns = cols


class LauncherWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} {__version__}")
        self.resize(1240, 820)
        self.settings = load_settings()
        self.cards: dict[str, GameCard] = {}

        central = QWidget()
        root = QVBoxLayout(central)
        root.setContentsMargins(24, 20, 24, 12)
        root.setSpacing(12)

        title = QLabel("GTA Checklist")
        title.setObjectName("appTitle")
        subtitle = QLabel("Choisis le GTA auquel tu joues pour ouvrir sa checklist du 100 %.")
        subtitle.setObjectName("appSubtitle")
        root.addWidget(title)
        root.addWidget(subtitle)

        bar = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Rechercher un jeu…")
        self.search.setClearButtonEnabled(True)
        self.search.setMinimumWidth(240)
        self.search.setMaximumWidth(320)
        self.search.textChanged.connect(self.refresh_layout)
        self.only_ready = QCheckBox("Seulement les checklists disponibles")
        self.only_ready.setChecked(self.settings.get("only_ready", False))
        self.only_ready.toggled.connect(self._toggle_only_ready)
        self.close_after = QCheckBox("Fermer le launcher après le lancement")
        self.close_after.setChecked(self.settings.get("close_after", False))
        self.close_after.toggled.connect(
            lambda v: self._set_setting("close_after", v))
        bar.addWidget(self.search)
        bar.addSpacing(16)
        bar.addWidget(self.only_ready)
        bar.addSpacing(12)
        bar.addWidget(self.close_after)
        bar.addStretch(1)
        self.counter = QLabel()
        self.counter.setObjectName("appSubtitle")
        bar.addWidget(self.counter)
        root.addLayout(bar)

        self.sections: list[EraSection] = []
        content = QWidget()
        self.content_lay = QVBoxLayout(content)
        self.content_lay.setContentsMargins(0, 4, 6, 4)
        self.content_lay.setSpacing(22)
        for era, era_title in ERAS:
            cards = []
            for game in (g for g in GAMES if g.era == era):
                card = GameCard(game)
                card.clicked.connect(self.open_card)
                card.menu_requested.connect(self.card_menu)
                self.cards[game.code] = card
                cards.append(card)
            section = EraSection(era_title, cards)
            self.sections.append(section)
            self.content_lay.addWidget(section)
        self.empty = QLabel("Aucun jeu ne correspond.")
        self.empty.setObjectName("appSubtitle")
        self.empty.setAlignment(Qt.AlignCenter)
        self.content_lay.addWidget(self.empty)
        self.content_lay.addStretch(1)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setWidget(content)
        self.scroll.viewport().installEventFilter(self)
        root.addWidget(self.scroll, 1)
        self.setCentralWidget(central)
        self.statusBar().showMessage(
            "Clic pour lancer · clic droit pour choisir l'exécutable d'une checklist")

        self.detect()

    # -- Détection -----------------------------------------------------
    def detect(self) -> None:
        last = self.settings.get("last")
        for code, card in self.cards.items():
            card.set_state(find_target(card.game, self.settings), code == last)
        self.refresh_layout()

    def refresh_layout(self) -> None:
        text = self.search.text().strip().lower()
        visible = set()
        for code, card in self.cards.items():
            g = card.game
            if self.only_ready.isChecked() and card.target is None:
                continue
            if text and text not in f"{g.title} {g.code} {g.year} {g.platforms}".lower():
                continue
            visible.add(code)
        width = self.scroll.viewport().width() - 6
        for section in self.sections:
            section.relayout(width, visible)
        self.empty.setVisible(not visible)
        ready = sum(1 for c in self.cards.values() if c.target)
        self.counter.setText(f"{ready} checklist{'s' if ready > 1 else ''} disponible"
                             f"{'s' if ready > 1 else ''} sur {len(self.cards)} jeux")

    def eventFilter(self, obj, event):
        if obj is self.scroll.viewport() and event.type() == QEvent.Resize:
            self.refresh_layout()
        return super().eventFilter(obj, event)

    def changeEvent(self, event):
        # une checklist a pu être construite ou déplacée pendant que le launcher était ouvert
        if event.type() == QEvent.ActivationChange and self.isActiveWindow():
            self.detect()
        super().changeEvent(event)

    # -- Actions -------------------------------------------------------
    def open_card(self, card: GameCard) -> None:
        if card.target is None:
            answer = QMessageBox.question(
                self, APP_NAME,
                f"La checklist de {card.game.title} n'existe pas encore.\n\n"
                f"Si tu l'as déjà, tu peux indiquer son exécutable "
                f"({card.game.folder}.exe ou main.py).\n\nChoisir le fichier ?",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if answer == QMessageBox.Yes:
                self.choose_target(card)
            return
        try:
            launch(card.target)
        except OSError as exc:
            QMessageBox.warning(self, APP_NAME,
                                f"Impossible de lancer {card.target} :\n{exc}")
            return
        self._set_setting("last", card.game.code)
        self.detect()
        self.statusBar().showMessage(f"{card.game.title} : checklist lancée", 5000)
        if self.close_after.isChecked():
            self.close()

    def card_menu(self, card: GameCard) -> None:
        menu = QMenu(self)
        act_open = QAction("Lancer la checklist", menu)
        act_open.setEnabled(card.target is not None)
        act_open.triggered.connect(lambda: self.open_card(card))
        act_choose = QAction("Choisir l'exécutable…", menu)
        act_choose.triggered.connect(lambda: self.choose_target(card))
        act_reset = QAction("Revenir à la détection automatique", menu)
        act_reset.setEnabled(card.game.code in self.settings.get("paths", {}))
        act_reset.triggered.connect(lambda: self.reset_target(card))
        act_folder = QAction("Ouvrir le dossier", menu)
        act_folder.setEnabled(card.target is not None)
        act_folder.triggered.connect(lambda: os.startfile(card.target.parent))
        for act in (act_open, None, act_choose, act_reset, act_folder):
            menu.addSeparator() if act is None else menu.addAction(act)
        menu.exec(QCursor.pos())

    def choose_target(self, card: GameCard) -> None:
        start = str(card.target.parent) if card.target else ""
        path, _ = QFileDialog.getOpenFileName(
            self, f"Checklist de {card.game.title}", start,
            "Checklist (*.exe *.py *.bat);;Tous les fichiers (*)")
        if path:
            self.settings.setdefault("paths", {})[card.game.code] = path
            save_settings(self.settings)
            self.detect()

    def reset_target(self, card: GameCard) -> None:
        self.settings.get("paths", {}).pop(card.game.code, None)
        save_settings(self.settings)
        self.detect()

    def _toggle_only_ready(self, value: bool) -> None:
        self._set_setting("only_ready", value)
        self.refresh_layout()

    def _set_setting(self, key: str, value) -> None:
        self.settings[key] = value
        save_settings(self.settings)
