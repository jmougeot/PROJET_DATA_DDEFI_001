# Cahier des charges : alerte sur l'accélération de l'inflation en zone euro

Écrit pour le jalon 1, modifié par pull request à chaque fois que le projet change d'avis.
Les chiffres de ce document se reproduisent avec `python scripts/episodes.py`.

## La persona : qui nous incarnons

Nous sommes l'équipe de recherche macro d'une société de gestion (fictive) qui gère des portefeuilles
obligataires en euros. Notre interlocuteur est le directeur des investissements (CIO) : il préside le
comité d'investissement et signe le seuil d'alerte. L'utilisateur au quotidien est le gérant taux.

Dans cette équipe, chacun tient le rôle le plus proche de son parcours :

| Membre | Rôle dans l'équipe macro | Rôle dans le projet |
|---|---|---|
| Antonin Cazals | quant, il construit et calibre le modèle d'alerte | Modèle |
| Jacques Mougeot | ingénieur data passé par un desk taux, il tient la chaîne de données et le dépôt | Données |
| Adam Gouasmi | économiste, il choisit les variables, lit le contexte BCE et rédige la note au CIO | Revue |
| Julien Pavassier | quant passé par la vente de dérivés structurés, il chiffre le coût des couvertures et porte le modèle lourd | Modèle |

Autres personas possibles : la direction ALM d'une banque (dépôts et prêts à taux fixe), la trésorerie d'un
assureur vie, ou un acheteur industriel qui négocie des contrats indexés.

## La question en une phrase

Chaque mois, à la publication de l'inflation (IPCH) de la zone euro, le gérant taux doit-il déclencher une
couverture contre l'inflation pour les six mois suivants, afin de ne pas subir une accélération de l'inflation
sans payer cette couverture à tort ?

