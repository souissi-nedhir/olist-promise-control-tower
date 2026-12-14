"""Génère le projet Power BI (.pbip) du tableau de bord : modèle en étoile, mesures DAX des 13 indicateurs
et pages V1 à V4 + annexe qualité. Usage : python -I scripts/build_powerbi.py data/model powerbi
Les tables sont lues depuis le dossier du paramètre « DossierDonnees » (modifiable dans Power BI)."""
import sys, os, json, uuid
import pandas as pd

M_DIR, OUT = os.path.abspath(sys.argv[1]), sys.argv[2]
NAME = "Olist_Tour_de_controle"
KIT = os.path.join(os.path.dirname(M_DIR), "..", "powerbi_kit")

# ---------- Tables chargées (colonnes utiles seulement) ----------
TABLES = {
    "fact_commande": ["id_commande", "statut", "mois_achat", "livree_valide", "en_retard", "retard_jours", "marge_promesse_jours",
                      "delai_promis_j", "delai_reel_j", "seg_validation_j", "seg_vendeur_j", "seg_transport_j", "note_avis",
                      "avis_negatif", "avis_avant_livraison", "retard_remise_max_j", "categorie_principale", "etat_client",
                      "region_client", "route_principale", "valeur_articles"],
    "fact_commande_vendeur": ["id_commande", "id_vendeur", "etat_vendeur", "route", "route_critique", "remise_tardive",
                              "retard_remise_j", "livree_valide", "en_retard", "note_avis"],
    "dim_mois": ["mois_achat", "periode"],
    "dim_etat": ["etat", "region"],
    "dim_route": ["route", "nb_cmd_2017", "taux_retard_2017", "route_critique"],
    "dim_vendeur": ["id_vendeur", "ville", "etat", "region"],
    "controles_qualite_apres": ["controle", "attendu", "obtenu", "statut"],
    "journal_etl": ["etape", "regle", "table", "lignes_avant", "lignes_apres", "justification"],
}
TYPES = {"bool": ("boolean", "type logical"), "int64": ("int64", "Int64.Type"), "float64": ("double", "type number")}


def col_types(path, cols):
    d = pd.read_csv(path, usecols=cols, nrows=5000)
    return [(c, TYPES.get(str(d[c].dtype), ("string", "type text"))) for c in cols]


def m_csv(fname, cols, extra=""):
    typed = ", ".join(f'{{"{c}", {mt}}}' for c, (_, mt) in cols)
    sel = ", ".join(f'"{c}"' for c, _ in cols)
    return "\n".join([
        "let",
        f'    Source = Csv.Document(File.Contents(DossierDonnees & "{fname}"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),',
        "    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),",
        f"    Colonnes = Table.SelectColumns(Entetes, {{{sel}}}),",
        f'    Types = Table.TransformColumnTypes(Colonnes, {{{typed}}}, "en-US"){"," if extra else ""}',
        extra,
        "in",
        "    " + ("Tranche" if extra else "Types"),
    ]).replace("\n\nin", "\nin")


TRANCHE = """    Tranche = Table.AddColumn(Types, "tranche_ecart", each
        if [livree_valide] <> true or [retard_jours] = null then null
        else if [retard_jours] <= -15 then "1 · ≤ −15 j"
        else if [retard_jours] <= -8 then "2 · −14 à −8 j"
        else if [retard_jours] <= -1 then "3 · −7 à −1 j"
        else if [retard_jours] = 0 then "4 · jour J"
        else if [retard_jours] <= 3 then "5 · +1 à +3 j"
        else if [retard_jours] <= 7 then "6 · +4 à +7 j"
        else if [retard_jours] <= 14 then "7 · +8 à +14 j"
        else "8 · > +14 j", type text)"""

tables = []
for t, cols in TABLES.items():
    ct = col_types(os.path.join(M_DIR, f"{t}.csv"), cols)
    columns = [{"name": c, "dataType": tt, "sourceColumn": c, "summarizeBy": "none"} for c, (tt, _) in ct]
    extra = TRANCHE if t == "fact_commande" else ""
    if extra:
        columns.append({"name": "tranche_ecart", "dataType": "string", "sourceColumn": "tranche_ecart", "summarizeBy": "none"})
    tables.append({"name": t, "columns": columns,
                   "partitions": [{"name": t, "mode": "import", "source": {"type": "m", "expression": m_csv(f"{t}.csv", ct, extra)}}]})

