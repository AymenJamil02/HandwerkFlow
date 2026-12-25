"""Liest Name, Adresse, Telefon, Problem und Dringlichkeit mit einem lokalen Modell aus.

Ollama muss laufen und das Modell geladen sein: ollama pull qwen2.5:7b
"""

from typing import Literal

import requests
from pydantic import BaseModel, ValidationError, field_validator

OLLAMA_URL = "http://localhost:11434/api/chat"
MODELL = "qwen2.5:7b"

ANWEISUNG = """Du liest E-Mails an einen Heizungs- und Sanitärbetrieb.
Gib nur ein JSON-Objekt mit diesen Feldern zurück:
- name: Name des Absenders, genau wie im Text, auch "Familie ..." oder abgekürzte Vornamen
- adresse: Straße und Hausnummer, dazu Postleitzahl und Ort, falls angegeben
- telefon: Telefonnummer, genau wie im Text
- problem: das Anliegen in höchstens sechs Wörtern
- dringlichkeit: "hoch", "mittel" oder "niedrig"

Regeln für die Dringlichkeit:
- hoch: Gefahr, Wasserschaden, kompletter Ausfall, oder der Kunde schreibt, dass es eilt
- mittel: etwas funktioniert nur eingeschränkt, oder es gibt eine Frist
- niedrig: kein Zeitdruck, oder der Kunde schreibt, dass es nicht eilt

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


def frage_ollama(verlauf):
    """Schickt den bisherigen Verlauf an Ollama und gibt die Antwort als Text zurück."""
    antwort = requests.post(
        OLLAMA_URL,
        json={
            "model": MODELL,
            "messages": verlauf,
            "format": Felder.model_json_schema(),  # Ollama soll sich an dieses Schema halten
            "stream": False,
            "options": {"temperature": 0},  # möglichst immer die gleiche Antwort
        },
        timeout=120,
    )
    antwort.raise_for_status()
    return antwort.json()["message"]["content"]


def lies_felder(text):
    """Gibt die geprüften Felder zurück oder None für "manuell prüfen"."""
    verlauf = [
        {"role": "system", "content": ANWEISUNG},
        {"role": "user", "content": text},
    ]
    for _ in range(2):
        antwort = frage_ollama(verlauf)
        try:
            return Felder.model_validate_json(antwort)
        except ValidationError as fehler:
            # Beim zweiten Versuch sieht das Modell seine Antwort und den Fehler.
            verlauf += [
                {"role": "assistant", "content": antwort},
                {"role": "user", "content": f"Das war ungültig: {fehler}\nAntworte noch einmal nur mit gültigem JSON."},
            ]
    return None
