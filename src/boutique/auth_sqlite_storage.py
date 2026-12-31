import sqlite3
import hashlib
import secrets
import hmac
import re

from datetime import datetime, timezone

from .config import (
    DATABASE_PATH,
    PASSWORD_ITERATIONS,
    PASSWORD_SALT_SIZE,
    PASSWORD_HASH_NAME,
)


def get_connection():
    """Ouvre une connexion ├á la base de donn├®es."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_database():
    """Cr├®e la table des utilisateurs si elle n'existe pas."""
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS utilisateurs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom_complet TEXT NOT NULL,
                username TEXT NOT NULL UNIQUE,
                password_salt TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'vendeur'
                    CHECK(role IN ('admin', 'vendeur')),
                date_creation TEXT NOT NULL
            )
        """)


def hash_password(password):
    """Transforme un mot de passe en empreinte s├®curis├®e."""
    salt = secrets.token_bytes(PASSWORD_SALT_SIZE)

    password_hash = hashlib.pbkdf2_hmac(
        PASSWORD_HASH_NAME,
        password.encode("utf-8"),
        salt,
        PASSWORD_ITERATIONS,
    )

    return salt.hex(), password_hash.hex()


def verify_password(password, salt, stored_hash):
    """V├®rifie un mot de passe sans le stocker en clair."""
    calculated_hash = hashlib.pbkdf2_hmac(
        PASSWORD_HASH_NAME,
        password.encode("utf-8"),
        bytes.fromhex(salt),
        PASSWORD_ITERATIONS,
    )

    return hmac.compare_digest(
        calculated_hash.hex(),
        stored_hash,
    )


def _password_error(password):
    if (
        len(password) < 8
        or re.search(r"[a-z]", password) is None
        or re.search(r"[A-Z]", password) is None
        or re.search(r"\d", password) is None
    ):
        return (
            "Le mot de passe doit contenir au moins 8 caract├¿res, "
            "une minuscule, une majuscule et un chiffre."
        )
    return None


def create_user(nom_complet, username, password, role="vendeur", actor_id=None):
    """Cr├®e un compte, r├®serv├® ├á un administrateur apr├¿s l'initialisation."""
    nom_complet = nom_complet.strip()
    username = username.strip().lower()

    if not nom_complet or not username or not password:
        return False, "Tous les champs sont obligatoires."

    password_error = _password_error(password)
    if password_error:
        return False, password_error

    if role not in ("admin", "vendeur"):
        return False, "R├┤le invalide."

    salt, password_hash = hash_password(password)

    try:
        with get_connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            if actor_id is None:
                duplicate = connection.execute(
                    "SELECT 1 FROM utilisateurs WHERE username = ?",
                    (username,),
                ).fetchone()
                if duplicate is not None:
                    return False, "Ce nom d'utilisateur existe d├®j├á."
                user_count = connection.execute(
                    "SELECT count(*) FROM utilisateurs"
                ).fetchone()[0]
                if user_count:
                    return False, "Acc├¿s r├®serv├® ├á l'administrateur."
            else:
                actor = connection.execute(
                    "SELECT role FROM utilisateurs WHERE id = ?", (actor_id,)
                ).fetchone()
                if actor is None or actor["role"] != "admin":
                    return False, "Acc├¿s r├®serv├® ├á l'administrateur."

            connection.execute("""
                INSERT INTO utilisateurs (
                    nom_complet,
                    username,
                    password_salt,
                    password_hash,
                    role,
                    date_creation
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                nom_complet,
                username,
                salt,
                password_hash,
                role,
                datetime.now(timezone.utc).isoformat(),
            ))

        return True, "Compte cr├®├® avec succ├¿s."

    except sqlite3.IntegrityError:
        return False, "Ce nom d'utilisateur existe d├®j├á."


def authenticate_user(username, password):
    """Authentifie un utilisateur."""
    username = username.strip().lower()

    with get_connection() as connection:
        user = connection.execute("""
            SELECT * FROM utilisateurs
            WHERE username = ?
        """, (username,)).fetchone()

    if user is None:
        return None

    if verify_password(
        password,
        user["password_salt"],
        user["password_hash"],
    ):
        return {
            "id": user["id"],
            "nom_complet": user["nom_complet"],
            "username": user["username"],
            "role": user["role"],
        }

    return None


def admin_exists():
    """Indique si au moins un administrateur existe."""
    with get_connection() as connection:
        row = connection.execute(
            "SELECT 1 FROM utilisateurs WHERE role = 'admin' LIMIT 1"
        ).fetchone()

    return row is not None


def is_admin(user_id):
    """V├®rifie dans la base que l'utilisateur est administrateur."""
    with get_connection() as connection:
        row = connection.execute(
            "SELECT role FROM utilisateurs WHERE id = ?", (user_id,)
        ).fetchone()

    return row is not None and row["role"] == "admin"


def list_users():
    """Liste les comptes sans exposer les donn├®es de mot de passe."""
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT id, nom_complet, username, role
            FROM utilisateurs
            ORDER BY username
        """).fetchall()

    return [dict(row) for row in rows]


def list_users_for_admin(actor_id):
    """Liste les comptes uniquement pour un administrateur authentifi├®."""
    with get_connection() as connection:
        actor = connection.execute(
            "SELECT role FROM utilisateurs WHERE id = ?", (actor_id,)
        ).fetchone()
        if actor is None or actor["role"] != "admin":
            raise PermissionError("Acc├¿s r├®serv├® ├á l'administrateur.")

        rows = connection.execute("""
            SELECT id, nom_complet, username, role, date_creation
            FROM utilisateurs
            ORDER BY username
        """).fetchall()
    return [dict(row) for row in rows]


def get_user_by_id(user_id):
    """Retourne les informations non sensibles d'un compte."""
    with get_connection() as connection:
        row = connection.execute("""
            SELECT id, nom_complet, username, role
            FROM utilisateurs
            WHERE id = ?
        """, (user_id,)).fetchone()

    return dict(row) if row is not None else None


def get_user_by_id_for_admin(actor_id, target_id):
    """Charge les informations d'un compte pour un administrateur."""
    with get_connection() as connection:
        actor = connection.execute(
            "SELECT role FROM utilisateurs WHERE id = ?", (actor_id,)
        ).fetchone()
        if actor is None or actor["role"] != "admin":
            raise PermissionError("Acc├¿s r├®serv├® ├á l'administrateur.")

        row = connection.execute("""
            SELECT id, nom_complet, username, role, date_creation
            FROM utilisateurs
            WHERE id = ?
        """, (target_id,)).fetchone()
    return dict(row) if row is not None else None


def update_user(
    actor_id,
    target_id,
    nom_complet,
    username,
    role,
    password=None,
):
    """Modifie un compte apr├¿s avoir rev├®rifi├® les droits administrateur."""
    nom_complet = nom_complet.strip()
    username = username.strip().lower()

    if not nom_complet or not username:
        return False, "Le nom complet et l'identifiant sont obligatoires."

    if role not in ("admin", "vendeur"):
        return False, "R├┤le invalide."

    if password:
        password_error = _password_error(password)
        if password_error:
            return False, password_error

    try:
        with get_connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            actor = connection.execute(
                "SELECT role FROM utilisateurs WHERE id = ?", (actor_id,)
            ).fetchone()

            if actor is None or actor["role"] != "admin":
                return False, "Acc├¿s r├®serv├® ├á l'administrateur."

            target = connection.execute(
                "SELECT id, role FROM utilisateurs WHERE id = ?",
                (target_id,),
            ).fetchone()

            if target is None:
                return False, "Ce compte n'existe plus."

            if target["role"] == "admin" and role != "admin":
                admin_count = connection.execute(
                    "SELECT count(*) FROM utilisateurs WHERE role = 'admin'"
                ).fetchone()[0]
                if admin_count <= 1:
                    return False, "Le dernier compte administrateur ne peut pas ├¬tre r├®trograd├®."

            if password:
                salt, password_hash = hash_password(password)
                connection.execute("""
                    UPDATE utilisateurs
                    SET nom_complet = ?, username = ?, role = ?,
                        password_salt = ?, password_hash = ?
                    WHERE id = ?
                """, (
                    nom_complet,
                    username,
                    role,
                    salt,
                    password_hash,
                    target["id"],
                ))
            else:
                connection.execute("""
                    UPDATE utilisateurs
                    SET nom_complet = ?, username = ?, role = ?
                    WHERE id = ?
                """, (
                    nom_complet,
                    username,
                    role,
                    target["id"],
                ))
    except sqlite3.IntegrityError:
        return False, "Ce nom d'utilisateur existe d├®j├á."

    return True, "Compte modifi├® avec succ├¿s."


def reset_user_password(actor_id, target_id, password):
    """R├®initialise le mot de passe d'un compte sur demande d'un administrateur."""
    if not password:
        return False, "Le mot de passe est obligatoire."

    password_error = _password_error(password)
    if password_error:
        return False, password_error

    try:
        with get_connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            actor = connection.execute(
                "SELECT role FROM utilisateurs WHERE id = ?", (actor_id,)
            ).fetchone()
            if actor is None or actor["role"] != "admin":
                return False, "Acc├¿s r├®serv├® ├á l'administrateur."

            target = connection.execute(
                "SELECT id FROM utilisateurs WHERE id = ?", (target_id,)
            ).fetchone()
            if target is None:
                return False, "Ce compte n'existe plus."

            salt, password_hash = hash_password(password)
            connection.execute("""
                UPDATE utilisateurs
                SET password_salt = ?, password_hash = ?
                WHERE id = ?
            """, (salt, password_hash, target["id"]))
    except sqlite3.IntegrityError:
        return False, "Impossible de r├®initialiser le mot de passe."

    return True, "Mot de passe r├®initialis├® avec succ├¿s."
