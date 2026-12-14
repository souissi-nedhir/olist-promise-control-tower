# Promise-to-Experience Control Tower — Olist

**Système de tableaux de bord BI (méthode GIMSI)** pilotant la promesse de livraison de la marketplace brésilienne **Olist** — réalisé dans le cadre du cours *« Conception de Tableau de Bord et Scoring »* (**ISG Tunis**).

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-Desktop%20(37%20DAX)-F2C811?logo=powerbi&logoColor=black)
![Méthode](https://img.shields.io/badge/M%C3%A9thode-GIMSI%20(10%20%C3%A9tapes)-17324d)
![ETL](https://img.shields.io/badge/Contr%C3%B4les%20ETL-22%2F22%20OK-0ca30c)
![Tests UI](https://img.shields.io/badge/Tests%20Dashboard-24%2F24%20OK-0ca30c)
![Licence](https://img.shields.io/badge/Licence-MIT-blue)

---

## Problématique métier et contexte

Olist permet à des milliers de commerçants indépendants de vendre sur les grandes marketplaces brésiliennes. L'échantillon public couvre **99 441 commandes** (96 096 clients uniques, 3 095 vendeurs, 27 États, sept. 2016 – oct. 2018), avec un périmètre d'analyse fixé sur **20 mois complets** (janvier 2017 – août 2018) :

> **Comment Olist peut-il fiabiliser sa promesse de livraison et protéger la satisfaction client, alors que l'exécution dépend de milliers de vendeurs indépendants et de transporteurs qu'il ne contrôle pas ?**

### Constats clés sur la référence (janvier – août 2017, 21 997 commandes livrées)
- **Effondrement de la satisfaction en cas de retard** : **57,8 %** d'avis négatifs (notes 1 ou 2 étoiles) pour les commandes livrées en retard, contre **8,9 %** pour les commandes livrées à l'heure.
- **L'avis se joue avant la réception** : **74,5 %** des avis des commandes en retard sont créés **avant la livraison** (négatifs à **68,1 %**, contre **28,0 %** après livraison).
- **Une promesse prudente mais mal calibrée** : délai promis médian de **24,1 jours** pour une marge restante médiane de **14 jours** hors routes critiques — avec **20 routes** sur-promises (`P90 ≤ −7 j`) et **3 routes critiques** (`MG→BA`, `SP→PE`, `SP→SC`) à **8,1 %** de retards contre **3,5 %** sur le réseau.

### Une vue par décideur (méthode GIMSI)
| Vue | Utilisateur cible *(rôle simulé)* | Question métier | Indicateurs clés |
|---|---|---|---|
| **V1 · Tour de contrôle** | `U1` Directeur des Opérations Marketplace | La promesse est-elle tenue et bien calibrée ? | `K1`, `K2`, `K3`, `K4`, `K9`, `K13` |
| **V2 · Vendeurs** | `U2` Responsable Performance Vendeurs | Quels vendeurs fragilisent la promesse ? | `K5`, `K6`, `K12` |
| **V3 · Routes et régions** | `U3` Responsable Logistique | Quelles routes sont lentes ou mal promises ? | `K2`, `K7`, `K8` |
| **V4 · Expérience et alerte** | `U4` Responsable Expérience Client | Quelles commandes risquent un mauvais avis ? | `K9`, `K10`, `K11`, `K12` |
| **Annexe · Qualité** | Tous & Audit | Peut-on faire confiance aux chiffres ? | 22 contrôles + `journal_etl.csv` |

---

## Architecture et flux de données

L'ETL applique **8 règles de transformation tracées (`T1` à `T8`)** et sépare strictement les deux grains analytiques (**commande** et **commande × vendeur**) afin d'éviter tout double comptage.

```mermaid
flowchart LR
    RAW["olist_dataset_brut/<br/>9 CSV bruts Olist"] --> PROF["profile_raw.py<br/>profil_brut.json"]
    RAW --> ETL["etl_olist.py<br/>Règles T1 à T8"]
    ETL --> STAR["Modèle en étoile (data/model/)<br/>fact_commande · fact_commande_vendeur<br/>dim_vendeur · dim_etat · dim_route · dim_mois<br/>+ SQLite & journal_etl.csv"]
    STAR --> QC["qc_post.py<br/>22/22 contrôles OK"]
    STAR --> KPI["kpi_v2.py<br/>kpi_v2_reference.json"]
    STAR --> JSON["build_dashboard_data.py<br/>dashboard_data.json"]
    JSON --> HTML["inline_dashboard.py<br/>olist_control_tower.html"]
    HTML --> TEST["test_dashboard.py<br/>24/24 tests Playwright OK"]
    STAR --> PBI["build_powerbi.py<br/>Olist_Tour_de_controle.pbip → .pbix"]
```

---

## Indicateurs clés (K1 à K13) et résultats

Règle générale de simulation des cibles 2018 (fixées fin août 2017 sans regarder 2018) : **−25 % de taux d'échec** par rapport à la référence janvier–août 2017.

| Objectif | Indicateur | Réf. janv.–août 2017 | Cible 2018 | Réalisé janv.–août 2018 | Statut 2018 |
|---|---|---:|---:|---:|---|
| **OG** | **K9** · Avis négatifs (notes 1–2) | 10,6 % | ≤ 10,2 % | 13,4 % | Rouge |
| **O1** | **K1** · Livrées à l'heure | 96,5 % | ≥ 97,4 % *(plancher 96,5 %)* | 92,3 % | Rouge |
| **O1** | **K2** · Retard moyen des commandes en retard | 14,7 j | *(gravité, sans cible)* | 9,9 j | Contexte |
| **O2** | **K3** · Marge médiane hors routes critiques | 14 j | ≤ 11 j *(si K1 vert)* | 12 j | Bloqué *(K1 rouge)* |
| **O1–O3** | **K4** · Chaîne *(Vendeur / Transport / Promis / Marge)* | 1,9 / 7,2 / 24,1 / 13,3 j | *(diagnostic)* | 1,7 / 6,9 / 22,4 / 11,1 j | Diagnostic |
| **O3** | **K5** · Remise au transporteur à temps | 91,3 % | ≥ 93,5 % | 91,5 % | Orange |
| **O3** | **K6** · Vendeurs actifs en zone rouge (> 20 % tardifs) | 15,3 % *(294 actifs)* | ≤ 11,5 % | 11,5 % *(660 actifs)* | Orange *(à 0,04 pt)* |
| **O4** | **K7** · Retard des routes critiques (`MG→BA`, `SP→PE`, `SP→SC`) | 8,1 % *(réseau 3,5 %)* | ≤ 5,8 % | 10,1 % | Rouge |
| **O2 / O4** | **K8** · Calibrage par route (`P90`, ≥ 100 cmd) | 20 racc. / 1 sous-pr. *(sur 32)* | *(équilibration)* | 0 racc. / 17 sous-pr. *(sur 50)* | Diagnostic |
| **O5** | **K10** · Avis négatifs parmi les retards | 57,8 % *(74,5 % avant livr.)* | ≤ 43,4 % | 62,9 % *(74,4 % avant livr.)* | Rouge |
| **—** | **K11** · Note moyenne *(complément)* | 4,23 / 5 | *(sans cible)* | 4,14 / 5 | Contexte |
| **O3 / O5** | **K12** · Alerte précoce « remise tardive » *(seuil > 1 j)* | Préc. 18,5 % · Couv. 24,7 % · × 6,7 | *(simulation)* | Préc. 34,9 % · Couv. 17,7 % · × 5,3 | Anticipation |
| **—** | **K13** · Indice saisonnier 2017 *(volume / tendance)* | Nov. = 1,30 *(12,4 % retards)* | *(anticipation)* | Contexte S2 2017 | Anticipation |

> **Enseignement de l'audit (Étape 10)** : le décrochage de 2018 est concentré en **février–mars 2018** avec un **doublement du volume mensuel** par rapport à 2017. La règle d'équilibration **O1/O2** (*ne raccourcir la promesse que si K1 est vert deux mois de suite*) aurait empêché d'abaisser la marge pendant la dégradation.

---

## Aperçus du tableau de bord

*Captures réelles générées automatiquement par `scripts/test_dashboard.py` (Playwright / Chromium, 24/24 tests alignés sur les calculs Python).*

### V1 — Tour de contrôle (Objectif 2018)
![V1 Tour de contrôle - Objectif 2018](projet_olist_control_tower/captures/01_V1_tour_de_controle_objectif2018.png)

### V2 — Performance vendeurs & V3 — Routes et régions
| V2 · Vendeurs (zone rouge) | V3 · Routes et régions |
|---|---|
| ![V2 Vendeurs](projet_olist_control_tower/captures/03_V2_vendeurs_objectif2018.png) | ![V3 Routes](projet_olist_control_tower/captures/04_V3_routes_objectif2018.png) |

### V4 — Expérience client et simulation d'alerte K12
![V4 Expérience et alerte K12](projet_olist_control_tower/captures/05_V4_experience_alerte_objectif2018.png)

<details>
<summary>Voir aussi : V1 Référence 2017 et Annexe qualité (22 contrôles + journal ETL)</summary>

#### V1 — Tour de contrôle (Référence janvier–août 2017)
![V1 Tour de contrôle - Référence 2017](projet_olist_control_tower/captures/02_V1_tour_de_controle_reference2017.png)

#### Annexe — Contrôles qualité après ETL et journal des règles
![Annexe qualité](projet_olist_control_tower/captures/06_annexe_qualite.png)

</details>

---

## Stack technique

| Couche | Technologies utilisées |
|---|---|
| **Traitement & Modélisation** | Python 3.10+, `pandas`, `numpy`, `sqlite3` (schéma en étoile CSV + SQLite) |
| **Tableau de bord web autonome** | HTML5, CSS3, JavaScript vanilla + SVG natifs (1 seul fichier autonome hors ligne) |
| **Progiciel BI** | Power BI Desktop (`.pbix` embarqué, `.pbip` généré par script, **37 mesures DAX**, 5 pages) |
| **Qualité & Tests automatisés** | Contrôles ETL dédiés (`22/22`) + Playwright / Chromium (`24/24` assertions UI) |
| **Méthodologie** | Démarche **GIMSI** complète en 10 étapes documentées |

---

## Structure du dépôt

```text
.
├── README.md                                  # Ce document
├── LICENSE                                    # Licence MIT du projet
├── requirements.txt                           # Dépendances Python (pandas, numpy)
├── .gitignore / .gitattributes
├── olist_dataset_brut/
│   └── LICENSE                                # Licence MIT officielle du dataset Olist (© 2019 @olist)
│                                              # (les 9 CSV bruts sont à télécharger pour rejouer l'ETL)
└── projet_olist_control_tower/
    ├── README.md                              # Documentation technique d'origine
    ├── olist_control_tower.html               # Tableau de bord web autonome hors ligne (9,04 Mo)
    ├── livrables/                             # Les 10 étapes GIMSI (GIMSI_etape1 à GIMSI_etape10)
    ├── scripts/                               # Chaîne Python complète (profilage, ETL, QC, KPI, BI, tests)
    ├── dashboard/
    │   └── template.html                      # Gabarit HTML/CSS/JS du tableau de bord web
    ├── data/
    │   ├── quality/profil_brut.json           # Profil qualité des données brutes
    │   └── model/                             # Dimensions, journal ETL, contrôles 22/22, références KPI
    ├── powerbi/
    │   └── Olist_Tour_de_controle.pbix        # Rapport Power BI prêt à l'emploi (données incluses)
    ├── powerbi_kit/                           # Mesures DAX, relations, plan des pages, K13
    └── captures/                              # 6 captures PNG + résultats des 24 tests JSON
```

### Livrables GIMSI (étapes 1 à 10)
| Phase | Étapes | Livrables |
|---|---|---|
| **Identification** | 1 – 2 | [Étape 1 · Environnement](projet_olist_control_tower/livrables/GIMSI_etape1_environnement.md) · [Étape 2 · Identification](projet_olist_control_tower/livrables/GIMSI_etape2_identification.md) |
| **Conception** | 3 – 7 | [Étape 3 · Objectifs](projet_olist_control_tower/livrables/GIMSI_etape3_objectifs.md) · [Étape 4 · Construction](projet_olist_control_tower/livrables/GIMSI_etape4_construction.md) · [Étape 5 · Indicateurs](projet_olist_control_tower/livrables/GIMSI_etape5_indicateurs.md) · [Étape 6 · Collecte & ETL](projet_olist_control_tower/livrables/GIMSI_etape6_collecte_ETL.md) · [Étape 7 · Système](projet_olist_control_tower/livrables/GIMSI_etape7_systeme.md) |
| **Mise en œuvre** | 8 – 9 | [Étape 8 · Progiciels](projet_olist_control_tower/livrables/GIMSI_etape8_progiciels.md) · [Étape 9 · Intégration & Déploiement](projet_olist_control_tower/livrables/GIMSI_etape9_integration_deploiement.md) · [Kit Power BI](projet_olist_control_tower/powerbi_kit/README.md) |
| **Suivi** | 10 | [Étape 10 · Audit du système](projet_olist_control_tower/livrables/GIMSI_etape10_audit.md) |

---

## Ouvrir les tableaux de bord (immédiat, sans exécution)

1. **Tableau de bord web autonome** : ouvrir [`projet_olist_control_tower/olist_control_tower.html`](projet_olist_control_tower/olist_control_tower.html) par double-clic dans **Chrome** ou **Edge**. Toutes les données et visualisations sont intégrées : aucune installation ni connexion internet requise.
2. **Rapport Power BI** : ouvrir [`projet_olist_control_tower/powerbi/Olist_Tour_de_controle.pbix`](projet_olist_control_tower/powerbi/Olist_Tour_de_controle.pbix) dans **Power BI Desktop** (données embarquées, 5 pages V1–V4 + annexe qualité, 37 mesures DAX).

---

## Reproduire toute la chaîne (ETL, modèle, dashboards)

> **Pourquoi certains fichiers volumineux ne sont pas versionnés dans Git ?**
> Pour garantir un clonage rapide (~25 Mo au total) et respecter les limites GitHub, les 9 CSV bruts Olist (~119 Mo), les tables de faits/SQLite générées (`olist_control_tower.sqlite`, `fact_commande.csv`, `fact_commande_vendeur.csv`, `dashboard_data.json`, ~138 Mo) et le projet `.pbip` généré sont exclus via `.gitignore`. Ils se régénèrent intégralement en moins d'une minute.

### 1. Récupérer le dataset brut Olist
Télécharger les 9 fichiers CSV depuis le dépôt officiel [`olist/work-at-olist-data`](https://github.com/olist/work-at-olist-data) (ou Kaggle *Brazilian E-Commerce Public Dataset by Olist*) et les placer dans `olist_dataset_brut/` (à côté de `olist_dataset_brut/LICENSE`) :
`olist_customers_dataset.csv`, `olist_geolocation_dataset.csv`, `olist_order_items_dataset.csv`, `olist_order_payments_dataset.csv`, `olist_order_reviews_dataset.csv`, `olist_orders_dataset.csv`, `olist_products_dataset.csv`, `olist_sellers_dataset.csv`, `product_category_name_translation.csv`.

### 2. Installer les dépendances Python (Python 3.10+)
```powershell
python -m pip install -r requirements.txt
```

### 3. Rejouer le pipeline complet (Windows, PowerShell)
Toutes les commandes se lancent depuis `projet_olist_control_tower/` :
```powershell
cd projet_olist_control_tower

python -I scripts/profile_raw.py ../olist_dataset_brut data/quality
python -I scripts/etl_olist.py ../olist_dataset_brut data/model
python -I scripts/qc_post.py ../olist_dataset_brut data/model
python -I scripts/kpi_v2.py data/model
python -I scripts/build_dashboard_data.py data/model data/model/dashboard_data.json
python -I scripts/inline_dashboard.py dashboard/template.html data/model/dashboard_data.json olist_control_tower.html
```

### 4. Régénérer le projet Power BI (`.pbip`)
```powershell
python -I scripts/build_powerbi.py data/model powerbi
```
Ouvrir ensuite `powerbi/Olist_Tour_de_controle.pbip` dans Power BI Desktop, cliquer sur **Actualiser**, puis **Fichier → Enregistrer sous → .pbix** (ajuster si besoin **Transformer les données → Modifier les paramètres → DossierDonnees** vers le chemin de `data/model/` terminé par `/`).

### 5. Vérifications facultatives
```powershell
# Recalcul indépendant des indicateurs directement sur les CSV bruts
python -I scripts/kpi_check.py ../olist_dataset_brut

# Vérification automatisée du HTML (24 tests) et régénération des captures
python -m pip install playwright
python -m playwright install chromium
python -I scripts/test_dashboard.py olist_control_tower.html data/model/kpi_v2_reference.json captures
```

---

## Limites méthodologiques assumées

- **Prototype historique** : données figées 2016–2018 ; l'alerte K12 est une simulation a posteriori et non un flux temps réel.
- **Cibles simulées** : Olist n'a publié aucun objectif ; les seuils et cibles (règle −25 %) sont des hypothèses documentées.
- **Associations statistiques** : la relation entre retard et note d'avis est une association observée et non une preuve de causalité.
- **Données absentes du dataset** : identifiants des transporteurs, suivi du colis, coûts/marges, paniers abandonnés et journal réel des actions.

---

## Source des données et licences

- **Données brutes Olist** : *Brazilian E-Commerce Public Dataset by Olist*, provenant de [`olist/work-at-olist-data`](https://github.com/olist/work-at-olist-data) sous licence **MIT (Copyright © 2019 @olist)** — voir [`olist_dataset_brut/LICENSE`](olist_dataset_brut/LICENSE).
- **Code, livrables GIMSI et tableaux de bord** : publiés sous licence **MIT** — voir [`LICENSE`](LICENSE).

---

## Auteur

**Nedhir Souissi** — ISG Tunis (*Conception de Tableau de Bord et Scoring*)
GitHub : [@souissi-nedhir](https://github.com/souissi-nedhir)
