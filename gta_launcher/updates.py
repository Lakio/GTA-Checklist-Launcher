"""Téléchargement des checklists depuis les releases GitHub.

Chaque jeu qui a un dépôt (games.py) publie son exécutable « <code>_Checklist.exe »
dans ses releases. Le launcher demande la dernière release à l'API GitHub, puis
télécharge l'exe dans un dossier « checklists » à côté de lui (ou dans
%APPDATA%\\GTA_Checklist\\checklists si ce dossier n'est pas modifiable).

Les checklists installées ainsi sont notées dans les réglages (version et chemin) :
le launcher peut alors signaler une nouvelle version.

Comme pour les jaquettes, tout passe par QtNetwork (certificats de Windows).
"""

import json
import os
from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import QObject, QUrl, Signal
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest

from . import __version__
from .games import Game
from .locator import app_dir, launcher_dir

USER_AGENT = f"GTA-Checklist-Launcher/{__version__}".encode()
API = "https://api.github.com/repos/{repo}/releases/latest"


@dataclass
class Release:
    tag: str
    url: str          # adresse de téléchargement de l'exe
    size: int
    page: str         # page de la release sur GitHub


def downloads_dir() -> Path:
    """Dossier « checklists » à côté du launcher s'il est modifiable, sinon dans APPDATA."""
    for base in (launcher_dir() / "checklists", app_dir() / "checklists"):
        try:
            base.mkdir(parents=True, exist_ok=True)
            probe = base / ".write_test"
            probe.write_bytes(b"")
            probe.unlink()
            return base
        except OSError:
            continue
    return app_dir()


def version_key(tag: str) -> tuple:
    """« v1.0.10 » → (1, 0, 10), pour comparer deux versions."""
    parts = []
    for p in tag.lstrip("vV").split("."):
        digits = "".join(ch for ch in p if ch.isdigit())
        parts.append(int(digits) if digits else 0)
    return tuple(parts)


def _request(url: str, accept: bytes | None = None) -> QNetworkRequest:
    req = QNetworkRequest(QUrl(url))
    req.setRawHeader(b"User-Agent", USER_AGENT)
    if accept:
        req.setRawHeader(b"Accept", accept)
    req.setAttribute(QNetworkRequest.RedirectPolicyAttribute,
                     QNetworkRequest.NoLessSafeRedirectPolicy)
    return req


class ChecklistUpdater(QObject):
    """Interroge GitHub et télécharge les checklists, une à la fois."""

    release_found = Signal(str, object)        # code, Release (ou None si rien)
    progress = Signal(str, int, int)           # code, octets reçus, total
    installed = Signal(str, str, str)          # code, version, chemin de l'exe
    failed = Signal(str, str)                  # code, message

    def __init__(self, parent=None):
        super().__init__(parent)
        self.net = QNetworkAccessManager(self)
        self.releases: dict[str, Release] = {}
        self.downloading: str | None = None

    # -- Dernière release -----------------------------------------------
    def check(self, games: list[Game]) -> None:
        for game in games:
            if game.repo:
                req = _request(API.format(repo=game.repo), b"application/vnd.github+json")
                req.setTransferTimeout(15000)
                reply = self.net.get(req)
                reply.finished.connect(lambda r=reply, g=game: self._checked(r, g))

    def _checked(self, reply: QNetworkReply, game: Game) -> None:
        data = bytes(reply.readAll())
        ok = reply.error() == QNetworkReply.NoError
        reply.deleteLater()
        release = None
        if ok:
            try:
                info = json.loads(data)
                wanted = f"{game.folder}.exe".lower()
                asset = next(a for a in info.get("assets", [])
                             if a.get("name", "").lower() == wanted)
                release = Release(info["tag_name"], asset["browser_download_url"],
                                  int(asset.get("size", 0)), info.get("html_url", ""))
            except (ValueError, KeyError, StopIteration, TypeError):
                release = None
        if release:
            self.releases[game.code] = release
        self.release_found.emit(game.code, release)

    # -- Téléchargement -------------------------------------------------
    def download(self, game: Game) -> bool:
        """Lance le téléchargement ; False si un autre est déjà en cours."""
        release = self.releases.get(game.code)
        if release is None or self.downloading:
            return False
        self.downloading = game.code
        dest = downloads_dir() / f"{game.folder}.exe"
        part = dest.with_suffix(".exe.part")
        try:
            handle = open(part, "wb")
        except OSError as exc:
            self.downloading = None
            self.failed.emit(game.code, f"Impossible d'écrire dans {part.parent} : {exc}")
            return True
        req = _request(release.url, b"application/octet-stream")
        reply = self.net.get(req)
        reply.readyRead.connect(lambda: handle.write(bytes(reply.readAll())))
        reply.downloadProgress.connect(
            lambda got, total: self.progress.emit(game.code, got, total or release.size))
        reply.finished.connect(lambda: self._downloaded(reply, game, release, handle, part, dest))
        return True

    def _downloaded(self, reply, game: Game, release: Release, handle, part: Path,
                    dest: Path) -> None:
        handle.write(bytes(reply.readAll()))
        handle.close()
        error = reply.error()
        message = reply.errorString()
        reply.deleteLater()
        self.downloading = None
        if error != QNetworkReply.NoError:
            part.unlink(missing_ok=True)
            self.failed.emit(game.code, f"Téléchargement interrompu : {message}")
            return
        if release.size and part.stat().st_size != release.size:
            part.unlink(missing_ok=True)
            self.failed.emit(game.code, "Fichier incomplet, réessaie plus tard.")
            return
        try:
            os.replace(part, dest)
        except OSError:
            part.unlink(missing_ok=True)
            self.failed.emit(game.code, "L'ancienne version est encore ouverte : ferme la "
                                        "checklist puis réessaie.")
            return
        self.installed.emit(game.code, release.tag, str(dest))
