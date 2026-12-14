# GIMSI — Étape 9 : Intégration et déploiement
*Projet « Promise-to-Experience Control Tower » — version 1.1, validée le 22/11*

Légende : **[F]** fait mesuré · **[H]** hypothèse ou interprétation · **[C]** notion du cours.

## 1. But de l'étape (selon le cours)
Le cours distingue les phases suivantes : **configuration** des progiciels, **développements spécifiques**, **intégration à l'existant** technologique et structurel, et **déploiement** de la solution [C].

## 2. Ce qui a été réalisé
| Phase du cours | Réalisation |
|---|---|
| Configuration | Paramètres centralisés : périodes (référence, contexte, objectif), routes critiques figées, seuils (zone rouge, alerte K12), cibles. Ils sont lus depuis `kpi_v2_reference.json`, et non codés à la main |
| Développements spécifiques | Tableau de bord web **autonome** : un fichier HTML de 9,5 Mo, avec les données et les graphiques intégrés (SVG faits main), **sans aucune dépendance internet** |
| Intégration à l'existant | Chaîne complète et reproductible : CSV bruts → `profile_raw.py` → `etl_olist.py` → `qc_post.py` → `kpi_v2.py` → `build_dashboard_data.py` → `inline_dashboard.py` → `test_dashboard.py` |
| Déploiement | ① Fichier hors ligne `olist_control_tower.html` pour la soutenance (Chrome ou Edge sous Windows) · ② page privée publiée sur claude.ai, partageable par son propriétaire |

## 3. Le tableau de bord
**Filtres communs** : période, État du client, catégorie principale, seuil de l'alerte K12.

| Vue | Contenu |
|---|---|
| **V1 Tour de contrôle** (U1) | 6 tuiles objectif (valeur, statut, référence, cible), cliquables vers le diagnostic ; **ruban de la promesse**, qui compare la référence à la période choisie ; K1 et K3 mensuels sur le même axe du temps (aucun double axe) ; indice saisonnier K13 |
| **V2 Vendeurs** (U2) | K5, K6, risque relatif K12 ; matrice des vendeurs actifs (remise tardive × note, taille = volume, zone rouge teintée) ; K5 mensuel ; liste zone rouge triée par volume |
| **V3 Routes** (U3) | K7, K2, K8 ; carte de chaleur État vendeur × région client (cases sous 30 commandes grisées) ; K8 par route (sous-promise / raccourcissable) |
| **V4 Expérience et alerte** (U4) | K9, K10, part des avis avant livraison, K11 ; « falaise » des avis négatifs selon l'écart à la date promise ; K10 avant / après livraison ; **simulation de l'alerte K12** avec un extrait de la liste qu'U4 aurait reçue |
| **Annexe qualité** | 22 contrôles après transformation et journal de l'ETL |

**Choix de conception** (skill `dataviz` appliqué) :
- palette catégorielle validée ;
- statuts toujours accompagnés d'un **libellé** (jamais la couleur seule) ;
- info-bulles sur chaque marque ;
- volume minimal avant tout statut ;
- **pas de double axe** ;
- textes en encre neutre.

## 4. Tests (`test_dashboard.py`, Playwright, Chrome sans interface)
- **24 tests sur 24 réussis.** Chaque indicateur **affiché** sur la référence (K1 à K12, y compris les deux seuils de K12, les 3 décomptes de K8 et les segments de K4) est égal à la valeur calculée en Python à l'étape 5, elle-même vérifiée sur les CSV bruts et par le relecteur indépendant.
- **0 erreur JavaScript.**
- Les captures d'écran sont **générées par le même script**, donc **réelles et reproductibles**.

## 5. Captures (dossier `captures/`)
| Fichier | Contenu |
|---|---|
| `01_V1_tour_de_controle_objectif2018.png` | V1 sur janvier-août 2018 |
| `02_V1_tour_de_controle_reference2017.png` | V1 sur la référence |
| `03_V2_vendeurs_objectif2018.png` | V2 |
| `04_V3_routes_objectif2018.png` | V3 |
| `05_V4_experience_alerte_objectif2018.png` | V4 et simulation K12 |
| `06_annexe_qualite.png` | Annexe qualité |

