
"""US4 - Enregistrement d'une vente.
US5 - Alertes stock bas.
"""

from datetime import datetime

from boutique.modeles import ErreurMetier, Mouvement

SEUIL_ALERTE = 10


class ErreurVente(ErreurMetier):
    """Erreur liée à l'enregistrement d'une vente."""
    pass


def calculer_total(catalogue, lignes):
    """Calcule le montant total d'une vente.

    lignes = [{"code": "6001", "quantite": 2}, ...]
    Le prix est pris dans le catalogue.
    """
    total = 0

    for ligne in lignes:
        if ligne["quantite"] <= 0:
            raise ErreurVente(
                "La quantité vendue doit être strictement positive"
            )

        produit = catalogue.trouver(ligne["code"])
        total += ligne["quantite"] * produit.prix

    return total


def enregistrer_vente(
    catalogue, lignes, utilisateur, historique, maintenant=None
):
    """Enregistre une vente et met à jour le stock.

    Refuse si :
    - produit inconnu ;
    - quantité inférieure ou égale à zéro ;
    - stock insuffisant, même lorsque le produit apparaît
      plusieurs fois dans les lignes de vente.

    Si la vente est refusée, le stock n'est pas modifié.

    Retourne : (total, [mouvements]).
    """

    # 1. Vérifier et cumuler les quantités par produit
    quantites = {}

    for ligne in lignes:
        quantite = ligne["quantite"]

        if quantite <= 0:
            raise ErreurVente(
                "La quantité vendue doit être strictement positive"
            )

        code = ligne["code"]
        quantites[code] = quantites.get(code, 0) + quantite

    # 2. Vérifier le stock total demandé avant toute modification
    for code, quantite in quantites.items():
        produit = catalogue.trouver(code)

        if produit.stock < quantite:
            raise ErreurVente(
                f"Stock insuffisant pour {code} : "
                f"stock {produit.stock}, demandé {quantite}"
            )

    # 3. Calculer le montant total
    total = calculer_total(catalogue, lignes)

    # 4. Mettre à jour le stock et enregistrer les mouvements
    mouvements = []
    date = maintenant or datetime.now()

    for ligne in lignes:
        produit = catalogue.trouver(ligne["code"])
        produit.stock -= ligne["quantite"]

        mouvement = Mouvement(
            date,
            utilisateur,
            ligne["code"],
            ligne["quantite"],
            "SORTIE"
        )

        historique.append(mouvement)
        mouvements.append(mouvement)

    return total, mouvements


def produits_en_alerte(catalogue, seuil=SEUIL_ALERTE):
    """Retourne les produits dont le stock est inférieur ou égal au seuil."""
    return [
        produit
        for produit in catalogue.tous()
        if produit.stock <= seuil
    ]
