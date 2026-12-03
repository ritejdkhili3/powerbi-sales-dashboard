"""Génère les données FICTIVES de l'enseigne « MaisonPlus » (équipement de la maison, 12 magasins en France).

Modèle en étoile :
    fait_ventes  ──► dim_date, dim_produit, dim_magasin, dim_client
    objectifs    ──► dim_magasin, dim_date (mois)

Des tendances réalistes sont injectées pour que le tableau de bord raconte une histoire :
  - saisonnalité forte en novembre-décembre (Black Friday, Noël) ;
  - l'Électroménager a beaucoup de remises en 2025, donc sa marge baisse ;
  - le magasin de Lille est sous son objectif depuis le printemps 2025 (ouverture d'un concurrent) ;
  - le taux de retour est plus élevé sur le High-Tech ;
  - la part du canal Web progresse d'année en année.
Usage : python generate_data.py  →  data/*.csv
"""
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(2026)
OUT = Path(__file__).parent / "data"
OUT.mkdir(exist_ok=True)

# ---------------------------------------------------------------- dimensions
magasins = pd.DataFrame([
    ("MAG01", "Paris La Défense", "Île-de-France", "Hypermarché", 2015, 1.60),
    ("MAG02", "Paris Bercy", "Île-de-France", "Centre-ville", 2018, 1.25),
    ("MAG03", "Versailles", "Île-de-France", "Périphérie", 2012, 1.05),
    ("MAG04", "Lyon Part-Dieu", "Auvergne-Rhône-Alpes", "Centre-ville", 2014, 1.30),
    ("MAG05", "Grenoble", "Auvergne-Rhône-Alpes", "Périphérie", 2019, 0.80),
    ("MAG06", "Marseille", "Provence-Alpes-Côte d'Azur", "Hypermarché", 2011, 1.20),
    ("MAG07", "Nice", "Provence-Alpes-Côte d'Azur", "Centre-ville", 2020, 0.85),
    ("MAG08", "Bordeaux", "Nouvelle-Aquitaine", "Périphérie", 2016, 1.00),
    ("MAG09", "Toulouse", "Occitanie", "Hypermarché", 2013, 1.10),
    ("MAG10", "Montpellier", "Occitanie", "Centre-ville", 2021, 0.75),
    ("MAG11", "Lille", "Hauts-de-France", "Hypermarché", 2010, 1.15),
    ("MAG12", "Nantes", "Pays de la Loire", "Périphérie", 2017, 0.90),
], columns=["id_magasin", "magasin", "region", "format", "annee_ouverture", "_poids"])

catalogue = {
    "Électroménager": [("Lave-linge", 449), ("Réfrigérateur", 699), ("Four micro-ondes", 119), ("Aspirateur robot", 299), ("Cafetière expresso", 249)],
    "High-Tech": [("Téléviseur 55\"", 599), ("Barre de son", 199), ("Casque sans fil", 129), ("Enceinte connectée", 89), ("Tablette", 329)],
    "Mobilier": [("Canapé 3 places", 799), ("Table à manger", 399), ("Chaise", 69), ("Bibliothèque", 149), ("Lit 160x200", 459)],
    "Décoration": [("Lampe", 49), ("Miroir", 79), ("Tapis", 129), ("Coussin", 19), ("Cadre photo", 15)],
    "Cuisine": [("Batterie de casseroles", 129), ("Robot pâtissier", 349), ("Couteaux (set)", 89), ("Vaisselle 18 pièces", 59), ("Blender", 79)],
}
marge_cat = {"Électroménager": 0.24, "High-Tech": 0.18, "Mobilier": 0.42, "Décoration": 0.55, "Cuisine": 0.38}
rows = []
for cat, items in catalogue.items():
    for i, (nom, prix) in enumerate(items):
        rows.append((f"P{len(rows)+1:03d}", nom, cat, prix, round(prix * (1 - marge_cat[cat]), 2)))
produits = pd.DataFrame(rows, columns=["id_produit", "produit", "categorie", "prix_catalogue", "cout_unitaire"])

clients = pd.DataFrame({
    "id_client": [f"C{i:05d}" for i in range(1, 6001)],
    "segment": rng.choice(["Particulier", "Particulier", "Particulier", "Professionnel", "Fidélité Premium"], 6000),
    "tranche_age": rng.choice(["18-25", "26-35", "36-50", "51-65", "65+"], 6000, p=[0.10, 0.27, 0.33, 0.20, 0.10]),
})

d0, d1 = date(2024, 1, 1), date(2025, 12, 31)
jours = pd.date_range(d0, d1, freq="D")
dim_date = pd.DataFrame({"date": jours})
dim_date["annee"] = dim_date.date.dt.year
dim_date["trimestre"] = "T" + dim_date.date.dt.quarter.astype(str)
dim_date["num_mois"] = dim_date.date.dt.month
dim_date["mois"] = dim_date.date.dt.month.map({1: "janv.", 2: "févr.", 3: "mars", 4: "avr.", 5: "mai", 6: "juin", 7: "juil.",
                                                8: "août", 9: "sept.", 10: "oct.", 11: "nov.", 12: "déc."})
