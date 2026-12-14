"""KPI v2 (après revue indépendante) — références janv.-août 2017 et cibles par règles explicites.
Calculé sur le modèle issu de l'ETL. Usage : python3 -I kpi_v2.py <dossier_modele>"""
import sys, json
import numpy as np
import pandas as pd

M = sys.argv[1]
fc = pd.read_csv(f"{M}/fact_commande.csv", parse_dates=["date_achat", "date_livraison", "date_promise", "date_limite_max", "remise_transporteur"])
fv = pd.read_csv(f"{M}/fact_commande_vendeur.csv")
REF = "Référence 2017"
R = {}
ref_all = fc[fc.periode == REF]
r = ref_all[ref_all.livree_valide]
crit = set(pd.read_csv(f"{M}/dim_route.csv").query("route_critique").route)

R["N commandes réf"] = len(ref_all)
R["N livrées réf"] = len(r)
R["Non livrées réf (survivance K1)"] = ref_all[~ref_all.livree_valide].statut.value_counts().to_dict()
R["K1 % à l'heure"] = (1 - r.en_retard.mean()) * 100
mon = r.groupby("mois_achat").en_retard.mean().rsub(1).mul(100)
R["K1 mensuel"] = mon.round(2).to_dict()
R["K2 retard moyen (j)"] = r.loc[r.en_retard == 1, "retard_jours"].mean()
R["K3 marge médiane (j) toutes routes"] = r.marge_promesse_jours.median()
nc = r[~r.route_principale.isin(crit)]
R["K3 marge médiane (j) hors routes critiques"] = nc.marge_promesse_jours.median()
for s in ["seg_validation_j", "seg_vendeur_j", "seg_transport_j", "delai_promis_j"]:
    R[f"K4 {s} médiane"] = r[s].median()
R["K4 marge (médiane des marges par commande, j)"] = (r.delai_promis_j - r.delai_reel_j).median()

rv = fv[(fv.periode == REF) & (fv.livree_valide == True) & fv.remise_tardive.notna()]
R["K5 % remise à temps"] = (1 - rv.remise_tardive.mean()) * 100
nmois = ref_all.mois_achat.nunique()
seuil = 2 * nmois
sv = rv.groupby("id_vendeur").agg(n=("id_commande", "size"), lh=("remise_tardive", "mean"))
act = sv[sv.n >= seuil]
R["K6 seuil activité (couples)"] = seuil
R["K6 vendeurs actifs"] = len(act)
R["K6 % zone rouge"] = (act.lh > 0.20).mean() * 100

rc = fv[(fv.periode == REF) & (fv.livree_valide == True)]
R["K7 routes critiques"] = sorted(crit)
R["K7 volume routes critiques"] = int(rc.route_critique.sum())
R["K7 % retard routes critiques"] = rc[rc.route_critique].en_retard.mean() * 100
R["K7 % retard réseau"] = rc.en_retard.mean() * 100

g = r.groupby("route_principale").agg(n=("id_commande", "size"), p90=("retard_jours", lambda x: x.quantile(.9)))
g = g[g.n >= 100]
R["K8 routes évaluées (>=100)"] = len(g)
R["K8 routes sous-promises (P90 retard > 0)"] = sorted(g[g.p90 > 0].index)
R["K8 routes raccourcissables (P90 retard <= -7 j)"] = len(g[g.p90 <= -7])
R["K8 part volume raccourcissable"] = r.route_principale.isin(g[g.p90 <= -7].index).mean() * 100

a = r[r.note_avis.notna()]
R["K9 % avis négatifs"] = a.avis_negatif.mean() * 100
late = a[a.en_retard == 1]; ont = a[a.en_retard == 0]
R["K10 % négatifs | retard"] = late.avis_negatif.mean() * 100
R["K10a part avis avant livraison | retard"] = late.avis_avant_livraison.mean() * 100
R["K10a % négatifs | retard, avis avant livraison"] = late[late.avis_avant_livraison == 1].avis_negatif.mean() * 100
R["K10c % négatifs | retard, avis après livraison"] = late[late.avis_avant_livraison == 0].avis_negatif.mean() * 100
R["K10b % négatifs | à l'heure"] = ont.avis_negatif.mean() * 100
R["K10 nb retards avec avis (réf)"] = len(late)
R["K11 note moyenne"] = a.note_avis.mean()

