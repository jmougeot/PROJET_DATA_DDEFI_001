"""Les données : l'IPCH de la BCE, zone euro et 21 pays membres, en un panel mensuel.

Trois séries par zone, en glissement annuel (%) : l'indice total, l'indice hors énergie et
alimentation (sous-jacent) et l'énergie. Téléchargées sans clé sur le portail de la BCE, puis
gardées dans data/raw/ : on ne retélécharge que si on le demande.

    python -m inflation.data           # télécharge si besoin, écrit data/processed/panel.csv
"""

from __future__ import annotations

import argparse
import io
import ssl
import urllib.request
from pathlib import Path

import certifi
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

API = "https://data-api.ecb.europa.eu/service/data/ICP/M.{zones}.N.{poste}.4.ANR?format=csvdata"
ZONE_EURO = "U2"
MEMBRES = "AT BE BG CY DE EE ES FI FR GR HR IE IT LT LU LV MT NL PT SI SK".split()
POSTES = {"total": "000000", "sous_jacent": "XEF000", "energie": "NRGY00"}


def telecharger(poste: str, force: bool = False) -> Path:
    """Un fichier CSV brut par poste, toutes zones confondues."""
    RAW.mkdir(parents=True, exist_ok=True)
    chemin = RAW / f"ipch_{poste}.csv"
    if force or not chemin.exists():
        url = API.format(zones="+".join([ZONE_EURO, *MEMBRES]), poste=POSTES[poste])
        contexte = ssl.create_default_context(cafile=certifi.where())
        with urllib.request.urlopen(url, timeout=120, context=contexte) as r:
            chemin.write_bytes(r.read())
    return chemin


def lire(poste: str) -> pd.Series:
    brut = pd.read_csv(telecharger(poste), usecols=["REF_AREA", "TIME_PERIOD", "OBS_VALUE"])
    brut = brut.dropna(subset=["OBS_VALUE"])
    brut["mois"] = pd.PeriodIndex(brut["TIME_PERIOD"], freq="M")
    return brut.set_index(["REF_AREA", "mois"])["OBS_VALUE"].rename(poste)


def panel() -> pd.DataFrame:
    """Une ligne par zone et par mois, une colonne par poste. La zone euro garde le code U2."""
    df = pd.concat([lire(p) for p in POSTES], axis=1).sort_index()
    df.index.names = ["zone", "mois"]
    return df.dropna(subset=["total"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Télécharge l'IPCH et écrit le panel.")
    p.add_argument("--force", action="store_true", help="retélécharger même si data/raw/ existe")
    a = p.parse_args()
    if a.force:
        for poste in POSTES:
            telecharger(poste, force=True)
    df = panel()
    PROCESSED.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED / "panel.csv")
    mois = df.index.get_level_values("mois")
    print(f"{len(df)} lignes, {df.index.get_level_values('zone').nunique()} zones, {mois.min()} à {mois.max()}")
