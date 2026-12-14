# GIMSI — Étape 1 : Environnement de l'entreprise
*Projet « Promise-to-Experience Control Tower » — dataset Olist — version 2, validée le 17/11*

Légende : **[F]** fait tiré du dataset (calculé par nous) · **[O]** déclaration d'Olist (README officiel, non daté) · **[H]** hypothèse de contexte à valider · **[P]** constat préliminaire, recalculé proprement à l'étape 6.

## 0. Provenance des données
- Source de référence : Kaggle, *Brazilian E-Commerce Public Dataset by Olist*.
- Accès effectif : dépôt GitHub officiel d'Olist `olist/work-at-olist-data` (licence MIT, dernier commit le 4 mars 2022). On y trouve les 9 mêmes fichiers CSV et les mêmes volumes que la version Kaggle (99 441 commandes). Kaggle n'était pas joignable depuis notre environnement.
- Olist précise que les données sont **un échantillon**, extrait **sans traitement** de son système transactionnel [O].

## 1. But de l'étape (selon le cours)
Analyser l'environnement économique et la stratégie pour : définir le **périmètre et la portée**, contrôler la **finalité**, mesurer l'**engagement de la direction** et la **participation**, et évaluer la **difficulté**. Le cours précise que cette étape doit rester rapide et non exhaustive.

## 2. L'entreprise et son marché
- **Olist** est une plateforme brésilienne qui permet à des commerçants indépendants de vendre sur les grandes marketplaces. Elle se décrit comme « la plus grande boutique de grands magasins des marketplaces », avec plus de 9 000 commerçants partenaires et plus de 950 000 produits au catalogue [O].
- Dans l'échantillon [F] : 99 441 commandes de septembre 2016 à octobre 2018, 96 096 clients uniques répartis dans les 27 États, 3 095 vendeurs dans 23 États, 32 951 produits, 73 catégories, 13,59 M BRL de ventes d'articles et 2,26 M BRL de fret (14,2 % du montant total).

### Complexité du marché (grille du cours, figure 3.1)
| Branche | Constats |
|---|---|
| **Clientèle** | Particuliers, nombreux et dispersés [F]. Très peu d'achats répétés : 3,1 % des clients ont plus d'une commande [F]. Clients exigeants sur les délais, car le retard est fortement associé à une mauvaise note [P]. |
| **Concurrence** | Créneau très concurrentiel : grandes marketplaces et autres intégrateurs [H]. Faibles barrières à l'entrée pour les plateformes [H]. |
| **Environnement** | Pays très étendu, logistique hétérogène selon les régions [H]. Ventes concentrées sur SP, RJ et MG [F]. |
| **Produits** | Catalogue large et peu personnalisé : 73 catégories [F]. Produits physiques qui doivent être expédiés : le délai fait partie du produit [H]. |
| **Fournisseurs et partenaires** | Environ 3 000 vendeurs indépendants, très concentrés : 60 % sont à SP et les 10 % les plus actifs font 68 % des articles [F]. 64 % des articles sont expédiés vers un autre État que celui du vendeur [F]. Les transporteurs sont **absents des données** : Olist ne maîtrise ni la préparation (vendeur) ni le transport [H]. |

**Conclusion** : la complexité du marché est **élevée sur la branche partenaires**. La promesse faite au client dépend d'acteurs qu'Olist ne contrôle pas directement.

### Stratégie (grille de Porter du cours)
- [H] Olist vise une **cible large** et se **différencie** par le service rendu aux petits commerçants, qui accèdent aux marketplaces sans avoir à gérer eux-mêmes ce canal. Sa stratégie ne repose pas sur la domination par les coûts.
- Conséquence [H] : sur une marketplace, la réputation s'attache à la plateforme. Un vendeur qui ne tient pas la promesse **dégrade la réputation collective**. La fiabilité de l'expérience fait donc partie de la différenciation.

