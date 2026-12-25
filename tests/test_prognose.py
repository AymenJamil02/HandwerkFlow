from datetime import date

import pandas as pd
import pytest

from prognose import vorhersage
from prognose.vorhersage import baue_eingaben


def test_fehlende_vorwoche_wird_durch_vor_14_tagen_ersetzt():
    # Heute ist der 21.01., die Beschwerden sind nur bis zum 19.01. bekannt.
    # Zur Kontrolle ist die Anzahl immer gleich dem Tag im Monat.
    tage = pd.date_range("2027-01-01", "2027-01-19")
    beschwerden = pd.DataFrame({"datum": tage, "anzahl": tage.day})
    prognosetage = pd.date_range("2027-01-22", "2027-01-28")
    wetter = pd.DataFrame({"datum": prognosetage, "temp_mittel": 1.0, "temp_min": 0.0, "temp_max": 2.0})

    eingaben = baue_eingaben(beschwerden, wetter, date(2027, 1, 22), date(2027, 1, 28))

    # 22. bis 26.: Wert vor 7 Tagen. 27. und 28.: Wert vor 14 Tagen.
    assert eingaben["wert_vor_7_tagen"].tolist() == [15, 16, 17, 18, 19, 13, 14]


def test_fehlendes_wetter_wird_gemeldet(monkeypatch):
    def beschwerden(start, ende):
        return pd.DataFrame({"datum": pd.date_range(start, ende), "anzahl": 100})

    def wetter(start, ende, url):
        # Der letzte Tag der Vorhersage ist leer.
        temperatur = [1.0] * 6 + [None]
        return pd.DataFrame({"datum": pd.date_range(start, ende), "temp_mittel": temperatur, "temp_min": temperatur})

    monkeypatch.setattr(vorhersage.joblib, "load", lambda pfad: {"modell": None})
    monkeypatch.setattr(vorhersage, "lade_beschwerden", beschwerden)
    monkeypatch.setattr(vorhersage, "lade_wetter", wetter)
    with pytest.raises(ValueError, match="fehlen Wetter- oder Beschwerdedaten"):
        vorhersage.prognose_7_tage()
