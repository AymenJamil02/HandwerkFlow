"""Sagt die Heizungsbeschwerden für die nächsten 7 Tage voraus.

Start aus dem Projektordner: python -m prognose.vorhersage
"""

from datetime import date, timedelta

import joblib
import pandas as pd

from prognose.daten_laden import VORHERSAGE_URL, lade_beschwerden, lade_wetter
from prognose.modell import MERKMALE, baue_merkmale
from prognose.training import MODELL_PFAD


def baue_eingaben(beschwerden, wetter, erster_tag, letzter_tag):
    """Baut für jeden Prognosetag eine Zeile mit allen Merkmalen."""
    # Lückenloser Kalender: drei Wochen Vergangenheit plus die Prognosetage.
    kalender = pd.date_range(erster_tag - timedelta(days=21), letzter_tag, name="datum")
    tage = pd.DataFrame(index=kalender)
    tage = tage.join(beschwerden.set_index("datum")).join(wetter.set_index("datum"))
    tage = baue_merkmale(tage)

    # Die neuesten Tage fehlen bei 311 noch. Für die letzten Prognosetage nehmen wir
    # deshalb den gleichen Wochentag von vor zwei Wochen.
    vor_14_tagen = tage["anzahl"].shift(14)
    tage["wert_vor_7_tagen"] = tage["wert_vor_7_tagen"].fillna(vor_14_tagen)
    return tage.loc[str(erster_tag) : str(letzter_tag)]


def prognose_7_tage():
    """Gibt für morgen bis in 7 Tagen je eine Zeile mit Wetter und Prognose zurück."""
    modell = joblib.load(MODELL_PFAD)["modell"]
    heute = date.today()
    erster_tag, letzter_tag = heute + timedelta(days=1), heute + timedelta(days=7)

    beschwerden = lade_beschwerden(heute - timedelta(days=20), heute - timedelta(days=2))
    wetter = lade_wetter(erster_tag, letzter_tag, url=VORHERSAGE_URL)
    eingaben = baue_eingaben(beschwerden, wetter, erster_tag, letzter_tag)
    if eingaben[MERKMALE].isna().any(axis=None):
        raise ValueError("Für die Prognose fehlen Wetter- oder Beschwerdedaten")

    prognose = eingaben[["temp_mittel", "temp_min"]].copy()
    prognose["prognose"] = modell.predict(eingaben[MERKMALE]).round().astype(int)
    return prognose


if __name__ == "__main__":
    print(prognose_7_tage().to_string())