dim_date["annee_mois"] = dim_date.date.dt.strftime("%Y-%m")
dim_date["jour_semaine"] = dim_date.date.dt.dayofweek.map(dict(enumerate(["lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim."])))
dim_date["num_jour_semaine"] = dim_date.date.dt.dayofweek + 1
dim_date["est_weekend"] = dim_date.num_jour_semaine >= 6

# ---------------------------------------------------------------- ventes
saison = {1: 0.85, 2: 0.75, 3: 0.85, 4: 0.9, 5: 0.95, 6: 1.0, 7: 0.9, 8: 0.8, 9: 0.95, 10: 1.0, 11: 1.6, 12: 1.9}
cat_freq = {"Électroménager": 0.18, "High-Tech": 0.22, "Mobilier": 0.12, "Décoration": 0.26, "Cuisine": 0.22}
prod_p = np.array([cat_freq[c] / 5 for c in produits.categorie])
lignes = []
id_cmd = 0
for d in jours:
    base = 55 * saison[d.month] * (1.35 if d.dayofweek >= 5 else 1.0) * (1.06 if d.year == 2025 else 1.0)
    for _, m in magasins.iterrows():
        poids = m._poids
        if m.id_magasin == "MAG11" and d >= pd.Timestamp("2025-04-01"):
            poids *= 0.72  # concurrent ouvert à Lille
        n_cmd = rng.poisson(base * poids / 12)
        for _ in range(n_cmd):
            id_cmd += 1
            web_share = 0.18 if d.year == 2024 else 0.27
            canal = "Web" if rng.random() < web_share else "Magasin"
            client = clients.id_client.iloc[rng.integers(0, len(clients))]
            for _ in range(rng.choice([1, 1, 1, 2, 2, 3])):
                p = produits.iloc[rng.choice(len(produits), p=prod_p)]
                qte = int(rng.choice([1, 1, 1, 2])) if p.prix_catalogue > 100 else int(rng.integers(1, 5))
                remise = rng.choice([0, 0, 0.05, 0.10])
                if p.categorie == "Électroménager" and d.year == 2025:
                    remise = rng.choice([0.10, 0.15, 0.20])  # guerre des prix 2025
                if d.month == 11 and 20 <= d.day <= 30:
                    remise = max(remise, 0.20)  # Black Friday
                pu = round(p.prix_catalogue * (1 - remise), 2)
                retour_p = 0.09 if p.categorie == "High-Tech" else 0.035
                if canal == "Web":
                    retour_p *= 1.6
                lignes.append((f"V{id_cmd:07d}", d.date(), m.id_magasin, p.id_produit, client, canal, qte, remise,
                               pu, round(pu * qte, 2), round(p.cout_unitaire * qte, 2), int(rng.random() < retour_p)))

ventes = pd.DataFrame(lignes, columns=["id_commande", "date", "id_magasin", "id_produit", "id_client", "canal", "quantite",
                                       "taux_remise", "prix_unitaire", "montant_ht", "cout_total", "est_retourne"])

# ---------------------------------------------------------------- objectifs mensuels par magasin
reel = ventes.assign(annee_mois=pd.to_datetime(ventes.date).dt.strftime("%Y-%m")).groupby(["id_magasin", "annee_mois"]).montant_ht.sum()
objectifs = reel.rename("reel").reset_index()
objectifs["mois"] = objectifs.annee_mois.str[5:]
# 2024 : objectif proche du réalisé (± 5 %). 2025 : réalisé 2024 du même mois + croissance visée de 2 à 8 % selon le magasin.
croissance = dict(zip(magasins.id_magasin, rng.uniform(1.02, 1.08, len(magasins)).round(3)))
base24 = objectifs[objectifs.annee_mois.str.startswith("2024")].set_index(["id_magasin", "mois"]).reel
def objectif(r):
    if r.annee_mois.startswith("2024"):
        return r.reel * rng.uniform(0.95, 1.05)
    return base24[(r.id_magasin, r.mois)] * croissance[r.id_magasin]
objectifs["objectif_ca"] = objectifs.apply(objectif, axis=1).round(-2)
objectifs["date_mois"] = pd.to_datetime(objectifs.annee_mois + "-01").dt.date

# ---------------------------------------------------------------- export
magasins.drop(columns="_poids").to_csv(OUT / "dim_magasin.csv", index=False, encoding="utf-8")
produits.to_csv(OUT / "dim_produit.csv", index=False, encoding="utf-8")
clients.to_csv(OUT / "dim_client.csv", index=False, encoding="utf-8")
dim_date.assign(date=dim_date.date.dt.date).to_csv(OUT / "dim_date.csv", index=False, encoding="utf-8")
ventes.to_csv(OUT / "fait_ventes.csv", index=False, encoding="utf-8")
objectifs[["id_magasin", "date_mois", "objectif_ca"]].to_csv(OUT / "objectifs.csv", index=False, encoding="utf-8")
print(f"{len(ventes):,} lignes de ventes, {ventes.id_commande.nunique():,} commandes")
