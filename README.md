# GTA Checklist

Launcher qui liste tous les GTA (sauf GTA Online) pour lancer la checklist 100%.

**[⬇ Télécharger le launcher (GTA_Checklist.exe)](https://github.com/Lakio/GTA-Checklist-Launcher/releases/latest/download/GTA_Checklist.exe)**. C'est un fichier unique qui fonctionne sans Python. Toutes les versions sont sur la [page des releases](https://github.com/Lakio/GTA-Checklist-Launcher/releases).

## Checklists disponibles

Chaque checklist est un projet à part, avec son propre dépôt :

| Jeu | Dépôt | Téléchargement |
|---|---|---|
| GTA 1 | [Lakio/GTA1-Checklist](https://github.com/Lakio/GTA1-Checklist) | [GTA1_Checklist.exe](https://github.com/Lakio/GTA1-Checklist/releases/latest/download/GTA1_Checklist.exe) |
| GTA London 1969 | [Lakio/GTA1969-Checklist](https://github.com/Lakio/GTA1969-Checklist) | [GTA1969_Checklist.exe](https://github.com/Lakio/GTA1969-Checklist/releases/latest/download/GTA1969_Checklist.exe) |
| GTA London 1961 | [Lakio/GTA1961-Checklist](https://github.com/Lakio/GTA1961-Checklist) | [GTA1961_Checklist.exe](https://github.com/Lakio/GTA1961-Checklist/releases/latest/download/GTA1961_Checklist.exe) |
| GTA 2 | [Lakio/GTA2-Checklist](https://github.com/Lakio/GTA2-Checklist) | [GTA2_Checklist.exe](https://github.com/Lakio/GTA2-Checklist/releases/latest/download/GTA2_Checklist.exe) |
| GTA III | [Lakio/GTA3-Checklist](https://github.com/Lakio/GTA3-Checklist) | [GTA3_Checklist.exe](https://github.com/Lakio/GTA3-Checklist/releases/latest/download/GTA3_Checklist.exe) |
| GTA Vice City | [Lakio/GTAVC-Checklist](https://github.com/Lakio/GTAVC-Checklist) | [GTAVC_Checklist.exe](https://github.com/Lakio/GTAVC-Checklist/releases/latest/download/GTAVC_Checklist.exe) |
| GTA San Andreas | [Lakio/GTASA-Checklist](https://github.com/Lakio/GTASA-Checklist) | [GTASA_Checklist.exe](https://github.com/Lakio/GTASA-Checklist/releases/latest/download/GTASA_Checklist.exe) |
| GTA Advance | [Lakio/GTAA-Checklist](https://github.com/Lakio/GTAA-Checklist) | [GTAA_Checklist.exe](https://github.com/Lakio/GTAA-Checklist/releases/latest/download/GTAA_Checklist.exe) |
| GTA Liberty City Stories | [Lakio/GTALCS-Checklist](https://github.com/Lakio/GTALCS-Checklist) | [GTALCS_Checklist.exe](https://github.com/Lakio/GTALCS-Checklist/releases/latest/download/GTALCS_Checklist.exe) |

Le plus simple est de laisser le launcher les télécharger (voir ci-dessous). Pour travailler sur leur code, clone chaque dépôt dans le dossier `Checklist\` du launcher, sous le nom `<code>_Checklist` (voir [plus bas](#comment-le-launcher-trouve-les-checklists)).

## Téléchargement depuis GitHub

Au démarrage, le launcher demande à GitHub la dernière release de chaque checklist qui a un dépôt.

- Un jeu dont la checklist n'est pas installée affiche **« ⬇ Télécharger »**, avec un cadre en pointillés. Un clic télécharge l'exe de la release dans le dossier `checklists\` à côté du launcher, où il est trouvé ensuite sans réglage.
- Si ce dossier n'est pas modifiable (par exemple dans `Program Files`), la checklist va dans `%APPDATA%\GTA_Checklist\checklists`.
- Quand une nouvelle release sort pour une checklist installée par le launcher, la carte affiche **« mise à jour »**. Clic droit, puis **Mettre à jour**. Il faut que la checklist soit fermée pendant la mise à jour.
- Une checklist trouvée ailleurs, par exemple une version de développement dans `dist\`, n'est jamais signalée comme à mettre à jour.
- Clic droit, puis **Voir sur GitHub**, pour ouvrir la page des releases.

Pour qu'une checklist soit téléchargeable, son jeu doit avoir un dépôt (`repo`) dans [gta_launcher/games.py](gta_launcher/games.py), et sa release doit contenir un fichier `<code>_Checklist.exe`.

## Lancer

### Version .exe (recommandée)

[Télécharge `GTA_Checklist.exe`](https://github.com/Lakio/GTA-Checklist-Launcher/releases/latest/download/GTA_Checklist.exe) depuis la dernière release. C'est un fichier unique qui fonctionne sans Python. Pour le reconstruire depuis les sources dans `dist\GTA_Checklist.exe`, double-clique sur **`build_exe.bat`**.

### Depuis les sources

Double-clique sur **`Lancer.bat`**. Au premier lancement, l'environnement Python est créé et les dépendances sont installées. Python 3.10 ou plus récent est requis.

## Les jeux

19 jeux, regroupés par époque :

| Époque | Jeux |
|---|---|
| 2D | GTA, London 1969, London 1961, GTA 2 |
| 3D | GTA III, Vice City, San Andreas, Advance, Liberty City Stories, Vice City Stories |
| HD | GTA IV, The Lost and Damned, The Ballad of Gay Tony, Chinatown Wars, GTA V, GTA VI |
| Definitive Edition | GTA III, Vice City, San Andreas |

- Chaque jeu est affiché avec sa jaquette. Un clic dessus lance la checklist du jeu.
- Un jeu sans checklist a sa jaquette en gris et affiche « Checklist à venir ».
- Le badge « Dernière partie » marque le dernier jeu lancé.
- Clic droit sur une carte pour :
  - choisir l'exécutable à la main ;
  - revenir à la détection automatique ;
  - ouvrir le dossier de la checklist ;
  - choisir une autre jaquette (n'importe quelle image) ou revenir à celle par défaut.

## Jaquettes

Les jaquettes ne sont pas incluses dans le dépôt. Le launcher les télécharge au premier lancement, puis les garde en cache. Il faut donc une connexion Internet la première fois.

- **Wikipédia** : jeux d'origine, avec l'image de l'article du jeu. GTA Advance vient du Wikipédia portugais, London 1961 du Wikipédia russe. London 1961 était une extension gratuite sans boîte, c'est donc sa bannière titre.
- **Steam** : les trois Definitive Edition.

Quand l'adresse d'une jaquette change dans le code, le launcher la télécharge à nouveau.

Si une jaquette ne se télécharge pas, le launcher affiche le titre du jeu à la place et réessaie au lancement suivant.

## Comment le launcher trouve les checklists

Chaque jeu a un code : `GTASA`, `GTAIV`, `GTAVC`… Sa checklist doit s'appeler `<code>_Checklist`. Le launcher cherche, dans cet ordre :

1. le chemin choisi à la main (clic droit) ;
2. `<code>_Checklist.exe` à côté du launcher ou dans un dossier `Checklist\` ou `checklists\` ;
3. le dossier du projet `<code>_Checklist\`, à côté du launcher, dans son dossier `Checklist\`, ou jusqu'à trois dossiers au-dessus (et leur dossier `Checklist\`). Il y prend `<code>_Checklist.exe`, puis `dist\<code>_Checklist.exe`, puis `main.py`.

Si seul `main.py` est trouvé, la checklist est lancée avec le Python de son dossier `.venv`.

Avec l'arborescence actuelle, les checklists sont trouvées sans réglage :

```
GTA_Checklist_Launcher\        ← ce launcher
└── Checklist\
    ├── GTA1_Checklist\        → dist\GTA1_Checklist.exe
    ├── GTA1969_Checklist\     → dist\GTA1969_Checklist.exe
    ├── GTA1961_Checklist\     → dist\GTA1961_Checklist.exe
    ├── GTA2_Checklist\        → dist\GTA2_Checklist.exe
    ├── GTA3_Checklist\        → dist\GTA3_Checklist.exe
    ├── GTAVC_Checklist\       → dist\GTAVC_Checklist.exe
    ├── GTASA_Checklist\       → dist\GTASA_Checklist.exe
    ├── GTAA_Checklist\        → dist\GTAA_Checklist.exe
    └── GTALCS_Checklist\      → dist\GTALCS_Checklist.exe
```

Le dossier `Checklist\` est ignoré par git : chaque checklist y garde son propre dépôt.

Pour ajouter un jeu, crée son projet `<code>_Checklist` dans `Checklist\`. Il apparaît dans le launcher sans modifier le code. Les codes de chaque jeu sont dans [gta_launcher/games.py](gta_launcher/games.py).

## Fichiers

Les données du launcher sont dans `%APPDATA%\GTA_Checklist` :

| Fichier | Contenu |
|---|---|
| `launcher.json` | réglages : chemins et jaquettes choisis à la main, filtres, dernier jeu lancé, version des checklists téléchargées |
| `covers\` | jaquettes téléchargées |
