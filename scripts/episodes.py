"""Compte les accélérations de l'inflation et score la règle naïve (chiffres du cahier des charges).

Télécharge l'IPCH (glissement annuel, mensuel) de la zone euro et des 21 pays membres
sur le portail de données de la BCE, sans clé. Bibliothèque standard seulement :

    python scripts/episodes.py
"""

import csv
import io
import urllib.request

API = "https://data-api.ecb.europa.eu/service/data/ICP/M.{zone}.N.000000.4.ANR?format=csvdata"
MEMBRES = "AT BE BG CY DE EE ES FI FR GR HR IE IT LT LU LV MT NL PT SI SK".split()
HORIZON = 6  # mois
SEUIL = 0.5  # point de pourcentage


def charger(zone: str) -> dict[str, dict[str, float]]:
    with urllib.request.urlopen(API.format(zone=zone), timeout=60) as r:
        lignes = csv.DictReader(io.StringIO(r.read().decode()))
        series: dict[str, dict[str, float]] = {}
        for l in lignes:
            if l["OBS_VALUE"]:
                series.setdefault(l["REF_AREA"], {})[l["TIME_PERIOD"]] = float(l["OBS_VALUE"])
        return series


def cible(s: dict[str, float], mois: list[str], i: int) -> bool:
    """1 si le glissement annuel dans six mois dépasse celui du mois t d'au moins 0,5 point."""
    return s[mois[i + HORIZON]] - s[mois[i]] >= SEUIL


def regle_naive(s: dict[str, float], mois: list[str], i: int) -> bool:
    """Alerte si le glissement annuel a déjà pris 0,5 point sur les six derniers mois."""
    return s[mois[i]] - s[mois[i - HORIZON]] >= SEUIL


def evaluer(series: list[dict[str, float]]) -> dict[str, float]:
    vp = fp = fn = n = 0
    for s in series:
        mois = sorted(s)
        for i in range(HORIZON, len(mois) - HORIZON):
            y, a = cible(s, mois, i), regle_naive(s, mois, i)
            n += 1
            vp += a and y
            fp += a and not y
            fn += y and not a
    return {
        "mois": n,
        "taux de base": round((vp + fn) / n, 3),
        "précision": round(vp / (vp + fp), 3),
        "rappel": round(vp / (vp + fn), 3),
    }


def episodes(s: dict[str, float]) -> int:
    """Nombre de suites de mois consécutifs où la cible vaut 1."""
    mois = sorted(s)
    positifs = [i for i in range(len(mois) - HORIZON) if cible(s, mois, i)]
    return sum(1 for k, i in enumerate(positifs) if k == 0 or i - positifs[k - 1] > 1)


if __name__ == "__main__":
    ea = charger("U2")["U2"]
    pays = charger("")
    panel = [pays[p] for p in MEMBRES if p in pays]
    print(f"Zone euro : {min(ea)} à {max(ea)}, {len(ea)} mois, {episodes(ea)} épisodes")
    print("Règle naïve, zone euro :", evaluer([ea]))
    print(f"Règle naïve, panel de {len(panel)} pays :", evaluer(panel))
