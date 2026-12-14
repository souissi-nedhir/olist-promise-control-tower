"""Étape 9 — Prépare les données compactes (colonnes) intégrées au tableau de bord HTML.
Usage : python3 -I build_dashboard_data.py <dossier_modele> <sortie.json>"""
import sys, json
import numpy as np
import pandas as pd

M, OUT = sys.argv[1], sys.argv[2]
fc = pd.read_csv(f"{M}/fact_commande.csv")
fv = pd.read_csv(f"{M}/fact_commande_vendeur.csv")
ref = json.load(open(f"{M}/kpi_v2_reference.json", encoding="utf-8"))
crit = sorted(pd.read_csv(f"{M}/dim_route.csv").query("route_critique").route)

keep = ["Référence 2017", "Contexte S2 2017", "Objectif 2018"]
fc = fc[fc.periode.isin(keep)].copy()
fv = fv[fv.periode.isin(keep)].copy()
months = sorted(fc.mois_achat.unique())
states = sorted(fc.etat_client.dropna().unique())
cats = fc.categorie_principale.fillna("unknown").value_counts().index.tolist()
routes = sorted(set(fc.route_principale.dropna()) | set(fv.route.dropna()))
sellers = fv.id_vendeur.value_counts().index.tolist()
statuts = sorted(fc.statut.unique())

def code(s, vocab):
    m = {v: i for i, v in enumerate(vocab)}
    return [m.get(x, -1) if isinstance(x, str) else -1 for x in s]

def num(s, scale=10):
    return [None if pd.isna(x) else int(round(float(x) * scale)) for x in s]

def b(s):
    return [None if pd.isna(x) else int(bool(x)) for x in s]

fc["categorie_principale"] = fc.categorie_principale.fillna("unknown")
cat_of = dict(zip(fc.id_commande, fc.categorie_principale))
O = {
    "p": code(fc.periode, keep), "m": code(fc.mois_achat, months), "st": code(fc.etat_client, states),
    "c": code(fc.categorie_principale, cats), "s": code(fc.statut, statuts), "lv": b(fc.livree_valide),
    "late": b(fc.en_retard), "rj": num(fc.retard_jours, 1), "dp": num(fc.delai_promis_j), "dr": num(fc.delai_reel_j),
    "sv": num(fc.seg_validation_j, 100), "sn": num(fc.seg_vendeur_j), "sp": num(fc.seg_transport_j),
    "n": num(fc.note_avis, 1), "pre": b(fc.avis_avant_livraison),
    "s0": b(fc.retard_remise_max_j.where(fc.retard_remise_max_j.isna(), fc.retard_remise_max_j > 0)),
    "s1": b(fc.retard_remise_max_j.where(fc.retard_remise_max_j.isna(), fc.retard_remise_max_j > 1)),
    "r": code(fc.route_principale, routes), "id": [x[:8] for x in fc.id_commande],
}
V = {
    "o": [int(x) for x in fv.id_commande.map(dict(zip(fc.id_commande, range(len(fc)))))],
    "v": code(fv.id_vendeur, sellers), "p": code(fv.periode, keep), "m": code(fv.mois_achat, months),
    "st": code(fv.etat_client, states), "c": code(fv.id_commande.map(cat_of), cats), "r": code(fv.route, routes),
    "lt": b(fv.remise_tardive), "rr": num(fv.retard_remise_j), "lv": b(fv.livree_valide), "late": b(fv.en_retard),
    "n": num(fv.note_avis, 1),
}
sv = pd.read_csv(f"{M}/dim_vendeur.csv").set_index("id_vendeur")
journal = pd.read_csv(f"{M}/journal_etl.csv").fillna("")
qc = pd.read_csv(f"{M}/controles_qualite_apres.csv").astype(str)
D = {
    "dict": {"periodes": keep, "mois": months, "etats": states, "categories": cats, "routes": routes,
             "statuts": statuts, "vendeurs": [s[:8] for s in sellers],
             "vendeur_etat": [sv.etat.get(s, "") for s in sellers], "routes_critiques": crit},
    "o": O, "v": V, "ref": ref,
    "journal": journal.to_dict("records"), "qc": qc.to_dict("records"),
}
json.dump(D, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("commandes", len(fc), "couples", len(fv), "taille Mo", round(len(json.dumps(D, separators=(",", ":"))) / 1e6, 2))
