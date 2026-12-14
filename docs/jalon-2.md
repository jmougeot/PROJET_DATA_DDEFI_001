# Jalon 2 : une OLS ou une classification simple (à rendre le mardi 26 janvier 2027, 23 h 59)

Chacun pousse sa partie sous son nom, par une branche et une pull request relue par un autre.

## Ce qui est prêt (branche `jalon-2-donnees`)

- `src/inflation/data.py` : l'IPCH total, sous-jacent et énergie, zone euro et 21 pays, 1996 à 2025, en un panel (`python -m inflation.data`).
- `src/inflation/cible.py` : la cible, six variables lues au mois t ou avant, la règle naïve, la coupe chronologique avec un trou de six mois entre les plis.
- `tests/test_cible.py` : pas de fuite temporelle, cible inconnue sur les six derniers mois, plis dans l'ordre.

Lancer : `pip install -r requirements.txt`, puis `PYTHONPATH=src python -m inflation.data` et `PYTHONPATH=src python -m pytest -q tests`.

La règle naïve sur le panel :

| Pli | Mois-zones | Taux de base | Précision | Rappel |
|---|---|---|---|---|
| train (1997-2012) | 4 130 | 32,5 % | 39,5 % | 39,9 % |
| validation (mi-2013 à 2018) | 1 452 | 29,1 % | 28,8 % | 27,9 % |
| test (mi-2019 à mi-2025), lu une seule fois | 1 584 | 42,0 % | — | — |

Le test contient le choc de 2021-2022 : son taux de base est bien plus haut. À écrire dans `DECISIONS.md` avant de le lire.

## Qui fait quoi

- **Jacques (Données)** : ajouter le pétrole en euros, le change, les prix à la production (Eurostat), chacun avec son délai de publication ; figer les fichiers bruts par leur empreinte SHA-256.
- **Adam (Revue)** : choisir et justifier les variables économiques ; écrire l'OLS de la variation du glissement annuel à six mois (coefficients, lecture économique) ; tenir `DECISIONS.md`.
- **Antonin (Modèle)** : la régression logistique sur le train, le seuil choisi par les coûts sur la validation, PR-AUC et Brier contre la règle naïve.
- **Tous** : écrire la règle du champion dans `DECISIONS.md`, puis lire le test une seule fois.
