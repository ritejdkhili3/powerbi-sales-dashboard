# Construire le rapport dans Power BI Desktop (≈ 1 h 30)

Prérequis : [Power BI Desktop](https://www.microsoft.com/fr-fr/power-platform/products/power-bi/desktop) (gratuit, Windows).

## 1. Importer les données (10 min)
1. **Accueil → Transformer les données** pour ouvrir Power Query.
2. **Gérer les paramètres → Nouveau paramètre** :
   - nom `DossierDonnees`, type *Texte* ;
   - valeur : le chemin du dossier `data\` **avec le `\` final**, par exemple `C:\Users\ASUS\powerbi-maisonplus\data\`.
3. Pour chaque table de [`powerquery/requetes.pq`](powerquery/requetes.pq) :
   - **Nouvelle source → Requête vide → Éditeur avancé** ;
   - colle le bloc `let … in` ;
   - renomme la requête comme la table (`fait_ventes`, `dim_date`…).
4. **Fermer et appliquer**.

> Les types sont définis avec la culture `en-US` : les décimales des CSV utilisent un point. Sans cela, un Power BI en français lirait mal les montants.

## 2. Modèle en étoile (10 min)
Dans la **vue Modèle**, crée les relations suivantes (plusieurs → un, filtrage simple) :

| De (plusieurs) | Vers (un) |
|---|---|
| `fait_ventes[date]` | `dim_date[date]` |
| `fait_ventes[id_produit]` | `dim_produit[id_produit]` |
| `fait_ventes[id_magasin]` | `dim_magasin[id_magasin]` |
| `fait_ventes[id_client]` | `dim_client[id_client]` |
| `objectifs[date_mois]` | `dim_date[date]` |
| `objectifs[id_magasin]` | `dim_magasin[id_magasin]` |

Ensuite :
- Sélectionne `dim_date` → **Outils de table → Marquer comme table de dates** → colonne `date`. C'est indispensable pour `SAMEPERIODLASTYEAR` et `TOTALYTD`.
- `dim_date[mois]` → **Trier par colonne** → `num_mois`. Fais de même pour `jour_semaine`, triée par `num_jour_semaine`.
- Masque les clés techniques (`id_…`) dans la vue Rapport.

## 3. Mesures DAX (15 min)
1. **Accueil → Entrer des données** → nomme la table `_Mesures` → OK.
2. Crée chaque mesure de [`dax/mesures.dax`](dax/mesures.dax) avec **Nouvelle mesure**, puis applique le format indiqué entre crochets.
3. Supprime la colonne vide de `_Mesures` : la table passe alors en haut de la liste avec une icône de calculatrice.

## 4. Thème (1 min)
**Affichage → Thèmes → Parcourir les thèmes** → choisis [`theme/maisonplus.json`](theme/maisonplus.json).

## 5. Les 3 pages (45 min)
Reproduis les maquettes de [`docs/maquettes/`](docs/maquettes). Sur chaque page, ajoute 3 segments en haut à droite : `dim_date[annee]`, `dim_magasin[region]` et `fait_ventes[canal]`.

**Page 1 — Vue d'ensemble**
- **5 cartes** (Carte nouvelle génération) : `CA HT`, `Marge %`, `Panier moyen`, `Part Web %`, `Taux de retour %`. Pour l'évolution sous le chiffre, ajoute `Évolution CA %` et `Écart marge (pts)` en valeur de référence.
- **Graphique en courbes** : axe `dim_date[mois]`, valeurs `CA HT` et `CA N-1`.
- **Barres** : `dim_magasin[region]` × `CA HT`.
- **Barres groupées** : `dim_produit[categorie]` × `CA HT` et `CA N-1`.
- **Colonnes empilées 100 %** : `dim_date[annee]` × `CA HT`, légende `fait_ventes[canal]`.

**Page 2 — Rentabilité**
- **Barres groupées** : `categorie` × `Marge %` et `Marge % N-1`.
- **Nuage de points** : X = `Remise moyenne %`, Y = `Marge %`, détails = `dim_date[annee_mois]`, légende = `categorie`.
- **Tableau** : `produit`, `categorie`, `CA HT`, `Marge %`, `Taux de retour %`, avec un filtre *Top N = 8* sur `produit` par `CA HT`. Mise en forme conditionnelle : `Taux de retour %` en rouge si > 8 %.

**Page 3 — Magasins & objectifs**
- **Barres** : `magasin` × `Atteinte objectif %`. Couleur des barres → **fx** → *Valeur du champ* → `Couleur atteinte`. Ajoute une ligne constante à 100 % (volet Analytique).
- **Courbes** : `dim_date[date]` (hiérarchie mois) × `CA HT` et `Objectif CA`, filtrées sur le magasin Lille.
- **Barres** : `dim_magasin[format]` × `CA HT`.

**Bonus (très apprécié en entretien) :**
- Une **info-bulle de page** : survol d'un magasin → mini-courbe de ses ventes.
- Un **bouton Q&A** ou un **visuel « Influenceurs clés »** sur `Marge %`.

## 6. Publier (5 min)
1. Enregistre `MaisonPlus.pbix`, puis fais des **captures d'écran** des 3 pages dans `docs/captures/`.
2. Dans le README, remplace les maquettes par tes captures.
3. Optionnel : **Fichier → Enregistrer sous → Projet Power BI (.pbip)** permet de versionner le rapport en texte dans Git.
