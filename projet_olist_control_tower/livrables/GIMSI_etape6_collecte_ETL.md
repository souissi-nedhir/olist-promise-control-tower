# GIMSI — Étape 6 : Collecte des informations et ETL
*Projet « Promise-to-Experience Control Tower » — version 1, à valider*

Légende : **[F]** fait mesuré sur les données · **[D]** décision de nettoyage (tracée dans `journal_etl.csv`).

## 1. But de l'étape (selon le cours)
Évaluer les informations nécessaires à la construction des indicateurs : de quelles informations fiables disposons-nous à moindre coût, comment les classer, les intégrer et les traiter, et qu'est-ce qui manque ? Le cours cite les bases relationnelles, l'**ETL** et le data warehouse. Ici, le « data warehouse » est un **schéma en étoile** construit par un ETL Python reproductible.

## 2. Inventaire des sources [F]
| Table | Lignes | Grain | Clé | Utilisée pour |
|---|---|---|---|---|
| `orders` | 99 441 | commande | `order_id` (unique) | Dates du processus, statut → K1 à K4, K12, K13 |
| `order_items` | 112 650 | article de commande | (`order_id`, `order_item_id`) | Vendeur, date limite d'expédition, prix, fret → K5 à K8 |
| `order_reviews` | 99 224 | avis | (`review_id`, `order_id`) | Note → K9 à K11 |
| `customers` | 99 441 | client-commande | `customer_id` (1 par commande) | État client ; `customer_unique_id` = vrai client |
| `sellers` | 3 095 | vendeur | `seller_id` | État vendeur |
| `products` | 32 951 | produit | `product_id` | Catégorie (filtre) |
| `category_translation` | 71 | catégorie | nom portugais | Libellé anglais |
| `geolocation` | 1 000 163 | point × préfixe postal | aucune | Centroïdes par État (carte V3) |
| `order_payments` | 103 886 | paiement | (`order_id`, `payment_sequential`) | **Non chargée** : aucun indicateur ne l'utilise, et la joindre multiplierait les lignes (plusieurs paiements par commande) |

