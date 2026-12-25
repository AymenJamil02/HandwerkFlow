"""Trainiert Modelle für die Störungsprognose und vergleicht sie mit der Baseline.

Start aus dem Projektordner: python -m prognose.modell
"""

import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor

from prognose.baseline import baseline_vorhersage, berechne_mae
from prognose.datensatz import lade_tageswerte, teile_auf
from prognose.grafik import zeichne_vergleich

MERKMALE = [
    "wochentag",
    "monat",
    "temp_mittel",
    "temp_min",
    "wert_vor_7_tagen",
    "mittel_vorwoche",
]


def baue_merkmale(tage):
    """Ergänzt die Eingaben (Features) für das Modell."""
    tage = tage.copy()
    tage["wochentag"] = tage.index.day_of_week  # 0 = Montag
    tage["monat"] = tage.index.month
    tage["wert_vor_7_tagen"] = tage["anzahl"].shift(7)
    # Mittelwert der Tage 7 bis 13 vor dem Vorhersagetag. Neuere Werte wären geschummelt:
    # Wer 7 Tage vorausschaut, kennt die Tage dazwischen noch nicht.
    tage["mittel_vorwoche"] = tage["anzahl"].shift(7).rolling(7, min_periods=1).mean()
    return tage


def modell_kandidaten():
    """Ein paar einfache Einstellungen, zwischen denen das Validierungsjahr entscheidet."""
    return {
        "Random Forest": RandomForestRegressor(
            n_estimators=300, min_samples_leaf=5, random_state=42
        ),
        "Gradient Boosting": GradientBoostingRegressor(random_state=42),
        "Gradient Boosting (langsamer, mehr Bäume)": GradientBoostingRegressor(
            n_estimators=300, learning_rate=0.03, random_state=42
        ),
        "Gradient Boosting (MAE als Ziel)": GradientBoostingRegressor(
            loss="absolute_error", n_estimators=300, random_state=42
        ),
    }


def nur_vollstaendige(tage):
    """Behält nur Tage, an denen der echte Wert und alle Merkmale vorhanden sind."""
    return tage.dropna(subset=["anzahl"] + MERKMALE)


def sage_vorher(modell, tage):
    """Gibt die Vorhersage als Reihe mit Datum zurück."""
    return pd.Series(modell.predict(tage[MERKMALE]), index=tage.index)


def waehle_modell(training, validierung):
    """Trainiert alle Kandidaten und gibt den mit dem kleinsten MAE auf 2023 zurück."""
    bestes_mae = None
    for name, modell in modell_kandidaten().items():
        modell.fit(training[MERKMALE], training["anzahl"])
        mae, _ = berechne_mae(validierung["anzahl"], sage_vorher(modell, validierung))
        print(f"  {name:<42} MAE: {mae:.1f}")
        if bestes_mae is None or mae < bestes_mae:
            bestes_mae, bester_name, bestes_modell = mae, name, modell
    return bester_name, bestes_modell


if __name__ == "__main__":
    tage = baue_merkmale(lade_tageswerte())
    tage["baseline"] = baseline_vorhersage(tage)
    training, validierung, test = [nur_vollstaendige(teil) for teil in teile_auf(tage)]

    print("Auswahl auf dem Validierungsjahr 2023:")
    name, modell = waehle_modell(training, validierung)
    print(f"Gewählt: {name}")

    # Das Testjahr wird erst hier benutzt, nachdem die Auswahl feststeht.
    test["modell"] = sage_vorher(modell, test)
    mae_baseline, bewertet = berechne_mae(test["anzahl"], test["baseline"])
    mae_modell, _ = berechne_mae(test["anzahl"], test["modell"])
    print(f"\nTestjahr 2024 ({bewertet} Tage):")
    print(f"  Baseline MAE: {mae_baseline:.1f}")
    print(f"  Modell MAE:   {mae_modell:.1f}")

    print("\nWichtigkeit der Merkmale im Modell:")
    wichtigkeit = pd.Series(modell.feature_importances_, index=MERKMALE)
    print(wichtigkeit.sort_values(ascending=False).round(3).to_string())

    zeichne_vergleich(test, "bilder/prognose_2024.png")
    print("\nGrafik gespeichert: bilder/prognose_2024.png")
