# GIMSI — Étape 10 : Audit du système
*Projet « Promise-to-Experience Control Tower » — version 1, rédigée le 22/11*

Légende : **[F]** fait mesuré sur les données · **[H]** hypothèse ou proposition · **[C]** notion du cours.

## 1. But de l'étape (selon le cours)
Le système de tableaux de bord n'est pas figé. L'audit vérifie **dans la durée** que le système reste **pertinent** (les objectifs et les indicateurs servent toujours la décision) et **fiable** (les chiffres sont justes et le feed-back fonctionne). Il s'appuie sur une **cartographie des risques** (probabilité × gravité) et débouche sur des **révisions** : indicateur inadapté, objectif modifié, décideur qui veut affiner [C].

Dans notre projet, l'audit est fait **a posteriori** : nous jouons U1 fin août 2018, qui confronte le système à ses huit premiers mois d'usage (période d'objectif janvier-août 2018).

## 2. Audit de fiabilité : les chiffres sont-ils justes ?
| Contrôle | Résultat [F] |
|---|---|
| Contrôles qualité après ETL | **22 sur 22** réussis (étape 6), relancés le 21/11 sur un autre poste : 0 échec |
| Calcul indépendant sur les CSV bruts | Identique au modèle pour les 9 indicateurs vérifiés (`kpi_check.py`) |
| Revue indépendante des 13 indicateurs | Valeurs retrouvées à moins de 0,1 point ; 1 problème bloquant, 7 importants, 3 mineurs, tous corrigés (étape 5) |
| Tableau de bord contre calculs Python | **24 tests sur 24** (`test_dashboard.py`), 0 erreur JavaScript |
| Reproductibilité | Même entrée, mêmes sorties ; reconstruction complète en moins d'une minute |

**Conclusion** : la chaîne de calcul est fiable. Les risques restants portent sur la **pertinence** et sur les **données absentes**, pas sur les calculs.

## 3. Audit de pertinence : le système a-t-il aidé à décider ?
### 3.1 Résultats de la période d'objectif (janvier-août 2018) [F]
| Objectif | Référence 2017 | Cible | 2018 | Statut |
|---|---|---|---|---|
| OG Avis négatifs (K9) | 10,6 % | ≤ 10,2 % | 13,4 % | Rouge |
| O1 Livrées à l'heure (K1) | 96,5 % | ≥ 97,4 % | 92,3 % | Rouge |
| O2 Marge médiane hors routes critiques (K3) | 14 j | ≤ 11 j si K1 vert | 12 j | Bloqué (K1 rouge) |
| O3 Remise à temps (K5) | 91,3 % | ≥ 93,5 % | 91,5 % | Orange |
| O3 Vendeurs en zone rouge (K6) | 15,3 % | ≤ 11,5 % | 11,5 % | Orange (à 0,04 point) |
| O4 Retard des routes critiques (K7) | 8,1 % | ≤ 5,8 % | 10,1 % | Rouge |
| O5 Avis négatifs si retard (K10) | 57,8 % | ≤ 43,4 % | 62,9 % | Rouge |

### 3.2 Lecture
- La dégradation est **concentrée en février-mars 2018** : 85,9 % puis 81,0 % à l'heure, alors que le délai réel médian montait à 14,3 j et 13,4 j et que la marge médiane **baissait** à 10 j puis 8 j [F].
- Le volume mensuel a **doublé** par rapport à 2017 (6 000 à 7 000 commandes livrées par mois) [F].
- **Ce que le système aurait apporté** : la règle d'arbitrage de l'étape 7 (« raccourcir la promesse seulement si K1 est vert deux mois de suite ») aurait bloqué la baisse de marge pendant la chute. Le système joue donc son rôle d'**équilibration** entre O1 et O2 [H : association, pas causalité ; les causes de la hausse du délai réel ne sont pas observables].
- **Ce qu'il n'aurait pas apporté** : l'alerte K12 ne couvre que 18 % des retards de 2018. L'essentiel des retards vient d'un maillon que le système ne voit pas : le transport.

### 3.3 Les cibles étaient-elles bien fixées ?
Les cibles −25 % étaient atteignables sur les mois de référence, mais elles supposaient un volume stable. Avec un volume doublé, elles se sont révélées **trop ambitieuses à court terme** [H]. Proposition : garder la règle, mais ajouter un **indicateur de contexte** (volume mensuel par rapport à la référence) affiché à côté de K1, pour qu'U1 lise les résultats à la lumière de la charge.

## 4. Révision des indicateurs (trois causes du cours) [C]
| Indicateur | Constat de l'audit | Décision proposée [H] |
|---|---|---|
| K1 Livrées à l'heure | Surestimé en fin de période : 1 214 commandes de 2018 (2,2 %) ne sont pas encore livrées et sont exclues | **Ajuster** : afficher à côté la part de commandes en cours ; ne juger un mois qu'une fois 95 % de ses commandes livrées |
| K3 Marge de promesse | Bloqué tout 2018 (K1 rouge), donc jamais évalué | **Garder** : c'est le comportement voulu |
| K6 Zone rouge | Statut qui bascule pour 0,04 point | **Ajuster** : ajouter une marge d'hystérésis (±1 point) avant de changer de statut |
| K7 Routes critiques | Liste figée sur 2017 (3 routes) ; en 2018, d'autres routes peuvent devenir critiques | **Ajuster** : revoir la liste chaque trimestre, sans toucher à celle de la période en cours |
| K8 Calibrage par route | 2018 : 17 routes sous-promises sur 50 évaluées, 0 raccourcissable (la référence en comptait 20) | **Garder** : en 2018, il signale qu'il faut **allonger** la promesse sur ces routes, pas la raccourcir ; il guidera O2 quand K1 redeviendra vert |
| K10 Avis négatifs si retard | 74 % des avis des retards sont créés avant la livraison | **Garder**, séparé avant / après livraison ; c'est là qu'O5 peut agir |
| K12 Alerte remise tardive | Risque × 5,3, mais 18 % des retards couverts et 80 % de fausses alertes | **Garder** pour U2 (relance peu coûteuse) ; **ne pas** l'utiliser seul pour U4 |
| K2, K11 | Compléments sans cible ni action propre | **Garder** comme contexte, hors statut |
| Nouveau : volume mensuel | La charge explique une partie de 2018 | **Ajouter** comme indicateur de contexte en V1 |

Chaque modification est inscrite au **journal des modifications** (date, auteur, motif), signée et communiquée à tous les utilisateurs (étape 4).

## 5. Cartographie des risques (probabilité × gravité) [H]
| | Probabilité moyenne | Probabilité élevée | Probabilité certaine |
|---|---|---|---|
| **Gravité élevée** | R3 | | R5 |
| **Gravité moyenne** | R6 | R2 | R1 |
| **Gravité faible** | | R4 | |

| Risque | Description | Correction proposée |
|---|---|---|
| **R1** | Données figées 2016-2018, pas de temps réel : les alertes sont des simulations | Brancher le modèle sur le système de commandes (actualisation quotidienne) |
| **R2** | Alerte K12 imparfaite : 80 % de fausses alertes, 18 % des retards couverts | Seuil réglable (déjà fait) ; ajouter le suivi du colis pour couvrir le transport |
| **R3** | Les cibles sont nos hypothèses, sans validation par une vraie direction | Les faire valider par la direction ; revue trimestrielle des cibles |
| **R4** | K1 surestimé en fin de période (commandes non livrées exclues) | Afficher la part de commandes en cours ; règle des 95 % livrées |
| **R5** | Transport non observable : aucun transporteur dans les données | Obtenir les données transporteur et les événements de suivi |
| **R6** | Seuil de zone rouge (20 %, 2 couples par mois) arbitraire | Plan d'amélioration avant toute sanction ; hystérésis ; revue du seuil après 2 trimestres |

**Priorités** : R5 et R3 (gravité élevée), puis R1 et R2.

## 6. Feed-back : la troisième limite du cours
Le cours cite la **fiabilité du feed-back** parmi les limites d'un système de tableaux de bord [C]. Les données ne contiennent **aucune action réelle** (relance d'un vendeur, contact d'un client). Le modèle de **journal des actions** proposé à l'étape 7 (date, indicateur, statut, cause, action, responsable, échéance) est donc vide. Sans lui, on voit les résultats mais on ne peut pas les attribuer aux actions. C'est la **première chose à mettre en place** dans un déploiement réel.

## 7. Informations manquantes à obtenir
| Information | Sert à | Risque traité |
|---|---|---|
| Transporteur et événements de suivi du colis | Couvrir le transport, compléter K12 | R2, R5 |
| Journal des actions (relances, contacts) | Mesurer l'effet des actions (O3, O5) | Feed-back |
| Contacts client et réclamations | Évaluer O5 au-delà de la note | Feed-back |
| Paniers abandonnés et conversion | Mesurer l'effet d'une promesse plus courte (O2) | R3 |
| Coûts et marges | Introduire un objectif de rentabilité | Hors périmètre actuel |

## 8. Plan d'amélioration du système
| Priorité | Amélioration | Responsable | Échéance [H] |
|---|---|---|---|
| 1 | Obtenir les données transporteur | U3 avec la direction | Trimestre 1 |
| 2 | Mettre en service le journal des actions | U1 | Immédiat |
| 3 | Ajouter l'indicateur de volume et la part de commandes en cours (K1) | Équipe BI | Mois 1 |
| 4 | Hystérésis sur K6, revue trimestrielle de la liste K7 | U2, U3 | Revue trimestrielle |
| 5 | Faire valider les cibles par la direction | U1 | Prochain comité |
| 6 | Fiche de performance individuelle pour les vendeurs (perspective de l'étape 2) | U2 | Trimestre 2 |

## 9. Conclusion de la démarche GIMSI
Le système répond à la problématique de l'étape 1 sur trois points : il **sépare les maillons** (vendeur, transport, satisfaction), il **arbitre** entre tenir et raccourcir la promesse, et il **anticipe** par le signal vendeur. Ses limites tiennent aux **données absentes** (transport, actions, coûts) et à son caractère **historique**. L'audit transforme ces limites en un plan d'amélioration concret, ce qui est la finalité de l'étape 10 : un système qui se révise au lieu de se figer.

## 10. Questions ouvertes
1. Validez-vous les révisions d'indicateurs proposées (section 4) ?
2. Validez-vous la cartographie des risques et le plan d'amélioration ?