# K13 : indice saisonnier précalculé (kit Power BI)
k13 = pd.read_csv(os.path.join(KIT, "k13_saisonnalite_2017.csv"))
rows = ", ".join(f'{{"{r.mois_achat}", {r.indice_saisonnier}, {r.pct_retard}}}' for r in k13.itertuples())
tables.append({"name": "k13_saisonnalite_2017", "columns": [
    {"name": "mois_achat", "dataType": "string", "sourceColumn": "mois_achat", "summarizeBy": "none"},
    {"name": "indice_saisonnier", "dataType": "double", "sourceColumn": "indice_saisonnier", "summarizeBy": "none"},
    {"name": "pct_retard", "dataType": "double", "sourceColumn": "pct_retard", "summarizeBy": "none"}],
    "partitions": [{"name": "k13", "mode": "import", "source": {"type": "m", "expression":
        f'let Source = #table(type table [mois_achat = text, indice_saisonnier = number, pct_retard = number], {{{rows}}}) in Source'}}]})

# Colonne calculée : route critique de la commande
fc = next(x for x in tables if x["name"] == "fact_commande")
fc["columns"].append({"type": "calculated", "name": "route_critique_principale", "dataType": "boolean", "summarizeBy": "none",
                      "expression": "COALESCE ( LOOKUPVALUE ( dim_route[route_critique], dim_route[route], fact_commande[route_principale] ), FALSE () )"})

# Table de paramètre K12
tables.append({"name": "Seuil K12", "columns": [{"type": "calculatedTableColumn", "name": "Seuil (jours)", "dataType": "int64",
                                                  "isNameInferred": True, "sourceColumn": "[Seuil (jours)]", "summarizeBy": "none"}],
               "partitions": [{"name": "Seuil K12", "source": {"type": "calculated", "expression": 'DATATABLE ( "Seuil (jours)", INTEGER, { { 0 }, { 1 } } )'}}]})

# ---------- Mesures ----------
L = "fact_commande[livree_valide] = TRUE ()"
LV = "fact_commande_vendeur[livree_valide] = TRUE ()"
VENDEURS = """VAR seuil = 2 * CALCULATE ( DISTINCTCOUNT ( fact_commande[mois_achat] ) )
VAR v = ADDCOLUMNS ( VALUES ( fact_commande_vendeur[id_vendeur] ),
    "n", CALCULATE ( COUNTROWS ( fact_commande_vendeur ), fact_commande_vendeur[livree_valide] = TRUE (), NOT ISBLANK ( fact_commande_vendeur[remise_tardive] ) ),
    "lh", CALCULATE ( AVERAGE ( fact_commande_vendeur[remise_tardive] ), fact_commande_vendeur[livree_valide] = TRUE () ) )
VAR actifs = FILTER ( v, [n] >= seuil )"""
ROUTES = """VAR r = ADDCOLUMNS ( VALUES ( fact_commande[route_principale] ),
    "n", CALCULATE ( COUNTROWS ( fact_commande ), fact_commande[livree_valide] = TRUE () ),
    "p90", CALCULATE ( PERCENTILE.INC ( fact_commande[retard_jours], 0.9 ), fact_commande[livree_valide] = TRUE () ) )"""
