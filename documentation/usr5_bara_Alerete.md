US5 — Alertes de stock bas

1. Objectif

Cette fonctionnalité permet de détecter les produits dont la quantité disponible en stock est faible afin de faciliter le réapprovisionnement.

2. Règle de gestion

Le seuil d’alerte est fixé à 10 unités.

Un produit est considéré comme étant en alerte lorsque son stock est inférieur ou égal à 10 unités.

3. Fonction concernée

La fonction produits_en_alerte(catalogue, seuil=10) parcourt le catalogue et retourne les produits dont le stock est inférieur ou égal au seuil défini.

4. Tests

Les tests vérifient notamment :

* La détection des produits dont le stock est inférieur au seuil.
* L’absence d’alerte pour les produits dont le stock est supérieur au seuil.
* La détection d’un produit ayant exactement 10 unités.

5. Résultat attendu

Les produits concernés sont identifiés dans la rubrique des alertes de stock bas de l’application BoutiqueGest.

6. Conclusion

La fonctionnalité US5 facilite le suivi des stocks et permet au gérant d’identifier les produits nécessitant un réapprovisionnement.