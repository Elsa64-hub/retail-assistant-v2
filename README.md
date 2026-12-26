# Retail Assistant V2

**Aide à la décision pour les responsables de magasin** · Prototype fonctionnel · Données fictives

À Lyon Part-Dieu, le lait et le jus d’orange sont tous deux en priorité élevée. Au rythme des sept derniers jours, il reste pourtant **1,36 jour de lait contre 4,10 jours de jus**. Par quel produit commencer quand le temps manque avant l’ouverture ?

Retail Assistant aide le responsable à repérer ses trois premières interventions, à comprendre leur ordre et à évaluer l’effet d’une réception immédiate. L’objectif est de réduire le temps d’analyse tout en laissant la décision au responsable.

## De Looker Studio à une application interactive

| Étape | V1 · Looker Studio | V2 · Streamlit |
|---|---|---|
| Repérer | Visualiser stocks, ventes et alertes | Voir les trois interventions prioritaires juste après les indicateurs du magasin |
| Prioriser | Consulter les priorités et les actions suggérées | Départager les produits de même priorité par leur couverture estimée |
| Décider | Consulter la consigne métier | Tester une quantité depuis une alerte de stock et comparer les résultats |

## Parcours de démonstration

1. **Tableau de bord** — sélectionner Paris République. Sur 10 références, une est en rupture et quatre sont en stock faible. Les graphiques interactifs comparent stocks et seuils, puis ventes des deux dernières semaines.
2. **Actions prioritaires** — examiner le lait, les yaourts et le beurre. Chaque intervention indique le stock, le seuil, la couverture, les ventes, leur variation et l’action suggérée.
3. **Simulateur** — depuis le lait, choisir « Simuler un réapprovisionnement » et saisir 30 unités. Le graphique permet de comparer les deux stocks au seuil de 20 unités.

| Indicateur | Source fictive | Réception simulée |
|---|---:|---:|
| Stock disponible | 0 unité | 30 unités |
| Écart au seuil | −20 unités | +10 unités |
| Couverture estimée | 0 jour | 2,50 jours |
| État | Rupture | Aucune alerte de stock |

Avec 84 unités vendues en sept jours, la couverture simulée vaut 30 ÷ (84 ÷ 7). Réinitialiser remet la quantité saisie à zéro. Le fichier source reste inchangé.

## Ma démarche produit avec l’IA

J’ai piloté les décisions produit et la recette. J’ai utilisé l’IA comme partenaire technique pour challenger le périmètre, vérifier les calculs et implémenter les parcours.

1. **Cadrage** — j’ai décrit dans [AGENTS.md](AGENTS.md) la cible, les objectifs, les contraintes de données et les règles de collaboration.
2. **Audit** — l’IA a contrôlé les 20 observations et les 16 colonnes du CSV. Les neuf alertes de stock faible classées au même niveau ont motivé le choix d’un second critère de tri.
3. **Spécifications** — j’ai défini le sens du stock, du seuil et de la réception hypothétique. La [spécification fonctionnelle](PRODUCT_SPEC.md) formalise les règles et les cas limites.
4. **Vibe coding** — à partir de ces critères, l’IA a développé les vues Streamlit, les calculs Pandas, les graphiques Plotly et les tests automatisés.
5. **Recette** — j’ai vérifié le parcours dans le navigateur, notamment le scénario des 30 unités de lait. La saisie fonctionnait, mais il fallait retrouver manuellement le produit dans le simulateur.
6. **Itérations** — j’ai priorisé les raccourcis depuis les alertes, la présélection du produit et la comparaison visuelle des gains. J’ai validé la recette fonctionnelle finale.

## Arbitrages et critères d’acceptation

| Décision | Comportement vérifiable |
|---|---|
| Travailler magasin par magasin | Tous les indicateurs et graphiques suivent la sélection. Les raccourcis conservent le magasin et le produit. |
| Conserver les priorités métier | Priorité source, puis couverture croissante avant arrondi, puis identifiant. Les alertes commerciales restent celles du CSV. |
| Traiter le seuil comme un minimum de surveillance | Stock nul = rupture. Stock positif strictement sous le seuil = stock faible. À égalité, aucune alerte de stock. |
| Rendre les calculs vérifiables | Couverture = 7 × stock / ventes récentes. Variation = 100 × (ventes récentes − précédentes) / ventes précédentes. Pour le magasin, les volumes sont additionnés avant calcul. Tout diviseur nul donne un résultat non calculable. |
| Isoler la simulation | Seules les quantités entières positives ou nulles sont acceptées. L’état de stock est recalculé. Source et simulation sont étiquetées séparément. Quitter la vue efface la quantité. |

## Installation locale

Python 3.12 · Depuis la racine du dépôt sous macOS ou Linux

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Sous Windows, créer l’environnement avec `py -3.12 -m venv .venv` et l’activer avec `.venv\Scripts\Activate.ps1` dans PowerShell. Ouvrir l’adresse locale affichée par Streamlit.

## Tests et résultats

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

**7 tests réussis sur 7 en local** dans [test_retail.py](test_retail.py). Trois tests couvrent les calculs, les seuils et le classement. Quatre parcours Streamlit AppTest vérifient notamment les filtres, les graphiques, la navigation, la simulation, la réinitialisation et l’intégrité du CSV. La recette dans le navigateur complète ces contrôles.

## Configuration prévue pour Streamlit Community Cloud

- Dépôt GitHub public et branche contenant le prototype, fichier d’entrée `app.py` à la racine, Python 3.12.
- Conserver [retail.py](retail.py) et [retail_assistant_magasin.csv](retail_assistant_magasin.csv) à côté de l’application. Le chemin du CSV est résolu depuis le module Python.
- Inclure [requirements.txt](requirements.txt) et [.streamlit/config.toml](.streamlit/config.toml). Les outils de test sont déclarés séparément dans [requirements-dev.txt](requirements-dev.txt).
- Aucun secret, service externe ou accès à une base de données requis par l’application.

## Limites et prochaine validation

Le relevé fictif du 8 décembre 2026 couvre deux magasins et dix produits. Il ne contient qu’un instantané des stocks et deux périodes agrégées de ventes. Les ventes pendant une rupture peuvent sous-estimer la demande. Les réceptions attendues sont toutes nulles et les délais fournisseurs sont absents.

La simulation suppose une réception immédiate et des ventes constantes, sans autre mouvement. Elle ne prédit pas la demande et ne déclenche aucune commande.

**Hypothèse à tester** — les responsables identifient plus vite les trois premières urgences avec la V2. Comparer le temps médian jusqu’à la désignation correcte des trois produits sur V1 et V2, en alternant l’ordre des versions et des magasins. Relever aussi erreurs et abandons. Le gain de temps et l’effet sur les ruptures restent à mesurer.
