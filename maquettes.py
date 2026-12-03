"""Maquettes des 3 pages du rapport, calculées sur les vraies données (aperçu avant construction dans Power BI).
Usage : python maquettes.py → docs/maquettes/*.png
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

D = Path(__file__).parent / "data"
OUT = Path(__file__).parent / "docs" / "maquettes"
OUT.mkdir(parents=True, exist_ok=True)
TEAL, BLUE, AMBER, RED, GREEN, GREY, INK = "#0F766E", "#2563EB", "#F59E0B", "#DC2626", "#16A34A", "#94A3B8", "#0F172A"
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.titleweight": "bold",
                     "axes.titlesize": 10, "axes.titlelocation": "left", "figure.facecolor": "#F1F5F9"})

v = pd.read_csv(D / "fait_ventes.csv", parse_dates=["date"])
v = v.merge(pd.read_csv(D / "dim_produit.csv"), on="id_produit").merge(pd.read_csv(D / "dim_magasin.csv"), on="id_magasin")
v["an"] = v.date.dt.year
v["marge"] = v.montant_ht - v.cout_total
v["mois"] = v.date.dt.month
obj = pd.read_csv(D / "objectifs.csv", parse_dates=["date_mois"])


def euros(x):
    return f"{x/1e6:.2f} M€" if x >= 1e6 else f"{x/1e3:.0f} k€"


def card(ax, titre, valeur, sous, couleur=INK):
    ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, color="white", ec="#E2E8F0", lw=1, zorder=0))
    ax.text(0.06, 0.78, titre, transform=ax.transAxes, color="#475569", fontsize=9)
    ax.text(0.06, 0.38, valeur, transform=ax.transAxes, color=INK, fontsize=17, fontweight="bold")
    ax.text(0.06, 0.12, sous, transform=ax.transAxes, color=couleur, fontsize=8.5)


def header(fig, titre):
    fig.text(0.015, 0.965, "MaisonPlus", color=TEAL, fontsize=15, fontweight="bold", va="top")
    fig.text(0.13, 0.962, f"|  {titre}", color=INK, fontsize=13, va="top")
    fig.text(0.985, 0.962, "Année : 2025 ▾   Région : Toutes ▾   Canal : Tous ▾", color="#475569", fontsize=9, va="top", ha="right")


y25, y24 = v[v.an == 2025], v[v.an == 2024]

# ------------------------------------------------------------------ page 1
fig = plt.figure(figsize=(13.3, 7.5))
header(fig, "Vue d'ensemble")
gs = fig.add_gridspec(3, 5, top=0.9, bottom=0.07, left=0.085, right=0.98, hspace=0.45, wspace=0.55, height_ratios=[0.55, 1.2, 1.2])
ca, ca1 = y25.montant_ht.sum(), y24.montant_ht.sum()
m, m1 = y25.marge.sum() / ca, y24.marge.sum() / ca1
pan, pan1 = ca / y25.id_commande.nunique(), ca1 / y24.id_commande.nunique()
web, web1 = y25[y25.canal == "Web"].montant_ht.sum() / ca, y24[y24.canal == "Web"].montant_ht.sum() / ca1
ret = y25.est_retourne.mean()
card(fig.add_subplot(gs[0, 0]), "Chiffre d'affaires HT", euros(ca), f"▲ {ca/ca1-1:+.1%} vs 2024", GREEN)
card(fig.add_subplot(gs[0, 1]), "Marge %", f"{m:.1%}", f"▼ {(m-m1)*100:+.1f} pts vs 2024", RED)
card(fig.add_subplot(gs[0, 2]), "Panier moyen", f"{pan:.0f} €", f"▼ {pan/pan1-1:+.1%} vs 2024", RED)
card(fig.add_subplot(gs[0, 3]), "Part du Web", f"{web:.0%}", f"▲ {(web-web1)*100:+.0f} pts vs 2024", GREEN)
card(fig.add_subplot(gs[0, 4]), "Taux de retour", f"{ret:.1%}", "lignes de vente retournées", "#475569")

ax = fig.add_subplot(gs[1, :3])
s25, s24 = y25.groupby("mois").montant_ht.sum() / 1e6, y24.groupby("mois").montant_ht.sum() / 1e6
ax.plot(s25.index, s25.values, color=TEAL, lw=2.5, marker="o", ms=4, label="2025")
ax.plot(s24.index, s24.values, color=GREY, lw=1.5, ls="--", label="2024")
ax.set_xticks(range(1, 13), ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."])
ax.set_title("CA mensuel (M€) — 2025 vs 2024")
ax.legend(frameon=False)
ax.annotate("Black Friday + Noël\n≈ 28 % du CA annuel", xy=(12, s25[12]), xytext=(8.3, s25[12] * 0.95), fontsize=8, color="#475569",
            arrowprops=dict(arrowstyle="->", color="#94A3B8"))

ax = fig.add_subplot(gs[1, 3:])
ax.tick_params(axis="y", labelsize=8)
r = y25.groupby("region").montant_ht.sum().sort_values() / 1e6
ax.barh(r.index, r.values, color=TEAL)
ax.set_title("CA par région (M€)")
for i, val in enumerate(r.values):
    ax.text(val + 0.03, i, f"{val:.2f}", va="center", fontsize=8)

ax = fig.add_subplot(gs[2, :3])
c = pd.DataFrame({"2024": y24.groupby("categorie").montant_ht.sum(), "2025": y25.groupby("categorie").montant_ht.sum()}) / 1e6
c = c.sort_values("2025")
idx = range(len(c))
ax.barh([i + 0.2 for i in idx], c["2025"], height=0.4, color=TEAL, label="2025")
ax.barh([i - 0.2 for i in idx], c["2024"], height=0.4, color=GREY, label="2024")
ax.set_yticks(list(idx), c.index)
ax.set_title("CA par catégorie (M€)")
ax.legend(frameon=False, loc="lower right")

ax = fig.add_subplot(gs[2, 3:])
w = v.groupby(["an", "canal"]).montant_ht.sum().unstack()
w = w.div(w.sum(1), axis=0) * 100
ax.bar(["2024", "2025"], w["Magasin"], color=GREY, label="Magasin")
ax.bar(["2024", "2025"], w["Web"], bottom=w["Magasin"], color=BLUE, label="Web")
for i, (mag, web_) in enumerate(zip(w["Magasin"], w["Web"])):
    ax.text(i, mag + web_ / 2, f"{web_:.0f} %", ha="center", color="white", fontweight="bold")
ax.set_title("Répartition du CA par canal (%)")
ax.legend(frameon=False, loc="lower right", fontsize=8)
fig.savefig(OUT / "page1_vue_ensemble.png", dpi=110)
plt.close(fig)

# ------------------------------------------------------------------ page 2
fig = plt.figure(figsize=(13.3, 7.5))
header(fig, "Rentabilité")
gs = fig.add_gridspec(2, 2, top=0.9, bottom=0.07, left=0.06, right=0.98, hspace=0.4, wspace=0.25)
ax = fig.add_subplot(gs[0, 0])
mc = pd.DataFrame({"2024": y24.groupby("categorie").apply(lambda g: g.marge.sum() / g.montant_ht.sum()),
                   "2025": y25.groupby("categorie").apply(lambda g: g.marge.sum() / g.montant_ht.sum())}) * 100
mc = mc.sort_values("2025")
idx = range(len(mc))
ax.barh([i - 0.2 for i in idx], mc["2024"], height=0.4, color=GREY, label="2024")
ax.barh([i + 0.2 for i in idx], mc["2025"], height=0.4, color=[RED if c == "Électroménager" else TEAL for c in mc.index], label="2025")
ax.set_yticks(list(idx), mc.index)
ax.set_title("Marge % par catégorie — 2025 vs 2024")
ax.legend(frameon=False, loc="lower right")
ax.text(mc.loc["Électroménager", "2025"] + 1, list(mc.index).index("Électroménager") + 0.2, "÷2 : remises 10-20 %", color=RED, va="center", fontsize=8)

ax = fig.add_subplot(gs[0, 1])
rm = v.groupby(["an", "mois", "categorie"]).apply(lambda g: pd.Series({"remise": g.taux_remise.mean() * 100, "marge": g.marge.sum() / g.montant_ht.sum() * 100})).reset_index()
for cat, col in [("Électroménager", RED), ("High-Tech", BLUE), ("Cuisine", AMBER), ("Mobilier", TEAL), ("Décoration", "#7C3AED")]:
    g = rm[rm.categorie == cat]
    ax.scatter(g.remise, g.marge, s=18, color=col, alpha=0.8, label=cat)
ax.set_xlabel("Remise moyenne (%)")
ax.set_ylabel("Marge (%)")
ax.set_title("Remise vs marge (un point = une catégorie × un mois)")
ax.legend(frameon=False, fontsize=7.5, ncol=2)

ax = fig.add_subplot(gs[1, :])
ax.axis("off")
t = y25.groupby(["produit", "categorie"]).agg(ca=("montant_ht", "sum"), marge=("marge", "sum"), ret=("est_retourne", "mean")).reset_index()
t["marge_pct"] = t.marge / t.ca
t = t.sort_values("ca", ascending=False).head(8)
cells = [[i + 1, r.produit, r.categorie, euros(r.ca), f"{r.marge_pct:.1%}", f"{r.ret:.1%}"] for i, r in enumerate(t.itertuples())]
tb = ax.table(cellText=cells, colLabels=["Rang", "Produit", "Catégorie", "CA 2025", "Marge %", "Taux de retour"], loc="upper center",
              cellLoc="left", colWidths=[0.06, 0.26, 0.18, 0.14, 0.12, 0.14])
tb.auto_set_font_size(False)
tb.set_fontsize(9)
tb.scale(1, 1.45)
for (r_, c_), cell in tb.get_celld().items():
    cell.set_edgecolor("#E2E8F0")
    if r_ == 0:
        cell.set_facecolor(TEAL)
        cell.set_text_props(color="white", fontweight="bold")
    elif c_ == 5 and float(cells[r_ - 1][5].rstrip("%")) > 8:
        cell.set_text_props(color=RED, fontweight="bold")
ax.set_title("Top 8 produits par CA — 2025 (retours > 8 % en rouge)", loc="left")
fig.savefig(OUT / "page2_rentabilite.png", dpi=110)
plt.close(fig)

# ------------------------------------------------------------------ page 3
fig = plt.figure(figsize=(13.3, 7.5))
header(fig, "Magasins & objectifs")
gs = fig.add_gridspec(2, 2, top=0.9, bottom=0.08, left=0.1, right=0.98, hspace=0.4, wspace=0.25)
v["date_mois"] = v.date.dt.to_period("M").dt.to_timestamp()
reel = v.groupby(["id_magasin", "magasin", "date_mois"]).montant_ht.sum().reset_index()
x = obj.merge(reel, on=["id_magasin", "date_mois"])
x25 = x[x.date_mois.dt.year == 2025]
att = (x25.groupby("magasin").montant_ht.sum() / x25.groupby("magasin").objectif_ca.sum()).sort_values()
ax = fig.add_subplot(gs[:, 0])
cols = [GREEN if a >= 1 else AMBER if a >= 0.95 else RED for a in att]
ax.barh(att.index, att.values * 100, color=cols)
ax.axvline(100, color=INK, lw=1, ls="--")
ax.set_xlim(60, 115)
ax.set_title("Atteinte de l'objectif CA 2025 par magasin (%)")
for i, a in enumerate(att.values):
    ax.text(a * 100 + 0.5, i, f"{a:.0%}", va="center", fontsize=8)

ax = fig.add_subplot(gs[0, 1])
li = x[x.magasin == "Lille"].sort_values("date_mois")
ax.plot(li.date_mois, li.montant_ht / 1e3, color=RED, lw=2, label="Réalisé")
ax.plot(li.date_mois, li.objectif_ca / 1e3, color=INK, lw=1.2, ls="--", label="Objectif")
ax.axvline(pd.Timestamp("2025-04-01"), color=GREY, lw=1)
ax.text(pd.Timestamp("2025-04-10"), ax.get_ylim()[1] * 0.92, "ouverture d'un\nconcurrent", fontsize=8, color="#475569", va="top")
ax.set_title("Lille — réalisé vs objectif (k€)")
ax.legend(frameon=False, fontsize=8)

ax = fig.add_subplot(gs[1, 1])
fm = y25.groupby("format").apply(lambda g: pd.Series({"ca_mag": g.montant_ht.sum() / g.id_magasin.nunique() / 1e6})).sort_values("ca_mag")
ax.barh(fm.index, fm.ca_mag, color=BLUE)
ax.set_title("CA moyen par magasin selon le format (M€, 2025)")
fig.savefig(OUT / "page3_magasins.png", dpi=110)
plt.close(fig)
print("Maquettes générées dans", OUT)