P, D1, D2, N = "0.0%", "0.0", "0.00", "#,0"
MEASURES = [
    ("Commandes", "COUNTROWS ( fact_commande )", N, "Bases"),
    ("Livrées", f"CALCULATE ( COUNTROWS ( fact_commande ), {L} )", N, "Bases"),
    ("Commandes en cours", "[Commandes] - [Livrées]", N, "Bases"),
    ("K1 Livrées à l'heure", f"1 - CALCULATE ( AVERAGE ( fact_commande[en_retard] ), {L} )", P, "K1"),
    ("K1 Cible", "0.974", P, "K1"),
    ("K1 Statut", 'SWITCH ( TRUE (), [Livrées] < 100, "Volume insuffisant", [K1 Livrées à l\'heure] >= 0.974, "Atteint", [K1 Livrées à l\'heure] >= 0.965, "Entre référence et cible", "Pire que la référence" )', None, "K1"),
    ("K2 Retard moyen (j)", f"CALCULATE ( AVERAGE ( fact_commande[retard_jours] ), {L}, fact_commande[en_retard] = 1 )", D1, "K2"),
    ("K3 Marge médiane (j)", f"CALCULATE ( MEDIAN ( fact_commande[marge_promesse_jours] ), {L}, fact_commande[route_critique_principale] = FALSE () )", D1, "K3"),
    ("K3 Statut", 'IF ( [K1 Statut] <> "Atteint", "Bloqué : K1 pas au vert", IF ( [K3 Marge médiane (j)] <= 11, "Atteint", "Au-dessus de la cible" ) )', None, "K3"),
    ("K4 Validation (j)", f"CALCULATE ( MEDIAN ( fact_commande[seg_validation_j] ), {L} )", D1, "K4"),
    ("K4 Vendeur (j)", f"CALCULATE ( MEDIAN ( fact_commande[seg_vendeur_j] ), {L} )", D1, "K4"),
    ("K4 Transport (j)", f"CALCULATE ( MEDIAN ( fact_commande[seg_transport_j] ), {L} )", D1, "K4"),
    ("K4 Délai promis (j)", f"CALCULATE ( MEDIAN ( fact_commande[delai_promis_j] ), {L} )", D1, "K4"),
    ("K4 Marge restante (j)", f"MEDIANX ( FILTER ( fact_commande, {L} ), fact_commande[delai_promis_j] - fact_commande[delai_reel_j] )", D1, "K4"),
    ("K5 Remise à temps", f"1 - CALCULATE ( AVERAGE ( fact_commande_vendeur[remise_tardive] ), {LV} )", P, "K5"),
    ("K6 Vendeurs actifs", VENDEURS + "\nRETURN COUNTROWS ( actifs )", N, "K6"),
    ("K6 Zone rouge", VENDEURS + "\nRETURN DIVIDE ( COUNTROWS ( FILTER ( actifs, [lh] > 0.2 ) ), COUNTROWS ( actifs ) )", P, "K6"),
    ("K7 Retard routes critiques", f"CALCULATE ( AVERAGE ( fact_commande_vendeur[en_retard] ), {LV}, fact_commande_vendeur[route_critique] = TRUE () )", P, "K7"),
    ("K7 Retard réseau", f"CALCULATE ( AVERAGE ( fact_commande_vendeur[en_retard] ), {LV} )", P, "K7"),
    ("K8 Routes raccourcissables", ROUTES + "\nRETURN COUNTROWS ( FILTER ( r, [n] >= 100 && [p90] <= -7 ) ) + 0", N, "K8"),
    ("K8 Routes sous-promises", ROUTES + "\nRETURN COUNTROWS ( FILTER ( r, [n] >= 100 && [p90] > 0 ) ) + 0", N, "K8"),
    ("K9 Avis négatifs", f"CALCULATE ( AVERAGE ( fact_commande[avis_negatif] ), {L}, NOT ISBLANK ( fact_commande[note_avis] ) )", P, "K9"),
    ("K10 Avis négatifs si retard", "CALCULATE ( [K9 Avis négatifs], fact_commande[en_retard] = 1 )", P, "K10"),
    ("K10 Avis négatifs si à l'heure", "CALCULATE ( [K9 Avis négatifs], fact_commande[en_retard] = 0 )", P, "K10"),
    ("K10 Part avis avant livraison", f"CALCULATE ( AVERAGE ( fact_commande[avis_avant_livraison] ), {L}, NOT ISBLANK ( fact_commande[note_avis] ), fact_commande[en_retard] = 1 )", P, "K10"),
    ("K11 Note moyenne", f"CALCULATE ( AVERAGE ( fact_commande[note_avis] ), {L} )", D2, "K11"),
    ("K12 Seuil (j)", "SELECTEDVALUE ( 'Seuil K12'[Seuil (jours)], 1 )", "0", "K12"),
    ("K12 Part signalée", """VAR s = [K12 Seuil (j)]
VAR base = FILTER ( ALL ( fact_commande[retard_remise_max_j] ), NOT ISBLANK ( fact_commande[retard_remise_max_j] ) )
RETURN DIVIDE ( CALCULATE ( COUNTROWS ( fact_commande ), KEEPFILTERS ( FILTER ( base, fact_commande[retard_remise_max_j] > s ) ) ),
    CALCULATE ( COUNTROWS ( fact_commande ), KEEPFILTERS ( base ) ) )""", P, "K12"),
    ("K12 Précision", f"""VAR s = [K12 Seuil (j)]
RETURN CALCULATE ( AVERAGE ( fact_commande[en_retard] ), {L},
    KEEPFILTERS ( FILTER ( ALL ( fact_commande[retard_remise_max_j] ), fact_commande[retard_remise_max_j] > s ) ) )""", P, "K12"),
    ("K12 Retard sans signal", f"""VAR s = [K12 Seuil (j)]
RETURN CALCULATE ( AVERAGE ( fact_commande[en_retard] ), {L},
    KEEPFILTERS ( FILTER ( ALL ( fact_commande[retard_remise_max_j] ), NOT ISBLANK ( fact_commande[retard_remise_max_j] ) && fact_commande[retard_remise_max_j] <= s ) ) )""", P, "K12"),
    ("K12 Risque relatif", "DIVIDE ( [K12 Précision], [K12 Retard sans signal] )", D1, "K12"),
    ("K12 Couverture", f"""VAR s = [K12 Seuil (j)]
VAR retards = CALCULATETABLE ( fact_commande, {L}, fact_commande[en_retard] = 1, NOT ISBLANK ( fact_commande[retard_remise_max_j] ) )
RETURN DIVIDE ( COUNTROWS ( FILTER ( retards, fact_commande[retard_remise_max_j] > s ) ), COUNTROWS ( retards ) )""", P, "K12"),
    ("K13 Indice saisonnier", "AVERAGE ( k13_saisonnalite_2017[indice_saisonnier] )", D2, "K13"),
    ("Couples", f"CALCULATE ( COUNTROWS ( fact_commande_vendeur ), {LV} )", N, "Vendeurs"),
    ("Taux de remise tardive", f"CALCULATE ( AVERAGE ( fact_commande_vendeur[remise_tardive] ), {LV} )", P, "Vendeurs"),
    ("Note moyenne vendeur", f"CALCULATE ( AVERAGE ( fact_commande_vendeur[note_avis] ), {LV} )", D2, "Vendeurs"),
    ("Taux de retard (couples)", f"CALCULATE ( AVERAGE ( fact_commande_vendeur[en_retard] ), {LV} )", P, "Routes"),
]
mtable = {"name": "_Mesures", "columns": [{"name": "Colonne", "dataType": "string", "sourceColumn": "Colonne", "isHidden": True, "summarizeBy": "none"}],
          "partitions": [{"name": "_Mesures", "mode": "import", "source": {"type": "m", "expression": "let Source = #table(type table [Colonne = text], {}) in Source"}}],
          "measures": []}