## 6. Premiers résultats sur la période d'objectif (janvier-août 2018) [F]
| Objectif | Référence | Cible | **2018** | Statut |
|---|---|---|---|---|
| OG Avis négatifs (K9) | 10,6 % | ≤ 10,2 % | **13,4 %** | 🔴 Pire que la référence |
| O1 Livrées à l'heure (K1) | 96,5 % | ≥ 97,4 % | **92,3 %** | 🔴 Pire que la référence |
| O2 Marge médiane hors routes critiques (K3) | 14 j | ≤ 11 j | **12 j** | 🔴 Bloqué (K1 rouge) |
| O3 Remise à temps (K5) | 91,3 % | ≥ 93,5 % | **91,5 %** | 🟠 Entre référence et cible |
| O3 Vendeurs en zone rouge (K6) | 15,3 % | ≤ 11,5 % | **11,5 %** | 🟠 À 0,04 point de la cible |
| O4 Routes critiques (K7) | 8,1 % | ≤ 5,8 % | **10,1 %** | 🔴 Pire que la référence |
| O5 Avis négatifs si retard (K10) | 57,8 % | ≤ 43,4 % | **62,9 %** | 🔴 Pire que la référence |

**Lecture mois par mois** [F] :
- **Février et mars 2018** concentrent la dégradation : 85,9 % et 81,0 % à l'heure, 19,4 % et 21,2 % d'avis négatifs. Le délai réel médian monte à 14,3 j et 13,4 j, alors que la marge médiane **baisse** à 10 j et 8 j.
- **Juin 2018** est le meilleur mois de la série : 98,8 % à l'heure.
- **Août 2018** : le délai promis médian tombe à 13,4 j (contre environ 22 j auparavant), et la marge à 7 j.
- **Contexte** : le volume mensuel a **doublé** (environ 6 000 à 7 000 commandes livrées par mois en 2018, contre 2 000 à 4 000 en 2017).

**Interprétation [H]** : en 2018, la promesse a été **raccourcie** (marge réduite) alors que le délai réel augmentait temporairement, ce qui va avec une chute de ponctualité et une hausse des avis négatifs. C'est **exactement la tension O1/O2 que le système prévoyait d'arbitrer**. La règle « O2 seulement si K1 est vert deux mois de suite » aurait **bloqué** la réduction de marge pendant cette période. Ce sont des **associations** : les données ne disent pas *pourquoi* le délai réel a augmenté en février-mars (croissance du volume, capacité des transporteurs, événements extérieurs : non observables).

**Limite de lecture** : les commandes d'août 2018 encore non livrées à la date d'extraction sont exclues de K1, qui est donc probablement **surestimé** pour la fin de période (survivance).

## 7. Limites du déploiement
- **Prototype historique** : les données sont figées (2017-2018), sans connexion à un système réel ni actualisation. L'alerte K12 est une **simulation a posteriori**.
- Le **journal des actions** (feed-back) n'est pas dans l'outil, comme l'équipe l'a décidé : il est décrit dans la présentation.
- **Fichier lourd** (9,5 Mo), qui s'ouvre en quelques secondes ; c'est acceptable pour une démonstration locale.
- Il n'y a **pas de gestion des droits** par utilisateur : toutes les vues sont visibles par tous.
- Les cibles et les seuils sont des **hypothèses du projet**.

## 8. Mode d'emploi pour la soutenance
1. Copier `olist_control_tower.html` sur le PC de présentation (une clé USB suffit).
2. L'ouvrir avec Chrome ou Edge (double-clic) : **aucune connexion n'est nécessaire**.
3. Parcours de démonstration suggéré (environ 2 min) :
   - V1, période **Objectif 2018** : tuiles rouges et ruban (la marge a fondu) ;
   - basculer sur **Référence** pour comparer ;
   - V4 : la falaise des avis après la date promise, puis l'alerte K12 ;
   - V2 : la zone rouge des vendeurs.

## 9. Décisions (v1.1, 22/11)
1. Tableau de bord **validé** par l'équipe (contenu, lisibilité, parcours de démonstration).
2. **Reconstruction vérifiée sur un poste Windows** le 21/11 : ETL, 22 contrôles qualité (0 échec), références et `olist_control_tower.html` régénérés à l'identique depuis les CSV bruts (voir `README.md`).
3. **Kit Power BI** livré dans `powerbi_kit/` : tables du modèle, relations, mesures DAX des 13 indicateurs et plan des pages, pour refaire le tableau de bord dans un progiciel du marché (option retenue à l'étape 8).

## 10. Prochaine étape
Étape 10 — **Audit du système** : contrôles de qualité et de pertinence dans la durée, révision des indicateurs, cartographie des risques (probabilité × gravité, selon le cours), puis construction de la présentation finale.
