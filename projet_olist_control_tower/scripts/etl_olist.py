"""ETL Olist — Projet « Promise-to-Experience Control Tower » (GIMSI étape 6).
Extract : 9 CSV bruts -> Transform : nettoyage + règles de calcul (étape 5) -> Load : schéma en étoile (CSV + SQLite).
Usage : python3 -I etl_olist.py <dossier_raw> <dossier_sortie>
Reproductible : aucune donnée aléatoire, aucune dépendance réseau. Chaque règle est tracée dans journal_etl.csv."""
import sys, sqlite3, json
import pandas as pd
import numpy as np

RAW, OUT = sys.argv[1], sys.argv[2]
REF = ("2017-01-01", "2017-09-01")      # période de référence = mêmes mois que l'objectif (revue indépendante)
CTX = ("2017-09-01", "2018-01-01")      # contexte saisonnier (pic de fin d'année), hors référence
OBJ = ("2018-01-01", "2018-09-01")      # période d'objectif
LOG = []

def log(etape, regle, table, avant, apres, justification):
    LOG.append(dict(etape=etape, regle=regle, table=table, lignes_avant=avant, lignes_apres=apres,
                    impact=avant - apres if isinstance(avant, (int, np.integer)) else "", justification=justification))

# ---------------- EXTRACT ----------------
rd = lambda f, **k: pd.read_csv(f"{RAW}/{f}", **k)
D = ["order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
     "order_delivered_customer_date", "order_estimated_delivery_date"]
orders = rd("olist_orders_dataset.csv", parse_dates=D)
items = rd("olist_order_items_dataset.csv", parse_dates=["shipping_limit_date"])
reviews = rd("olist_order_reviews_dataset.csv", parse_dates=["review_creation_date", "review_answer_timestamp"])
customers = rd("olist_customers_dataset.csv", dtype={"customer_zip_code_prefix": str})
sellers = rd("olist_sellers_dataset.csv", dtype={"seller_zip_code_prefix": str})
products = rd("olist_products_dataset.csv")
transl = rd("product_category_name_translation.csv")
geo = rd("olist_geolocation_dataset.csv", dtype={"geolocation_zip_code_prefix": str})
for n, t in [("orders", orders), ("order_items", items), ("order_reviews", reviews), ("customers", customers),
             ("sellers", sellers), ("products", products), ("geolocation", geo)]:
    log("E", "Lecture du fichier brut", n, len(t), len(t), "Extraction sans modification")

# ---------------- TRANSFORM ----------------
o = orders.copy()
n0 = len(o)
# T1 périmètre temporel (on garde tout, on étiquette)
p = o.order_purchase_timestamp
o["periode"] = np.select([(p >= REF[0]) & (p < REF[1]), (p >= CTX[0]) & (p < CTX[1]), (p >= OBJ[0]) & (p < OBJ[1])],
                         ["Référence 2017", "Contexte S2 2017", "Objectif 2018"], "Hors périmètre")
o["mois_achat"] = p.dt.to_period("M").astype(str)
log("T1", "Étiquette de période (mois d'achat) : référence janv.-août 2017, contexte sept.-déc. 2017, objectif janv.-août 2018 ; 2016 et sept.-oct. 2018 hors périmètre", "orders",
    n0, int((o.periode != "Hors périmètre").sum()), "Référence sur les mêmes mois que l'objectif pour neutraliser la saisonnalité (pic de novembre) ; mois quasi vides exclus")

# T2 dates incohérentes
bad_carrier = o.order_delivered_carrier_date < o.order_purchase_timestamp
o["flag_remise_avant_achat"] = bad_carrier
o["remise_transporteur"] = o.order_delivered_carrier_date.where(~bad_carrier)
log("T2", "Date de remise au transporteur antérieure à l'achat -> date invalidée (NaN)", "orders",
    int(o.order_delivered_carrier_date.notna().sum()), int(o.remise_transporteur.notna().sum()),
    "Impossible physiquement ; erreur de saisie probable")
o["flag_remise_avant_validation"] = (o.remise_transporteur < o.order_approved_at)
log("T2", "Remise antérieure à la validation -> conservée, signalée, exclue du segment 'vendeur' de K4", "orders",
    int(o.flag_remise_avant_validation.sum()), int(o.flag_remise_avant_validation.sum()),
    "Plausible si la validation du paiement est enregistrée en retard ; la date de remise reste utilisable pour K5")
o["flag_livraison_avant_remise"] = o.order_delivered_customer_date < o.remise_transporteur
log("T2", "Livraison antérieure à la remise -> conservée, signalée, exclue du segment 'transport' de K4", "orders",
    int(o.flag_livraison_avant_remise.sum()), int(o.flag_livraison_avant_remise.sum()), "Incohérence de dates isolée")

