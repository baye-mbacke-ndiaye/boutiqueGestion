RAPPORT DE COORDINATION, D’INTÉGRATION ET DE TESTS



Projet Boutique Gestion – Groupe 7



Responsable : Modou Marame Ndiaye

Formation : Licence 3 Informatique de gestion – UCAB

Date : 31 décembre 2026



1\. Présentation de la contribution



Dans le cadre du projet collectif Boutique Gestion, ma mission porte principalement sur la coordination des travaux du groupe, l’intégration des différents modules, les tests globaux et la documentation technique.



L’objectif est de contribuer à la cohérence de l’application et de vérifier le bon fonctionnement des différentes fonctionnalités.



2\. Coordination du projet



Les responsabilités prises en charge sont :



\* Suivre l’avancement des travaux des membres.

\* Vérifier la disponibilité des modules développés.

\* Faciliter leur intégration dans le projet commun.

\* Identifier les éventuels problèmes de compatibilité.

\* Participer à la validation de la version finale.



3\. Intégration des modules



L’application comporte plusieurs fonctionnalités principales :



\* Authentification et gestion des utilisateurs.

\* Gestion des produits et des catégories.

\* Gestion des entrées et sorties de stock.

\* Gestion des ventes.

\* Alertes de réapprovisionnement.

\* Historique des opérations.

\* Gestion du profil utilisateur.



Une vérification particulière a été effectuée sur l’intégration de la gestion des catégories dans les formulaires d’ajout et de modification des produits.



4\. Tests automatisés



La suite de tests du projet a été exécutée avec Pytest.



Résultat obtenu : 25 tests réussis.



Les fichiers de tests existants couvrent notamment :



\* test\_app.py

\* test\_auth.py

\* test\_produits.py

\* test\_stock.py

\* test\_ventes\_alertes.py



5\. Vérifications fonctionnelles manuelles



Un scénario de test a été réalisé dans l’application :



1\. Création du produit Cahier, code T001.

2\. Attribution de la catégorie Papeterie.

3\. Modification de la catégorie en Fournitures scolaires.

4\. Vérification du stock initial de 10 unités.

5\. Enregistrement d’une vente d’une unité pour 500 FCFA.

6\. Vérification du stock restant de 9 unités.

7\. Vérification du déclenchement de l’alerte de stock.

8\. Vérification de l’enregistrement du mouvement et de la vente dans l’historique.



Les résultats observés dans l’interface correspondent au scénario attendu.



6\. Limites techniques constatées



Lors de la vérification du profil, l’application indique que les comptes utilisateurs sont stockés dans SQLite, tandis que les produits, mouvements et ventes restent en mémoire pendant la session.



Cette organisation constitue une limite pour la conservation durable des données. Une évolution vers une persistance centralisée en base de données est recommandée.



7\. Recommandations



\* Renforcer la persistance des données.

\* Poursuivre les tests d’intégration.

\* Vérifier les interactions entre les différents modules.

\* Améliorer la documentation technique.

\* Maintenir une organisation claire des branches Git.

\* Effectuer une validation collective avant la fusion finale.



8\. Conclusion



Les vérifications réalisées montrent que les principales fonctionnalités de Boutique Gestion sont accessibles et interagissent correctement dans le scénario testé.



Les 25 tests automatisés ont réussi. Les vérifications manuelles ont également permis de contrôler le parcours allant de la création d’un produit jusqu’à son apparition dans l’historique des ventes et des mouvements de stock.



La poursuite du travail portera sur la documentation, la coordination des contributions et la validation collective de la version finale.

