"""Liste de tous les GTA (hors GTA Online).

Chaque jeu a un code. Sa checklist est une appli à part, rangée dans un dossier
« <code>_Checklist » qui contient « <code>_Checklist.exe » (ou main.py pour
la version sources). Exemple : GTASA_Checklist/dist/GTASA_Checklist.exe.
Une nouvelle checklist rangée de cette façon apparaît dans le launcher sans
rien changer ici.

Les jaquettes ne sont pas fournies avec le launcher : elles sont téléchargées
au premier lancement et gardées en cache dans %APPDATA%\\GTA_Checklist\\covers.
Sources : Wikipédia, et Steam pour les Definitive Edition.

Un jeu qui a un dépôt GitHub (repo) peut aussi être téléchargé par le launcher
depuis la dernière release du dépôt (voir updates.py).
"""

from dataclasses import dataclass
from urllib.parse import quote


def wiki(file: str, lang: str = "en") -> str:
    return f"https://{lang}.wikipedia.org/wiki/Special:FilePath/{quote(file.replace(' ', '_'))}"


def steam(app_id: int) -> str:
    return f"https://shared.steamstatic.com/store_item_assets/steam/apps/{app_id}/library_600x900.jpg"


@dataclass(frozen=True)
class Game:
    code: str          # préfixe des dossiers de checklist (GTASA → GTASA_Checklist)
    title: str
    year: int
    era: str
    color: str         # couleur d'accent de la carte
    cover: str         # adresse de la jaquette
    repo: str = ""     # dépôt GitHub dont les releases publient « <code>_Checklist.exe »

    @property
    def folder(self) -> str:
        return f"{self.code}_Checklist"


ERAS = [
    ("2d", "Époque 2D"),
    ("3d", "Époque 3D"),
    ("hd", "Époque HD"),
    ("de", "Definitive Edition"),
]

GAMES = [
    # -- Époque 2D -----------------------------------------------------
    Game("GTA1", "Grand Theft Auto", 1997, "2d", "#c0392b", wiki("GTA - Box Front.jpg"),
         repo="Lakio/GTA1-Checklist"),
    Game("GTA1969", "GTA: London 1969", 1999, "2d", "#8e44ad",
         wiki("Grand Theft Auto London 1969.jpg"), repo="Lakio/GTA1969-Checklist"),
    # extension gratuite sans boîte : bannière titre
    Game("GTA1961", "GTA: London 1961", 1999, "2d", "#7d3c98",
         wiki("Обложка GTA London 1961.png", "ru"), repo="Lakio/GTA1961-Checklist"),
    Game("GTA2", "Grand Theft Auto 2", 1999, "2d", "#d35400", wiki("GTA2 Box art.jpg"),
         repo="Lakio/GTA2-Checklist"),
    # -- Époque 3D -----------------------------------------------------
    Game("GTA3", "Grand Theft Auto III", 2001, "3d", "#7f8c8d", wiki("GTA3boxcover.jpg"),
         repo="Lakio/GTA3-Checklist"),
    Game("GTAVC", "GTA: Vice City", 2002, "3d", "#e84393", wiki("Vice-city-cover.jpg"),
         repo="Lakio/GTAVC-Checklist"),
    Game("GTASA", "GTA: San Andreas", 2004, "3d", "#27ae60", wiki("GTASABOX.jpg"),
         repo="Lakio/GTASA-Checklist"),
    Game("GTAA", "GTA Advance", 2004, "3d", "#16a085", wiki("GTA Advance-cover.jpg", "pt"),
         repo="Lakio/GTAA-Checklist"),
    Game("GTALCS", "GTA: Liberty City Stories", 2005, "3d", "#2980b9",
         wiki("Grand Theft Auto Liberty City Stories box.jpg"), repo="Lakio/GTALCS-Checklist"),
    Game("GTAVCS", "GTA: Vice City Stories", 2006, "3d", "#f39c12",
         wiki("GTA Vice City Stories PSP boxart.jpg")),
    # -- Époque HD -----------------------------------------------------
    Game("GTAIV", "Grand Theft Auto IV", 2008, "hd", "#95a5a6",
         wiki("Grand Theft Auto IV cover.jpg")),
    Game("GTATLAD", "GTA IV: The Lost and Damned", 2009, "hd", "#6d4c41",
         wiki("Grand Theft Auto IV coverart.jpg")),
    Game("GTATBOGT", "GTA IV: The Ballad of Gay Tony", 2009, "hd", "#e91e63",
         wiki("The Ballad of Gay Tony cover.jpg")),
    Game("GTACTW", "GTA: Chinatown Wars", 2009, "hd", "#e74c3c", wiki("ChinatownWars.jpg")),
    Game("GTAV", "Grand Theft Auto V", 2013, "hd", "#2ecc71", wiki("Grand Theft Auto V.png")),
    Game("GTAVI", "Grand Theft Auto VI", 2026, "hd", "#ff6f91", wiki("Grand Theft Auto VI.png")),
    # -- Definitive Edition -------------------------------------------
    Game("GTA3DE", "GTA III – Definitive Edition", 2021, "de", "#607d8b", steam(1546970)),
    Game("GTAVCDE", "GTA Vice City – Definitive Edition", 2021, "de", "#ec407a", steam(1546990)),
    Game("GTASADE", "GTA San Andreas – Definitive Edition", 2021, "de", "#43a047",
         steam(1547000)),
]
