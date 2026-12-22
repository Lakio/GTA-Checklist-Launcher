"""Fenêtre du launcher : une jaquette par jeu, groupées par époque."""

import os
from pathlib import Path

from PySide6.QtCore import QEvent, QRectF, Qt, QUrl, Signal
from PySide6.QtGui import (QAction, QColor, QCursor, QDesktopServices, QFont, QImage,
                           QLinearGradient, QPainter, QPainterPath, QPixmap)
from PySide6.QtWidgets import (QCheckBox, QFileDialog, QFrame, QGridLayout, QHBoxLayout,
                               QLabel, QLineEdit, QMainWindow, QMenu, QMessageBox,
                               QScrollArea, QVBoxLayout, QWidget)

from . import APP_NAME, __version__
from .covers import CoverDownloader, cover_path
from .games import ERAS, GAMES, Game
from .locator import find_target, launch, load_settings, save_settings
from .updates import ChecklistUpdater, Release, version_key

COVER_W, COVER_H = 184, 236   # format proche des jaquettes (~0,78)
CARD_PAD = 8
CARD_W = COVER_W + 2 * CARD_PAD
GRID_SPACING = 12


def _mix(color: str, alpha: float) -> str:
    c = QColor(color)
    return f"rgba({c.red()}, {c.green()}, {c.blue()}, {alpha})"


class CoverView(QWidget):
    """Jaquette aux coins arrondis. En gris si la checklist n'existe pas encore."""

    def __init__(self, game: Game):
        super().__init__()
        self.game = game
        self.setFixedSize(COVER_W, COVER_H)
        self.color: QImage | None = None
        self.gray: QImage | None = None
        self.ready = False
        self.is_last = False

    def set_image(self, path: Path | None) -> None:
        img = QImage(str(path)) if path else QImage()
        if img.isNull():
            self.color = self.gray = None
        else:
            self.color = img.convertToFormat(QImage.Format_ARGB32)
            self.gray = img.convertToFormat(QImage.Format_Grayscale8)
        self.update()

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        rect = QRectF(self.rect())
        clip = QPainterPath()
        clip.addRoundedRect(rect, 6, 6)
        p.setClipPath(clip)
        img = self.color if self.ready else self.gray
        if img is None:
            self._paint_placeholder(p, rect)
        else:
            p.fillRect(rect, QColor("#101214"))
            # image entière, jamais rognée : les titres touchent souvent les bords
            scaled = img.scaled(self.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
            p.drawImage(int((rect.width() - scaled.width()) / 2),
                        int((rect.height() - scaled.height()) / 2), scaled)
            if not self.ready:
                p.fillRect(rect, QColor(16, 18, 20, 110))
        if self.is_last:
            self._paint_badge(p, "Dernière partie")

    def _paint_placeholder(self, p: QPainter, rect: QRectF) -> None:
        accent = QColor(self.game.color)
        if not self.ready:
            gray = accent.lightness()
            accent = QColor(gray, gray, gray).darker(160)
        grad = QLinearGradient(rect.topLeft(), rect.bottomRight())
        grad.setColorAt(0, accent)
        grad.setColorAt(1, accent.darker(320))
        p.fillRect(rect, grad)
        p.setPen(QColor(255, 255, 255, 230))
        font = QFont(self.font())
        font.setPointSizeF(13)
        font.setBold(True)
        p.setFont(font)
        p.drawText(rect.adjusted(14, 14, -14, -14), Qt.AlignCenter | Qt.TextWordWrap,
                   self.game.title)

    def _paint_badge(self, p: QPainter, text: str) -> None:
        font = QFont(self.font())
        font.setPointSizeF(8)
        font.setBold(True)
        p.setFont(font)
        w = p.fontMetrics().horizontalAdvance(text) + 14
        badge = QRectF(8, 8, w, 20)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(20, 22, 26, 220))
        p.drawRoundedRect(badge, 4, 4)
        p.setPen(QColor("#f2f2f2"))
        p.drawText(badge, Qt.AlignCenter, text)