# T3 population livrée valide
o["livree_valide"] = (o.order_status == "delivered") & o.order_delivered_customer_date.notna()
log("T3", "Population 'livrée' = statut delivered ET date de livraison renseignée", "orders",
    int((o.order_status == "delivered").sum()), int(o.livree_valide.sum()),
    "8 commandes delivered sans date ; 6 non-delivered avec date restent exclues (le statut prime)")

# T4 mesures commande
day = lambda x: x.dt.normalize()
dd = lambda a, b: (a - b).dt.total_seconds() / 86400
L = o.livree_valide
o["en_retard"] = np.where(L, day(o.order_delivered_customer_date) > o.order_estimated_delivery_date, np.nan)
o["retard_jours"] = np.where(L, (day(o.order_delivered_customer_date) - o.order_estimated_delivery_date).dt.days, np.nan)
o["marge_promesse_jours"] = -o["retard_jours"]
o["delai_promis_j"] = dd(o.order_estimated_delivery_date, o.order_purchase_timestamp)
o["delai_reel_j"] = np.where(L, dd(o.order_delivered_customer_date, o.order_purchase_timestamp), np.nan)
seg_val = dd(o.order_approved_at, o.order_purchase_timestamp)
seg_ven = dd(o.remise_transporteur, o.order_approved_at)
seg_tra = dd(o.order_delivered_customer_date, o.remise_transporteur)
o["seg_validation_j"] = seg_val.where(seg_val >= 0)
o["seg_vendeur_j"] = seg_ven.where(seg_ven >= 0)
o["seg_transport_j"] = seg_tra.where(seg_tra >= 0)
o["flag_delai_sup_60j"] = o.delai_reel_j > 60
log("T4", "Délais > 60 j conservés et signalés (pas supprimés)", "orders", int(o.flag_delai_sup_60j.sum()),
    int(o.flag_delai_sup_60j.sum()), "Expériences client réelles ; les indicateurs reposent sur des médianes ou des taux")

# T5 avis : 1 par commande (le plus récent répondu)
r = reviews.sort_values(["order_id", "review_answer_timestamp"])
r1 = r.drop_duplicates("order_id", keep="last")
log("T5", "Un avis par commande = le plus récemment répondu", "order_reviews", len(reviews), len(r1),
    "547 commandes ont plusieurs avis ; évite le double comptage dans K9-K11")
o = o.merge(r1[["order_id", "review_score", "review_creation_date", "review_answer_timestamp"]], on="order_id", how="left")
o["avis_negatif"] = np.where(o.review_score.notna(), o.review_score <= 2, np.nan)
o["avis_avant_livraison"] = np.where(o.review_score.notna() & o.order_delivered_customer_date.notna(),
                                     o.review_creation_date < o.order_delivered_customer_date.dt.normalize(), np.nan)
log("T5", "Indicateur avis_avant_livraison (enquête créée avant la livraison effective)", "orders",
    int(o.review_score.notna().sum()), int(o.review_score.notna().sum()),
    "74,5 % des avis des commandes en retard sont créés avant livraison (revue indépendante) : K10 est éclaté")
o["a_commentaire"] = o.order_id.isin(r1.loc[r1.review_comment_message.notna(), "order_id"])

# T6 produits & catégories
pr = products.copy()
extra = pd.DataFrame({"product_category_name": ["pc_gamer", "portateis_cozinha_e_preparadores_de_alimentos"],
                      "product_category_name_english": ["pc_gamer", "portable_kitchen_and_food_preparers"]})
transl = pd.concat([transl, extra], ignore_index=True)
log("T6", "Ajout manuel de 2 traductions de catégories manquantes", "category_translation", 71, 73, "13 produits sinon sans libellé")
pr = pr.merge(transl, on="product_category_name", how="left")
pr["categorie"] = pr.product_category_name_english.fillna("unknown")
log("T6", "Produits sans catégorie -> 'unknown' (conservés)", "products", len(pr), len(pr), "610 produits ; les supprimer retirerait des commandes")

# T7 grain commande x vendeur
it = items.merge(pr[["product_id", "categorie"]], on="product_id", how="left")
os_ = it.groupby(["order_id", "seller_id"], as_index=False).agg(
    date_limite_expedition=("shipping_limit_date", "max"), nb_articles=("order_item_id", "size"),
    valeur_articles=("price", "sum"), valeur_fret=("freight_value", "sum"))
