"""Recherche et lancement des checklists de chaque jeu."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from .games import Game

CREATE_FLAGS = 0
if sys.platform == "win32":
    CREATE_FLAGS = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP


# -- Réglages ----------------------------------------------------------

def app_dir() -> Path:
    base = Path(os.environ.get("APPDATA") or Path.home())
    path = base / "GTA_Checklist"
    path.mkdir(parents=True, exist_ok=True)
    return path


def load_settings() -> dict:
    try:
        return json.loads((app_dir() / "launcher.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_settings(settings: dict) -> None:
    (app_dir() / "launcher.json").write_text(
        json.dumps(settings, indent=2, ensure_ascii=False), encoding="utf-8")


# -- Recherche ---------------------------------------------------------

def launcher_dir() -> Path:
    """Dossier du launcher : celui de l'exe, ou la racine du projet pour les sources."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def search_roots() -> list[Path]:
    """Dossiers où chercher les checklists, du plus proche au plus éloigné."""
    here = launcher_dir()
    roots = [here, here / "Checklist", here / "checklists"]
    # launcher lancé depuis dist\ : on remonte jusqu'au dossier qui contient les projets
    for parent in list(here.parents)[:3]:
        roots += [parent, parent / "Checklist", parent / "checklists"]
    roots.append(app_dir() / "checklists")      # téléchargées, si le dossier du launcher est protégé
    seen, out = set(), []
    for r in roots:
        key = str(r).lower()
        if key not in seen:
            seen.add(key)
            out.append(r)
    return out


def candidates(game: Game) -> list[Path]:
    exe = f"{game.folder}.exe"
    out = []
    for root in search_roots():
        out += [root / exe,
                root / game.folder / exe,
                root / game.folder / "dist" / exe,
                root / game.folder / "main.py"]
    return out


def find_target(game: Game, settings: dict) -> Path | None:
    """Exécutable (ou main.py) de la checklist du jeu, ou None."""
    chosen = settings.get("paths", {}).get(game.code)
    if chosen and Path(chosen).is_file():
        return Path(chosen)
    for path in candidates(game):
        if path.is_file():
            return path
    return None


# -- Lancement ---------------------------------------------------------

def python_for(script: Path) -> list[str]:
    """Interpréteur pour lancer un main.py : son .venv d'abord, sinon celui du système."""
    venv = script.parent / ".venv" / "Scripts"
    for name in ("pythonw.exe", "python.exe"):
        if (venv / name).is_file():
            return [str(venv / name)]
    for name in ("pyw", "pythonw", "py", "python"):
        found = shutil.which(name)
        if found:
            return [found]
    raise FileNotFoundError("Python est introuvable pour lancer la version sources.")


def launch(target: Path) -> None:
    suffix = target.suffix.lower()
    if suffix == ".py":
        cmd = python_for(target) + [str(target)]
    elif suffix in (".bat", ".cmd"):
        cmd = ["cmd", "/c", str(target)]
    else:
        cmd = [str(target)]
    subprocess.Popen(cmd, cwd=str(target.parent), creationflags=CREATE_FLAGS,
                     close_fds=True)
