"""Lädt Heizungsbeschwerden (NYC 311) und Wetterdaten und speichert sie als CSV in data/.

Start aus dem Projektordner: python -m prognose.daten_laden
"""

import time
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import requests

DATEN_ORDNER = Path("data")

# Vor dem 11.03.2014 hieß der Beschwerdetyp "HEATING", deshalb starten wir hier.
START = date(2014, 3, 11)
# Die letzten ein bis zwei Tage sind bei 311 noch unvollständig.
ENDE = date.today() - timedelta(days=2)

BESCHWERDEN_URL = "https://data.cityofnewyork.us/resource/{}.json"
DATENSAETZE = ["76ig-c548", "erm2-nwe9"]  # 2010 bis 2019, ab 2020

WETTER_URL = "https://archive-api.open-meteo.com/v1/archive"
VORHERSAGE_URL = "https://api.open-meteo.com/v1/forecast"
BREITE, LAENGE = 40.78, -73.97  # Central Park


def hole_json(url, parameter, versuche=3):
    """Fragt eine API ab und versucht es bei Fehlern noch einmal."""
    for versuch in range(1, versuche + 1):
        try:
            antwort = requests.get(url, params=parameter, timeout=90)
            antwort.raise_for_status()
            return antwort.json()
        except requests.RequestException as fehler:
            print(f"Versuch {versuch} von {versuche} fehlgeschlagen: {fehler}")
            if versuch == versuche:
                raise
            time.sleep(5)


def lade_beschwerden(start, ende):
    """Lädt die Zahl der Heizungsbeschwerden pro Tag aus beiden 311-Datensätzen."""
    teile = []
    for datensatz in DATENSAETZE:
        parameter = {
            # Die API zählt selbst pro Tag. So laden wir keine Millionen Einzelzeilen.
            "$select": "date_trunc_ymd(created_date) as datum, count(*) as anzahl",
            # Seit Ende 2026 wird der Typ anders geschrieben, wir brauchen beide.
            "$where": "complaint_type in ('HEAT/HOT WATER', 'Heat/Hot Water')"
            f" and created_date >= '{start}'"
            f" and created_date < '{ende + timedelta(days=1)}'",
            "$group": "datum",
            "$order": "datum",
            "$limit": 50000,
        }
        zeilen = hole_json(BESCHWERDEN_URL.format(datensatz), parameter)
        print(f"311-Datensatz {datensatz}: {len(zeilen)} Tage")
        teile.append(pd.DataFrame(zeilen))

    beschwerden = pd.concat(teile)
    beschwerden["datum"] = pd.to_datetime(beschwerden["datum"])
    beschwerden["anzahl"] = beschwerden["anzahl"].astype(int)
    return beschwerden.sort_values("datum")


def lade_wetter(start, ende, url=WETTER_URL):
    """Lädt Tagesmittel, Minimum und Maximum der Temperatur in Grad Celsius.

    Mit url=VORHERSAGE_URL kommt die Wettervorhersage statt der Vergangenheit.
    """
    parameter = {
        "latitude": BREITE,
        "longitude": LAENGE,
        "start_date": start.isoformat(),
        "end_date": ende.isoformat(),
        "daily": "temperature_2m_mean,temperature_2m_min,temperature_2m_max",
        "timezone": "America/New_York",
    }
    tage = hole_json(url, parameter)["daily"]
    print(f"Wetter: {len(tage['time'])} Tage")
    return pd.DataFrame(
        {
            "datum": pd.to_datetime(tage["time"]),
            "temp_mittel": tage["temperature_2m_mean"],
            "temp_min": tage["temperature_2m_min"],
            "temp_max": tage["temperature_2m_max"],
        }
    )


if __name__ == "__main__":
    DATEN_ORDNER.mkdir(exist_ok=True)
    print(f"Zeitraum: {START} bis {ENDE}")
    lade_beschwerden(START, ENDE).to_csv(DATEN_ORDNER / "beschwerden.csv", index=False)
    lade_wetter(START, ENDE).to_csv(DATEN_ORDNER / "wetter.csv", index=False)
    print("Gespeichert: data/beschwerden.csv und data/wetter.csv")
