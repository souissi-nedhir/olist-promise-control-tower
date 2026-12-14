# Promise-to-Experience Control Tower — Olist (méthode GIMSI)

Projet du cours « Conception de Tableau de Bord et Scoring » : un système de tableaux de bord qui pilote la promesse de livraison d'Olist, construit sur le jeu de données public Olist (99 441 commandes, 2016-2018).

## Contenu du dossier
| Dossier / fichier | Rôle |
|---|---|
| `livrables/` | Les 10 étapes GIMSI rédigées (`GIMSI_etape1` à `GIMSI_etape10`) |
| `presentation/` | Le support de soutenance (`.pptx`, aussi dans Canva sous le nom « projet ctbs ») |
| `olist_control_tower.html` | Le tableau de bord, en un seul fichier, qui s'ouvre **sans internet** dans Chrome ou Edge |
| `powerbi/Olist_Tour_de_controle.pbix` | **Le tableau de bord Power BI prêt à l'emploi** (données incluses) : pages V1 à V4 + annexe qualité, 37 mesures DAX |
| `powerbi/Olist_Tour_de_controle.pbip` | Le même rapport en projet Power BI (fichiers texte), régénérable par `scripts/build_powerbi.py` |
| `powerbi_kit/` | Documentation du modèle Power BI (mesures DAX, relations, pages, valeurs attendues) |
| `scripts/` | La chaîne de traitement Python (profilage, ETL, contrôles, indicateurs, tableau de bord, tests) |
| `data/model/` | Modèle en étoile produit par l'ETL (CSV et SQLite), références et cibles des indicateurs |
| `data/quality/` | Profil qualité des données brutes |
| `captures/` | Captures réelles du tableau de bord et résultats des tests |
| `../olist_dataset_brut/` | Les 9 CSV bruts d'Olist (GitHub `olist/work-at-olist-data`, licence MIT), jamais modifiés |

## Rejouer toute la chaîne (Windows, PowerShell)
Prérequis : Python 3.10 ou plus récent, et `pandas` (`python -m pip install pandas`).
Toutes les commandes se lancent depuis ce dossier (`projet_olist_control_tower`).

```powershell
python -I scripts/profile_raw.py ../olist_dataset_brut data/quality
python -I scripts/etl_olist.py ../olist_dataset_brut data/model
python -I scripts/qc_post.py ../olist_dataset_brut data/model
python -I scripts/kpi_v2.py data/model
python -I scripts/build_dashboard_data.py data/model data/model/dashboard_data.json
python -I scripts/inline_dashboard.py dashboard/template.html data/model/dashboard_data.json olist_control_tower.html
```

| Étape | Script | Sortie |
|---|---|---|
| Contrôles avant traitement | `profile_raw.py` | `data/quality/profil_brut.json` |
| ETL (environ 10 s) | `etl_olist.py` | `data/model/*.csv`, `olist_control_tower.sqlite`, `journal_etl.csv` |
| 22 contrôles après traitement | `qc_post.py` | `data/model/controles_qualite_apres.csv` (doit afficher `ÉCHECS : 0`) |
| Références et cibles | `kpi_v2.py` | `data/model/kpi_v2_reference.json` |
| Tableau de bord | `build_dashboard_data.py` puis `inline_dashboard.py` | `olist_control_tower.html` |

**Régénérer le projet Power BI** (après un nouvel ETL)
```powershell
python -I scripts/build_powerbi.py data/model powerbi
```
Ouvrez ensuite `powerbi/Olist_Tour_de_controle.pbip` dans Power BI Desktop, cliquez sur **Actualiser**, puis **Fichier → Enregistrer sous → .pbix**. Si le dossier du projet a changé de place : **Transformer les données → Modifier les paramètres → DossierDonnees** (chemin de `data/model/`, terminé par `/`).

**Facultatif : vérifications supplémentaires**
```powershell
python -I scripts/kpi_check.py ../olist_dataset_brut
```
Recalcule les indicateurs directement sur les CSV bruts, sans passer par l'ETL.

```powershell
python -m pip install playwright
python -m playwright install chromium
python -I scripts/test_dashboard.py olist_control_tower.html data/model/kpi_v2_reference.json captures
```
Vérifie que chaque chiffre affiché par le tableau de bord égale le calcul Python (24 tests) et régénère les captures.

Aucun aléa et aucune connexion réseau : mêmes données en entrée, mêmes résultats en sortie.

## Pour la soutenance
1. Copier `olist_control_tower.html` sur une clé USB, avec le PDF de la présentation (export Canva).
2. Ouvrir le fichier HTML par double-clic dans Chrome ou Edge : aucune connexion n'est nécessaire.
3. Parcours de démonstration (environ 2 min) : V1 sur « Objectif 2018 », bascule sur « Référence », V4 (avis et alerte K12), V2 (zone rouge des vendeurs).
