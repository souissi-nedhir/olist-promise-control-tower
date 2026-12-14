"""Étape 6 — Contrôles qualité APRÈS transformation (réconciliation brut <-> modèle + KPI).
Usage : python3 -I qc_post.py <dossier_raw> <dossier_modele>"""
import sys
import pandas as pd

RAW, M = sys.argv[1], sys.argv[2]
fc = pd.read_csv(f"{M}/fact_commande.csv", parse_dates=["date_achat", "date_livraison", "date_promise", "date_limite_max"])
fv = pd.read_csv(f"{M}/fact_commande_vendeur.csv")
items = pd.read_csv(f"{RAW}/olist_order_items_dataset.csv")
orders = pd.read_csv(f"{RAW}/olist_orders_dataset.csv")
reviews = pd.read_csv(f"{RAW}/olist_order_reviews_dataset.csv")
sellers = pd.read_csv(f"{RAW}/olist_sellers_dataset.csv")
res = []
def chk(nom, attendu, obtenu, tol=0.0):
    ok = abs(attendu - obtenu) <= tol if isinstance(attendu, (int, float)) else attendu == obtenu
    res.append(dict(controle=nom, attendu=attendu, obtenu=obtenu, statut="OK" if ok else "ÉCHEC"))

chk("Lignes fact_commande = commandes brutes", len(orders), len(fc))
chk("Clé id_commande unique", 0, int(fc.id_commande.duplicated().sum()))
chk("Lignes fact_commande_vendeur = couples (commande, vendeur) bruts", int(items.groupby(["order_id", "seller_id"]).ngroups), len(fv))
chk("Clé (commande, vendeur) unique", 0, int(fv.duplicated(["id_commande", "id_vendeur"]).sum()))
chk("Somme des prix conservée (BRL)", round(items.price.sum(), 2), round(fc.valeur_articles.sum(), 2), 0.01)
chk("Somme du fret conservée (BRL)", round(items.freight_value.sum(), 2), round(fc.valeur_fret.sum(), 2), 0.01)
chk("Somme des prix conservée au grain commande x vendeur", round(items.price.sum(), 2), round(fv.valeur_articles.sum(), 2), 0.01)
chk("Commandes avec avis = commandes distinctes dans reviews", int(reviews.order_id.nunique()), int(fc.note_avis.notna().sum()))
chk("Livrée valide sans date de livraison", 0, int((fc.livree_valide & fc.date_livraison.isna()).sum()))
chk("Vendeurs inconnus dans fact_commande_vendeur", 0, int((~fv.id_vendeur.isin(sellers.seller_id)).sum()))
chk("en_retard renseigné pour toutes les livrées valides", int(fc.livree_valide.sum()), int(fc.loc[fc.livree_valide, "en_retard"].notna().sum()))
chk("Note d'avis dans [1,5]", True, bool(fc.note_avis.dropna().between(1, 5).all()))
chk("Segments K4 sans valeur négative", True, bool((fc[["seg_validation_j", "seg_vendeur_j", "seg_transport_j"]].min() >= 0).all()))

# Recalcul des KPI de référence 2017 depuis le modèle (doit égaler l'étape 5)
r = fc[(fc.periode == "Référence 2017") & fc.livree_valide]
rv = fv[(fv.periode == "Référence 2017") & (fv.livree_valide == True) & fv.remise_tardive.notna()]
k = {}
k["K1 % à l'heure"] = (1 - r.en_retard.mean()) * 100
k["K3 marge médiane"] = r.marge_promesse_jours.median()
k["K5 % remise à temps"] = (1 - rv.remise_tardive.mean()) * 100
sv = rv.groupby("id_vendeur").agg(n=("id_commande", "size"), lh=("remise_tardive", "mean"))
k["K6 % zone rouge (>=16 couples)"] = (sv[sv.n >= 16].lh > 0.2).mean() * 100
rc = fv[(fv.periode == "Référence 2017") & (fv.livree_valide == True)]
k["K7 % retard routes critiques"] = rc[rc.route_critique].en_retard.mean() * 100
a = r[r.note_avis.notna()]
k["K9 % avis négatifs"] = a.avis_negatif.mean() * 100
k["K10 % négatifs | retard"] = a[a.en_retard == 1].avis_negatif.mean() * 100
x = r[r.signal_remise_tardive.notna()]
k["K12 précision"] = x[x.signal_remise_tardive == 1].en_retard.mean() * 100
k["K12 couverture"] = x[x.en_retard == 1].signal_remise_tardive.mean() * 100
# Valeurs attendues = calcul indépendant sur les CSV bruts (kpi_check.py, janv.-août 2017) ; K6/K7 = kpi_v2
etape5 = {"K1 % à l'heure": 96.5, "K3 marge médiane": 14.0, "K5 % remise à temps": 91.32, "K6 % zone rouge (>=16 couples)": 15.31,
          "K7 % retard routes critiques": 8.05, "K9 % avis négatifs": 10.59, "K10 % négatifs | retard": 57.84,
          "K12 précision": 12.3, "K12 couverture": 30.3}
for n, v in k.items():
    chk(f"Recalcul {n} (attendu {etape5[n]})", etape5[n], round(v, 2), 0.3)

out = pd.DataFrame(res)
out.to_csv(f"{M}/controles_qualite_apres.csv", index=False)
print(out.to_string())
print("\nÉCHECS :", (out.statut != "OK").sum())