for name, expr, fmt, folder in MEASURES:
    m = {"name": name, "expression": expr, "displayFolder": folder}
    if fmt: m["formatString"] = fmt
    mtable["measures"].append(m)
tables.insert(0, mtable)

rels = [("fact_commande", "mois_achat", "dim_mois", "mois_achat"), ("fact_commande_vendeur", "id_commande", "fact_commande", "id_commande"),
        ("fact_commande_vendeur", "id_vendeur", "dim_vendeur", "id_vendeur"), ("fact_commande_vendeur", "route", "dim_route", "route"),
        ("fact_commande", "etat_client", "dim_etat", "etat"), ("dim_mois", "mois_achat", "k13_saisonnalite_2017", "mois_achat")]
relationships = [{"name": str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{a}{b}{c}{d}")), "fromTable": a, "fromColumn": b, "toTable": c, "toColumn": d} for a, b, c, d in rels]
# dim_mois -> k13 : 1 à 1 (k13 ne contient que 2017)
relationships[-1].update({"fromCardinality": "one", "crossFilteringBehavior": "bothDirections"})

data_dir = M_DIR.replace("\\", "/").rstrip("/") + "/"
model = {"compatibilityLevel": 1567, "model": {
    "culture": "fr-FR", "defaultPowerBIDataSourceVersion": "powerBI_V3", "sourceQueryCulture": "en-US",
    "dataAccessOptions": {"legacyRedirects": True, "returnErrorValuesAsNull": True},
    "tables": tables, "relationships": relationships,
    "expressions": [{"name": "DossierDonnees", "kind": "m",
                     "expression": f'"{data_dir}" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]'}],
    "annotations": [{"name": "PBI_QueryOrder", "value": json.dumps(["DossierDonnees"] + [t["name"] for t in tables if t["partitions"][0]["source"]["type"] == "m"])},
                    {"name": "__PBI_TimeIntelligenceEnabled", "value": "0"}]}}

# ---------- Rapport ----------
def lit(v): return {"expr": {"Literal": {"Value": v}}}
def s(v): return "'" + v.replace("'", "''") + "'"

class Page:
    def __init__(self, name, title, subtitle):
        self.name, self.title, self.vis, self.n = name, title, [], 0
        self.text(20, 10, 1240, 44, title, 20, True)
        self.text(20, 50, 1240, 30, subtitle, 11, False, "#5B6472")

    def add(self, x, y, w, h, vtype, proj, title=None, objects=None, filt=None, sort=None):
        self.n += 1
        ents, select, projections = {}, [], {}
        for role, fields in proj.items():
            projections[role] = []
            for (tbl, field, kind) in fields:
                alias = ents.setdefault(tbl, f"t{len(ents)}")
                ref = f"{tbl}.{field}"
                expr = {"Expression": {"SourceRef": {"Source": alias}}, "Property": field}
                select.append({("Measure" if kind == "m" else "Column"): expr, "Name": ref})
                projections[role].append({"queryRef": ref, **({"active": True} if role in ("Category", "Rows") else {})})
        sv = {"visualType": vtype, "projections": projections,
              "prototypeQuery": {"Version": 2, "From": [{"Name": a, "Entity": t, "Type": 0} for t, a in ents.items()], "Select": select,
                                 **({"OrderBy": [{"Direction": 2, "Expression": {"Measure": {"Expression": {"SourceRef": {"Source": ents[sort[0]]}}, "Property": sort[1]}}}]} if sort else {})},
              "drillFilterOtherVisuals": True}
        vc = {}
        if title: vc["title"] = [{"properties": {"show": lit("true"), "text": lit(s(title))}}]
        if vc: sv["vcObjects"] = vc
        if objects: sv["objects"] = objects
        cfg = {"name": f"{self.name}_{self.n}", "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": self.n * 1000, "width": w, "height": h}}], "singleVisual": sv}
        self.vis.append({"x": x, "y": y, "z": self.n * 1000, "width": w, "height": h, "config": json.dumps(cfg, ensure_ascii=False), "filters": json.dumps(filt or [])})

    def text(self, x, y, w, h, t, size, bold, color="#14304A"):
        self.n += 1
        style = {"fontSize": f"{size}pt", "color": color}
        if bold: style["fontWeight"] = "bold"
        cfg = {"name": f"{self.name}_{self.n}", "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": self.n * 1000, "width": w, "height": h}}],
               "singleVisual": {"visualType": "textbox", "drillFilterOtherVisuals": True,
                                "objects": {"general": [{"properties": {"paragraphs": [{"textRuns": [{"value": t, "textStyle": style}]}]}}]}}}
        self.vis.append({"x": x, "y": y, "z": self.n * 1000, "width": w, "height": h, "config": json.dumps(cfg, ensure_ascii=False), "filters": "[]"})

    def card(self, x, y, measure, title, w=200, h=110, size=24):
        self.add(x, y, w, h, "card", {"Values": [("_Mesures", measure, "m")]}, title,
                 {"labels": [{"properties": {"fontSize": lit(f"{size}D")}}], "categoryLabels": [{"properties": {"show": lit("false")}}]})

    def slicer(self, x, y, w, tbl, col, title, default=None):
        obj = {"data": [{"properties": {"mode": lit("'Dropdown'")}}], "header": [{"properties": {"show": lit("false")}}]}
        if default is not None:
            obj["general"] = [{"properties": {"filter": {"filter": {"Version": 2, "From": [{"Name": "d", "Entity": tbl, "Type": 0}],
                "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": col}}],
                                                "Values": [[{"Literal": {"Value": default}}]]}}}]}}}}]
        self.add(x, y, w, 62, "slicer", {"Values": [(tbl, col, "c")]}, title, obj)

    def section(self, i):
        return {"name": self.name, "displayName": self.title.split(" · ")[0], "displayOption": 1, "width": 1280, "height": 720,
                "filters": "[]", "config": "{}", "ordinal": i, "visualContainers": self.vis}

