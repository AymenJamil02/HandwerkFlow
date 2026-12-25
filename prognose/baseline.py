"""Baseline: Vorhersage ist der Wert vom gleichen Wochentag der Vorwoche.

Start aus dem Projektordner: python -m prognose.baseline
"""

from sklearn.metrics import mean_absolute_error

from prognose.datensatz import lade_tageswerte, teile_auf


def baseline_vorhersage(tage):
    """Verschiebt die Beschwerden um 7 Zeilen, also genau um 7 Tage."""
    return tage["anzahl"].shift(7)


def berechne_mae(echt, vorhersage):
    """Gibt den MAE und die Zahl der bewerteten Tage zurück.

    Tage ohne echten Wert oder ohne Vorhersage werden nicht bewertet.
    """
    gueltig = echt.notna() & vorhersage.notna()
    return mean_absolute_error(echt[gueltig], vorhersage[gueltig]), gueltig.sum()


if __name__ == "__main__":
    tage = lade_tageswerte()
    # Erst verschieben, dann aufteilen: So kennt der 1. Januar den Wert vom 25. Dezember.
    tage["baseline"] = baseline_vorhersage(tage)

    namen = ["Training", "Validierung", "Test"]
    for name, teil in zip(namen, teile_auf(tage)):
        mae, bewertet = berechne_mae(teil["anzahl"], teil["baseline"])
        print(
            f"{name:<12} {teil.index.min().date()} bis {teil.index.max().date()}  "
            f"Tage: {len(teil)}, bewertet: {bewertet}, "
            f"Mittelwert: {teil['anzahl'].mean():.1f}, MAE: {mae:.1f}"
        )
