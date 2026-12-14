# GIMSI — Étape 5 : Choix des indicateurs
*Projet « Promise-to-Experience Control Tower » — **version 2** (corrigée après revue indépendante), à re-valider*

Légende : **[F]** valeur de la référence janvier-août 2017, calculée deux fois (sur les CSV bruts et sur le modèle) · **[H]** hypothèse ou seuil à valider · **[C]** exigence du cours.

## 0. Revue indépendante (demandée par l'équipe)
Un relecteur indépendant, qui n'avait pas vu le travail, a **recalculé les 13 indicateurs avec son propre code** : toutes les valeurs de la v1 étaient exactes (écart inférieur à 0,1). Il a relevé 1 problème bloquant, 7 importants et 3 mineurs. Nous les avons **tous traités** :

| # | Gravité | Problème | Correction appliquée |
|---|---|---|---|
| 1 | Bloquant | Référence sur 12 mois contre objectif sur janvier-août : saisonnalité. O1, O4 et OG étaient déjà atteints sur janvier-août 2017 | **Référence = janvier-août 2017** ; cibles recalculées (étape 3 v2) ; routes critiques re-figées |
| 2 | Important | 74,5 % des avis des commandes en retard sont créés **avant la livraison** : K10 mesure en partie la plainte « pas encore reçu » | K10 **éclaté en avant / après livraison** ; O5 recentré ; interprétation corrigée |
| 3 | Important | K8 comparait le 90ᵉ centile d'une distribution à la médiane d'une autre (à l'heure près contre au jour près) ; quasi redondant avec K7 | K8 = 90ᵉ centile **par route** de (livraison − date promise) au jour près ; il sert surtout à repérer les routes **raccourcissables** |
| 4 | Important | K13 : la corrélation de 0,70 tient à novembre, et le volume du mois n'est connu qu'en fin de mois | K13 = **indice désaisonnalisé** (volume / tendance) du même mois de l'année précédente ; corrélation retirée |
| 5 | Important | K12 : 80 % de fausses alertes, population limitée aux commandes livrées, seuil fixe | **Seuil paramétrable** (> 0 j ou > 1 j) ; commandes non livrées signalées comptées ; délai depuis la remise réelle ajouté |
| 6 | Important | K6 : le seuil de 20 couples dépend de la durée de la période | Seuil **proportionnel** : au moins 2 couples par mois (16 sur 8 mois) |
| 7 | Important | Règle de statut couleur incomplète (pas de cible, bruit, K3 qui peut passer au vert alors que K1 est rouge) | **Statut défini fiche par fiche**, volume minimal, K3 conditionnel à K1 |
| 8 | Important | K7 (« allonger la promesse ») contredit O2 (« raccourcir ») | K3 / O2 calculés **hors routes critiques** |
| 9-11 | Mineurs | Libellés, survivance de K1, marge K4 = somme de médianes, notes de la grille | Corrigés (voir fiches et grille) |

## 1. But de l'étape (selon le cours)
Un bon indicateur est **utilisable en temps réel**, **mesure un objectif**, **induit l'action**, est **constructible** et **présentable** [C]. Il est choisi en deux phases : étude des causes, puis grille notée de 0 à 3.

## 2. Règles de calcul communes
| Sujet | Règle |
|---|---|
| Période | **Mois d'achat**. Référence = janvier-août 2017 ; contexte = septembre-décembre 2017 ; objectif = janvier-août 2018 |
| Population « livrée » | `delivered` **et** date de livraison renseignée. Les commandes non livrées de la référence (330 `shipped`, 235 `unavailable`, 171 `canceled`…) sont **hors de K1**. Cette survivance est signalée : K1 peut être légèrement surestimé |
| À l'heure | Livraison ≤ date promise, **au jour près** (la date promise n'a jamais d'heure) |
| Grain vendeur et route | Commande × vendeur ; la date de remise au transporteur est **commune à la commande** (limite : 1,3 % de commandes à plusieurs vendeurs) |
| Avis | Un par commande, le plus récemment répondu. Le résultat est robuste : premier, dernier ou tous les avis donnent ±0,05 point. Pour mémoire, 789 identifiants d'avis couvrent plusieurs commandes |
| Routes critiques | **Figées sur la référence** : au moins 100 commandes et retard supérieur à 2 fois le réseau → **MG→BA, SP→PE, SP→SC** |
| Volume minimal | Un taux mensuel n'a de statut que s'il repose sur **au moins 100 observations** ; sinon il est grisé « volume insuffisant » |

## 3. Étude des causes
Promesse (délai inadapté selon la route ou la saison) · Vendeur (remise tardive) · Transport (distance, route, pic) · Enquête (envoyée avant la livraison en cas de retard) · Produit (hors des données). → Couvrir la promesse, le vendeur, le transport et la satisfaction, et les relier.

## 4. Grille de sélection (0 à 3) [C]
TR temps réel · OBJ mesure un objectif · ACT induit l'action · CON constructible · PRE présentable. TR = 3 si l'information existe **dès l'événement** (livraison, date limite dépassée) ; TR = 2 si c'est une synthèse périodique.

| Indicateur | TR | OBJ | ACT | CON | PRE | /15 | Décision |
|---|---|---|---|---|---|---|---|
| K1 Livrées à l'heure | 3 | 3 | 2 | 3 | 3 | 14 | ✅ |
| K2 Retard moyen | 3 | 2 | 2 | 3 | 3 | 13 | ✅ complément sans cible |
| K3 Marge de promesse médiane | 2 | 3 | 3 | 3 | 3 | 14 | ✅ |
| K4 Chaîne de la promesse | 2 | 3 | 3 | 3 | 3 | 14 | ✅ |
| K5 Remise à temps | 3 | 3 | 3 | 3 | 3 | 15 | ✅ |
| K6 Vendeurs en zone rouge | 2 | 3 | 3 | 3 | 3 | 14 | ✅ |
| K7 Retard des routes critiques | 3 | 3 | 3 | 3 | 3 | 15 | ✅ |
| K8 Calibrage de la promesse par route | 2 | 3 | 3 | 3 | 2 | 13 | ✅ |
| K9 Avis négatifs | 2 | 3 | 2 | 3 | 3 | 13 | ✅ |
| K10 Avis négatifs \| retard (avant / après livraison) | 2 | 3 | 3 | 3 | 3 | 14 | ✅ |
| K11 Note moyenne | 2 | 2 | 1 | 3 | 3 | 11 | ✅ complément sans cible |
| K12 Alerte précoce « remise tardive » | 3 | 3 | 3 | **2** | 2 | 13 | ✅ (CON = 2 : date de remise commune à la commande) |
| K13 Indice saisonnier | 2 | 2 | 3 | 2 | 3 | 12 | ✅ |
| Rejetés (inchangés) : chiffre d'affaires, panier moyen, annulations, analyse de sentiment, délai de réponse à l'enquête, réachat | | | | | | 7 à 9 | ❌ |

Seuil de sélection : 11 au moins, sans 0 sur OBJ ni ACT [H]. **Le prototype est historique** : la note TR décrit l'usage dans un système réel, pas notre démonstration.

## 5. Fiches indicateurs
Champs communs : **filtres** période, État client, catégorie principale · **source** modèle en étoile (étape 6) · **fréquence du prototype** : données figées.

### K1 — Livrées à l'heure · O1 · Alerte · V1
- **Formule** : nombre de livrées avec livraison ≤ date promise ÷ nombre de livrées. **Unité** : %. **Grain** : commande. **Dimensions** : mois, État, catégorie, route.
- **Référence** [F] : **96,5 %** (mois de 93,4 % à 97,2 %). **Cible** : ≥ 97,4 % sur la période, ≥ 96,5 % chaque mois.
- **Statut** : vert ≥ 97,4 % · orange de 96,5 % à 97,4 % · rouge < 96,5 %.
- **Rythme réel** : quotidien, revue mensuelle.
- **Action** : en dessous du plancher, revue d'U1 avec U2 et U3 pour savoir quel maillon décroche (K4, K5, K7).

### K2 — Retard moyen des commandes en retard · O1 · Gravité · V1, V3
- **Formule** : moyenne de (livraison − date promise) sur les commandes en retard. **Référence** [F] : **14,7 j**.
- **Sans cible, sans statut** : il qualifie la gravité de K1.

### K3 — Marge de promesse médiane (hors routes critiques) · O2 · **Équilibration** · V1
- **Formule** : médiane de (date promise − livraison) en jours, sur les livrées hors routes critiques. **Référence** [F] : **14 j** (identique toutes routes confondues).
- **Cible** : ≤ 11 j.
- **Statut conditionnel** : vert **seulement si K1 est vert** ; si K1 est rouge, K3 est rouge quelle que soit sa valeur.
- **Affichage** : toujours **sur le même graphique que K1**.

### K4 — Chaîne de la promesse · O1, O2, O3 · Productivité · V1
- **Formule** : médianes des segments validation, vendeur et transport, et **médiane de la marge par commande** (délai promis − délai réel), et non la somme des médianes.
- **Référence** [F] : validation **0,01 j** · vendeur **1,9 j** · transport **7,2 j** · promis **24,1 j** · marge **13,3 j**. Durées négatives exclues et comptées (étape 6).
- **Sans statut** : outil de diagnostic.

### K5 — Remise au transporteur à temps · O3 · Alerte · V2
- **Formule** : nombre de couples (commande, vendeur) remis avant la date limite ÷ nombre de couples remis. **Grain** : commande × vendeur.
- **Référence** [F] : **91,3 %**. **Cible** : ≥ 93,5 %. **Statut** : vert ≥ 93,5 % · orange de 91,3 % à 93,5 % · rouge < 91,3 %.

### K6 — Vendeurs actifs en zone rouge · O3 · Alerte · V2
- **Formule** : vendeurs avec au moins **2 couples par mois** sur la période et plus de 20 % de remises tardives ÷ vendeurs actifs [seuils H].
- **Référence** [F] : **15,3 %** (294 actifs). **Cible** : ≤ 11,5 %.
- **Affichage** : liste triée par volume, volume toujours visible (équilibration volume / fiabilité).

### K7 — Retard des routes critiques · O4 · Alerte · V3
- **Formule** : nombre de commandes en retard ÷ nombre de livrées sur MG→BA, SP→PE, SP→SC (liste figée).
- **Référence** [F] : **8,1 %** (907 commandes) contre 3,5 % pour le réseau. **Cible** : ≤ 5,8 %. Statut sur la période uniquement (volume mensuel insuffisant).

### K8 — Calibrage de la promesse par route · O2, O4 · **Équilibration** · V3
- **Formule** : par route d'au moins 100 livrées, **90ᵉ centile de (livraison − date promise)** au jour près.
  - **Sous-promise** si le 90ᵉ centile > 0 (plus de 10 % de retards).
  - **Raccourcissable** si le 90ᵉ centile ≤ −7 j : 90 % des commandes arrivent au moins 7 jours en avance [k = 7, H].
- **Référence** [F] : 32 routes évaluées · **1 sous-promise** (MG→BA) · **20 raccourcissables**, soit **29 %** du volume.
- **Action** : raccourcir la promesse par paliers sur les routes raccourcissables (O2), l'allonger sur les routes sous-promises (O4).

### K9 — Avis négatifs · OG · Alerte · V1, V4
- **Formule** : nombre de livrées avec un avis de 1 ou 2 ÷ nombre de livrées avec avis. **Référence** [F] : **10,6 %** (couverture des avis : 99 %). **Cible** : ≤ 10,2 %.
- **Statut** : vert ≤ 10,2 % · orange de 10,2 % à 10,6 % · rouge > 10,6 %.

### K10 — Avis négatifs parmi les commandes en retard · O5 · Alerte · V4
- **Formule** : nombre de commandes en retard avec un avis de 1 ou 2 ÷ nombre de commandes en retard avec avis, **éclaté** selon que l'avis a été créé avant ou après la livraison.
- **Référence** [F] :

| | Part des avis | Avis négatifs |
|---|---|---|
| Ensemble des commandes en retard | 100 % | **57,8 %** |
| Avis créés **avant** la livraison | **74,5 %** | **68 %** |
| Avis créés **après** la livraison | 25,5 % | **28 %** |
| Commandes à l'heure (K10b) | — | **8,9 %** |

- **Cible** : ≤ 43,4 % sur la période.
- **Interprétation** : l'enquête part en médiane 2 jours après la date promise, souvent avant la réception du colis. Le mécontentement mesuré vient donc **en bonne partie de la promesse non tenue elle-même**. C'est une association, pas une causalité.
- **Volume** : environ 90 retards avec avis par mois, donc le statut ne se calcule que sur la période.
- **Action** : contact proactif **avant** l'envoi de l'enquête (signal K12).

### K11 — Note moyenne · OG · Complément sans statut · V4
**Référence** [F] : **4,23**. K9 est préféré pour décider, car une moyenne masque les avis négatifs.

### K12 — Alerte précoce « remise tardive » · O3, O5 · **Anticipation** · V4, V2
- **Signal** : la date limite d'expédition d'un vendeur de la commande est dépassée, avec un **seuil paramétrable** de > 0 j ou > 1 j de retard.
- **Calculable sur l'historique ?** **Oui** : le signal est connu **avant** le résultat, il n'y a pas de fuite d'information. **Mais le prototype ne fonctionne pas en temps réel** : il montre « ce que l'alerte aurait signalé ».

| Référence [F] | Seuil > 0 j | Seuil > 1 j |
|---|---|---|
| Part des commandes signalées | 8,7 % | 4,7 % |
| Dont jamais livrées (également alertées) | 37 | 23 |
| Précision : retard parmi les signalées | 12,3 % | **18,5 %** |
| Retard sans signal | 2,7 % | 2,8 % |
| Risque relatif | ×4,6 | **×6,7** |
| Couverture : retards précédés du signal | **30,3 %** | 24,7 % |
| Délai médian entre la date limite et la date promise | 15,6 j | 16,3 j |
| Délai médian entre la remise réelle et la date promise | 6,4 j | 5,5 j |

- **Interprétation** : signal **précoce mais imparfait** (plus de 80 % de fausses alertes, 70 % des retards non couverts).
- **Usage recommandé** : seuil > 1 j pour U4 (contact client), seuil > 0 j pour U2 (relance du vendeur, peu coûteuse).
- Les autres retards sont **probablement** liés au transport [H, non observable].

### K13 — Indice saisonnier prévisionnel · O1 · **Anticipation** · V1
- **Formule** : volume du même mois de l'année précédente ÷ tendance linéaire de l'année précédente.
- **Référence 2017** [F] : novembre **1,30** (son taux de retard monte à 12,4 %), janvier 0,65, les autres mois entre 0,86 et 1,25.
- **Calculable sur l'historique ?** Oui, mais **une seule année** est observée : la répétition du pic de novembre est une hypothèse [H], plausible avec le Black Friday.
- **Usage** : pas de pic attendu entre janvier et août 2018. L'indicateur sert à **préparer la fin d'année 2018**.

## 6. Couverture des objectifs
| Objectif | Alerte | Équilibration | Anticipation | Compléments |
|---|---|---|---|---|
| OG | K9 | — | — | K11 |
| O1 | K1 | — | K13 | K2, K4 |
| O2 | — | **K3 × K1**, K8 | — | K4 |
| O3 | K5, K6 | K6 (volume) | **K12** | K4 |
| O4 | K7 | K8 | — | K2 |
| O5 | K10 | — | **K12** | — |

## 7. Questions ouvertes
1. Validez-vous la **v2 des 13 indicateurs** ?
2. Seuil de l'alerte K12 par défaut : **> 1 j** pour le contact client et **> 0 j** pour la relance du vendeur ?

## 8. Prochaine étape
Étape 6 : collecte des informations et ETL (déjà réalisée en parallèle, à présenter).
