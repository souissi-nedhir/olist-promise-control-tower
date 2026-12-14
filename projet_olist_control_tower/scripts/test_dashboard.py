"""Étape 9 — Test automatique du tableau de bord (Playwright, file://) + captures réelles.
Usage : python3 -I test_dashboard.py <dashboard.html> <kpi_v2_reference.json> <dossier_captures>"""
import sys, json, os, pathlib
from playwright.sync_api import sync_playwright

HTML, REFJ, SHOTS = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(SHOTS, exist_ok=True)
ref = json.load(open(REFJ, encoding="utf-8"))["references"]
url = pathlib.Path(HTML).resolve().as_uri()  # file:/// valide sous Windows et Linux
errors, results = [], []

def check(name, expected, got, tol):
    ok = got is not None and abs(expected - got) <= tol
    results.append((name, expected, None if got is None else round(got, 2), "OK" if ok else "ÉCHEC"))

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)  # Chromium installé par « playwright install chromium »
    pg = b.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1.5)
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    # Référence, seuil > 0 j pour K12
    pg.goto(url + "?p=0&th=0"); pg.wait_for_load_state("load"); pg.wait_for_function("window.__KPI")
    K = pg.evaluate("""() => { const K = window.__KPI; return {k1: K.k1*100, k3: K.k3, k5: K.k5*100, k6: K.k6*100, k7: K.k7*100,
        k9: K.k9*100, k10: K.k10*100, k10b: K.k10b*100, k10pre: K.k10pre.share*100, k11: K.k11, k2: K.k2,
        p: K.k12.prec*100, cov: K.k12.cov*100, share: K.k12.share*100,
        k8u: K.k8.filter(r => r.p90 > 0).length, k8s: K.k8.filter(r => r.p90 <= -7).length, k8n: K.k8.length,
        ven: K.k4.ven, tra: K.k4.tra, prom: K.k4.prom, marge: K.k4.marge, actifs: K.actifs.length} }""")
    check("K1 % à l'heure", ref["K1 % à l'heure"], K["k1"], .05)
    check("K2 retard moyen (j)", ref["K2 retard moyen (j)"], K["k2"], .05)
    check("K3 marge hors routes critiques", ref["K3 marge médiane (j) hors routes critiques"], K["k3"], .01)
    check("K4 vendeur (j)", ref["K4 seg_vendeur_j médiane"], K["ven"], .06)
    check("K4 transport (j)", ref["K4 seg_transport_j médiane"], K["tra"], .06)
    check("K4 promis (j)", ref["K4 delai_promis_j médiane"], K["prom"], .06)
    check("K4 marge (j)", ref["K4 marge (médiane des marges par commande, j)"], K["marge"], .11)
    check("K5 % remise à temps", ref["K5 % remise à temps"], K["k5"], .05)
    check("K6 vendeurs actifs", ref["K6 vendeurs actifs"], K["actifs"], 0)
    check("K6 % zone rouge", ref["K6 % zone rouge"], K["k6"], .05)
    check("K7 % routes critiques", ref["K7 % retard routes critiques"], K["k7"], .05)
    check("K8 routes évaluées", ref["K8 routes évaluées (>=100)"], K["k8n"], 0)
    check("K8 sous-promises", len(ref["K8 routes sous-promises (P90 retard > 0)"]), K["k8u"], 0)
    check("K8 raccourcissables", ref["K8 routes raccourcissables (P90 retard <= -7 j)"], K["k8s"], 0)
    check("K9 % avis négatifs", ref["K9 % avis négatifs"], K["k9"], .05)
    check("K10 % négatifs | retard", ref["K10 % négatifs | retard"], K["k10"], .05)
    check("K10 part avis avant livraison", ref["K10a part avis avant livraison | retard"], K["k10pre"], .05)
    check("K10b % négatifs | à l'heure", ref["K10b % négatifs | à l'heure"], K["k10b"], .05)
    check("K11 note moyenne", ref["K11 note moyenne"], K["k11"], .01)
    check("K12 (>0 j) précision", ref["K12 seuil >0 j précision P(retard|signal)"], K["p"], .05)
    check("K12 (>0 j) couverture", ref["K12 seuil >0 j couverture P(signal|retard)"], K["cov"], .05)
    check("K12 (>0 j) part signalée", ref["K12 seuil >0 j part commandes signalées"], K["share"], .05)
    pg.goto(url + "?p=0&th=1"); pg.wait_for_function("window.__KPI")
    K1 = pg.evaluate("() => ({p: window.__KPI.k12.prec*100, cov: window.__KPI.k12.cov*100})")
    check("K12 (>1 j) précision", ref["K12 seuil >1 j précision P(retard|signal)"], K1["p"], .05)
    check("K12 (>1 j) couverture", ref["K12 seuil >1 j couverture P(signal|retard)"], K1["cov"], .05)

    # Captures réelles : période d'objectif 2018 (et référence pour V1)
    shots = [("01_V1_tour_de_controle_objectif2018", "?p=2&th=1&view=v1"), ("02_V1_tour_de_controle_reference2017", "?p=0&th=1&view=v1"),
             ("03_V2_vendeurs_objectif2018", "?p=2&th=1&view=v2"), ("04_V3_routes_objectif2018", "?p=2&th=1&view=v3"),
             ("05_V4_experience_alerte_objectif2018", "?p=2&th=1&view=v4"), ("06_annexe_qualite", "?p=2&th=1&view=v5")]
    for name, q in shots:
        pg.goto(url + q); pg.wait_for_function("window.__KPI"); pg.wait_for_timeout(300)
        pg.screenshot(path=f"{SHOTS}/{name}.png", full_page=True)
    obj = pg.evaluate("""() => { const K = window.__KPI; return {k1: K.k1*100, k3: K.k3, k5: K.k5*100, k6: K.k6*100, k7: K.k7*100, k7n: K.k7n,
        k9: K.k9*100, k10: K.k10*100, k10n: K.k10n, k10pre: K.k10pre.share*100, k12p: K.k12.prec*100, k12c: K.k12.cov*100, k12lift: K.k12.lift,
        nL: K.nL, nAll: K.nAll, actifs: K.actifs.length, k8s: K.k8.filter(r => r.p90 <= -7).length, k8u: K.k8.filter(r=>r.p90>0).map(r=>r.r), k8n: K.k8.length,
        ven: K.k4.ven, tra: K.k4.tra, prom: K.k4.prom, marge: K.k4.marge, k11: K.k11, k2: K.k2} }""")
    b.close()

for r in results: print(f"{r[3]:6} {r[0]:36} attendu {r[1]:>8}  affiché {r[2]}")
print("ÉCHECS :", sum(r[3] != "OK" for r in results), "| erreurs JS :", errors[:5])
print("OBJECTIF 2018 :", json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in obj.items()}, ensure_ascii=False))
json.dump({"tests": results, "erreurs_js": errors, "objectif_2018": obj}, open(f"{SHOTS}/test_resultats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
