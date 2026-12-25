"""Prüft die geladenen CSV-Dateien auf Lücken und zeigt eine Übersicht pro Jahr.

Start aus dem Projektordner: python -m prognose.daten_pruefen
"""

import pandas as pd

from prognose.daten_laden import DATEN_ORDNER, START


def fehlende_tage(daten, start, ende):
    """Gibt alle Tage zwischen start und ende zurück, die in den Daten fehlen."""
    alle_tage = pd.date_range(start, ende, freq="D")
    return alle_tage.difference(daten["datum"])


def pruefe(name, daten, start, ende):
    luecken = fehlende_tage(daten, start, ende)
    print(f"\n{name}: {len(daten)} Zeilen")
    print(f"  Zeitraum:       {daten['datum'].min().date()} bis {daten['datum'].max().date()}")
    print(f"  Fehlende Tage:  {len(luecken)} {[str(tag.date()) for tag in luecken[:10]]}")
    print(f"  Doppelte Tage:  {daten['datum'].duplicated().sum()}")
    print(f"  Leere Werte:    {daten.isna().sum().sum()}")


if __name__ == "__main__":
    beschwerden = pd.read_csv(DATEN_ORDNER / "beschwerden.csv", parse_dates=["datum"])
    wetter = pd.read_csv(DATEN_ORDNER / "wetter.csv", parse_dates=["datum"])

    # Beide Dateien müssen denselben Zeitraum abdecken, deshalb gilt das spätere Ende.
    ende = max(beschwerden["datum"].max(), wetter["datum"].max())
    pruefe("Beschwerden", beschwerden, START, ende)
    pruefe("Wetter", wetter, START, ende)

    print("\nBeschwerden pro Jahr:")
    pro_jahr = beschwerden.groupby(beschwerden["datum"].dt.year)["anzahl"]
    print(pro_jahr.agg(["count", "sum", "mean", "min", "max"]).round(1).to_string())
