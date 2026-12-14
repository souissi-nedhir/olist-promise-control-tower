# GIMSI — Étape 3 : Définition des objectifs
*Projet « Promise-to-Experience Control Tower » — **version 2** (corrigée après revue indépendante), à re-valider*

Légende : **[F]** fait calculé sur le dataset · **[H]** hypothèse ou choix de simulation à valider · **[C]** exigence du cours.

> **Ce qui change par rapport à la v1 (validée le 17/11)**
> - La v1 prenait toute l'année 2017 comme référence, alors que la période d'objectif (janvier-août 2018) exclut le pic de novembre-décembre. Les cibles O1, O4 et OG étaient donc **déjà atteintes sur les mêmes mois de 2017**, sans aucun progrès.
> - La v2 compare désormais **des mois identiques** : référence **janvier-août 2017**.
> - Toutes les cibles suivent **une règle unique et explicite**.
> - Les routes critiques sont re-figées sur cette référence.

## 1. But de l'étape (selon le cours)
Choisir les objectifs les plus utiles pour décider. Un objectif doit être **borné**, **mesurable**, **accessible**, **réaliste** (actions : qui, avec quoi, combien de temps, quand, priorités, dépendances), **fédérateur** et **constructif** [C].

## 2. Règle du jeu (simulation)
- Olist n'a publié aucune cible : **toutes les cibles sont nos hypothèses** [H].
- Nous jouons le décideur au **31 août 2017**, qui fixe les objectifs de **janvier à août 2018**.
- **Référence** : janvier-août 2017 (22 968 commandes, dont 21 997 livrées) [F]. Ce sont les **mêmes mois** que la période d'objectif, ce qui neutralise la saisonnalité.
- **Septembre-décembre 2017** est conservé comme **contexte** pour anticiper les pics, sans servir de référence.
- **Garde-fou** : les cibles sont calculées uniquement à partir de la référence, par règle. 2018 n'a pas été regardé.
- **Règle générale des cibles** [H] : **réduire de 25 % le taux d'échec** par rapport à la référence, par exemple le taux de retard ou de remise tardive. Les exceptions sont justifiées objectif par objectif.

## 3. Situation de référence (janvier-août 2017) [F]
| Mesure | Référence |
|---|---|
| Livrées à l'heure | **96,5 %** (mois de 93,4 % à 97,2 %) |
| Marge de promesse médiane | **14 j** (délai promis médian 24,1 j) |
| Remise au transporteur à temps | **91,3 %** |
| Vendeurs actifs (au moins 16 couples, soit 2 par mois) en zone rouge (plus de 20 % de remises tardives) | **15,3 %** (294 vendeurs actifs) |
| Routes critiques (au moins 100 commandes, retard supérieur à 2 fois celui du réseau) | **MG→BA, SP→PE, SP→SC** : 907 commandes, **8,1 %** de retards contre 3,5 % pour le réseau |
| Avis négatifs (commandes livrées) | **10,6 %** (note moyenne 4,23) |
| Avis négatifs parmi les commandes en retard / à l'heure | **57,8 %** contre **8,9 %** |
| … dont avis **créés avant la livraison** (commandes en retard) | **74,5 %** de ces avis, négatifs à **68 %**. Après livraison : négatifs à 28 % |

**Découverte** : pour les commandes en retard, l'enquête de satisfaction part **avant** que le client ait reçu le colis, en médiane 2 jours après la date promise. La note mesure alors en grande partie la **promesse non tenue**. C'est une **association** à présenter avec prudence, pas une causalité.

## 4. Méthode de sélection
Notation de 0 à 3 sur les six critères du cours, inchangée par rapport à la v1. La notation de 0 à 3 vient de la grille du cours pour les indicateurs ; **son application aux objectifs est notre adaptation**.

| Objectif candidat | Borné | Mesurable | Accessible | Réaliste | Fédérateur | Constructif | Total /18 | Décision |
|---|---|---|---|---|---|---|---|---|
| Tenir la promesse de livraison | 3 | 3 | 2 | 3 | 3 | 3 | **17** | ✅ O1 |
| Fiabiliser la remise des vendeurs | 3 | 3 | 2 | 3 | 2 | 3 | **16** | ✅ O3 |
| Réduire le taux d'avis négatifs | 3 | 3 | 2 | 2 | 3 | 3 | **16** | ✅ OG |
| Sécuriser les routes critiques | 3 | 3 | 2 | 2 | 2 | 3 | **15** | ✅ O4 |
| Limiter les dégâts des retards | 3 | 3 | 2 | 2 | 2 | 3 | **15** | ✅ O5 |
| Calibrer la promesse | 3 | 3 | 3 | 2 | 1 | 2 | **14** | ✅ O2, sous contrainte |
| Augmenter le chiffre d'affaires | 3 | 3 | 1 | 1 | 3 | 1 | 12 | ❌ hors finalité |
| Améliorer la marge | 3 | **0** | 1 | 1 | 3 | 2 | 10 | ❌ non mesurable (aucune donnée de coûts) |
| Augmenter le réachat | 2 | 3 | 1 | 1 | 2 | 2 | 11 | ❌ trop rare (3,1 %) et trop lent |
| Réduire le coût du fret | 3 | 1 | 1 | 1 | 2 | 1 | 9 | ❌ seul le fret facturé est connu |

