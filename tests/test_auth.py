import pytest

from boutique.auth_sqlite import ErreurConnexion, Utilisateurs
from boutique import auth_sqlite_storage as stockage


@pytest.fixture
def comptes(tmp_path, monkeypatch):
    """Crée une base SQLite isolée pour chaque test."""
    monkeypatch.setattr(
        stockage,
        "DATABASE_PATH",
        tmp_path / "test_auth.db",
    )

    u = Utilisateurs()

    u.creer(
        "moussa",
        "Gerant#2026",
        "gerant",
        nom_complet="Moussa Test",
    )

    admin = u.dernier_utilisateur
    # Le compte est récupéré après authentification.
    admin = stockage.authenticate_user("moussa", "Gerant#2026")

    u.creer(
        "awa",
        "Secret#2026",
        "vendeur",
        nom_complet="Awa Test",
        actor_id=admin["id"],
    )

    return u


def test_ct01_connexion_valide(comptes):
    """CT1 : identifiants corrects et bons rôles."""
    assert comptes.connecter("awa", "Secret#2026") == "vendeur"
    assert comptes.connecter("moussa", "Gerant#2026") == "gerant"


def test_ct02_mot_de_passe_errone_refuse(comptes):
    """CT2 : un mauvais mot de passe est refusé."""
    with pytest.raises(ErreurConnexion, match="incorrect"):
        comptes.connecter("awa", "mauvais")


def test_login_inconnu_meme_message(comptes):
    """Un login inconnu ne révèle pas l'existence du compte."""
    with pytest.raises(
        ErreurConnexion,
        match="Identifiant ou mot de passe incorrect",
    ):
        comptes.connecter("inconnu", "Secret#2026")


def test_mot_de_passe_jamais_stocke_en_clair(comptes):
    """Les mots de passe ne sont jamais stockés en clair."""
    with stockage.get_connection() as connection:
        utilisateur = connection.execute(
            "SELECT password_salt, password_hash FROM utilisateurs "
            "WHERE username = ?",
            ("awa",),
        ).fetchone()

    assert utilisateur is not None
    assert "Secret#2026" not in utilisateur["password_hash"]
    assert utilisateur["password_salt"]
    assert utilisateur["password_hash"]