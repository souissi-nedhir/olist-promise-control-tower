"""Vérification de constructibilité des KPI (étape 5) sur la période de référence 2017.
Données brutes, règles provisoires (l'ETL définitif est l'étape 6)."""
import sys
import pandas as pd
import numpy as np

RAW = sys.argv[1] if len(sys.argv) > 1 else "../olist_dataset_brut"
START = "2017-01-01"
END = sys.argv[2] if len(sys.argv) > 2 else "2018-01-01"
D = ["order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
     "order_delivered_customer_date", "order_estimated_delivery_date"]

o = pd.read_csv(f"{RAW}/olist_orders_dataset.csv", parse_dates=D)
it = pd.read_csv(f"{RAW}/olist_order_items_dataset.csv", parse_dates=["shipping_limit_date"])
s = pd.read_csv(f"{RAW}/olist_sellers_dataset.csv")
c = pd.read_csv(f"{RAW}/olist_customers_dataset.csv")
r = pd.read_csv(f"{RAW}/olist_order_reviews_dataset.csv", parse_dates=["review_creation_date", "review_answer_timestamp"])

o = o[(o.order_purchase_timestamp >= START) & (o.order_purchase_timestamp < END)].copy()
day = lambda x: x.dt.normalize()
dd = lambda a, b: (a - b).dt.total_seconds() / 86400

# Population livrée
d = o[(o.order_status == "delivered") & o.order_delivered_customer_date.notna()].copy()
d["late"] = day(d.order_delivered_customer_date) > d.order_estimated_delivery_date
d["late_days"] = (day(d.order_delivered_customer_date) - d.order_estimated_delivery_date).dt.days
d["margin"] = -d["late_days"]
d["m"] = d.order_purchase_timestamp.dt.to_period("M")
out = {}
out["N livrées"] = len(d)
out["K1 % à l'heure"] = 100 - d.late.mean() * 100
out["K2 retard moyen (j, commandes en retard)"] = d.loc[d.late, "late_days"].mean()
out["K3 marge médiane (j)"] = d.margin.median()

# K4 chaîne de la promesse
a = dd(d.order_approved_at, d.order_purchase_timestamp)
v = dd(d.order_delivered_carrier_date, d.order_approved_at)
t = dd(d.order_delivered_customer_date, d.order_delivered_carrier_date)
p = dd(d.order_estimated_delivery_date, d.order_purchase_timestamp)
for k, x in [("validation", a), ("vendeur", v), ("transport", t), ("promis", p)]:
    out[f"K4 {k} médiane (j)"] = x[x >= 0].median()
    out[f"K4 {k} valeurs négatives/manquantes"] = int((x < 0).sum() + x.isna().sum())

# K5 / K6 remise au transporteur, grain commande x vendeur
os_ = it.groupby(["order_id", "seller_id"], as_index=False).shipping_limit_date.max()
os_ = os_.merge(d[["order_id", "order_delivered_carrier_date", "late", "customer_id"]], on="order_id")
os_ = os_[os_.order_delivered_carrier_date.notna()]
os_["late_handover"] = os_.order_delivered_carrier_date > os_.shipping_limit_date
out["N commande x vendeur"] = len(os_)
out["K5 % remise à temps"] = 100 - os_.late_handover.mean() * 100
sv = os_.groupby("seller_id").agg(n=("order_id", "size"), lh=("late_handover", "mean"))
act = sv[sv.n >= 20]
out["K6 vendeurs actifs (>=20)"] = len(act)
out["K6 % vendeurs actifs en zone rouge (>20% tardif)"] = (act.lh > 0.20).mean() * 100

# K7 / K8 routes
os_ = os_.merge(s[["seller_id", "seller_state"]], on="seller_id").merge(c[["customer_id", "customer_state"]], on="customer_id")
os_["route"] = os_.seller_state + ">" + os_.customer_state
rt = os_.groupby("route").agg(n=("order_id", "size"), late=("late", "mean"))
crit = rt[(rt.n >= 100) & (rt.late > 0.10)].sort_values("late", ascending=False)
out["K7 routes critiques (liste figée 2017)"] = ", ".join(crit.index)
out["K7 % retard routes critiques"] = os_[os_.route.isin(crit.index)].late.mean() * 100
out["K7 % retard réseau"] = os_.late.mean() * 100
dr = d.merge(os_[["order_id", "route"]].drop_duplicates("order_id"), on="order_id")
dr["real"] = dd(dr.order_delivered_customer_date, dr.order_purchase_timestamp)
dr["prom"] = dd(dr.order_estimated_delivery_date, dr.order_purchase_timestamp)
g = dr.groupby("route").agg(n=("order_id", "size"), p90=("real", lambda x: x.quantile(.9)), prom=("prom", "median"))
g = g[g.n >= 100]
out["K8 routes où P90 réel > promis médian"] = int((g.p90 > g.prom).sum())
out["K8 routes évaluées (>=100)"] = len(g)

# Avis : 1 avis par commande = le plus récent répondu
rv = r.sort_values("review_answer_timestamp").drop_duplicates("order_id", keep="last")[["order_id", "review_score"]]
d = d.merge(rv, on="order_id", how="left")
out["Couverture avis (% livrées)"] = d.review_score.notna().mean() * 100
dv = d[d.review_score.notna()]
out["K9 % avis négatifs (1-2)"] = (dv.review_score <= 2).mean() * 100
out["K10 % avis négatifs | retard"] = (dv[dv.late].review_score <= 2).mean() * 100
out["K10b % avis négatifs | à l'heure"] = (dv[~dv.late].review_score <= 2).mean() * 100
out["K11 note moyenne"] = dv.review_score.mean()

# K12 alerte précoce : signal = au moins un vendeur a dépassé sa date limite
sig = os_.groupby("order_id").agg(signal=("late_handover", "max"), limit=("shipping_limit_date", "max"))
x = d.merge(sig, on="order_id")
P = lambda m: m.mean() * 100
out["K12 précision P(retard|signal)"] = P(x[x.signal].late)
out["K12 P(retard|pas de signal)"] = P(x[~x.signal].late)
out["K12 lift"] = x[x.signal].late.mean() / x[~x.signal].late.mean()
out["K12 couverture P(signal|retard)"] = P(x[x.late].signal)
out["K12 part des commandes signalées"] = P(x.signal)
lead = dd(x.loc[x.signal & x.late, "order_estimated_delivery_date"], x.loc[x.signal & x.late, "limit"])
out["K12 délai d'anticipation médian (j) avant date promise"] = lead.median()

# K13 saisonnalité
mo = d.groupby("m").agg(n=("order_id", "size"), late=("late", "mean"))
mo["idx"] = mo.n / mo.n.mean()
out["K13 corrélation indice volume / % retard (mensuel 2017)"] = mo[["idx", "late"]].corr().iloc[0, 1]
out["K13 indice volume max"] = mo.idx.max()

for k, val in out.items():
    print(f"{k}: {round(val, 2) if isinstance(val, (float, np.floating)) else val}")
