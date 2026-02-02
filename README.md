# StegoLSB GUI

Interface graphique pour le script de stéganographie `stegolsb.py`.

## Prérequis

- Python 3.x installé.
- `pip` (gestionnaire de paquets Python).

## Installation

1. Ouvrez un terminal dans ce dossier.
2. Installez les dépendances nécessaires :

```bash
pip install tinyscript Pillow
```

*Note : `tkinter` est généralement inclus avec Python sur Windows. S'il est manquant, vous devrez peut-être réinstaller Python en cochant l'option "tcl/tk and IDLE".*

## Utilisation

Pour lancer l'interface graphique :

```bash
python stegolsb_gui.py
```

### Fonctionnalités

- **Extract** : Pour extraire des données cachées si vous connaissez les paramètres (bits, canaux, etc.).
- **Bruteforce** : Pour tenter de deviner les paramètres et extraire des données lisibles automatiquement.