def common_slicers(p):
    p.slicer(20, 85, 230, "dim_mois", "periode", "Période", "'Objectif 2018'")
    p.slicer(260, 85, 200, "dim_etat", "etat", "État du client")
    p.slicer(470, 85, 260, "fact_commande", "categorie_principale", "Catégorie principale")

M = lambda name: ("_Mesures", name, "m")
VOL = lambda n: json.loads('''[{"name": "volmin", "expression": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Mesures"}}, "Property": "Couples"}},
          "filter": {"Version": 2, "From": [{"Name": "m", "Entity": "_Mesures", "Type": 0}], "Where": [{"Condition": {"Comparison": {"ComparisonKind": 2,
              "Left": {"Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": "Couples"}}, "Right": {"Literal": {"Value": "%dL"}}}}}]},
          "type": "Advanced", "howCreated": 1}]''' % n)
pages = []

p = Page("V1", "V1 Tour de contrôle · La promesse de livraison est-elle tenue ?", "U1 · Direction des opérations · statuts par rapport à la référence janv.-août 2017 et aux cibles 2018")
common_slicers(p)
for i, (m, t) in enumerate([("K9 Avis négatifs", "OG · Avis négatifs (cible ≤ 10,2 %)"), ("K1 Livrées à l'heure", "O1 · Livrées à l'heure (cible ≥ 97,4 %)"),
                            ("K3 Marge médiane (j)", "O2 · Marge médiane, j (cible ≤ 11 j si K1 vert)"), ("K5 Remise à temps", "O3 · Remise à temps (cible ≥ 93,5 %)"),
                            ("K7 Retard routes critiques", "O4 · Retard routes critiques (cible ≤ 5,8 %)"), ("K10 Avis négatifs si retard", "O5 · Avis négatifs si retard (cible ≤ 43,4 %)")]):
    p.card(20 + i * 207, 155, m, t, 200, 105)
