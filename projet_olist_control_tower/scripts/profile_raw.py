"""Étape 6 — Profilage des données brutes (contrôles AVANT transformation).
Usage : python3 -I profile_raw.py <dossier_raw> <dossier_sortie>"""
import sys, json
import pandas as pd
import numpy as np

RAW, OUT = sys.argv[1], sys.argv[2]
T = {
    "orders": ("olist_orders_dataset.csv", ["order_id"]),
    "order_items": ("olist_order_items_dataset.csv", ["order_id", "order_item_id"]),
    "order_payments": ("olist_order_payments_dataset.csv", ["order_id", "payment_sequential"]),
    "order_reviews": ("olist_order_reviews_dataset.csv", ["review_id", "order_id"]),
    "customers": ("olist_customers_dataset.csv", ["customer_id"]),
    "sellers": ("olist_sellers_dataset.csv", ["seller_id"]),
    "products": ("olist_products_dataset.csv", ["product_id"]),
    "geolocation": ("olist_geolocation_dataset.csv", None),
    "category_translation": ("product_category_name_translation.csv", ["product_category_name"]),
}
df = {k: pd.read_csv(f"{RAW}/{f}") for k, (f, _) in T.items()}
rep = {"tables": {}, "relations": {}, "anomalies": {}}

for k, (f, key) in T.items():
    d = df[k]
    info = {"fichier": f, "lignes": len(d), "colonnes": d.shape[1],
            "doublons_lignes_completes": int(d.duplicated().sum()),
            "manquants": {c: int(n) for c, n in d.isna().sum().items() if n > 0}}
    if key:
        info["cle_candidate"] = key
        info["cle_unique"] = bool(not d.duplicated(key).any())
        info["doublons_cle"] = int(d.duplicated(key).sum())
    rep["tables"][k] = info

def orphans(child, ck, parent, pk):
    return int((~df[child][ck].isin(df[parent][pk])).sum())

R = [("order_items", "order_id", "orders", "order_id"), ("order_payments", "order_id", "orders", "order_id"),
     ("order_reviews", "order_id", "orders", "order_id"), ("orders", "customer_id", "customers", "customer_id"),
     ("order_items", "seller_id", "sellers", "seller_id"), ("order_items", "product_id", "products", "product_id"),
     ("products", "product_category_name", "category_translation", "product_category_name")]
for c, ck, p, pk in R:
    rep["relations"][f"{c}.{ck} -> {p}.{pk}"] = {"orphelins": orphans(c, ck, p, pk)}
rep["relations"]["orders sans article"] = int((~df["orders"].order_id.isin(df["order_items"].order_id)).sum())
rep["relations"]["orders sans paiement"] = int((~df["orders"].order_id.isin(df["order_payments"].order_id)).sum())
rep["relations"]["orders sans avis"] = int((~df["orders"].order_id.isin(df["order_reviews"].order_id)).sum())
rep["relations"]["clients (customer_id) par customer_unique_id >1"] = int((df["customers"].groupby("customer_unique_id").size() > 1).sum())

# Anomalies métier
o = df["orders"].copy()
D = ["order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date", "order_delivered_customer_date", "order_estimated_delivery_date"]
for c in D: o[c] = pd.to_datetime(o[c])
A = rep["anomalies"]
A["delivered_sans_date_livraison"] = int(((o.order_status == "delivered") & o.order_delivered_customer_date.isna()).sum())
A["non_delivered_avec_date_livraison"] = int(((o.order_status != "delivered") & o.order_delivered_customer_date.notna()).sum())
A["validation_avant_achat"] = int((o.order_approved_at < o.order_purchase_timestamp).sum())
A["remise_transporteur_avant_validation"] = int((o.order_delivered_carrier_date < o.order_approved_at).sum())
A["remise_transporteur_avant_achat"] = int((o.order_delivered_carrier_date < o.order_purchase_timestamp).sum())
A["livraison_avant_remise_transporteur"] = int((o.order_delivered_customer_date < o.order_delivered_carrier_date).sum())
A["promis_avant_achat"] = int((o.order_estimated_delivery_date < o.order_purchase_timestamp.dt.normalize()).sum())
dl = (o.order_delivered_customer_date - o.order_purchase_timestamp).dt.days
A["delai_livraison_jours_quantiles"] = {str(q): float(dl.quantile(q)) for q in [0.5, 0.9, 0.99, 1.0]}
A["delai_livraison_sup_60j"] = int((dl > 60).sum())
A["periode_achat"] = [str(o.order_purchase_timestamp.min()), str(o.order_purchase_timestamp.max())]
it = df["order_items"]
A["prix_quantiles"] = {str(q): float(it.price.quantile(q)) for q in [0.5, 0.99, 1.0]}
A["fret_zero"] = int((it.freight_value == 0).sum())
p = df["order_payments"]
A["paiement_valeur_zero"] = int((p.payment_value == 0).sum())
A["paiement_type_not_defined"] = int((p.payment_type == "not_defined").sum())
it_tot = it.groupby("order_id").apply(lambda x: (x.price + x.freight_value).sum(), include_groups=False)
pay_tot = p.groupby("order_id").payment_value.sum()
gap = (pay_tot - it_tot).dropna().abs()
A["ecart_paiement_vs_articles_sup_1BRL"] = int((gap > 1).sum())
r = df["order_reviews"]
A["avis_par_commande_>1"] = int((r.groupby("order_id").size() > 1).sum())
A["review_id_partage_entre_commandes"] = int((r.groupby("review_id").order_id.nunique() > 1).sum())
A["avis_score_distribution"] = {int(k): int(v) for k, v in r.review_score.value_counts().sort_index().items()}
A["avis_commentaire_present_pct"] = round(r.review_comment_message.notna().mean() * 100, 1)
pr = df["products"]
A["produits_sans_categorie"] = int(pr.product_category_name.isna().sum())
A["categories_sans_traduction"] = sorted(set(pr.product_category_name.dropna()) - set(df["category_translation"].product_category_name))
g = df["geolocation"]
A["geo_lignes"] = len(g)
A["geo_doublons_complets"] = int(g.duplicated().sum())
A["geo_prefixes_uniques"] = int(g.geolocation_zip_code_prefix.nunique())
A["geo_points_par_prefixe_median"] = float(g.groupby("geolocation_zip_code_prefix").size().median())
# Brésil approx : lat -33.8..5.3, lng -73.99..-34.8
out_br = ~g.geolocation_lat.between(-33.8, 5.3) | ~g.geolocation_lng.between(-74.0, -34.7)
A["geo_points_hors_bresil"] = int(out_br.sum())
A["geo_prefixe_multi_etats"] = int((g.groupby("geolocation_zip_code_prefix").geolocation_state.nunique() > 1).sum())
cz = df["customers"].customer_zip_code_prefix
A["clients_prefixe_absent_geo"] = int((~cz.isin(g.geolocation_zip_code_prefix)).sum())
sz = df["sellers"].seller_zip_code_prefix
A["vendeurs_prefixe_absent_geo"] = int((~sz.isin(g.geolocation_zip_code_prefix)).sum())
A["statuts_commande"] = o.order_status.value_counts().to_dict()

with open(f"{OUT}/profil_brut.json", "w", encoding="utf-8") as fh:
    json.dump(rep, fh, ensure_ascii=False, indent=1, default=str)
print(json.dumps(rep, ensure_ascii=False, indent=1, default=str))
