# Retail Assistant V2 · MVP

Le responsable de magasin choisit un magasin dans la barre latérale. Toutes les vues utilisent exclusivement ses références. Les données fictives restent en lecture seule. La date affichée correspond à la dernière mise à jour du magasin.

## Parcours et critères de recette

1. **Tableau de bord** — compter les ruptures, stocks faibles et alertes commerciales sources. Additionner les ventes sur sept jours. Comparer les stocks aux seuils et les ventes aux sept jours précédents par produit dans deux graphiques interactifs. Afficher les alertes.
2. **Actions prioritaires** — exclure les lignes sans alerte. Trier par priorité source (critique, élevée, moyenne), puis couverture croissante sans arrondi, valeurs inconnues en dernier, puis identifiant. Mettre en avant les trois premières interventions. Justifier chaque action source par le stock, le seuil, les ventes et leur variation.
3. **Simulateur** — choisir une référence du magasin et ajouter une quantité entière positive ou nulle au stock déclaré. Afficher côte à côte source et scénario avec stock, écart au seuil, couverture et état de stock recalculé. Conserver séparément les alertes commerciales du CSV. Changer de produit ou de magasin réinitialise la saisie.

## Règles

- Stock nul = rupture. Stock strictement positif sous le seuil minimal de surveillance = stock faible. À partir du seuil, aucune alerte de stock.
- Écart = stock − seuil. Couverture en jours = 7 × stock / ventes sur 7 jours. Variation en % = 100 × (ventes récentes − précédentes) / précédentes. Diviseur nul = indicateur non calculable.
- Réception hypothétique immédiate, ventes constantes, sans autre mouvement. Aucun enregistrement, aucune commande ni prévision. Aucun nouveau seuil commercial.

## Hypothèse à tester

Comparer sur V1 et V2 le temps médian entre l’affichage du magasin et la désignation correcte des trois premières urgences. Faire alterner l’ordre des versions et des magasins entre participants, utiliser un classement de référence validé et relever erreurs et abandons séparément. Le gain reste à mesurer.

## Parcours accéléré · critères complémentaires

- Après les KPI, afficher jusqu’à trois interventions issues du même classement que le centre d’actions. Signaler les ruptures et stocks faibles par couleur et libellé. Accès direct à la liste complète.
- Afficher la variation des ventes par produit et sur le total magasin en comparant les sommes des deux périodes de sept jours. Arrondir à une décimale après calcul.
- Depuis les deux vues, réserver « Simuler un réapprovisionnement » aux ruptures et stocks faibles. Conserver le magasin et présélectionner le produit. La sélection persiste lors des allers-retours dans le même magasin. Sortir du simulateur efface la quantité hypothétique.
- Afficher les statuts en rouge (rupture), orange (stock faible) et vert (aucune alerte de stock), toujours accompagnés de leur libellé. Comparer source et simulation sur un graphique commun avec seuil en pointillés.
- Gains = valeurs après réception moins valeurs sources, calculés avant arrondi. Si les ventes sont nulles, le gain de couverture est non calculable. Réinitialiser remet uniquement la quantité à zéro.