p.card(20, 270, "K1 Statut", "Statut K1", 300, 80, 14)
p.card(330, 270, "K3 Statut", "Statut K3 (conditionnel à K1)", 300, 80, 14)
for i, (m, t) in enumerate([("K4 Vendeur (j)", "K4 · Vendeur (j)"), ("K4 Transport (j)", "K4 · Transport (j)"),
                            ("K4 Délai promis (j)", "K4 · Délai promis (j)"), ("K4 Marge restante (j)", "K4 · Marge restante (j)")]):
    p.card(640 + i * 157, 270, m, t, 150, 150, 20)
p.add(20, 430, 610, 280, "lineChart", {"Category": [("dim_mois", "mois_achat", "c")], "Y": [M("K1 Livrées à l'heure"), M("K1 Cible")]},
      "K1 · Livrées à l'heure par mois d'achat (ligne : cible 97,4 %)")
p.add(640, 430, 620, 280, "lineChart", {"Category": [("dim_mois", "mois_achat", "c")], "Y": [M("K3 Marge médiane (j)")]},
      "K3 · Marge de promesse médiane par mois (à lire avec K1)")
pages.append(p)

p = Page("V2", "V2 Vendeurs · Quels vendeurs fragilisent la promesse ?", "U2 · Performance vendeurs · zone rouge = plus de 20 % de remises tardives (vendeurs actifs : au moins 2 couples par mois)")
common_slicers(p)
p.slicer(740, 85, 260, "Seuil K12", "Seuil (jours)", "Seuil de l'alerte K12 (jours de retard de remise)")
for i, (m, t) in enumerate([("K5 Remise à temps", "K5 · Remise à temps"), ("K6 Zone rouge", "K6 · Vendeurs actifs en zone rouge"),
                            ("K6 Vendeurs actifs", "Vendeurs actifs"), ("K12 Risque relatif", "K12 · Risque de retard si remise tardive (×)")]):
    p.card(20 + i * 310, 155, m, t, 300, 100)
