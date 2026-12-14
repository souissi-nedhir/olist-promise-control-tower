# GIMSI — Étape 7 : Système de tableaux de bord
*Projet « Promise-to-Experience Control Tower » — version 1.1, validée le 17/11*

Légende : **[C]** notion du cours · **[H]** règle de fonctionnement proposée (simulée).

## 1. But de l'étape (selon le cours)
« Le décideur et son tableau de bord ne sont pas isolés. » Il faut étudier les **échanges entre tableaux de bord** et assurer la **cohérence globale**. L'autonomie des décideurs ne doit pas conduire à « une somme d'actions désordonnées et opportunistes » [C]. Le cours cite trois limites à surveiller : la **fixation des objectifs**, la **pertinence des indicateurs** et la **fiabilité du feed-back**.

## 2. Le système : 4 tableaux de bord, une seule source de vérité
| Tableau de bord | Décideur | Rythme réel [H] | Reçoit de | Transmet à |
|---|---|---|---|---|
| V2 Vendeurs | U2 | Quotidien (relances), revue hebdomadaire | Modèle (K5, K6, K12) | V1 : K5, K6, actions vendeurs · V4 : signal K12 |
| V3 Routes | U3 | Revue hebdomadaire | Modèle (K7, K8, K2) | V1 : K7, propositions de délai par route issues de K8 |
| V4 Expérience et alerte | U4 | Quotidien (contacts), revue hebdomadaire | Modèle (K9 à K11) + signal K12 venu de V2 | V1 : K9, K10 avant / après livraison |
| **V1 Tour de contrôle** | **U1** | Comité mensuel | Synthèses de V2, V3, V4 + K1, K3, K4, K13 | Décisions : cibles, politique de promesse, arbitrages |

**Accès global aux données → échange d'informations structurées** [C] : toutes les vues lisent le **même modèle en étoile** (étape 6), avec **une seule définition par indicateur** (fiches de l'étape 5). Deux décideurs ne peuvent donc pas obtenir deux chiffres différents pour le même indicateur.

## 3. Circulation de l'information et instances de décision [H]
1. **Au quotidien** (dans un système réel) : U2 relance les vendeurs dont la date limite est dépassée (K12, seuil > 0 j). U4 contacte les clients des commandes en retard de remise de plus d'un jour (K12, seuil > 1 j), **avant l'envoi de l'enquête**.
2. **Revue opérationnelle hebdomadaire** (U2, U3, U4) : chacun présente une **fiche de revue standard** (indicateur · statut · cause probable · action · responsable · échéance). Les problèmes qui traversent plusieurs maillons sont traités ensemble, par exemple un vendeur lent sur une route critique.
3. **Comité de pilotage mensuel** (U1, avec U2, U3 et U4) : lecture de V1, arbitrages, mise à jour du **journal des actions**. C'est le même rôle que le « comité de pilotage » du cours.
4. **Revue trimestrielle du système** : pertinence des indicateurs et des seuils, ce qui alimente l'audit (étape 10).

## 4. Règles de cohérence : éviter les actions désordonnées [C]
### 4.1 Droits de décision (qui décide quoi)
| Décision | Décide | Propose | Est informé |
|---|---|---|---|
| Modifier le délai promis (global ou par route) | **U1** | U3 (à partir de K8), U2 | U4 |
| Plan d'amélioration ou avertissement d'un vendeur | **U2** | — | U1 |
| Négociation avec les transporteurs | **U3** | — | U1 |
| Contact proactif d'un client | **U4** | — | — |
| Changer une cible, un seuil ou une définition d'indicateur | **U1, après revue trimestrielle** | Tous | Tous (modification **signée et communiquée**, selon le cours) |

### 4.2 Arbitrages prédéfinis entre objectifs en tension
| Tension | Risque | Règle d'arbitrage |
|---|---|---|
| **O2 (raccourcir) contre O1 (tenir)** | Promettre plus court fait monter les retards | O2 n'est activé **que si K1 est vert deux mois de suite**, et **seulement sur les routes raccourcissables de K8**. Il est suspendu dès que K1 passe à l'orange |
| **O2 contre O4** | U1 raccourcit pendant qu'U3 allonge | Les routes critiques sont **exclues de O2 et de K3** |
| **O3 contre l'offre de vendeurs** | Sanctionner fait partir les vendeurs | Pas de sanction sous le volume minimal de K6 ; toujours **un plan d'amélioration avant un avertissement** |
| **O5 contre O1** | Le contact client masque le problème au lieu de le régler | K10 est toujours lu **avec** K1 et K5 ; le contact ne remplace pas l'action sur la cause |

### 4.3 Mesure de la performance globale
Chaque indicateur local se rattache à un objectif local, et chaque objectif local à l'objectif global OG (arbre de l'étape 3). Par exemple : K5 (vendeur) → O3 → réduction des retards (K1, O1) → avis négatifs (K9, OG). V1 affiche cette **chaîne de contribution**, pour que U1 voie quel maillon fait bouger OG.

## 5. Les limites du système (cours) et nos parades
| Limite [C] | Dans notre système | Parade |
|---|---|---|
| **Fixation des objectifs** (objectifs flous ou hors politique générale) | Les cibles sont **nos hypothèses** (règle de −25 %) | Règles écrites et revues chaque trimestre (étape 10) ; cibles reliées à la finalité |
| **Pertinence des indicateurs** | K12 est imparfait (plus de 80 % de fausses alertes, 70 % des retards non couverts) ; K13 repose sur une seule année | Imperfections **affichées** dans les fiches ; seuils paramétrables ; réévaluation trimestrielle |
| **Fiabilité du feed-back** (suivre l'effet des actions) | **Aucune donnée d'action** dans le dataset (contacts, relances, plans vendeurs) | **Journal des actions** (date, action, cible, responsable), à relier aux indicateurs. Dans le prototype, ce journal est un **modèle vide** : nous ne fabriquons aucune action. C'est un besoin d'information prioritaire pour l'audit |

## 6. Ce que le prototype montrera, et ce qu'il ne montrera pas
- **Montré** : les 4 vues et l'annexe, alimentées par le même modèle ; la navigation de V1 vers le diagnostic ; les statuts par rapport aux cibles ; la simulation de l'alerte K12.
- **Non montré** : les échanges réels entre personnes, les réunions, les actions et leurs effets. Ce sont des **règles d'organisation proposées**, présentées comme telles.

## 7. Décisions (17/11)
1. Instances et matrice des droits de décision **validées**.
2. Le journal des actions est **décrit dans la présentation seulement**, pas inclus dans le tableau de bord.

## 8. Prochaine étape
Étape 8 — **Choix des progiciels** : grille de critères pour comparer les outils (Power BI, Tableau, Looker Studio, Metabase, tableau de bord web codé…). **Nous aurons besoin de vos informations sur votre environnement technique.**
