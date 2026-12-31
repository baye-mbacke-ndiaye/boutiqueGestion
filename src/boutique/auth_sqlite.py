
"""Adaptateur SQLite pour l'authentification de BoutiqueGest."""

from . import auth_sqlite_storage as stockage
from .modeles import ErreurMetier

# Compatibilité avec les rôles utilisés dans l'interface Streamlit.
ROLE_VERS_STOCKAGE = {
    "gerant": "admin",
    "vendeur": "vendeur",
}

ROLE_VERS_INTERFACE = {
    "admin": "gerant",
    "vendeur": "vendeur",
}

class ErreurConnexion(ErreurMetier):
    """Erreur générique lors d'une tentative de connexion."""


class Utilisateurs:
    """Interface compatible avec l'ancienne classe Utilisateurs."""

    def __init__(self):
        stockage.init_database()
        self.dernier_utilisateur = None

    def creer(
        self,
        login: str,
        mot_de_passe: str,
        role: str,
        nom_complet: str | None = None,
        actor_id: int | None = None,
    ) -> None:
        """Crée un compte durable dans SQLite."""
        if role not in ROLE_VERS_STOCKAGE:
            raise ValueError(f"Rôle inconnu : {role}")

        nom = (nom_complet or login).strip()
        username = login.strip().lower()

        role_stockage = ROLE_VERS_STOCKAGE[role]

        succes, message = stockage.create_user(
            nom_complet=nom,
            username=username,
            password=mot_de_passe,
            role=role_stockage,
            actor_id=actor_id,
        )

        if not succes:
            raise ValueError(message)

    def connecter(self, login: str, mot_de_passe: str) -> str:
        """Vérifie les identifiants et retourne le rôle de l'utilisateur."""
        utilisateur = stockage.authenticate_user(login, mot_de_passe)

        if utilisateur is None:
            raise ErreurConnexion(
                "Identifiant ou mot de passe incorrect"
            )

        self.dernier_utilisateur = utilisateur
        return ROLE_VERS_INTERFACE[utilisateur["role"]]
