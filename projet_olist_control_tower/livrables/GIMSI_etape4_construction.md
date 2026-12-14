# GIMSI — Étape 4 : Construction du tableau de bord
*Projet « Promise-to-Experience Control Tower » — version 1.1, validée le 17/11*

Légende : **[C]** exigence ou notion du cours · **[H]** choix de conception à valider.

## 1. But de l'étape (selon le cours)
Définir la **structure** du tableau de bord du décideur et la **relation entre les informations de l'entreprise et les indicateurs**. Le tableau de bord doit être un **instrument cohérent**, pas un assemblage d'indicateurs [C].

## 2. Principes de conception tirés du cours
### 2.1 Le modèle du pilote (partie 1)
Le décideur **perçoit** (mesure), **décide**, **agit**, sous des **contraintes** et des **perturbations**, en fonction d'**objectifs**. Chaque vue répond donc, dans cet ordre, à trois questions :
1. **Où en est-on par rapport à l'objectif ?** (perception)
2. **Où et pourquoi ça décroche ?** (diagnostic)
3. **Sur quoi agir ?** (liste actionnable)

### 2.2 Les défauts du tableau de bord classique (partie 1) et nos parades
| Défaut cité par le cours | Parade dans notre conception |
|---|---|
| Perte de précision (décideur loin du terrain) | Descente du global vers la route, le vendeur, puis la commande |
| Boucle de mesure trop longue | Granularité mensuelle pour U1 ; hebdomadaire pour U2, U3 et U4 |
| Information incomplète | La livraison **et** la satisfaction dans la même vue |
| Présentation standardisée et universelle | Une vue **par décideur**, centrée sur ses décisions |

## 3. Structure proposée : 1 vue de synthèse, 3 vues de diagnostic, 1 annexe [H]
| Vue | Utilisateur | Question de décision | Objectifs | Contenu principal |
|---|---|---|---|---|
| **V1 – Tour de contrôle de la promesse** | U1 (sponsor) | La promesse est-elle tenue et bien calibrée ? | OG, O1, O2 | Indicateurs clés par rapport à la cible et à 2017 ; tendance mensuelle ; **chaîne de la promesse** (où passe le temps : validation, vendeur, transport, marge restante) ; graphique d'équilibre marge / ponctualité |
| **V2 – Vendeurs** | U2 | Quels vendeurs fragilisent la promesse ? | O3 | Remise à temps par rapport à la cible ; **matrice vendeurs** fiabilité de remise × note moyenne ; liste « zone rouge » triée par volume |
| **V3 – Routes et régions** | U3 | Quelles routes sont lentes ou imprévisibles ? | O4 | Matrice ou carte État vendeur → État client ; routes critiques ; dispersion du délai réel par rapport au délai promis |
| **V4 – Expérience client et alerte précoce** | U4 | Quelles commandes risquent un mauvais avis ? | O5, OG | Note selon le retard (en jours) ; **simulation d'alerte précoce** fondée sur la remise tardive, avec ce qu'elle aurait détecté |
| **Annexe – Qualité des données** | Tous, et l'audit | Peut-on faire confiance aux chiffres ? | — | Lignes exclues et pourquoi, contrôles avant et après l'ETL, couverture des champs |

**Navigation** : V1 est la porte d'entrée. Chaque indicateur de V1 renvoie vers la vue de diagnostic concernée.

**Filtres communs** : période (référence 2017 / objectif 2018), État client, catégorie de produit.

**Conventions visuelles** [H] :
- Chaque graphique porte une **ligne de cible** et une **ligne de référence 2017**.
- Un code de statut (atteint / proche / hors cible) avec des seuils marqués comme **hypothèses**.
- Chaque chiffre indique sa source et sa période.

## 4. Les catégories d'indicateurs du cours, réparties dans la structure
Ceci est un aperçu ; les fiches détaillées viendront à l'étape 5.

| Catégorie [C] | Rôle | Dans notre tableau de bord | Calculable sur l'historique ? |
|---|---|---|---|
| **Alerte** | Signaler un écart qui exige une action | Ponctualité mensuelle sous 95 % (V1) ; vendeur en zone rouge (V2) ; route critique au-dessus de sa cible (V3) | Oui |
| **Équilibration** | Montrer un arbitrage entre deux objectifs | **Marge de promesse × ponctualité** (O2 contre O1, V1) ; volume du vendeur × fiabilité (V2), pour ne pas sanctionner un petit vendeur sur trois commandes | Oui |
| **Anticipation** | Prévenir avant que le résultat ne se dégrade | **Remise tardive au transporteur → risque de retard client** (V4, V2) ; **saisonnalité des pics**, par exemple novembre 2017, pour préparer novembre 2018 (V1) | **Oui, a posteriori** : l'association est mesurable sur l'historique, mais le prototype ne fonctionne pas en temps réel |
| **Performance : productivité** | Efficacité d'une activité | Délai de préparation du vendeur (V2) ; délai de transit (V3) | Oui |
| **Performance : progrès** | Chemin parcouru et restant | Écart à la cible et trajectoire 2018 par rapport à 2017 (toutes les vues) | Oui |

## 5. Lien entre informations et indicateurs (aperçu pour l'étape 6)
| Vue | Tables sources (étape 2) |
|---|---|
| V1 | `orders` (dates), `order_reviews` |
| V2 | `order_items` (vendeur, date limite), `orders`, `sellers`, `order_reviews` |
| V3 | `orders`, `customers`, `sellers`, plus éventuellement `geolocation` agrégée par État |
| V4 | `orders`, `order_items`, `order_reviews` |
| Annexe | Toutes, avec le journal de l'ETL |

## 6. Cohérence globale : les trois niveaux du cours [C]
1. **Avec les objectifs** : chaque visuel est rattaché à un objectif (OG, O1 à O5). **Aucun visuel orphelin** : un graphique qui n'éclaire aucune décision est retiré.
2. **Entre les informations visualisées** (comportements opposés) :
   - O1 et O2 sont montrés **sur le même graphique**, pour que réduire la marge ne se fasse jamais sans voir l'effet sur la ponctualité.
   - En V2, un taux n'est affiché qu'**à partir d'un volume minimal**, et le volume est toujours affiché à côté. Cela évite qu'U2 sanctionne des vendeurs sur des échantillons trop petits.
   - La note client est suivie pour **toutes** les commandes, pas seulement les retards, pour ne pas pousser U4 à ne regarder que les retards.
3. **Avec l'évolution du système** : un **journal des modifications** (date, auteur, motif). Il reprend les trois causes de révision du cours : indicateur inadapté, objectif modifié, décideur qui veut affiner. Toute modification est **signée et communiquée** à tous les utilisateurs [C].

## 7. Ce que cette structure ne fait pas (honnêteté)
- Elle ne montre **pas de rentabilité** (aucune donnée de coûts).
- Elle ne fonctionne pas en **temps réel** : l'alerte de V4 est une simulation sur l'historique.
- Elle ne **nomme pas** de transporteur (absent des données) ni de vendeur (identifiants anonymisés).

## 8. Décisions
1. Structure **V1 à V4 plus l'annexe qualité** validée.
2. L'annexe qualité figure **seulement dans le tableau de bord**, pas dans la présentation.

## 9. Prochaine étape
Étape 5 — **Choix des indicateurs** : une fiche complète par indicateur (objectif, formule, unité, grain, dimensions, filtres, source, fréquence, interprétation, action), la grille de sélection notée de 0 à 3 du cours, et une vérification de constructibilité sur les données.
