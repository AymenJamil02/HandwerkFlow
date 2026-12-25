"""Liest Name, Adresse, Telefon, Problem und Dringlichkeit mit einem lokalen Modell aus.

Ollama muss laufen und das Modell geladen sein: ollama pull qwen2.5:7b
"""

import re
from typing import Literal

import requests
from pydantic import BaseModel, ValidationError, field_validator

from auftragsannahme.keyword_baseline import vereinfache

# 127.0.0.1 statt localhost: Unter Windows kostet localhost sonst 2 Sekunden pro Anfrage.
OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
MODELL = "qwen2.5:7b"

ANWEISUNG = """Du liest E-Mails an einen Heizungs- und Sanitärbetrieb.
Gib nur ein JSON-Objekt mit diesen Feldern zurück:
- name: Name des Absenders, genau wie im Text, auch "Familie ..." oder abgekürzte Vornamen
- adresse: Straße und Hausnummer, dazu Postleitzahl und Ort, falls angegeben
- telefon: Telefonnummer, genau wie im Text
- problem: das Anliegen auf Deutsch in höchstens sechs Wörtern
- dringlichkeit: "hoch", "mittel" oder "niedrig"

Regeln für die Dringlichkeit:
- hoch: Gefahr, Wasserschaden, kompletter Ausfall, oder der Kunde schreibt, dass es eilt.
  Beispiele: Gasgeruch, Rohrbruch, Heizung ganz aus, gar kein warmes Wasser, einzige Toilette verstopft
- mittel: etwas funktioniert nur eingeschränkt, oder es gibt eine Frist.
  Beispiele: ein Heizkörper bleibt kalt, Abfluss riecht, Mahnung, Rechnung bald fällig, Termin verschieben
- niedrig: kein Zeitdruck, oder der Kunde schreibt, dass es nicht eilt.
  Beispiele: Wartung, Angebot, allgemeine Frage
Schreibt der Kunde selbst, dass es eilt oder nicht eilt, dann zählt das.

Wenn Name, Adresse oder Telefon nicht im Text stehen, setze null. Erfinde nichts."""


class Felder(BaseModel):
    """Beschreibt, wie eine gültige Antwort aussehen muss."""

    name: str | None
    adresse: str | None
    telefon: str | None
    problem: str
    dringlichkeit: Literal["hoch", "mittel", "niedrig"]

    @field_validator("name", "adresse", "telefon", mode="before")
    @classmethod
    def leer_wird_none(cls, wert):
        if isinstance(wert, str) and wert.strip().lower() in ["", "null", "none"]:
            return None
        return wert

    @field_validator("telefon")
    @classmethod
    def telefon_hat_ziffern(cls, wert):
        if wert is not None and sum(zeichen.isdigit() for zeichen in wert) < 6:
            raise ValueError("Eine Telefonnummer braucht mindestens 6 Ziffern")
        return wert

    @field_validator("problem")
    @classmethod
    def problem_nicht_leer(cls, wert):
        if not wert.strip():
            raise ValueError("Das Problem darf nicht leer sein")
        return wert


def nur_zeichen(text):
    """Nur Buchstaben und Ziffern, damit Leerzeichen und Kommas beim Vergleich egal sind."""
    # +49 171 und 0171 sind dieselbe Nummer.
    return re.sub(r"[^a-z0-9]", "", vereinfache(text).replace("+49", "0"))


def pruefe_antwort(antwort, text):
    """Prüft Form und Inhalt. Gibt (Felder, None) oder (None, Fehlergrund) zurück."""
    try:
        felder = Felder.model_validate_json(antwort)
    except ValidationError as fehler:
        return None, "; ".join(einzeln["msg"] for einzeln in fehler.errors())

    # Sprachmodelle erfinden manchmal etwas. Diese Angaben müssen wirklich im Text stehen.
    for feld in ["name", "adresse", "telefon"]:
        wert = getattr(felder, feld)
        if wert and nur_zeichen(wert) not in nur_zeichen(text):
            return None, f"{feld} steht so nicht in der E-Mail"
    return felder, None


def frage_ollama(anweisung, text):
    """Schickt Anweisung und Nachricht an Ollama und gibt die Antwort als Text zurück."""
    antwort = requests.post(
        OLLAMA_URL,
        json={
            "model": MODELL,
            "messages": [
                {"role": "system", "content": anweisung},
                {"role": "user", "content": text},
            ],
            "format": Felder.model_json_schema(),  # Ollama soll sich an dieses Schema halten
            "stream": False,
            "options": {
                "temperature": 0,  # möglichst immer die gleiche Antwort
                "num_predict": 300,  # bricht ab, falls das Modell endlos weiterschreibt
            },
        },
        timeout=120,
    )
    antwort.raise_for_status()
    return antwort.json()["message"]["content"]


def lies_felder(text):
    """Gibt die geprüften Felder zurück oder None für "manuell prüfen"."""
    felder, grund = pruefe_antwort(frage_ollama(ANWEISUNG, text), text)
    if felder is None:
        # Zweiter Versuch: Das Modell erfährt nur den Grund, nicht seine falsche Antwort.
        # Sonst übernimmt es daraus erfundene Angaben.
        hinweis = f"\n\nAchtung: Die letzte Antwort war ungültig. Grund: {grund}"
        felder, _ = pruefe_antwort(frage_ollama(ANWEISUNG + hinweis, text), text)
    return felder
