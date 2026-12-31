import os
"""Paramètres métier et configuration de sécurité de BoutiqueGest."""

from pathlib import Path

# Paramètres métier du groupe
DEVISE = "FCFA"

# Seuil de Baye : anticiper les besoins de réapprovisionnement.
# Contribution de Babacar : alerter tôt pour éviter la rupture de stock.
# Valeur retenue : 10, conformément aux tests automatisés.
SEUIL_STOCK_BAS = 10

# Répertoire principal du projet
BASE_DIR = Path(__file__).resolve().parents[2]

# Base de données SQLite
DATABASE_DIR = BASE_DIR / "data"
DATABASE_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = Path(
    os.environ.get(
        "BOUTIQUE_DATABASE_PATH",
        str(DATABASE_DIR / "boutique.db"),
    )
)
# Configuration de l'application
APP_NAME = "Boutique Gestion"
APP_VERSION = "1.0.0"

# Sécurité des mots de passe
PASSWORD_ITERATIONS = 600_000
PASSWORD_SALT_SIZE = 16
PASSWORD_HASH_NAME = "sha256"