### SWOT (synthèse)
| | Positif | Négatif |
|---|---|---|
| **Interne** | **Forces** : réseau de vendeurs ; données horodatées tout au long du parcours [F] ; une promesse prudente avec un délai médian promis de 23 jours contre 10 jours réels [P]. | **Faiblesses** : contrôle indirect des vendeurs et transporteurs ; très faible fidélisation [F] ; aucune donnée de coûts. |
| **Externe** | **Opportunités** : promettre des délais plus courts et plus justes pour mieux convertir [H] ; donner des avantages aux vendeurs fiables (question posée par Olist dans son README [O]). | **Menaces** : concurrents plus rapides [H] ; avis négatifs publics [H] ; inégalités logistiques entre régions [H]. |

### Politique interne (grille managériale du cours)
Non observable dans les données. Nous adoptons l'hypothèse d'un **style participatif (9,9)** [H], cohérent avec le pilotage partagé entre Olist et ses vendeurs que nous proposons.

## 3. Problématique retenue
> **Comment Olist peut-il fiabiliser sa promesse de livraison et protéger la satisfaction client, alors que l'exécution dépend de milliers de vendeurs indépendants et de transporteurs qu'il ne contrôle pas ?**

Constat préliminaire qui la justifie [P] : 6,8 % des commandes livrées arrivent après la date estimée. Leur note moyenne est de **2,27 sur 5, contre 4,29** pour les commandes à l'heure, alors que la date promise est déjà très prudente. C'est une **association**, pas une preuve de causalité. Ce qui est en jeu, c'est à la fois **l'exécution** (les retards) et **le calibrage** de la promesse (un délai très prudent peut freiner l'achat [H]).

## 4. Résultats de l'étape (livrables exigés par le cours)
| Résultat | Proposition |
|---|---|
| **Finalité** | Améliorer l'expérience client après l'achat en faisant de la promesse de livraison un engagement fiable, piloté avec les vendeurs. |
| **Portée** | Processus « de la commande à l'avis » : validation, préparation et remise au transporteur par le vendeur, transport, livraison, avis. **Période proposée : janvier 2017 à août 2018**, soit 20 mois complets ; les mois très creux de 2016 et de septembre-octobre 2018 sont exclus [H, à confirmer à l'étape 6]. **Hors champ** : acquisition et marketing, fixation des prix, marges et rentabilité (pas de données de coûts). |
| **Engagement de la direction** | Simulé [H] : un sponsor fictif, le *Directeur des Opérations Marketplace*. Dans notre projet, le rôle de validation est tenu par l'encadrant et l'équipe, comme les groupes de travail du cours qui « disposent du pouvoir de validation de l'étape ». |
| **Difficulté** | **Moyenne à élevée.** Données : 9 tables à grains différents (risque de double comptage), géolocalisation bruitée, avis en portugais, pas de données transporteur. Organisation : les acteurs clés sont externes. Méthode : prototype sur l'historique, pas du temps réel. |
| **Degré de coopération** | Côté vendeurs, une coopération à **obtenir** (indépendants qu'il faut inciter, d'où l'intérêt d'un pilotage transparent) [H]. En interne, une coopération supposée bonne [H]. |

## 5. Décisions prises (v2, 17/11)
1. **Sponsor fictif retenu** : le *Directeur des Opérations Marketplace*, décideur principal. L'équipe lui a délégué ce choix.
2. **Période retenue : janvier 2017 à août 2018** (20 mois complets). Seuls 329 commandes sont exclues sur 2016, et 20 sur septembre-octobre 2018. Ces mois incomplets fausseraient les tendances mensuelles. La règle exacte sera contrôlée à l'étape 6.
3. **Contraintes de soutenance** : le 23/11, 7 groupes passent en 1 h 30, soit environ **12 min 50 par groupe**, changement de groupe compris.
   - Format proposé : **9 à 10 min d'exposé, 2 à 3 min de questions**, et environ 1 min de marge pour l'installation [H : la répartition entre exposé et questions n'est pas connue].
   - Conséquence : **10 à 12 diapositives de contenu** au maximum (environ 1 min par diapositive), plus une annexe pour les questions du jury.

## 6. Questions encore ouvertes
- Quelle est la taille de l'équipe ? Cela sert à répartir la parole à l'oral.

## 7. Prochaine étape
Étape 2 — **Identification de l'entreprise** : cartographier le processus « de la commande à l'avis » (activités, entrées et sorties, acteurs) et identifier les utilisateurs du tableau de bord et leurs besoins.
