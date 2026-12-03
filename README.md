# 📊 Tableau de bord Power BI — Performance commerciale MaisonPlus

Une enseigne d'équipement de la maison (**12 magasins en France + site web**) veut comprendre **pourquoi sa rentabilité baisse alors que ses ventes augmentent**. Le rapport Power BI répond en 3 pages : vue d'ensemble, rentabilité, magasins & objectifs.

> Données **fictives** générées par [`generate_data.py`](generate_data.py) : 84 000 lignes de vente, 50 600 commandes, 2024-2025. Des tendances réalistes y sont volontairement cachées, et le tableau de bord doit les faire ressortir.

## Questions métier et réponses

| Question de la direction | Ce que montre le rapport |
|---|---|
| Comment évoluent les ventes ? | **CA 2025 : 11,98 M€ (+2,0 %)**. Novembre et décembre pèsent ≈ 28 % de l'année (Black Friday, Noël). |
| Pourquoi la marge baisse-t-elle ? | **Marge : 28,2 % → 25,7 % (-2,5 pts)**. La cause est l'**Électroménager** : remises de 10 à 20 % en 2025, marge divisée par 2 (20 % → 10 %) et CA en recul de 6 %. Les autres catégories sont stables. |
| Le web progresse-t-il ? | **Part du web : 18 % → 27 %**, mais le taux de retour y est plus élevé. |
| Quels produits posent problème ? | Le **High-Tech** a ≈ 10 % de retours, contre ≈ 4 % ailleurs. Le téléviseur 55″ est n°1 en CA mais aussi en retours. |
| Quels magasins sont en retard ? | **Lille : 75 % de son objectif** depuis l'ouverture d'un concurrent en avril 2025. Tous les autres sont entre 96 et 106 %. |

**Recommandations :** revoir la politique de remises de l'Électroménager (la marge perdue dépasse le CA gagné), analyser les causes de retour du High-Tech, et mettre en place un plan d'action local à Lille.

## Aperçu

> Maquettes calculées sur les données. Les captures du rapport Power BI les remplaceront.

![Vue d'ensemble](docs/maquettes/page1_vue_ensemble.png)
![Rentabilité](docs/maquettes/page2_rentabilite.png)
![Magasins](docs/maquettes/page3_magasins.png)

## Modèle de données (schéma en étoile)

```mermaid
erDiagram
    fait_ventes }o--|| dim_date : date
    fait_ventes }o--|| dim_produit : id_produit
    fait_ventes }o--|| dim_magasin : id_magasin
    fait_ventes }o--|| dim_client : id_client
    objectifs }o--|| dim_magasin : id_magasin
    objectifs }o--|| dim_date : date_mois
    fait_ventes {
        text id_commande
        date date
        int quantite
        decimal montant_ht
        decimal cout_total
        decimal taux_remise
        text canal
        bool est_retourne
    }
    objectifs {
        date date_mois
        decimal objectif_ca
    }
```

## Compétences mises en œuvre
- **Power Query (M)** : import paramétré (dossier en paramètre), typage avec culture `en-US` → [`powerquery/requetes.pq`](powerquery/requetes.pq)
- **Modélisation** : schéma en étoile, table de dates marquée, tri des mois, deux tables de faits (ventes et objectifs) qui partagent les mêmes dimensions
- **DAX** (28 mesures) → [`dax/mesures.dax`](dax/mesures.dax)
  - Intelligence temporelle : `SAMEPERIODLASTYEAR`, `TOTALYTD`, `DATESINPERIOD` (cumul annuel, N-1, 3 mois glissants)
  - Classements et parts : `RANKX`, `TOPN`, `ALLSELECTED`
  - Mise en forme conditionnelle pilotée par une mesure (`Couleur atteinte`) et titres dynamiques
- **Visualisation** : thème personnalisé → [`theme/maisonplus.json`](theme/maisonplus.json), segments synchronisés, règles de couleur feu tricolore sur l'atteinte des objectifs

## Reproduire
```bash
pip install pandas numpy matplotlib
python generate_data.py      # → data/*.csv
python maquettes.py          # → docs/maquettes/*.png
```
Ensuite, suis le guide pas à pas : **[GUIDE.md](GUIDE.md)**.

---
**Ritej Dkhili** — AI & Data Engineer · [Portfolio](https://ritejdkhili3.github.io)
