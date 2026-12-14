# GIMSI — Étape 8 : Choix des progiciels
*Projet « Promise-to-Experience Control Tower » — version 1.1, validée le 17/11*

## 1. But de l'étape (selon le cours)
Après avoir étudié l'offre du marché des outils de BI, définir une **méthode d'évaluation des outils en fonction de nos propres besoins** : élaborer une **grille de sélection** pour choisir le progiciel adéquat.

## 2. Nos contraintes (déclarées par l'équipe le 17/11)
- Postes **Windows** ; **Power BI Desktop** disponible (gratuit).
- **Les 4 membres de l'équipe maîtrisent Power BI.** Aucun outil n'est imposé par l'enseignante.
- **Démonstration en direct, sans connexion internet**, pendant la soutenance.
- Projet à **terminer aujourd'hui**, avec des **captures d'écran réelles** dans la présentation.
- **Contrainte technique de notre côté** : je ne peux pas produire de fichier Power BI (`.pbix`) depuis mon environnement, qui n'a ni Windows ni Power BI. En revanche, je peux construire, tester et capturer un tableau de bord web.

## 3. Grille de sélection (notes de 1 à 5, pondérées)
| Critère | Poids | Power BI Desktop | Web codé (HTML autonome) | Excel | Tableau Public | Looker Studio |
|---|---|---|---|---|---|---|
| Démo en direct **hors ligne** | 3 | 5 | 5 (fichier local, aucune dépendance) | 5 | 2 (classeurs publiés en ligne) | 1 (en ligne uniquement) |
| **Faisable aujourd'hui** (construit, testé, capturé) | 3 | 2 (l'équipe doit tout construire elle-même) | 5 (construit et testé par moi) | 3 | 2 | 2 |
| **Maîtrise par l'équipe** et défense à l'oral | 3 | 5 | 2 (code à expliquer) | 4 | 1 | 1 |
| Interactivité (filtres, navigation entre vues) | 2 | 5 | 4 | 2 | 5 | 4 |
| **Traçabilité** avec l'ETL (même code, versionnable) | 2 | 3 | 5 | 3 | 3 | 2 |
| Captures réelles pour la présentation | 2 | 3 (à faire par l'équipe) | 5 (automatisées) | 3 | 3 | 3 |
| Coût / licence | 1 | 5 | 5 | 4 | 5 | 5 |
| Légitimité « progiciel BI » (cours) | 2 | 5 | 2 | 2 | 5 | 4 |
| Partage | 1 | 2 (publication payante) | 5 | 3 | 5 | 5 |
| **Total / 95** | | **75** | **78** | 63 | 57 | 48 |

Les notes sont **nos jugements argumentés** ; le jury peut les discuter. Power BI et le web codé sont **quasi à égalité**, et pour des raisons opposées.

## 4. Décision proposée : un choix hybride
1. **Solution principale : le tableau de bord web autonome** (un seul fichier HTML, données intégrées, aucune dépendance internet).
   - Il est construit, testé et capturé aujourd'hui, et c'est lui qui alimente les captures de la présentation.
   - Il fonctionne **hors ligne** : on l'ouvre dans Chrome ou Edge sur le PC de la soutenance.
   - Il est aussi **publié** comme page privée partageable.
2. **Complément envisagé, non retenu par l'équipe : un kit Power BI** pour capitaliser sur la maîtrise de l'équipe.
   - Le kit contient les CSV du modèle en étoile, les relations, les **mesures DAX** des 13 indicateurs et le plan des pages.
   - L'équipe peut reconstruire une version Power BI si elle le souhaite. Ce n'est **pas obligatoire** pour la soutenance.

**Lien avec le cours** : l'étape 9 de GIMSI cite explicitement les « **développements spécifiques** » parmi les phases d'intégration. Un tableau de bord codé est un développement spécifique, justifié ici par la contrainte « tout aujourd'hui, avec des captures réelles ».

**Écart à signaler honnêtement** : le cours parle de « progiciel ». Notre solution principale est un **développement spécifique**, pas un progiciel du marché. Le kit Power BI montre que la solution **se transpose dans un progiciel standard**.

## 5. Spécifications du tableau de bord web (à réaliser à l'étape 9)
- Les 4 vues (V1 à V4) et l'annexe qualité ; filtres période, État client et catégorie.
- Les indicateurs sont calculés **dans le navigateur** à partir des données du modèle, selon les mêmes règles que les fiches de l'étape 5.
- Statuts vert / orange / rouge selon les règles par fiche, avec lignes de cible et de référence.
- Chaque chiffre affiche sa source et sa période ; les limites sont rappelées (prototype historique, pas de temps réel).
- Un test automatique vérifie que les chiffres affichés égalent les valeurs de référence de l'étape 5.

## 6. Décisions (17/11)
1. Choix hybride **validé** : le tableau de bord web autonome est la solution principale.
2. **Pas de kit Power BI** : le web seul suffit.

## 7. Prochaine étape
Étape 9 — **Intégration et déploiement** : construction du tableau de bord, tests, captures réelles, documentation du déploiement et de ses limites.

## Décision finale (22/11)
Après la construction des deux versions, l'équipe retient **Power BI comme outil principal** : `powerbi/Olist_Tour_de_controle.pbix` (5 pages, 37 mesures DAX, données incluses), dont les chiffres ont été comparés aux valeurs de référence calculées en Python. Raisons : écart faible dans la grille (78 contre 75), progiciel du marché comme le recommande le cours, maîtrise des 4 membres. Le tableau de bord web `olist_control_tower.html` est conservé comme **version de secours** : il s'ouvre sans rien installer.
