# Retail Assistant V2

## Product context

Retail Assistant est un outil d'aide à la décision destiné aux
responsables de magasins.

La V1 a été développée sous Looker Studio pour visualiser les
stocks, les ventes, les alertes et les actions prioritaires.

La V2 doit transformer ce dashboard en une application interactive
permettant de mieux comprendre et anticiper les décisions métier.

## Product objectives

- Réduire le temps nécessaire à l'analyse des stocks.
- Faciliter l'identification des situations prioritaires.
- Permettre la simulation de décisions de réapprovisionnement.
- Transformer les données en actions opérationnelles.

## Target user

Responsable de magasin disposant de peu de temps pour analyser
ses données et prioriser ses actions quotidiennes.

## Data governance

- Utiliser retail_assistant_magasin.csv comme source de référence.
- Ne jamais modifier le fichier source.
- Ne jamais inventer de données.
- Identifier les données manquantes et les incohérences.
- Documenter les formules et les règles métier.
- Distinguer les données réelles des résultats simulés.
- Indiquer que le jeu de données est fictif.

## Technical stack

- Python
- Pandas
- Streamlit
- Plotly
- Git et GitHub

Privilégier une architecture simple, maintenable et sans API payante.

## UX/UI guidelines

- Interface en français.
- Design moderne, minimaliste et professionnel.
- Hiérarchisation claire des informations.
- Navigation intuitive.
- Priorité à la valeur utilisateur plutôt qu'à la complexité visuelle.

## AI collaboration rules

Agir comme un partenaire technique de la Product Manager.

- Challenger les propositions lorsqu'une alternative est pertinente.
- Expliciter les hypothèses et les limites.
- Présenter les arbitrages techniques et fonctionnels.
- Demander validation avant toute modification majeure du périmètre.
- Ne pas ajouter de fonctionnalités non validées.
- Expliquer les décisions techniques dans un langage accessible.
- Tester les fonctionnalités avant de les considérer terminées.
- Ne jamais déclarer un test réussi sans l'avoir exécuté.

## Definition of Done

Une fonctionnalité est terminée lorsque :

- Les critères d'acceptation sont respectés.
- Les calculs ont été vérifiés.
- Les interactions utilisateur fonctionnent.
- Les cas limites ont été testés.
- La documentation est à jour.
- Les limites connues sont documentées.
