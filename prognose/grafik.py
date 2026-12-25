"""Zeichnet den Vergleich von echten Werten, Modell und Baseline für das Testjahr."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

SCHWARZ, GRAU, HELLGRAU = "#191919", "#666666", "#e4e4e4"
BLAU, ORANGE = "#257de0", "#f47230"
MONATE = ["Jan", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"]


def gestalte_achse(achse, titel):
    achse.set_title(titel, loc="left", fontsize=11, color=SCHWARZ)
    achse.set_ylabel("Beschwerden pro Tag", color=GRAU)
    achse.set_ylim(bottom=0)
    achse.grid(axis="y", color=HELLGRAU, linewidth=0.8)
    achse.set_axisbelow(True)
    achse.tick_params(colors=GRAU, length=0)
    achse.spines[["top", "right", "left"]].set_visible(False)
    achse.spines["bottom"].set_color(HELLGRAU)
    # Tausenderpunkt wie im Deutschen: 1.000 statt 1000
    achse.yaxis.set_major_formatter(lambda wert, _: f"{wert:,.0f}".replace(",", "."))
    achse.legend(frameon=False, loc="upper center", ncols=2, labelcolor=GRAU)


def zeichne_vergleich(test, pfad):
    """Erwartet eine Tabelle mit den Spalten anzahl, modell und baseline."""
    bild, (oben, unten) = plt.subplots(2, 1, figsize=(10, 7.5), layout="constrained")

    # Mit allen Kalendertagen zeichnen, damit die Linie an fehlenden Tagen unterbrochen ist.
    jahr = test.reindex(pd.date_range("2024-01-01", "2024-12-31"))
    oben.plot(jahr.index, jahr["anzahl"], color=SCHWARZ, linewidth=1.5, label="Echte Werte")
    oben.plot(jahr.index, jahr["modell"], color=BLAU, linewidth=1.5, label="Modell")
    oben.set_xticks(pd.date_range("2024-01-01", "2024-12-01", freq="MS"), MONATE)
    oben.margins(x=0.01)
    gestalte_achse(oben, "Heizungsbeschwerden in New York 2024: echte Werte und Modell")

    fehler_modell = (test["anzahl"] - test["modell"]).abs()
    fehler_baseline = (test["anzahl"] - test["baseline"]).abs()
    monat = test.index.month
    positionen = range(12)
    unten.bar(
        [p - 0.2 for p in positionen], fehler_baseline.groupby(monat).mean(),
        width=0.36, color=ORANGE, label="Baseline",
    )
    unten.bar(
        [p + 0.2 for p in positionen], fehler_modell.groupby(monat).mean(),
        width=0.36, color=BLAU, label="Modell",
    )
    unten.set_xticks(positionen, MONATE)
    gestalte_achse(unten, "Mittlerer Fehler (MAE) pro Monat, kleiner ist besser")

    Path(pfad).parent.mkdir(exist_ok=True)
    bild.savefig(pfad, dpi=150)
    plt.close(bild)