class GameCard(QFrame):
    clicked = Signal(object)
    menu_requested = Signal(object)

    def __init__(self, game: Game):
        super().__init__()
        self.game = game
        self.target: Path | None = None
        self.setObjectName("card")
        self.setCursor(QCursor(Qt.PointingHandCursor))

        lay = QVBoxLayout(self)
        lay.setContentsMargins(CARD_PAD, CARD_PAD, CARD_PAD, CARD_PAD)
        lay.setSpacing(6)
        self.cover = CoverView(game)
        title = QLabel(game.title)
        title.setObjectName("cardTitle")
        title.setWordWrap(True)
        title.setFixedWidth(COVER_W)
        title.setFixedHeight(title.fontMetrics().lineSpacing() * 2 + 4)
        title.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.status = QLabel()
        self.status.setObjectName("cardStatus")
        lay.addWidget(self.cover)
        lay.addWidget(title)
        lay.addWidget(self.status)
        self.setFixedWidth(CARD_W)
        self.set_state(None, False)

    def set_cover(self, path: Path | None) -> None:
        self.cover.set_image(path)

    def set_state(self, target: Path | None, is_last: bool, release: Release | None = None,
                  update: str | None = None, progress: float | None = None) -> None:
        """target : checklist trouvée ; release : dernière version sur GitHub ;
        update : nouvelle version d'une checklist téléchargée ; progress : 0..1."""
        self.target = target
        self.release = release
        accent = self.game.color
        ready = target is not None
        downloadable = not ready and release is not None
        lit = ready or downloadable
        self.cover.ready = ready
        self.cover.is_last = is_last
        self.cover.update()
        if progress is not None:
            text = f"⬇  Téléchargement… {progress * 100:.0f} %"
        elif ready and update:
            text = f"▶  Lancer  ·  mise à jour {update}"
        elif ready:
            text = "▶  Lancer la checklist"
        elif downloadable:
            text = f"⬇  Télécharger ({release.tag})"
        else:
            text = "Checklist à venir"
        self.status.setText(text)
        self.status.setStyleSheet(
            f"color: {QColor(accent).lighter(125).name()}; font-weight: 600;"
            if lit or progress is not None else "color: #6b7280;")
        if ready:
            tip = str(target) + (f"\nNouvelle version disponible : {update} (clic droit)"
                                 if update else "")
        elif downloadable:
            tip = f"Clic pour télécharger la checklist depuis GitHub ({self.game.repo})"
        else:
            tip = f"Aucune checklist trouvée (dossier attendu : {self.game.folder})"
        self.setToolTip(tip)
        self.setStyleSheet(f"""
            QFrame#card {{
                background: {_mix(accent, 0.12) if ready else '#1a1d22'};
                border: 1px {'dashed' if downloadable else 'solid'} {_mix(accent, 0.6) if lit else '#2a2f36'};
                border-radius: 8px;
            }}
            QFrame#card:hover {{
                background: {_mix(accent, 0.24) if lit else '#20242a'};
                border-color: {accent if lit else '#3a4049'};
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
        self.grid.setSpacing(GRID_SPACING)
        self.grid.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        lay.addLayout(self.grid)

    def relayout(self, width: int, visible: set[str]) -> None:
        shown = [c for c in self.cards if c.game.code in visible]
        self.setVisible(bool(shown))
        cols = max(1, (width + GRID_SPACING) // (CARD_W + GRID_SPACING))
        for c in self.cards:
            self.grid.removeWidget(c)
            c.setVisible(c in shown)
        for i, card in enumerate(shown):
            self.grid.addWidget(card, i // cols, i % cols)


class LauncherWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} {__version__}")
        self.resize(1240, 860)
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
                card.set_cover(cover_path(game, self.settings))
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
        self.hint = ("Clic pour lancer ou télécharger · clic droit pour les mises à jour, "
                     "l'exécutable ou la jaquette")
        self.statusBar().showMessage(self.hint)

        self.progress: dict[str, float] = {}
        self.updater = ChecklistUpdater(self)
        self.updater.release_found.connect(lambda _code, _rel: self.detect())
        self.updater.progress.connect(self._download_progress)
        self.updater.installed.connect(self._download_done)
        self.updater.failed.connect(self._download_failed)

        self.detect()
        self.updater.check(GAMES)

        self.downloader = CoverDownloader(self)
        self.downloader.ready.connect(self._cover_ready)
        self.downloader.finished.connect(self._covers_done)
        self.downloader.fetch(GAMES)
        if self.downloader.busy:
            self.statusBar().showMessage("Téléchargement des jaquettes…")

    # -- Jaquettes -----------------------------------------------------
    def _cover_ready(self, code: str) -> None:
        card = self.cards[code]
        card.set_cover(cover_path(card.game, self.settings))

    def _covers_done(self, failed: int) -> None:
        if failed:
            self.statusBar().showMessage(
                f"{failed} jaquette{'s' if failed > 1 else ''} non téléchargée"
                f"{'s' if failed > 1 else ''} (pas de connexion ?). "
                "Nouvel essai au prochain lancement.")
        else:
            self.statusBar().showMessage(self.hint)

    # -- Détection -----------------------------------------------------
    def detect(self) -> None:
        last = self.settings.get("last")
        for code, card in self.cards.items():
            target = find_target(card.game, self.settings)
            release = self.updater.releases.get(code)
            card.set_state(target, code == last, release,
                           self._update_for(code, target, release), self.progress.get(code))
        self.refresh_layout()

    def _update_for(self, code: str, target: Path | None, release: Release | None) -> str | None:
        """Version plus récente d'une checklist installée par le launcher, sinon None."""
        record = self.settings.get("downloads", {}).get(code)
        if not (record and target and release):
            return None
        if Path(record.get("path", "")).resolve() != target.resolve():
            return None             # checklist trouvée ailleurs (version de développement…)
        if version_key(release.tag) > version_key(record.get("tag", "0")):
            return release.tag
        return None

    def refresh_layout(self) -> None:
        text = self.search.text().strip().lower()
        visible = set()
        for code, card in self.cards.items():
            g = card.game
            if self.only_ready.isChecked() and card.target is None and card.release is None:
                continue
            if text and text not in f"{g.title} {g.code} {g.year}".lower():
                continue
            visible.add(code)
        width = self.scroll.viewport().width() - 6
        for section in self.sections:
            section.relayout(width, visible)
        self.empty.setVisible(not visible)
        ready = sum(1 for c in self.cards.values() if c.target)
        to_get = sum(1 for c in self.cards.values() if c.target is None and c.release)
        text = (f"{ready} checklist{'s' if ready > 1 else ''} installée"
                f"{'s' if ready > 1 else ''} sur {len(self.cards)} jeux")
        if to_get:
            text += f" · {to_get} à télécharger"
        self.counter.setText(text)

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
        if card.target is None and card.release is not None:
            self.download(card)
            return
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
        code = card.game.code
        menu = QMenu(self)
        actions = [
            ("Lancer la checklist", card.target is not None, lambda: self.open_card(card)),
            None,
            ("Choisir l'exécutable…", True, lambda: self.choose_target(card)),
            ("Revenir à la détection automatique", code in self.settings.get("paths", {}),
             lambda: self.reset_target(card)),
            ("Ouvrir le dossier", card.target is not None,
             lambda: os.startfile(card.target.parent)),
            None,
            (self._download_label(card), card.release is not None
             and self.updater.downloading is None, lambda: self.download(card)),
            ("Voir sur GitHub", bool(card.game.repo), lambda: QDesktopServices.openUrl(
                QUrl(f"https://github.com/{card.game.repo}/releases"))),
            None,
            ("Choisir une jaquette…", True, lambda: self.choose_cover(card)),
            ("Jaquette par défaut", code in self.settings.get("covers", {}),
             lambda: self.reset_cover(card)),
        ]
        for entry in actions:
            if entry is None:
                menu.addSeparator()
                continue
            label, enabled, slot = entry
            act = QAction(label, menu)
            act.setEnabled(enabled)
            act.triggered.connect(slot)
            menu.addAction(act)
        menu.exec(QCursor.pos())

    # -- Téléchargement depuis GitHub -----------------------------------
    def _download_label(self, card: GameCard) -> str:
        if card.release is None:
            return "Télécharger depuis GitHub" if card.game.repo else "Pas de version sur GitHub"
        update = self._update_for(card.game.code, card.target, card.release)
        if update:
            return f"Mettre à jour ({update})"
        if card.target is not None:
            return f"Retélécharger depuis GitHub ({card.release.tag})"
        return f"Télécharger depuis GitHub ({card.release.tag})"

    def download(self, card: GameCard) -> None:
        if not self.updater.download(card.game):
            self.statusBar().showMessage("Un téléchargement est déjà en cours.", 5000)
            return
        self.progress[card.game.code] = 0.0
        self.detect()
        self.statusBar().showMessage(f"{card.game.title} : téléchargement de la checklist…")

    def _download_progress(self, code: str, got: int, total: int) -> None:
        if total > 0:
            self.progress[code] = got / total
            card = self.cards[code]
            card.set_state(card.target, card.cover.is_last, card.release, None,
                           self.progress[code])

    def _download_done(self, code: str, tag: str, path: str) -> None:
        self.progress.pop(code, None)
        self.settings.setdefault("downloads", {})[code] = {"tag": tag, "path": path}
        save_settings(self.settings)
        self.detect()
        title = self.cards[code].game.title
        self.statusBar().showMessage(f"{title} : checklist {tag} installée dans {path}", 10000)

    def _download_failed(self, code: str, message: str) -> None:
        self.progress.pop(code, None)
        self.detect()
        QMessageBox.warning(self, APP_NAME, f"{self.cards[code].game.title} :\n{message}")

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

    def choose_cover(self, card: GameCard) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, f"Jaquette de {card.game.title}", "",
            "Images (*.png *.jpg *.jpeg *.webp *.bmp)")
        if not path:
            return
        if QPixmap(path).isNull():
            QMessageBox.warning(self, APP_NAME, "Cette image n'a pas pu être lue.")
            return
        self.settings.setdefault("covers", {})[card.game.code] = path
        save_settings(self.settings)
        card.set_cover(cover_path(card.game, self.settings))

    def reset_cover(self, card: GameCard) -> None:
        self.settings.get("covers", {}).pop(card.game.code, None)
        save_settings(self.settings)
        card.set_cover(cover_path(card.game, self.settings))
        self.downloader.fetch([card.game])

    def _toggle_only_ready(self, value: bool) -> None:
        self._set_setting("only_ready", value)
        self.refresh_layout()

    def _set_setting(self, key: str, value) -> None:
        self.settings[key] = value
        save_settings(self.settings)
