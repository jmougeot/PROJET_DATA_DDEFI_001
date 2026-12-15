# Alerte sur l'accélération de l'inflation en zone euro

Groupe 5, cours de machine learning, option DDEFI, Centrale Méditerranée (2026-2027).

Chaque mois, à la publication de l'inflation (IPCH) de la zone euro, un gérant de portefeuilles obligataires
doit-il déclencher une couverture contre l'inflation pour les six mois suivants ? Le projet construit
l'alerte qui l'aide à décider : la probabilité que l'inflation accélère d'au moins 0,5 point en six mois.

Le détail de la décision servie (cible, métrique, garde-fous, données, plan) est dans
[`docs/cahier-des-charges.md`](docs/cahier-des-charges.md).

## L'équipe

| Membre | GitHub | Rôle | Ce qu'il tient |
|---|---|---|---|
| Antonin Cazals | `acazals` | Modèle | la régression logistique, la validation glissante, le seuil par les coûts |
| Jacques Mougeot | `jmougeot` | Données | le téléchargement par API, les dates de publication, la carte des fuites, le dépôt |
| Adam Gouasmi | `AdmGi` | Revue | le choix des variables économiques, la variante OLS, les garde-fous, la note au CIO |
| Julien Pavassier | `pavass06` | Modèle | le gradient boosting, le coût des couvertures en points de base |

## La cible et la règle à battre

`acceleration` vaut 1 si le glissement annuel de l'IPCH dans six mois dépasse celui du mois de la décision
d'au moins 0,5 point. On la prédit le jour de la publication, on la connaît six mois plus tard.

Sans modèle, on suit la tendance : alerte si le glissement annuel a déjà pris 0,5 point sur les six derniers
mois. C'est la règle naïve, et c'est la barre :

| Échantillon | Mois évalués | Taux de base | Précision | Rappel |
|---|---|---|---|---|
| Zone euro (1997-2025) | 336 | 23,8 % | 42,5 % | 42,5 % |
| Panel de 21 pays membres | 7 166 | 33,1 % | 43,5 % | 43,2 % |

Elle rate plus d'une accélération sur deux : elle sonne quand l'accélération est déjà là. La zone euro seule
ne compte que 13 épisodes en 29 ans, donc on apprend sur le panel des 21 pays et on juge sur la zone euro.

## Lancer

Python 3.10 ou plus, bibliothèque standard seulement, aucune clé :

```bash
python scripts/episodes.py
```

Le script télécharge l'IPCH sur le portail de données de la BCE et affiche les chiffres du tableau ci-dessus :

```
Zone euro : 1997-01 à 2025-12, 348 mois, 13 épisodes
Règle naïve, zone euro : {'mois': 336, 'taux de base': 0.238, 'précision': 0.425, 'rappel': 0.425}
Règle naïve, panel de 21 pays : {'mois': 7166, 'taux de base': 0.331, 'précision': 0.435, 'rappel': 0.432}
```

Les chiffres bougent quand la BCE publie un nouveau mois. Si Python refuse le certificat du portail
(`CERTIFICATE_VERIFY_FAILED`, fréquent sur macOS) : `pip install certifi`, puis
`SSL_CERT_FILE=$(python -m certifi) python scripts/episodes.py`.

## Où est quoi

| Fichier | Contenu |
|---|---|
| [`docs/cahier-des-charges.md`](docs/cahier-des-charges.md) | la persona, la question, les six lignes, le plan, qui nous sommes ; modifié par pull request |
| [`scripts/episodes.py`](scripts/episodes.py) | la cible, la règle naïve et le compte des épisodes, sur les données de la BCE |

## Les jalons

| Jalon | Contenu | État |
|---|---|---|
| 1 | cahier des charges, règle naïve chiffrée | sur `main` |
| 2 | une OLS ou une classification simple : panel de données, régression logistique seuillée par les coûts, comparée à la règle naïve | en cours, branche `jalon-2-donnees`, à rendre le 26 janvier 2027 |
| Final | gradient boosting sur le panel, validation glissante, explication des alertes | à venir |

## Les données

Portail de données de la BCE (`data-api.ecb.europa.eu`), jeu `ICP` : glissement annuel mensuel de l'IPCH,
série `M.{zone}.N.000000.4.ANR`, zone euro (`U2`) et 21 pays membres, depuis janvier 1997. Réutilisation
libre avec citation de la source. Les données ne sont pas dans le dépôt : le script les télécharge.

## Comment on travaille

Une branche par tâche, une pull request relue par un autre membre avant fusion, personne ne pousse sur `main`.
Le jeu de test (2019-2025, avec le choc de 2021-2022) ne se lit qu'une fois.

## Références

- Atkeson, A. et Ohanian, L. E. (2001). Are Phillips Curves Useful for Forecasting Inflation? *Federal Reserve Bank of Minneapolis Quarterly Review*, 25(1), 2-11. [doi:10.21034/qr.2511](https://doi.org/10.21034/qr.2511). Une prévision naïve de l'inflation fait aussi bien que les courbes de Phillips : on chiffre le naïf avant tout modèle.
- Ciccarelli, M. et Mojon, B. (2010). Global Inflation. *Review of Economics and Statistics*, 92(3), 524-535. [doi:10.1162/REST_a_00008](https://doi.org/10.1162/REST_a_00008). L'inflation des pays suit largement un facteur commun : apprendre sur un panel de pays a du sens.
- Chahad, M., Hofmann-Drahonsky, A.-C., Meunier, B., Page, A. et Tirpák, M. (2022). What explains recent errors in the inflation projections of Eurosystem and ECB staff? *Bulletin économique de la BCE*, 3/2022, encadré 5. [Texte](https://www.ecb.europa.eu/press/economic-bulletin/focus/2022/html/ecb.ebbox202203_05~6d1fb8f5b0.en.html). Les erreurs de 2021-2022 viennent aux trois quarts des hypothèses, surtout les prix de l'énergie : d'où nos variables d'énergie.
- Sarlin, P. (2013). On policymakers' loss functions and the evaluation of early warning systems. *Economics Letters*, 119(1), 1-7. [doi:10.1016/j.econlet.2012.12.030](https://doi.org/10.1016/j.econlet.2012.12.030). Une alerte est utile si elle bat « toujours alerter » et « jamais alerter », selon le poids que le décideur donne à chaque erreur : d'où le seuil par les coûts.
- Saito, T. et Rehmsmeier, M. (2015). The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets. *PLOS ONE*, 10(3), e0118432. [doi:10.1371/journal.pone.0118432](https://doi.org/10.1371/journal.pone.0118432). Quand les positifs sont minoritaires, on lit la courbe précision-rappel : d'où la PR-AUC.
- Medeiros, M. C., Vasconcelos, G. F. R., Veiga, Á. et Zilberman, E. (2021). Forecasting Inflation in a Data-Rich Environment: The Benefits of Machine Learning Methods. *Journal of Business & Economic Statistics*, 39(1), 98-119. [doi:10.1080/07350015.2019.1637745](https://doi.org/10.1080/07350015.2019.1637745). Les méthodes à base d'arbres battent les références sur l'inflation américaine : d'où le modèle lourd.

## Licence

Code : [MIT](LICENSE). Données : Banque centrale européenne, portail de données de la BCE (jeu `ICP`).
