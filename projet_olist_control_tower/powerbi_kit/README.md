# Kit Power BI — Tour de contrôle de la promesse

> **Le tableau de bord Power BI est déjà construit** : `../powerbi/Olist_Tour_de_controle.pbix` (données incluses, 5 pages, chiffres vérifiés contre les valeurs de la section 5). Ce kit documente le modèle et sert si vous voulez le refaire à la main.

Ce kit permet de refaire le tableau de bord dans **Power BI Desktop** à partir du modèle produit par l'ETL (étape 6). C'est l'option retenue à l'étape 8 : le tableau de bord web sert à la démonstration, le kit montre que la solution passe dans un progiciel du marché.

**Contenu**
| Fichier | Rôle |
|---|---|
| `mesures.dax` | Les mesures DAX des 13 indicateurs, avec cibles et statuts, mêmes règles que `scripts/kpi_v2.py` |
| `k13_saisonnalite_2017.csv` | Indice saisonnier K13, précalculé (volume du mois / tendance linéaire 2017) |
| `../data/model/*.csv` | Les tables du modèle en étoile (sorties de l'ETL) |

> Les mesures n'ont pas pu être testées dans Power BI sur le poste où le kit a été préparé. La section 5 donne les valeurs attendues : vérifiez-les avant toute démonstration.

## 1. Importer les tables
1. **Fichier > Options et paramètres > Options > Fichier actif > Paramètres régionaux** : choisir **Anglais (États-Unis)**. Les CSV utilisent le point comme séparateur décimal ; avec les paramètres français, `0.367` serait mal lu.
2. **Obtenir les données > Texte/CSV**, puis importer depuis `data/model/` :
   - `fact_commande.csv`
   - `fact_commande_vendeur.csv`
   - `dim_mois.csv`, `dim_vendeur.csv`, `dim_route.csv`, `dim_etat.csv`
   - et `powerbi_kit/k13_saisonnalite_2017.csv`
3. Dans Power Query, vérifier les types :
   | Colonnes | Type |
   |---|---|
   | `livree_valide`, `route_critique`, `interetats` | Vrai/Faux |
   | `en_retard`, `avis_negatif`, `avis_avant_livraison`, `remise_tardive`, `signal_remise_tardive` | Nombre entier (vides conservés) |
   | `date_*`, `remise_transporteur` | Date/heure |
   | `mois_achat`, `id_*`, `route*`, `etat*`, `periode` | Texte |
   | toutes les colonnes en `_j` ou `_jours`, `note_avis`, `valeur_*` | Nombre décimal |

## 2. Relations (vue Modèle)
| De (côté 1) | Vers (côté plusieurs) | Filtrage |
|---|---|---|
| `dim_mois[mois_achat]` | `fact_commande[mois_achat]` | Unique |
| `fact_commande[id_commande]` | `fact_commande_vendeur[id_commande]` | Unique |
| `dim_vendeur[id_vendeur]` | `fact_commande_vendeur[id_vendeur]` | Unique |
| `dim_route[route]` | `fact_commande_vendeur[route]` | Unique |
| `dim_etat[etat]` | `fact_commande[etat_client]` | Unique |
| `k13_saisonnalite_2017[mois_achat]` | `dim_mois[mois_achat]` | Unique (1 à 1) |

**Ne pas** relier `fact_commande_vendeur[mois_achat]` à `dim_mois` ni `dim_route` à `fact_commande` : ces chemins seraient ambigus. Le mois et la période filtrent `fact_commande_vendeur` en passant par `fact_commande`.

## 3. Ajouter les mesures
1. Créer la colonne calculée `route_critique_principale` dans `fact_commande` et la table de paramètre `Seuil K12` (code en tête de `mesures.dax`).
2. **Accueil > Entrer des données** : créer une table vide `_Mesures`.
3. Pour chaque bloc de `mesures.dax`, faire **Nouvelle mesure** dans `_Mesures` et coller le code.
4. Formats : K1, K5, K6, K7, K9, K10, K12 en **pourcentage, 1 décimale** ; K2, K3, K4 en **nombre, 1 décimale** ; K11 en **nombre, 2 décimales**.

## 4. Pages (mêmes vues que le tableau de bord web)
**Segments communs à toutes les pages** : `dim_mois[periode]` (Référence 2017 / Objectif 2018), `dim_etat[etat]`, `fact_commande[categorie_principale]`, et `Seuil K12` sur V2 et V4. Pour synchroniser les segments : **Affichage > Synchroniser les segments**.

| Page | Décideur | Visuels |
|---|---|---|
| **V1 Tour de contrôle** | U1 | 6 cartes (K9, K1, K3, K5, K7, K10) avec leur statut ; barre empilée K4 (validation, vendeur, transport, marge) ; courbe K1 par `mois_achat` avec une ligne constante à 97,4 % ; courbe K3 par mois ; histogramme K13 |
| **V2 Vendeurs** | U2 | Cartes K5, K6, K12 Risque relatif ; nuage de points par `id_vendeur` (X : taux de remise tardive, Y : K11, taille : nombre de couples) ; tableau de la zone rouge trié par volume |
| **V3 Routes** | U3 | Cartes K7, K2, K8 ; matrice `etat_vendeur` × `region` du client avec mise en forme conditionnelle sur le taux de retard ; tableau des routes (volume, P90, statut K8) |
| **V4 Expérience et alerte** | U4 | Cartes K9, K10, part des avis avant livraison, K11 ; histogramme K10 avant / après livraison ; cartes K12 (part signalée, précision, couverture) |
| **Annexe qualité** | Tous | Tables `controles_qualite_apres.csv` et `journal_etl.csv` |

**Règles de lecture reprises du tableau de bord web** : statut toujours écrit en toutes lettres (jamais la couleur seule) ; pas de double axe ; K3 toujours présenté à côté de K1 ; aucun taux mensuel jugé sous 100 observations.

## 5. Vérification : valeurs attendues
Avec le segment **période = Référence 2017** et aucun autre filtre, les mesures doivent donner (source : `data/model/kpi_v2_reference.json`) :

| Mesure | Valeur attendue |
|---|---|
| Commandes / Livrées | 22 968 / 21 997 |
| K1 Livrées à l'heure | 96,5 % |
| K2 Retard moyen | 14,7 j |
| K3 Marge médiane hors routes critiques | 14 j |
| K4 Vendeur / Transport / Délai promis / Marge restante | 1,9 / 7,2 / 24,1 / 13,3 j |
| K5 Remise à temps | 91,3 % |
| K6 Vendeurs actifs / Zone rouge | 294 / 15,3 % |
| K7 Retard routes critiques / réseau | 8,1 % / 3,5 % |
| K8 Routes raccourcissables / sous-promises | 20 / 1 |
| K9 Avis négatifs | 10,6 % |
| K10 Négatifs si retard / si à l'heure | 57,8 % / 8,9 % |
| K10 Part des avis avant livraison (retards) | 74,5 % |
| K11 Note moyenne | 4,23 |
| K12 seuil 1 j : part signalée / précision / couverture / risque relatif | 4,7 % / 18,5 % / 24,7 % / × 6,7 |
| K12 seuil 0 j : précision / couverture | 12,3 % / 30,3 % |

Avec **période = Objectif 2018** : K1 92,3 %, K9 13,4 %, K5 91,5 %, K6 11,5 % (660 vendeurs actifs), K7 10,1 %, K10 62,9 %.

Si une valeur diffère, vérifier d'abord les **paramètres régionaux** (étape 1.1), puis les **types** (étape 1.3), puis les **relations** (section 2).