p.add(20, 265, 760, 445, "scatterChart", {"Category": [("fact_commande_vendeur", "id_vendeur", "c")], "X": [M("Taux de remise tardive")],
                                          "Y": [M("Note moyenne vendeur")], "Size": [M("Couples")]},
      "Vendeurs actifs (≥ 16 couples) : remises tardives (X) × note (Y), taille = volume", filt=VOL(16))
p.add(790, 265, 470, 200, "lineChart", {"Category": [("dim_mois", "mois_achat", "c")], "Y": [M("K5 Remise à temps")]}, "K5 · Remise à temps par mois")
p.add(790, 475, 470, 235, "tableEx", {"Values": [("fact_commande_vendeur", "id_vendeur", "c"), ("dim_vendeur", "etat", "c"), M("Couples"),
                                                 M("Taux de remise tardive"), M("Note moyenne vendeur")]}, "Vendeurs actifs, triés par volume", filt=VOL(16), sort=("_Mesures", "Couples"))
pages.append(p)

p = Page("V3", "V3 Routes · Quelles routes sont lentes ou mal promises ?", "U3 · Logistique · route = État du vendeur → État du client ; routes critiques figées sur 2017 : MG>BA, SP>PE, SP>SC")
common_slicers(p)
for i, (m, t) in enumerate([("K7 Retard routes critiques", "K7 · Retard des routes critiques"), ("K7 Retard réseau", "Retard du réseau"),
                            ("K2 Retard moyen (j)", "K2 · Retard moyen quand il y a retard (j)"), ("K8 Routes raccourcissables", "K8 · Routes raccourcissables"),
                            ("K8 Routes sous-promises", "K8 · Routes sous-promises")]):
    p.card(20 + i * 248, 155, m, t, 240, 100)
p.add(20, 265, 760, 445, "pivotTable", {"Rows": [("fact_commande_vendeur", "etat_vendeur", "c")], "Columns": [("fact_commande", "region_client", "c")],
                                        "Values": [M("Taux de retard (couples)")]}, "Taux de retard : État du vendeur × région du client")
p.add(790, 265, 470, 445, "tableEx", {"Values": [("fact_commande_vendeur", "route", "c"), ("dim_route", "route_critique", "c"), M("Couples"),
                                                 M("Taux de retard (couples)")]}, "Routes d'au moins 30 couples, triées par volume", filt=VOL(30), sort=("_Mesures", "Couples"))
pages.append(p)

p = Page("V4", "V4 Expérience et alerte · Quelles commandes risquent un mauvais avis ?", "U4 · Expérience client · l'alerte K12 est une simulation a posteriori, pas un système en temps réel")
common_slicers(p)
p.slicer(740, 85, 260, "Seuil K12", "Seuil (jours)", "Seuil de l'alerte K12 (jours de retard de remise)")
for i, (m, t) in enumerate([("K9 Avis négatifs", "K9 · Avis négatifs"), ("K10 Avis négatifs si retard", "K10 · Avis négatifs si retard"),
                            ("K10 Avis négatifs si à l'heure", "Avis négatifs si à l'heure"), ("K10 Part avis avant livraison", "Avis des retards créés avant livraison"),
                            ("K11 Note moyenne", "K11 · Note moyenne")]):
    p.card(20 + i * 248, 155, m, t, 240, 100)
p.add(20, 265, 760, 445, "clusteredColumnChart", {"Category": [("fact_commande", "tranche_ecart", "c")], "Y": [M("K9 Avis négatifs")]},
      "La falaise : part d'avis négatifs selon l'écart à la date promise (association, pas causalité)")