log("T7", "Agrégation articles -> commande x vendeur (date limite = la plus tardive du vendeur)", "order_items",
    len(items), len(os_), "Grain des indicateurs vendeurs et routes (K5-K8) ; une date de remise unique par commande")
os_ = os_.merge(o[["order_id", "remise_transporteur"]], on="order_id", how="left")
os_["remise_tardive"] = np.where(os_.remise_transporteur.notna(), os_.remise_transporteur > os_.date_limite_expedition, np.nan)
os_["retard_remise_j"] = (os_.remise_transporteur - os_.date_limite_expedition).dt.total_seconds() / 86400

# catégorie principale de la commande = catégorie de l'article le plus cher
main_cat = it.sort_values(["order_id", "price"], ascending=[True, False]).drop_duplicates("order_id")[["order_id", "categorie", "seller_id"]]
main_cat.columns = ["order_id", "categorie_principale", "vendeur_principal"]
log("T7", "Catégorie et vendeur principaux de la commande = ceux de l'article le plus cher", "order_items",
    int(items.order_id.nunique()), len(main_cat), "Permet un filtre catégorie au grain commande sans double comptage")
agg = os_.groupby("order_id").agg(nb_vendeurs=("seller_id", "size"), nb_articles=("nb_articles", "sum"),
                                  valeur_articles=("valeur_articles", "sum"), valeur_fret=("valeur_fret", "sum"),
                                  signal_remise_tardive=("remise_tardive", "max"),
                                  date_limite_max=("date_limite_expedition", "max"),
                                  retard_remise_max_j=("retard_remise_j", "max")).reset_index()
o = o.merge(agg, on="order_id", how="left").merge(main_cat, on="order_id", how="left")
o["sans_article"] = o.nb_vendeurs.isna()
log("T7", "Commandes sans article conservées et signalées", "orders", int(o.sans_article.sum()), int(o.sans_article.sum()),
    "775 commandes, quasi toutes annulées ou indisponibles ; hors des indicateurs vendeurs")

# T8 géographie : clients, vendeurs, routes, régions
REG = {"N": ["AC", "AP", "AM", "PA", "RO", "RR", "TO"], "NE": ["AL", "BA", "CE", "MA", "PB", "PE", "PI", "RN", "SE"],
       "CO": ["DF", "GO", "MT", "MS"], "SE": ["ES", "MG", "RJ", "SP"], "S": ["PR", "RS", "SC"]}
REGL = {"N": "Nord", "NE": "Nord-Est", "CO": "Centre-Ouest", "SE": "Sud-Est", "S": "Sud"}
st2reg = {s: REGL[k] for k, v in REG.items() for s in v}
o = o.merge(customers[["customer_id", "customer_unique_id", "customer_state", "customer_city"]], on="customer_id", how="left")
os_ = os_.merge(sellers[["seller_id", "seller_state"]], on="seller_id", how="left").merge(
    o[["order_id", "customer_state", "periode", "mois_achat", "livree_valide", "en_retard", "avis_negatif", "review_score"]],
    on="order_id", how="left")
os_["route"] = os_.seller_state + ">" + os_.customer_state
os_["interetats"] = os_.seller_state != os_.customer_state

# routes critiques : liste figée sur la référence (janv.-août 2017)
ref = os_[(os_.periode == "Référence 2017") & (os_.livree_valide == True)]
rt = ref.groupby("route").agg(n=("order_id", "size"), taux_retard=("en_retard", "mean"))
reseau = ref.en_retard.mean()
crit = sorted(rt[(rt.n >= 100) & (rt.taux_retard > 2 * reseau)].index)
os_["route_critique"] = os_.route.isin(crit)
log("T8", f"Routes critiques figées sur la référence janv.-août 2017 (>=100 cmd, retard > 2 x réseau) : {', '.join(crit)}", "routes",
    len(rt), len(crit), "La liste ne doit pas être re-sélectionnée sur la période d'évaluation")
vp = os_.drop_duplicates("order_id")[["order_id"]]  # placeholder
o = o.merge(sellers[["seller_id", "seller_state"]].rename(columns={"seller_id": "vendeur_principal", "seller_state": "etat_vendeur_principal"}),
            on="vendeur_principal", how="left")
o["route_principale"] = o.etat_vendeur_principal + ">" + o.customer_state
o["region_client"] = o.customer_state.map(st2reg)