## 5. Objectifs retenus (période : janvier-août 2018)
**Finalité** : faire de la promesse de livraison un engagement fiable, piloté avec les vendeurs.

| | Objectif | Décideur | Référence | **Cible** | Règle |
|---|---|---|---|---|---|
| **OG** | Protéger la satisfaction : avis négatifs | U1 | 10,6 % | **≤ 10,2 %** | **Dérivée de O1** : 2,6 % × 57,8 % + 97,4 % × 8,9 % ≈ 10,2 %. Si O5 réussit aussi : environ 9,8 % (bonus, non visé) |
| **O1** | Tenir la promesse : livrées à l'heure | U1, U3 | 96,5 % | **≥ 97,4 %** sur la période, **≥ 96,5 %** chaque mois | −25 % de retards (3,5 % → 2,6 %) ; plancher mensuel = 1ᵉʳ quartile des mois de référence (96,6 %), arrondi |
| **O2** | Calibrer la promesse : marge médiane **hors routes critiques** | U1 | 14 j | **≤ 11 j**, **seulement si O1 est tenu** | −3 j [H]. Calculé hors routes critiques pour ne pas contredire O4, qui allonge la promesse sur ces routes |
| **O3** | Fiabiliser les vendeurs : remise à temps | U2 | 91,3 % | **≥ 93,5 %** | −25 % de remises tardives |
| | … et vendeurs actifs en zone rouge | U2 | 15,3 % | **≤ 11,5 %** | −25 % |
| **O4** | Sécuriser les routes critiques : retard sur MG→BA, SP→PE, SP→SC | U3 | 8,1 % | **≤ 5,8 %** | Réduire de moitié l'écart avec le réseau (3,5 %) |
| **O5** | Limiter les dégâts des retards : avis négatifs parmi les commandes en retard | U4 | 57,8 % | **≤ 43,4 %** | −25 % [H]. La cible porte d'abord sur les avis **créés avant la livraison** (68 % négatifs), là où un contact proactif peut changer la perception |

**Limites assumées**
- **O2** : l'effet supposé d'une promesse plus courte sur les ventes n'est **pas mesurable** (pas de paniers abandonnés dans les données).
- **O5** : il n'y a **aucune donnée de contact client**. On suit le résultat sans pouvoir l'attribuer à l'action ; c'est un besoin d'information pour l'audit (étape 10).
- **Routes critiques** : 3 routes seulement, soit 4 % des commandes. La v1 en comptait 8, mais leur sélection reflétait surtout le pic de fin d'année.

## 6. Plan d'actions (critère « réaliste ») [H]
| Objectif | Action | Responsable | Ressources | Durée | Début | Priorité | Dépend de |
|---|---|---|---|---|---|---|---|
| O3 | Alerter le vendeur dès que la date limite d'expédition est dépassée ; plan d'amélioration pour la zone rouge | U2 | Vue vendeurs, chargés de compte | 8 mois, revue hebdomadaire | Janv. 2018 | **1** | — |
| O5 | Contacter le client dès que l'alerte de remise tardive se déclenche, avant l'envoi de l'enquête | U4 | Liste d'alerte, service client | Continu | Févr. 2018 | 2 | O3 (le signal) |
| O4 | Revoir le délai promis sur les 3 routes critiques ; discuter avec les transporteurs | U3 | Vue routes | 3 mois puis suivi | Févr. 2018 | 2 | — |
| O1 | Plan de préparation du pic de fin d'année 2018 (Black Friday) à partir du contexte de novembre 2017 | U1 + U3 | Contexte S2 2017 | Préparation sept.-oct. | Sept. 2018 | 3 | O3 |
| O2 | Raccourcir la promesse par paliers, **seulement** sur les routes fiables (voir K8) | U1 | Vue calibrage | Paliers mensuels | Avr. 2018 | 4 | O1 tenu, O4 |

## 7. Contrôle des critères du cours
- **Borné** : janvier-août 2018 pour tous.
- **Mesurable** : % ou jours.
- **Accessible** : Olist fixe la promesse et anime les vendeurs ; le transport n'est influençable qu'indirectement.
- **Réaliste** : plan d'actions ci-dessus.
- **Fédérateur** : chaque utilisateur porte au moins un objectif, et la tension O1/O2 est explicitée.
- **Constructif** : la cible OG découle de O1, et O3 et O5 alimentent OG.

## 8. Questions ouvertes
1. Validez-vous la **référence janvier-août 2017**, la **règle de −25 %** et les cibles recalculées ?
2. Acceptez-vous que O4 ne porte plus que sur **3 routes**, ce qui est plus honnête mais réduit sa portée ?

## 9. Prochaine étape
Revalidation de l'étape 5, révisée de la même façon, puis étape 6.