for th in [0, 1]:
    s_ = ref_all[ref_all.retard_remise_max_j.notna()].copy()
    s_["sig"] = s_.retard_remise_max_j > th
    d_ = s_[s_.livree_valide]
    k = f"K12 seuil >{th} j"
    R[f"{k} part commandes signalées"] = s_.sig.mean() * 100
    R[f"{k} précision P(retard|signal)"] = d_[d_.sig].en_retard.mean() * 100
    R[f"{k} P(retard|pas signal)"] = d_[~d_.sig].en_retard.mean() * 100
    R[f"{k} lift"] = d_[d_.sig].en_retard.mean() / d_[~d_.sig].en_retard.mean()
    R[f"{k} couverture P(signal|retard)"] = d_[d_.en_retard == 1].sig.mean() * 100
    R[f"{k} signalées non livrées"] = int((s_.sig & ~s_.livree_valide).sum())
    dl = d_[d_.sig & (d_.en_retard == 1)]
    R[f"{k} anticipation médiane date limite->promise (j)"] = ((dl.date_promise - dl.date_limite_max).dt.total_seconds() / 86400).median()
    R[f"{k} anticipation médiane remise réelle->promise (j)"] = ((dl.date_promise - dl.remise_transporteur).dt.total_seconds() / 86400).median()

v = fc[fc.date_achat.between("2017-01-01", "2017-12-31 23:59:59")].groupby("mois_achat").size()
x = np.arange(len(v)); b = np.polyfit(x, v.values, 1)
idx = v.values / np.polyval(b, x)
R["K13 indice désaisonnalisé (volume / tendance) 2017"] = dict(zip(v.index, np.round(idx, 2)))
lr = fc[fc.livree_valide & fc.date_achat.between("2017-01-01", "2017-12-31 23:59:59")].groupby("mois_achat").en_retard.mean().mul(100)
R["K13 % retard par mois 2017"] = lr.round(1).to_dict()

# ---- Cibles (règles explicites, calculées uniquement sur la référence) ----
red = 0.25
C = {}
C["O1 K1 cible"] = 100 - (100 - R["K1 % à l'heure"]) * (1 - red)
C["O1 K1 plancher mensuel"] = float(np.percentile(mon.values, 25))
C["O3 K5 cible"] = 100 - (100 - R["K5 % remise à temps"]) * (1 - red)
C["O3 K6 cible"] = R["K6 % zone rouge"] * (1 - red)
C["O4 K7 cible"] = (R["K7 % retard routes critiques"] + R["K7 % retard réseau"]) / 2
C["O5 K10 cible"] = R["K10 % négatifs | retard"] * (1 - red)
C["O2 K3 cible (hors routes critiques)"] = R["K3 marge médiane (j) hors routes critiques"] - 3
lt = (100 - C["O1 K1 cible"]) / 100
C["OG K9 cible (dérivée de O1)"] = lt * R["K10 % négatifs | retard"] + (1 - lt) * R["K10b % négatifs | à l'heure"]
C["OG K9 cible (dérivée de O1 et O5)"] = lt * C["O5 K10 cible"] + (1 - lt) * R["K10b % négatifs | à l'heure"]

def rnd(z):
    if isinstance(z, (float, np.floating)): return round(float(z), 2)
    if isinstance(z, dict): return {k: rnd(w) for k, w in z.items()}
    return z
out = {"references": rnd(R), "cibles": rnd(C)}
json.dump(out, open(f"{M}/kpi_v2_reference.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for sec in out:
    print("=====", sec)
    for k, w in out[sec].items(): print(f"{k}: {w}")