| Marqueur | Dans notre question |
|---|---|
| Une décision | déclencher la couverture (obligations indexées, swaps d'inflation) ou ne rien faire |
| Une mesure | accélérations ratées, fausses alertes, et leur coût en points de base |
| Un périmètre | l'IPCH mensuel de la zone euro, horizon six mois, depuis 1997 |
| Un responsable | le gérant taux, et le CIO qui signe le seuil d'alerte en comité |

## Les six lignes

| Ligne | Réponse |
|---|---|
| **1. La décision servie** | À chaque publication de l'IPCH (estimation rapide, fin de mois), le gérant taux déclenche ou non une couverture contre l'inflation sur six mois. Une accélération ratée coûte plus cher qu'une fausse alerte : le ratio est à fixer avec le CIO. |
| **2. La cible** | `acceleration` : 1 si le glissement annuel de l'IPCH dans six mois dépasse celui du mois de la décision d'au moins 0,5 point (`IPCH(t+6) − IPCH(t) ≥ 0,5`). On la connaît six mois plus tard, on la prédit le jour de la publication. Une trace datée, pas « l'inflation est inquiétante ». |
| **3. La métrique** | Pour le comité : le coût attendu par mois de décision au seuil retenu, en points de base. Pour l'ingénieur : PR-AUC (les accélérations sont minoritaires, 24 % des mois), score de Brier et courbe de calibration. Seuil d'utilité : battre la règle naïve ci-dessous, et les deux règles extrêmes « toujours couvrir » et « jamais couvrir ». |
| **4. Les garde-fous** | Pas de fuite temporelle : chaque variable entre avec sa date de publication réelle, jamais avec sa date de référence. Coupe chronologique, jamais aléatoire, avec un trou de six mois entre apprentissage et validation (les cibles se chevauchent). Le test 2019-2025, qui contient le choc de 2021-2022, ne se lit qu'une fois. La décision reste humaine : l'alerte motive un passage en comité, elle n'achète rien seule. Pas de données personnelles : l'AI Act ne classe pas ce système à haut risque, mais une alerte vendue à des clients serait du conseil en investissement (MiFID II). |
| **5. Les données** | Portail de données de la BCE (`data-api.ecb.europa.eu`, sans clé, réutilisation libre avec citation de la source) : IPCH total et sous-jacent (hors énergie et alimentation), zone euro et 21 pays membres, janvier 1997 à décembre 2025 (348 mois, dernier mois servi par l'API au 14 décembre 2026). Variables explicatives prévues : prix de l'énergie et pétrole en euros, prix à la production et salaires (Eurostat), taux de change, M3, taux directeurs (BCE), anticipations de prix des enquêtes de la Commission. Ce qui manque : les millésimes (les séries corrigées des variations saisonnières sont révisées) et le prix réel des couvertures. |
| **6. Le plan** | Voir plus bas. |

## Pourquoi un modèle : la règle naïve à battre

Sans modèle, on suit la tendance : alerte si le glissement annuel a déjà pris 0,5 point sur les six derniers mois.

| Échantillon | Mois évalués | Taux de base | Précision | Rappel |
|---|---|---|---|---|
| Zone euro | 336 | 23,8 % | 42,5 % | 42,5 % |
| Panel de 21 pays membres | 7 166 | 33,1 % | 43,5 % | 43,2 % |

La règle rate plus d'une accélération sur deux et se trompe une fois sur deux quand elle sonne : elle arrive
quand l'accélération est déjà là. Un modèle doit voir venir les tournants (énergie, prix à la production,
salaires, change) avant qu'ils passent dans l'indice.

La zone euro seule ne compte que 13 épisodes d'accélération en 29 ans : trop peu pour apprendre. On apprend
donc sur le panel des 21 pays membres (mêmes définitions, même horizon), et on juge le modèle sur la zone euro,
qui est la décision servie.

## Le plan

- **Naïf** : la règle de tendance ci-dessus, chiffrée.
- **Meilleur**, au jalon 2 : une régression logistique sur une dizaine de variables publiées avant la décision, seuillée par les coûts d'erreur. Variante : une OLS qui prédit la variation du glissement annuel à six mois.
- **Lourd**, pour la présentation finale : un gradient boosting (XGBoost) sur le panel, comparé à la logistique en validation glissante (*walk-forward*), avec l'explication des alertes (SHAP).
- **Qui fait quoi** :
  - Données, Jacques : téléchargement par API, dates de publication de chaque variable, carte des fuites, `make reproduce`.
  - Modèle, Antonin : la logistique au jalon 2, la validation glissante et le seuil par les coûts.
  - Modèle, Julien : le gradient boosting pour la présentation finale, le coût des couvertures en points de base.
  - Revue, Adam : le choix des variables économiques, la variante OLS, la lecture des épisodes (2008, 2021-2022), les garde-fous et la note au CIO.
  - Chacun relit la pull request d'un autre avant fusion.

## Ce que le projet ne fait pas

- Il ne prévoit pas le niveau de l'inflation, seulement le passage d'un seuil d'accélération.
- Il ne choisit pas l'instrument ni le montant de la couverture : c'est le gérant.
- Il ne prédit pas les décélérations : un second modèle, symétrique, serait un autre projet.

## Les questions posées au commanditaire (réponses supposées, à confirmer)

1. Que coûte une fausse alerte ? Le portage d'une couverture inutile pendant six mois : à chiffrer en points de base avec le CIO.
2. Que coûte une accélération ratée ? Hypothèse de départ : trois fois une fausse alerte.
3. Le seuil de 0,5 point en six mois est-il le bon ? Avec 1 point, il ne reste que 7 épisodes en zone euro (12 % des mois).

## Qui nous sommes

- **Antonin Cazals**, rôle Modèle. Parcours : classes préparatoires MPSI puis MP* au lycée Masséna, ingénieur Centrale Méditerranée en mathématiques et statistiques, et depuis 2025 le master Mathématiques de la finance et des données de l'École des Ponts (ex DEA Lamberton). Métier visé : la finance quantitative. Pourquoi ce track : passer des probabilités à un modèle tenu sur des données réelles, avec un coût d'erreur.
- **Jacques Mougeot**, rôle Données. Parcours : classes préparatoires au lycée Champollion, ingénieur Centrale Méditerranée (finance mathématique, économie, informatique), assistant de recherche à McMaster (Agda, programmes vérifiés), stage de recherche quantitative taux et options chez Aurel BGC (modèles de courbe et de volatilité, nettoyage de données de marché), co-fondateur d'Azerit depuis 2026, qui trouve des ingénieurs par leur code. Métier visé : la recherche quantitative ou la création d'entreprise dans la data. Pourquoi ce track : relier les données de marché aux décisions qu'elles servent. Centres d'intérêt : l'investissement (responsable du pôle investissement de Centrale Méditerranée Finance), le tutorat (Échanges Phocéens).
- **Adam Gouasmi**, rôle Revue. Parcours : ingénieur Centrale Méditerranée spécialisé en économie, double diplôme avec le master Expertise en affaires internationales de Sciences Po Aix (2025-2027), assistant de recherche à l'École de santé publique de l'Université de Montréal (Stata), au Cercle des économistes en 2026. Métier visé : l'économie appliquée et les affaires internationales. Pourquoi ce track : mettre des chiffres sous les questions de politique économique. Centres d'intérêt : la presse étudiante (vice-président de La Tribune de Centrale Marseille), l'entrepreneuriat (statut étudiant entrepreneur, PÉPITE Provence), le tutorat (Échanges Phocéens).
- **Julien Pavassier**, rôle Modèle. Parcours : classes préparatoires au lycée Marcelin Berthelot, ingénieur Centrale Méditerranée, chercheur quantitatif à l'Imperial College London en 2025 (modèles à agents en C++ et Python sur les politiques macroéconomiques et les dynamiques de marché), stage en vente de dérivés actions structurés chez HSBC, puis analyste quantitatif chez BGC Group, où il est consultant externe depuis septembre 2026 ; fondateur de ByKit (électrification de vélos). Métier visé : la finance quantitative. Centres d'intérêt : la formation en finance (responsable formation de Centrale Méditerranée Finance), la junior-entreprise (KSI).

Ce qui nous réunit sur ce sujet : l'inflation de 2021-2022, que les marchés et les banques centrales ont vue trop tard. Elle se trouve au croisement de nos parcours : le modèle, les marchés de taux et la macroéconomie.
