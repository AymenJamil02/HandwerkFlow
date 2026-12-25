"""Zeigt 40 Nachrichten ohne Label, fragt die eigene Einschätzung ab und vergleicht.

Start aus dem Projektordner: python -m auftragsannahme.handpruefung
Mit q kann man jederzeit aufhören und später weitermachen.
"""

import csv
import json
import random
import sys
from pathlib import Path

from auftragsannahme.nachrichten_erzeugen import ANZAHL, NACHRICHTEN_PFAD

ERGEBNIS_PFAD = Path("testdaten/handpruefung.csv")
SPALTEN = ["id", "kategorie", "dringlichkeit", "felder_ok"]

KATEGORIEN = {str(nummer): name for nummer, name in enumerate(ANZAHL, start=1)}
DRINGLICHKEITEN = {"h": "hoch", "m": "mittel", "n": "niedrig"}


def frage(text, erlaubt):
    """Fragt so lange, bis eine erlaubte Antwort kommt. Mit q endet das Programm."""
    while True:
        antwort = input(text).strip().lower()
        if antwort == "q":
            sys.exit("Pause. Der bisherige Stand ist gespeichert.")
        if antwort in erlaubt:
            return antwort
        print("Erlaubt sind:", ", ".join(erlaubt), "oder q")


def lade_ergebnisse():
    if not ERGEBNIS_PFAD.exists():
        return {}
    with open(ERGEBNIS_PFAD, encoding="utf-8", newline="") as datei:
        return {int(zeile["id"]): zeile for zeile in csv.DictReader(datei)}


def speichere(zeile):
    """Hängt eine Zeile an, damit nach jeder Nachricht alles gesichert ist."""
    neu = not ERGEBNIS_PFAD.exists()
    with open(ERGEBNIS_PFAD, "a", encoding="utf-8", newline="") as datei:
        schreiber = csv.DictWriter(datei, SPALTEN)
        if neu:
            schreiber.writeheader()
        schreiber.writerow(zeile)


def pruefe_nachricht(nachricht):
    print("\n" + "=" * 60 + f"\n{nachricht['text']}\n" + "-" * 60)
    print("  ".join(f"{nummer}={name}" for nummer, name in KATEGORIEN.items()))
    kategorie = KATEGORIEN[frage("Kategorie: ", KATEGORIEN)]
    dringlichkeit = DRINGLICHKEITEN[frage("Dringlichkeit (h/m/n): ", DRINGLICHKEITEN)]

    # Erst nach der eigenen Einschätzung zeigen wir die gespeicherten Felder.
    for feld in ["name", "adresse", "telefon", "problem"]:
        print(f"  {feld}: {nachricht[feld]}")
    felder_ok = frage("Stimmen diese Felder? (j/n): ", ["j", "n"])
    speichere(dict(zip(SPALTEN, [nachricht["id"], kategorie, dringlichkeit, felder_ok])))


def zeige_vergleich(auswahl, ergebnisse):
    print(f"\nVergleich für {len(auswahl)} Nachrichten:")
    for feld in ["kategorie", "dringlichkeit"]:
        anders = [n for n in auswahl if ergebnisse[n["id"]][feld] != n[feld]]
        print(f"  {feld}: {len(auswahl) - len(anders)} gleich, {len(anders)} anders")
        for n in anders:
            print(f"    Nachricht {n['id']}: Label {n[feld]}, von Hand {ergebnisse[n['id']][feld]}")
    falsch = [n["id"] for n in auswahl if ergebnisse[n["id"]]["felder_ok"] == "n"]
    print(f"  Felder nicht in Ordnung bei Nachricht: {falsch if falsch else 'keiner'}")


if __name__ == "__main__":
    nachrichten = json.loads(NACHRICHTEN_PFAD.read_text(encoding="utf-8"))
    random.seed(1)  # immer dieselben 40 Nachrichten
    auswahl = random.sample(nachrichten, 40)

    fertig = lade_ergebnisse()
    offen = [n for n in auswahl if n["id"] not in fertig]
    for nummer, nachricht in enumerate(offen, start=1):
        print(f"\nNoch {len(offen) - nummer + 1} von {len(auswahl)}")
        pruefe_nachricht(nachricht)
    zeige_vergleich(auswahl, lade_ergebnisse())