for i, (m, t) in enumerate([("K12 Part signalée", "K12 · Commandes signalées"), ("K12 Précision", "K12 · Précision (retard si signal)"),
                            ("K12 Couverture", "K12 · Couverture (retards signalés)"), ("K12 Retard sans signal", "Retard sans signal")]):
    p.card(790 + (i % 2) * 240, 265 + (i // 2) * 120, m, t, 230, 110)
p.text(790, 515, 470, 190, "Lecture : une commande signalée (remise au transporteur après la date limite) a plusieurs fois plus de risque d'arriver en retard, mais l'alerte ne voit qu'une partie des retards : le reste vient probablement du transport (hypothèse).", 11, False, "#1F2937")
pages.append(p)

p = Page("Annexe", "Annexe qualité · Peut-on faire confiance aux chiffres ?", "22 contrôles après transformation et journal des règles de l'ETL")
p.add(20, 90, 620, 620, "tableEx", {"Values": [("controles_qualite_apres", c, "c") for c in ["controle", "attendu", "obtenu", "statut"]]}, "Contrôles qualité après ETL")
p.add(650, 90, 610, 620, "tableEx", {"Values": [("journal_etl", c, "c") for c in ["etape", "regle", "lignes_avant", "lignes_apres"]]}, "Journal de l'ETL")
pages.append(p)

THEME = "CY25SU11"  # thème de base de Power BI Desktop 2.149 (fichier copié dans StaticResources)
report = {"id": 0,
          "resourcePackages": [{"resourcePackage": {"name": "SharedResources", "type": 2, "items": [{"type": 202, "path": f"BaseThemes/{THEME}.json", "name": THEME}], "disabled": False}}],
          "sections": [dict(pg.section(i), id=i) for i, pg in enumerate(pages)],
          "config": json.dumps({"version": "5.68", "themeCollection": {"baseTheme": {"name": THEME, "version": {"visual": "2.4.0", "report": "3.0.0", "page": "2.3.0"}, "type": 2}},
                                "activeSectionIndex": 0, "defaultDrillFilterOtherVisuals": True,
                                "settings": {"useNewFilterPaneExperience": True, "allowChangeFilterTypes": True, "useStylableVisualContainerHeader": True,
                                             "queryLimitOption": 6, "exportDataMode": 1, "useDefaultAggregateDisplayName": True, "useEnhancedTooltips": True}}),
          "layoutOptimization": 0}

# ---------- Écriture du projet ----------
rep, sem = os.path.join(OUT, f"{NAME}.Report"), os.path.join(OUT, f"{NAME}.SemanticModel")
os.makedirs(rep, exist_ok=True); os.makedirs(sem, exist_ok=True)
def w(path, obj): open(path, "w", encoding="utf-8").write(obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False, indent=2))
w(os.path.join(OUT, f"{NAME}.pbip"), {"version": "1.0", "artifacts": [{"report": {"path": f"{NAME}.Report"}}], "settings": {"enableAutoRecovery": True}})
w(os.path.join(rep, "definition.pbir"), {"version": "1.0", "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}, "byConnection": None}})
w(os.path.join(rep, "report.json"), report)
th = os.path.join(rep, "StaticResources", "SharedResources", "BaseThemes")
os.makedirs(th, exist_ok=True)
w(os.path.join(th, f"{THEME}.json"), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"pbi_theme_{THEME}.json"), encoding="utf-8").read())
w(os.path.join(rep, ".platform"), {"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
                                   "metadata": {"type": "Report", "displayName": NAME}, "config": {"version": "2.0", "logicalId": str(uuid.uuid5(uuid.NAMESPACE_DNS, NAME + "r"))}})
w(os.path.join(sem, "definition.pbism"), {"version": "1.0", "settings": {}})
w(os.path.join(sem, "model.bim"), model)
w(os.path.join(sem, ".platform"), {"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
                                   "metadata": {"type": "SemanticModel", "displayName": NAME}, "config": {"version": "2.0", "logicalId": str(uuid.uuid5(uuid.NAMESPACE_DNS, NAME + "s"))}})
print("Projet Power BI écrit :", os.path.abspath(os.path.join(OUT, f"{NAME}.pbip")), "|", len(MEASURES), "mesures,", len(pages), "pages")
