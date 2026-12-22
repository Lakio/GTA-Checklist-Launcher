"""Liste de tous les GTA (hors GTA Online).

Chaque jeu a un code. Sa checklist est une appli à part, rangée dans un dossier
« <code>_Checklist » qui contient « <code>_Checklist.exe » (ou main.py pour
la version sources). Exemple : GTASA_Checklist/dist/GTASA_Checklist.exe.
Une nouvelle checklist rangée de cette façon apparaît dans le launcher sans
rien changer ici.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Game:
    code: str          # préfixe des dossiers de checklist (GTASA → GTASA_Checklist)
    title: str
    year: int
    platforms: str
    era: str
    color: str         # couleur d'accent de la carte
    summary: str       # contenu du 100 % ou de la progression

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
    Game("GTA1", "Grand Theft Auto", 1997, "PC, PlayStation, Game Boy Color", "2d", "#c0392b",
         "Six chapitres sur Liberty City, San Andreas et Vice City. Il faut atteindre le score "
         "visé dans chaque chapitre."),
    Game("GTA1969", "GTA: London 1969", 1999, "PC, PlayStation", "2d", "#8e44ad",
         "Extension de GTA : deux chapitres à Londres, avec missions et score."),
    Game("GTA1961", "GTA: London 1961", 1999, "PC", "2d", "#7d3c98",
         "Extension gratuite de London 1969 sur PC, qui se passe en 1961."),
    Game("GTA2", "Grand Theft Auto 2", 1999, "PC, PlayStation, Dreamcast, Game Boy Color", "2d",
         "#d35400",
         "Trois secteurs d'Anywhere City, trois gangs par secteur. Missions, respect des gangs, "
         "kill frenzies et jetons."),
    # -- Époque 3D -----------------------------------------------------
    Game("GTA3", "Grand Theft Auto III", 2001, "PC, PS2, Xbox, mobile", "3d", "#7f8c8d",
         "Missions, 100 paquets cachés, rampages, sauts uniques, missions de véhicules "
         "et import/export."),
    Game("GTAVC", "GTA: Vice City", 2002, "PC, PS2, Xbox, mobile", "3d", "#e84393",
         "Missions, propriétés, 100 paquets cachés, sauts uniques, rampages, courses "
         "et missions de véhicules."),
    Game("GTASA", "GTA: San Andreas", 2004, "PC, PS2, Xbox, mobile", "3d", "#27ae60",
         "Missions, tags, photos, fers à cheval, huîtres, écoles, export/import, planques. "
         "Lecture du jeu en direct et carte."),
    Game("GTAA", "GTA Advance", 2004, "Game Boy Advance", "3d", "#16a085",
         "Missions à Liberty City, paquets cachés, rampages et missions annexes."),
    Game("GTALCS", "GTA: Liberty City Stories", 2005, "PSP, PS2, mobile", "3d", "#2980b9",
         "Missions, 100 paquets cachés, sauts uniques, rampages, missions de véhicules et "
         "missions annexes de Toni."),
    Game("GTAVCS", "GTA: Vice City Stories", 2006, "PSP, PS2", "3d", "#f39c12",
         "Missions, empire (business), 99 ballons, sauts uniques, rampages et missions "
         "annexes."),
    # -- Époque HD -----------------------------------------------------
    Game("GTAIV", "Grand Theft Auto IV", 2008, "PC, PS3, Xbox 360", "hd", "#95a5a6",
         "Missions, 200 pigeons, 50 sauts uniques, missions d'amis, missions de flics, "
         "véhicules volés et meurtres."),
    Game("GTATLAD", "GTA IV: The Lost and Damned", 2009, "PC, PS3, Xbox 360", "hd", "#6d4c41",
         "Missions de Johnny, 50 mouettes, courses de motos, guerres de gangs et missions "
         "annexes."),
    Game("GTATBOGT", "GTA IV: The Ballad of Gay Tony", 2009, "PC, PS3, Xbox 360", "hd",
         "#e91e63",
         "Missions de Luis, 50 mouettes, sauts BASE, boîtes de nuit, combats en cage et "
         "trafic de drogue."),
    Game("GTACTW", "GTA: Chinatown Wars", 2009, "DS, PSP, mobile", "hd", "#e74c3c",
         "Missions, caméras de surveillance, sauts uniques, rampages, trafic de drogue et "
         "médailles."),
    Game("GTAV", "Grand Theft Auto V", 2013, "PC, PS3, PS4, PS5, Xbox", "hd", "#2ecc71",
         "Missions, Hasards et Délires, lettres, pièces de vaisseau, sauts uniques, "
         "activités et hobbies."),
    Game("GTAVI", "Grand Theft Auto VI", 2026, "PS5, Xbox Series", "hd", "#ff6f91",
         "Leonida et Vice City. Pas encore sur PC."),
    # -- Definitive Edition -------------------------------------------
    Game("GTA3DE", "GTA III – Definitive Edition", 2021, "PC, PS4, PS5, Xbox, Switch, mobile",
         "de", "#607d8b",
         "Remaster de GTA III : même 100 %."),
    Game("GTAVCDE", "GTA Vice City – Definitive Edition", 2021,
         "PC, PS4, PS5, Xbox, Switch, mobile", "de", "#ec407a",
         "Remaster de Vice City : même 100 %."),
    Game("GTASADE", "GTA San Andreas – Definitive Edition", 2021,
         "PC, PS4, PS5, Xbox, Switch, mobile", "de", "#43a047",
         "Remaster de San Andreas : même 100 %. La checklist GTASA ne lit pas cette version."),
]
