"""US3 – Entrées en stock."""

from datetime import datetime

from boutique.modeles import ErreurMetier, Mouvement


class ErreurStock(ErreurMetier):
    pass


def entree_stock(catalogue, code, quantite, utilisateur, historique, maintenant=None):
    """Ajoute une quantité au stock et enregistre le mouvement."""

    if isinstance(quantite, bool) or not isinstance(quantite, int):
        raise ErreurStock("La quantité doit être un nombre entier")

    if quantite <= 0:
        raise ErreurStock("La quantité d'une entrée doit être strictement positive")

    produit = catalogue.trouver(code)
    produit.stock += quantite

    mouvement = Mouvement(
        maintenant or datetime.now(),
        utilisateur,
        code,
        quantite,
        "ENTREE"
    )

    historique.append(mouvement)
    return mouvement