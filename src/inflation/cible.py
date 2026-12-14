"""La cible, les variables connues le jour de la décision, et la coupe chronologique.

Cible (cahier des charges, ligne 2) : 1 si le glissement annuel de l'IPCH dans six mois dépasse
celui du mois t d'au moins 0,5 point. Toutes les variables sont lues au mois t ou avant : aucune
ne regarde vers l'avant (test_aucune_variable_ne_regarde_l_avenir).
"""

from __future__ import annotations

import pandas as pd

HORIZON = 6  # mois
SEUIL = 0.5  # point de pourcentage
CIBLE = "acceleration"

# Coupe chronologique, jamais aléatoire. Le trou de HORIZON mois entre deux plis évite qu'une
# cible d'entraînement lise des mois de validation (les cibles se chevauchent sur six mois).
PLIS = {
    "train": ("1997-01", "2012-12"),
    "validation": ("2013-07", "2018-12"),
    "test": ("2019-07", "2025-06"),
}


def ajouter_cible(panel: pd.DataFrame) -> pd.DataFrame:
    futur = panel.groupby(level="zone")["total"].shift(-HORIZON)
    out = panel.copy()
    out[CIBLE] = (futur - panel["total"] >= SEUIL).astype("Int64").where(futur.notna())
    return out


def variables(panel: pd.DataFrame) -> pd.DataFrame:
    """Le minimum pour démarrer ; Adam et Antonin en ajoutent (énergie en euros, prix à la production…)."""
    g = panel.groupby(level="zone")
    return pd.DataFrame(
        {
            "total": panel["total"],
            "sous_jacent": panel["sous_jacent"],
            "energie": panel["energie"],
            "elan_6m": panel["total"] - g["total"].shift(HORIZON),
            "elan_3m": panel["total"] - g["total"].shift(3),
            "ecart_sous_jacent": panel["sous_jacent"] - panel["total"],
        },
        index=panel.index,
    )


def regle_naive(x: pd.DataFrame) -> pd.Series:
    """L'alerte sans modèle : l'inflation a déjà pris 0,5 point sur six mois."""
    return (x["elan_6m"] >= SEUIL).astype(int)


def pli(df: pd.DataFrame, nom: str) -> pd.DataFrame:
    debut, fin = (pd.Period(m, freq="M") for m in PLIS[nom])
    mois = df.index.get_level_values("mois")
    return df[(mois >= debut) & (mois <= fin)]