**Information manquante** (pour l'audit, étape 10) : transporteur, coûts et marges, contacts client, paniers abandonnés, suivi du colis.

## 3. Relations et risques de double comptage [F]
- Toutes les clés étrangères sont résolues (0 orphelin), **sauf** 623 produits dont la catégorie est absente ou non traduite.
- Une commande peut avoir **plusieurs articles** (112 650 pour 98 666 commandes), **plusieurs vendeurs** (1,3 %), **plusieurs paiements** et **plusieurs avis** (547 commandes). Inversement, 789 identifiants d'avis couvrent plusieurs commandes.
- **Règle anti-double comptage** : on ne joint jamais deux tables « plusieurs » entre elles.
  - Les indicateurs commande sont calculés sur `fact_commande` (1 ligne par commande).
  - Les indicateurs vendeur et route sont calculés sur `fact_commande_vendeur` (1 ligne par couple).
  - Les articles sont **agrégés avant** jointure ; les avis sont **réduits à un par commande** avant jointure.
- 775 commandes n'ont aucun article (quasi toutes annulées ou indisponibles) ; 1 commande n'a pas de paiement.

## 4. Contrôles qualité AVANT transformation [F] (`profil_brut.json`)
| Contrôle | Résultat |
|---|---|
| Doublons de lignes ou de clés (tables métier) | 0 |
| Dates manquantes | validation 160 · remise au transporteur 1 783 · livraison 2 965 (surtout des commandes non livrées) |
| Statut `delivered` sans date de livraison | 8 |
| Statut non livré mais date de livraison renseignée | 6 |
| Remise au transporteur **avant l'achat** | **166** (impossible) |
| Remise au transporteur avant la validation | 1 359 (dont les 166) |
| Livraison avant la remise au transporteur | 23 |
| Délai de livraison supérieur à 60 j | 288 (maximum 209 j) |
| Prix | médiane 75 BRL, 99ᵉ centile 890, maximum 6 735 : plausible pour une marketplace |
| Fret à 0 | 383 articles (livraison offerte plausible) |
| Écart paiement / (prix + fret) supérieur à 1 BRL | 312 commandes (intérêts du paiement en plusieurs fois probables) ; sans effet, la table n'est pas utilisée |
| Avis sans commentaire | 58,7 % |
| Produits sans catégorie / catégories non traduites | 610 / 2 |
| Géolocalisation | **261 831 doublons exacts**, **42 points hors du Brésil**, 8 préfixes rattachés à plusieurs États, 279 clients et 8 vendeurs dont le préfixe est absent |

## 5. ETL : Extract, Transform, Load
**Extract.** Lecture des 9 CSV bruts **sans modification**. Ils sont conservés dans `data/raw/`, tels que publiés par Olist.

**Transform** (chaque règle est tracée, avec les lignes avant et après, dans `journal_etl.csv`) :
| # | Décision [D] | Impact | Justification |
|---|---|---|---|
| T1 | Étiquette de période selon le **mois d'achat** : Référence (janv.-août 2017), Contexte S2 2017, Objectif (janv.-août 2018), Hors périmètre | 349 commandes hors périmètre (**étiquetées, pas supprimées**) | Mêmes mois pour la référence et l'objectif (neutralise la saisonnalité) ; mois quasi vides exclus |
| T2 | Remise au transporteur antérieure à l'achat → **date invalidée** | 166 dates | Impossible physiquement |
| T2 | Remise antérieure à la validation → conservée, signalée, **exclue du segment « vendeur » de K4** | 1 193 | Validation probablement enregistrée en retard ; la date de remise reste utile pour K5 |
| T2 | Livraison antérieure à la remise → signalée, exclue du segment « transport » de K4 | 23 | Incohérence isolée |
| T3 | Population livrée = `delivered` **et** date de livraison renseignée | 96 478 → 96 470 | Le statut prime sur la date |
| T4 | Délais supérieurs à 60 j **conservés** et signalés | 306 | Ce sont de vraies expériences client ; les indicateurs reposent sur des médianes ou des taux |
| T5 | **Un avis par commande** : le plus récemment répondu ; ajout de `avis_avant_livraison` | 99 224 → 98 673 | Anti-double comptage pour K9 à K11 ; éclatement de K10 avant / après livraison |
| T6 | 2 traductions de catégories ajoutées à la main ; produits sans catégorie → `unknown` | 610 produits conservés | Ne pas perdre de commandes |
| T7 | Articles agrégés au grain **commande × vendeur** (date limite = la plus tardive du vendeur) ; ajout de `retard_remise_j` | 112 650 → 100 010 | Grain de K5 à K8 ; seuil paramétrable de K12 |
| T7 | Catégorie et vendeur **principaux** de la commande = ceux de l'article le plus cher | 98 666 commandes | Filtre catégorie sans double comptage |
| T8 | **Routes critiques figées sur la référence** (au moins 100 commandes, retard supérieur à 2 fois le réseau) : MG→BA, SP→PE, SP→SC | 3 routes sur 295 | Pas de re-sélection sur la période évaluée |
| T8 | Géolocalisation : suppression des doublons exacts, suppression des points hors du Brésil, cohérence préfixe / État, **agrégation à l'État** (médiane lat/lng) | 1 000 163 → 27 États | Le grain préfixe est bruité ; le tableau de bord n'a besoin que de l'État. **Aucune analyse au niveau du client individuel** |

**Load** : un schéma en étoile, exporté en **CSV** et dans une base **SQLite** (`olist_control_tower.sqlite`), lisible par n'importe quel outil (étape 8).

## 6. Modèle de données (schéma en étoile)
| Table | Grain | Lignes | Contenu clé |
|---|---|---|---|
| **fact_commande** | commande | 99 441 | Dates, statut, période, `en_retard`, `retard_jours`, `marge_promesse_jours`, segments K4, note, `avis_negatif`, `avis_avant_livraison`, `signal_remise_tardive`, `retard_remise_max_j`, catégorie et route principales, indicateurs de qualité |
| **fact_commande_vendeur** | commande × vendeur | 100 010 | Date limite, date de remise, `remise_tardive`, route, `route_critique`, retard et note de la commande |
| dim_vendeur | vendeur | 3 095 | État, ville, région |
| dim_etat | État | 27 | Centroïde lat/lng, région |
| dim_route | route | 295 | Volume et taux de retard de la référence, indicateur route critique |
| dim_mois | mois | 25 | Période |

Liens : `fact_commande_vendeur.id_commande` → `fact_commande` ; `id_vendeur` → `dim_vendeur` ; `route` → `dim_route` ; `etat_client` → `dim_etat` ; `mois_achat` → `dim_mois`.

## 7. Contrôles qualité APRÈS transformation [F] (`controles_qualite_apres.csv`) : 22 sur 22 OK
- **Réconciliation** : nombre de lignes égal aux commandes brutes ; clés uniques ; **somme des prix (13 591 643,70 BRL) et du fret (2 256 599,44 BRL) conservée** aux deux grains ; commandes avec avis = commandes distinctes de `reviews`.
- **Cohérence** : aucune livrée sans date ; aucun vendeur inconnu ; notes entre 1 et 5 ; aucun segment K4 négatif.
- **Indicateurs** : les 9 indicateurs recalculés à partir du modèle sont **identiques** à un calcul indépendant fait directement sur les CSV bruts (`kpi_check.py`, référence janvier-août 2017). Un relecteur indépendant a lui aussi retrouvé les mêmes valeurs avec son propre code.

## 8. Reproductibilité
```
python3 -I scripts/profile_raw.py data/raw data/quality    # contrôles avant
python3 -I scripts/etl_olist.py   data/raw data/model      # ETL (environ 10 s)
python3 -I scripts/qc_post.py     data/raw data/model      # contrôles après
python3 -I scripts/kpi_v2.py      data/model               # références et cibles (étapes 3 et 5)
```
Aucun aléa, aucune dépendance réseau. Mêmes données en entrée, mêmes résultats en sortie.

## 9. Limites restantes
- La date de remise au transporteur est **commune à la commande** : pour les 1,3 % de commandes à plusieurs vendeurs, la remise tardive est attribuée à chaque vendeur de la commande.
- La géolocalisation n'est exploitée qu'**à l'État** (centroïdes indicatifs, pas des adresses).
- Les 1 193 commandes « remise avant validation » faussent légèrement le segment validation et vendeur ; elles sont exclues de K4 mais restent dans K5.
- 2017 est en partie la phase de croissance de la plateforme : janvier 2017 est atypique (faible volume, 77,7 % de remises à temps).

## 10. Questions et hypothèses ouvertes
1. Validez-vous les **décisions de nettoyage T1 à T8**, en particulier l'invalidation des 166 dates et la conservation des délais supérieurs à 60 j ?
2. Validez-vous l'exclusion de `order_payments` du modèle ?

## 11. Prochaine étape
Étape 7 — **Système de tableaux de bord** : comment les vues se complètent, qui les utilise, comment l'information circule entre décideurs et comment préserver la cohérence des décisions.