# géolocalisation -> centroïdes par État
g = geo.drop_duplicates()
log("T8", "Suppression des doublons exacts de géolocalisation", "geolocation", len(geo), len(g), "Lignes strictement identiques")
inb = g.geolocation_lat.between(-33.8, 5.3) & g.geolocation_lng.between(-74.0, -34.7)
n1 = len(g); g = g[inb]
log("T8", "Suppression des points hors du Brésil (boîte englobante)", "geolocation", n1, len(g), "Coordonnées aberrantes (ex. Europe)")
mode_state = g.groupby("geolocation_zip_code_prefix").geolocation_state.agg(lambda s: s.mode().iloc[0])
g = g[g.geolocation_state == g.geolocation_zip_code_prefix.map(mode_state)]
n2 = len(g)
cent = g.groupby("geolocation_state").agg(lat=("geolocation_lat", "median"), lng=("geolocation_lng", "median"),
                                           nb_points=("geolocation_lat", "size")).reset_index()
log("T8", "Agrégation au niveau État (médiane lat/lng) après cohérence préfixe/État", "geolocation", n2, len(cent),
    "Le grain préfixe est bruité (29 points/préfixe en médiane) ; le tableau de bord n'a besoin que de l'État")

# ---------------- LOAD ----------------
fact_commande = o[["order_id", "customer_id", "customer_unique_id", "order_status", "periode", "mois_achat",
                   "order_purchase_timestamp", "order_approved_at", "remise_transporteur", "order_delivered_customer_date",
                   "order_estimated_delivery_date", "livree_valide", "en_retard", "retard_jours", "marge_promesse_jours",
                   "delai_promis_j", "delai_reel_j", "seg_validation_j", "seg_vendeur_j", "seg_transport_j",
                   "review_score", "avis_negatif", "avis_avant_livraison", "a_commentaire", "nb_vendeurs", "nb_articles", "valeur_articles", "valeur_fret",
                   "signal_remise_tardive", "retard_remise_max_j", "date_limite_max", "categorie_principale", "vendeur_principal",
                   "etat_vendeur_principal", "customer_state", "region_client", "route_principale",
                   "flag_remise_avant_achat", "flag_remise_avant_validation", "flag_livraison_avant_remise",
                   "flag_delai_sup_60j", "sans_article"]].rename(columns={
    "order_id": "id_commande", "customer_id": "id_client_commande", "customer_unique_id": "id_client",
    "order_status": "statut", "order_purchase_timestamp": "date_achat", "order_approved_at": "date_validation",
    "order_delivered_customer_date": "date_livraison", "order_estimated_delivery_date": "date_promise",
    "review_score": "note_avis", "customer_state": "etat_client"})
fact_cv = os_[["order_id", "seller_id", "seller_state", "customer_state", "route", "interetats", "route_critique",
               "periode", "mois_achat", "date_limite_expedition", "remise_transporteur", "remise_tardive", "retard_remise_j",
               "nb_articles", "valeur_articles", "valeur_fret", "livree_valide", "en_retard", "review_score",
               "avis_negatif"]].rename(columns={"order_id": "id_commande", "seller_id": "id_vendeur",
                                                "seller_state": "etat_vendeur", "customer_state": "etat_client",
                                                "review_score": "note_avis"})
dim_vendeur = sellers.rename(columns={"seller_id": "id_vendeur", "seller_zip_code_prefix": "prefixe_cp",
                                      "seller_city": "ville", "seller_state": "etat"})
dim_vendeur["region"] = dim_vendeur.etat.map(st2reg)
dim_etat = cent.rename(columns={"geolocation_state": "etat"})
dim_etat["region"] = dim_etat.etat.map(st2reg)
dim_route = rt.reset_index().rename(columns={"n": "nb_cmd_2017", "taux_retard": "taux_retard_2017"})
dim_route["route_critique"] = dim_route.route.isin(crit)
dim_mois = pd.DataFrame({"mois_achat": sorted(o.mois_achat.unique())})
dim_mois["periode"] = dim_mois.mois_achat.map(o.groupby("mois_achat").periode.first())

tables = {"fact_commande": fact_commande, "fact_commande_vendeur": fact_cv, "dim_vendeur": dim_vendeur,
          "dim_etat": dim_etat, "dim_route": dim_route, "dim_mois": dim_mois}
con = sqlite3.connect(f"{OUT}/olist_control_tower.sqlite")
for n, t in tables.items():
    t.to_csv(f"{OUT}/{n}.csv", index=False)
    t.to_sql(n, con, if_exists="replace", index=False)
    log("L", "Chargement", n, len(t), len(t), "CSV + SQLite")
con.close()
pd.DataFrame(LOG).to_csv(f"{OUT}/journal_etl.csv", index=False)
json.dump({"routes_critiques_2017": crit}, open(f"{OUT}/parametres.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(pd.DataFrame(LOG)[["etape", "regle", "table", "lignes_avant", "lignes_apres"]].to_string())
