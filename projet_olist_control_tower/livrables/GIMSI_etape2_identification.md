# GIMSI — Étape 2 : Identification de l'entreprise
*Projet « Promise-to-Experience Control Tower » — version 1, à valider*

Légende : **[F]** fait calculé sur le dataset (périmètre janvier 2017 à août 2018, 99 092 commandes, données brutes non nettoyées) · **[H]** hypothèse à valider.

## 1. But de l'étape (selon le cours)
Identifier le **processus cible**, les **activités** concernées (entrées, sorties, valeur ajoutée), les **acteurs**, et constituer les **groupes de travail**. Le cours insiste sur la **vision horizontale, celle du client** : un processus va « du client au client » et traverse plusieurs métiers de l'entreprise.

## 2. Métiers traversés
Le processus retenu traverse trois des métiers de la roue du cours : **Vendre** (Olist et vendeurs), **Livrer** (vendeurs et transporteurs) et **Soutien** (service client). Aucun service ne le maîtrise de bout en bout : c'est l'argument central d'un pilotage transversal.

## 3. Processus cible : « De la commande à l'avis » (order-to-review)
- **Résultat précis et mesurable** : une commande **livrée au plus tard à la date promise** et **bien notée** par le client.
- **Sous-processus d'exception** (suivi, mais pas au centre du projet) : annulation et indisponibilité, soit 1 182 commandes (1,2 %) [F].

## 4. Activités (entrées, sorties, valeur ajoutée, trace dans les données)
| # | Activité | Acteur | Entrée (I) | Sortie (O) | Valeur ajoutée | Champs du dataset | Mesure observée [F] |
|---|---|---|---|---|---|---|---|
| A1 | Commander | Client | Produit choisi | Commande et paiement | Intention convertie en vente | `order_purchase_timestamp`, `order_payments` | 99 092 commandes |
| A2 | Valider et **promettre** | Olist | Commande | Paiement validé, **date promise** au client, **date limite d'expédition** imposée au vendeur | Engagement explicite envers le client | `order_approved_at`, `order_estimated_delivery_date`, `shipping_limit_date` | Validation médiane ≈ 18 min ; délai promis médian 23 j |
| A3 | Préparer et expédier | Vendeur | Commande validée, date limite | Colis remis au transporteur | Produit préparé | `order_delivered_carrier_date` comparé à `shipping_limit_date` | Médiane 1,8 j ; **8,9 % remis après la date limite** |
| A4 | Transporter et livrer | Transporteur (non identifié) | Colis | Colis livré | Produit chez le client | `order_delivered_customer_date` | Transit médian 7,1 j, mesuré **par différence de dates** seulement |
| A5 | Solliciter l'avis | Olist | Livraison | Enquête de satisfaction envoyée | Recueil de la voix du client | `review_creation_date` | Envoi médian J+1 après livraison |
| A6 | Noter l'expérience | Client | Enquête | Note de 1 à 5, commentaire éventuel | Signal de satisfaction et de réputation | `review_score`, `review_comment_message`, `review_answer_timestamp` | 99,2 % des commandes ont un avis ; 41 % des avis ont un commentaire |

**Lecture « activité et non fonction » (selon le cours)** : le **contrôle du délai** n'appartient à aucun service. Il intervient en A3 (respect de la date limite par le vendeur) et en A4 (respect de la date promise). Le tableau de bord doit donc suivre ces deux points de contrôle séparément.

**Zone aveugle** : A4 n'a ni transporteur, ni itinéraire, ni événement de suivi. Toute analyse du transport sera **indirecte** (différence de dates, croisement État vendeur et État client).

## 5. Acteurs
| Acteur | Rôle dans le processus | Présence dans les données |
|---|---|---|
| Clients | A1, A6 | 96 096 clients uniques [F] |
| Vendeurs | A3 | 3 095 vendeurs [F] |
| Transporteurs | A4 | Absents (aucun identifiant) |
| Olist : Opérations Marketplace | A2 (fixe la promesse), pilotage d'ensemble | Implicite [H] |
| Olist : Performance Vendeurs | Suivi et animation des vendeurs | Implicite [H] |
| Olist : Logistique et transport | Relation avec les transporteurs | Implicite [H] |
| Olist : Expérience client | A5, gestion des insatisfactions | Implicite [H] |

## 6. Utilisateurs du tableau de bord et besoins [H : rôles simulés]
| Utilisateur | Niveau | Question clé | Décisions possibles | Rythme cible (système réel) |
|---|---|---|---|---|
| **U1 – Directeur des Opérations Marketplace** (sponsor) | Stratégique | La promesse est-elle **tenue** et **bien calibrée** ? | Fixer la politique de promesse et les cibles, arbitrer les moyens | Mensuel |
| **U2 – Responsable Performance Vendeurs** | Tactique | Quels vendeurs fragilisent la promesse ? | Plan d'action, avertissement, valorisation des vendeurs fiables | Hebdomadaire |
| **U3 – Responsable Logistique** | Tactique | Quelles routes (État vendeur → État client) sont lentes ou imprévisibles ? | Ajuster le délai promis par route, renégocier avec les transporteurs | Hebdomadaire ou mensuel |
| **U4 – Responsable Expérience Client** | Opérationnel | Quelles commandes risquent un mauvais avis ? | Contact proactif, geste commercial | Quotidien |

**Limite honnête** : notre prototype repose sur des données historiques figées. Le besoin quotidien de U4 sera montré comme une **simulation a posteriori** (« ce que l'alerte aurait signalé »), jamais comme un système en temps réel. Le cours exige qu'un indicateur soit « utilisable en temps réel » ; nous l'assumons comme une limite de déploiement.

Les **vendeurs** eux-mêmes sont des utilisateurs potentiels d'une fiche de performance individuelle. C'est hors périmètre de la v1, mais ce sera une perspective pour l'audit (étape 10).

## 7. Groupes de travail (rôles du cours, simulés)
| Rôle du cours | Dans notre projet |
|---|---|
| Comité de pilotage (délais, budget) | Sponsor fictif U1, plus l'encadrant du cours |
| Groupe de travail (utilisateurs et informaticiens), qui **valide chaque étape** | L'équipe : chaque membre **incarne un utilisateur** (U1 à U4) pour défendre ses besoins, et l'équipe joue aussi le rôle technique (ETL, tableau de bord) |
| Architecte ou consultant tableau de bord | Coordination méthodologique : l'encadrant BI, c'est-à-dire mon rôle |

Intérêt pour l'oral : chaque intervenant peut présenter « sa » vue du tableau de bord du point de vue de son personnage.

## 8. Ce que cette étape apporte aux suivantes
- Les **sorties datées** des activités A2 à A6 deviennent les **points de mesure** des indicateurs (étape 5).
- La séparation **vendeur (A3)** / **transport (A4)** permettra de décomposer le délai par responsable, une idée centrale de la « Control Tower ».
- Point de grain à traiter à l'étape 6 : 1,3 % des commandes ont **plusieurs vendeurs** [F]. Ces commandes ont plusieurs dates limites d'expédition mais une seule date de remise au transporteur.

## 9. Questions et hypothèses ouvertes
1. Validez-vous les **quatre utilisateurs** U1 à U4, y compris U4 présenté comme une simulation ?
2. Le personnage « un membre de l'équipe = un utilisateur » vous convient-il pour l'oral ?

## 10. Prochaine étape
Étape 3 — **Définition des objectifs** : des objectifs bornés, mesurables, accessibles, réalistes, fédérateurs et constructifs pour U1 à U4, rattachés à la finalité de l'étape 1.
