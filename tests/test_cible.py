"""Les deux garde-fous de la ligne 4 : pas de fuite temporelle, une coupe sans chevauchement."""

import pandas as pd

from inflation.cible import HORIZON, PLIS, ajouter_cible, variables


def petit_panel(n=30):
    mois = pd.period_range("2000-01", periods=n, freq="M")
    idx = pd.MultiIndex.from_product([["FR"], mois], names=["zone", "mois"])
    total = pd.Series(range(n), index=idx, dtype=float) / 10
    return pd.DataFrame({"total": total, "sous_jacent": total, "energie": total})


def test_aucune_variable_ne_regarde_l_avenir():
    p = petit_panel()
    avant = variables(p)
    p2 = p.copy()
    p2.iloc[20:, :] = 99.0  # on change tout l'avenir à partir du mois 20
    apres = variables(p2)
    pd.testing.assert_frame_equal(avant.iloc[:20], apres.iloc[:20])


def test_cible_inconnue_sur_les_six_derniers_mois():
    c = ajouter_cible(petit_panel())["acceleration"]
    assert c.iloc[-HORIZON:].isna().all()
    assert c.iloc[:-HORIZON].notna().all()


def test_plis_dans_l_ordre_avec_un_trou_de_six_mois():
    bornes = [tuple(pd.Period(m, freq="M") for m in PLIS[k]) for k in ("train", "validation", "test")]
    for (_, fin), (debut, _) in zip(bornes, bornes[1:]):
        assert (debut - fin).n > HORIZON
