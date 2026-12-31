"""US2 - Gestion des produits : catalogue."""
from boutique.modeles import ErreurMetier, Produit

class ErreurCatalogue(ErreurMetier):
    pass

class Catalogue:
    def __init__(self):
        self._produits = {}

    def ajouter(self, code: str, nom: str, prix: int, stock: int = 0, categorie: str = "Divers") -> Produit:
        if not code or not nom.strip():
            raise ErreurCatalogue("Le code et le nom sont obligatoires")
        if code in self._produits:
            raise ErreurCatalogue(f"Le code {code} est déjà utilisé")
        if prix <= 0:
            raise ErreurCatalogue("Le prix doit être strictement positif")
        if stock < 0:
            raise ErreurCatalogue("Le stock initial ne peut pas être négatif")
        categorie = (categorie or "Divers").strip() or "Divers"
        produit = Produit(code, nom.strip(), prix, stock, categorie)
        self._produits[code] = produit
        return produit

    def trouver(self, code: str) -> Produit:
        try:
            return self._produits[code]
        except KeyError:
            raise ErreurCatalogue("Produit inconnu") from None

    def modifier_prix(self, code: str, prix: int) -> None:
        if prix <= 0:
            raise ErreurCatalogue("Le prix doit être strictement positif")
        self.trouver(code).prix = prix

    def modifier(self, code: str, nom: str, prix: int, categorie: str = None) -> None:
        if not nom.strip():
            raise ErreurCatalogue("Le nom du produit est obligatoire")
        produit = self.trouver(code)
        self.modifier_prix(code, prix)
        produit.nom = nom.strip()
        if categorie is not None:
            produit.categorie = categorie.strip() or "Divers"

    def supprimer(self, code: str) -> None:
        produit = self.trouver(code)
        if produit.stock != 0:
            raise ErreurCatalogue(
                "Impossible de supprimer un produit dont le stock n'est pas nul"
            )
        del self._produits[code]

    def tous(self):
        return list(self._produits.values())

    def par_categorie(self, categorie: str):
        """Retourne les produits d'une catégorie, sans tenir compte de la casse."""
        categorie = (categorie or "").strip().lower()
        return [p for p in self._produits.values() if p.categorie.lower() == categorie]

    def categories(self):
        """Retourne la liste triée des catégories utilisées."""
        return sorted({p.categorie for p in self._produits.values()})