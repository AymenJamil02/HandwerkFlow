"""Misst pro Feld, wie oft die Felderkennung richtig liegt.

Start aus dem Projektordner: python -m auftragsannahme.felder_auswerten
Zum Verbessern des Prompts nur Trainingsnachrichten benutzen:
python -m auftragsannahme.felder_auswerten training
"""

import json
import re
import sys
from pathlib import Path

import requests

from auftragsannahme.aufteilung import lade_nachrichten, teile_auf
from auftragsannahme.felder import MODELL, lies_felder
from auftragsannahme.keyword_baseline import vereinfache

FELDER = ["name", "adresse", "telefon", "problem", "dringlichkeit"]


def normalisiere(feld, wert):
    """Macht Schreibweisen vergleichbar, zum Beispiel +49 171 und 0171."""
    if wert is None:
        return None
    if feld == "telefon":
        return re.sub(r"\D", "", wert.replace("+49", "0"))
    # Leerzeichen, Punkte und Kommas sollen keine Rolle spielen.
    return re.sub(r"[^a-z0-9]", "", vereinfache(wert))


def wortanfaenge(text):
    """Die ersten 5 Buchstaben aller längeren Wörter, so passt "tropft" zu "tropfen"."""
    return {wort[:5] for wort in re.findall(r"[a-z]{5,}", vereinfache(text))}


def ist_richtig(feld, erkannt, label):
    if feld == "problem":
        # Freitext lässt sich nicht genau vergleichen. Grobe Näherung:
        # Mindestens ein wichtiges Wort aus dem Label kommt vor.
        return bool(wortanfaenge(erkannt) & wortanfaenge(label))
    return normalisiere(feld, erkannt) == normalisiere(feld, label)


def werte_aus(nachrichten):
    """Liest alle Nachrichten aus und merkt sich pro Feld, ob es stimmt."""
    ergebnisse = []
    for nummer, nachricht in enumerate(nachrichten, start=1):
        felder = lies_felder(nachricht["text"])
        zeile = {"id": nachricht["id"], "manuell_pruefen": felder is None}
        for feld in FELDER:
            # Bei "manuell prüfen" zählt jedes Feld als nicht erkannt.
            erkannt = getattr(felder, feld) if felder else None
            richtig = felder is not None and ist_richtig(feld, erkannt, nachricht[feld])
            zeile[feld] = {"label": nachricht[feld], "erkannt": erkannt, "richtig": richtig}
        ergebnisse.append(zeile)
        print(f"\r{nummer} von {len(nachrichten)}", end="", flush=True)
    print()
    return ergebnisse


def zeige_trefferquote(ergebnisse):
    anzahl = len(ergebnisse)
    print(f"Manuell prüfen: {sum(zeile['manuell_pruefen'] for zeile in ergebnisse)} von {anzahl}")
    for feld in FELDER:
        werte = [zeile[feld] for zeile in ergebnisse]
        treffer = sum(wert["richtig"] for wert in werte)
        erfunden = sum(wert["label"] is None and wert["erkannt"] is not None for wert in werte)
        print(f"  {feld:<14} {treffer} von {anzahl} richtig ({treffer / anzahl:.1%}), erfunden: {erfunden}")


if __name__ == "__main__":
    teil = sys.argv[1] if len(sys.argv) > 1 else "test"
    if teil not in ["training", "test"]:
        sys.exit("Bitte training oder test angeben.")
    training, test = teile_auf(lade_nachrichten())
    auswahl = training if teil == "training" else test
    # pandas speichert fehlende Angaben als NaN, wir brauchen None.
    nachrichten = auswahl.astype(object).where(auswahl.notna(), None).to_dict("records")

    print(f"Modell: {MODELL}, {len(nachrichten)} Nachrichten ({teil})")
    try:
        ergebnisse = werte_aus(nachrichten)
    except requests.RequestException as fehler:
        sys.exit(f"Fehler bei Ollama: {fehler}\nLäuft Ollama, und ist das Modell geladen? ollama pull {MODELL}")
    zeige_trefferquote(ergebnisse)

    pfad = Path(f"testdaten/felder_{teil}.json")
    inhalt = json.dumps(ergebnisse, ensure_ascii=False, indent=2)
    pfad.write_text(inhalt + "\n", encoding="utf-8", newline="\n")
    print(f"Alle Antworten zum Nachlesen: {pfad.as_posix()}")
