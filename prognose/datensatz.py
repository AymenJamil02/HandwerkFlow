"""Verbindet Beschwerden und Wetter zu einer Tabelle und teilt sie nach Zeit auf."""

import pandas as pd

from prognose.daten_laden import DATEN_ORDNER


def lade_tageswerte():
    """Gibt eine Tabelle mit genau einer Zeile pro Kalendertag zurück."""
    beschwerden = pd.read_csv(DATEN_ORDNER / "beschwerden.csv", parse_dates=["datum"])
    wetter = pd.read_csv(DATEN_ORDNER / "wetter.csv", parse_dates=["datum"])

    # Das Wetter hat keine Lücken. Mit how="left" bleibt deshalb jeder Tag erhalten,
    # und fehlende Beschwerden werden zu NaN (leer) statt zu 0.
    tage = wetter.merge(beschwerden, on="datum", how="left")
    return tage.set_index("datum").sort_index()


def teile_auf(tage):
    """Teilt nach Zeit: Training bis 2022, Validierung 2023, Test 2024."""
    training = tage.loc[:"2022-12-31"]
    validierung = tage.loc["2023-01-01":"2023-12-31"]
    test = tage.loc["2024-01-01":"2024-12-31"]
    return training, validierung, test
