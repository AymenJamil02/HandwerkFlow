"""Trainiert das endgültige Modell mit allen geladenen Daten und speichert es.

Start aus dem Projektordner: python -m prognose.training
"""

from pathlib import Path

import joblib

from prognose.datensatz import lade_tageswerte
from prognose.modell import MERKMALE, baue_merkmale, modell_kandidaten, nur_vollstaendige

MODELL_PFAD = Path("modelle/stoerungsprognose.joblib")

# Diese Einstellung hatte den kleinsten Fehler auf dem Validierungsjahr 2023.
GEWAEHLT = "Gradient Boosting (langsamer, mehr Bäume)"


if __name__ == "__main__":
    tage = nur_vollstaendige(baue_merkmale(lade_tageswerte()))
    modell = modell_kandidaten()[GEWAEHLT]
    modell.fit(tage[MERKMALE], tage["anzahl"])

    # Neben dem Modell merken wir uns, bis wann die Trainingsdaten reichen.
    trainiert_bis = str(tage.index.max().date())
    MODELL_PFAD.parent.mkdir(exist_ok=True)
    joblib.dump({"modell": modell, "trainiert_bis": trainiert_bis}, MODELL_PFAD)
    print(f"Trainiert mit {len(tage)} Tagen bis {trainiert_bis}")
    print(f"Gespeichert: {MODELL_PFAD.as_posix()}")
