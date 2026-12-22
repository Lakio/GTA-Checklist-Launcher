"""Jaquettes : téléchargées une fois, puis lues dans le cache.

Le téléchargement passe par Qt (QtNetwork), qui utilise les certificats de
Windows. Les jaquettes sont demandées une par une, avec une pause, car
Wikipédia refuse les rafales de requêtes (erreur 429).

index.json garde l'adresse de chaque jaquette en cache : si l'adresse change
dans games.py, la jaquette est téléchargée à nouveau.
"""

import json
from collections import deque
from pathlib import Path

from PySide6.QtCore import QObject, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QImage
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest

from . import __version__
from .games import Game
from .locator import app_dir

USER_AGENT = f"GTA-Checklist-Launcher/{__version__}".encode()
MAX_HEIGHT = 600          # taille gardée en cache (les cartes font ~260 px de haut)
PAUSE_MS = 1200           # entre deux téléchargements
RETRY_MS = 8000           # après une erreur 429
MAX_TRIES = 3


def cache_dir() -> Path:
    path = app_dir() / "covers"
    path.mkdir(parents=True, exist_ok=True)
    return path


def cached_path(game: Game) -> Path:
    return cache_dir() / f"{game.code}.png"


def _index_path() -> Path:
    return cache_dir() / "index.json"


def load_index() -> dict:
    try:
        return json.loads(_index_path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def is_cached(game: Game, index: dict) -> bool:
    return cached_path(game).is_file() and index.get(game.code) == game.cover


def cover_path(game: Game, settings: dict) -> Path | None:
    """Jaquette à afficher : celle choisie à la main, sinon celle du cache."""
    custom = settings.get("covers", {}).get(game.code)
    if custom and Path(custom).is_file():
        return Path(custom)
    path = cached_path(game)
    return path if path.is_file() else None


class CoverDownloader(QObject):
    """Télécharge les jaquettes manquantes, une à la fois."""

    ready = Signal(str)        # code du jeu dont la jaquette vient d'arriver
    finished = Signal(int)     # nombre de jaquettes non téléchargées

    def __init__(self, parent=None):
        super().__init__(parent)
        self.net = QNetworkAccessManager(self)
        self.queue: deque[tuple[Game, int]] = deque()
        self.index = load_index()
        self.failed = 0
        self.busy = False

    def fetch(self, games: list[Game]) -> None:
        for game in games:
            if not is_cached(game, self.index):
                self.queue.append((game, 1))
        if self.queue and not self.busy:
            self.busy = True
            self.failed = 0
            self._next()

    def _next(self) -> None:
        if not self.queue:
            self.busy = False
            self.finished.emit(self.failed)
            return
        game, tries = self.queue.popleft()
        req = QNetworkRequest(QUrl(game.cover))
        req.setRawHeader(b"User-Agent", USER_AGENT)
        req.setAttribute(QNetworkRequest.RedirectPolicyAttribute,
                         QNetworkRequest.NoLessSafeRedirectPolicy)
        req.setTransferTimeout(20000)
        reply = self.net.get(req)
        reply.finished.connect(lambda: self._done(reply, game, tries))

    def _done(self, reply: QNetworkReply, game: Game, tries: int) -> None:
        status = reply.attribute(QNetworkRequest.HttpStatusCodeAttribute)
        data = bytes(reply.readAll())
        reply.deleteLater()
        delay = PAUSE_MS
        img = QImage()
        if reply.error() == QNetworkReply.NoError and img.loadFromData(data):
            if img.height() > MAX_HEIGHT:
                img = img.scaledToHeight(MAX_HEIGHT, Qt.SmoothTransformation)
            if img.save(str(cached_path(game)), "PNG"):
                self.index[game.code] = game.cover
                _index_path().write_text(json.dumps(self.index, indent=2), encoding="utf-8")
                self.ready.emit(game.code)
            else:
                self.failed += 1
        elif tries < MAX_TRIES:
            self.queue.append((game, tries + 1))
            if status == 429:
                delay = RETRY_MS
        else:
            self.failed += 1
        QTimer.singleShot(delay, self._next)

