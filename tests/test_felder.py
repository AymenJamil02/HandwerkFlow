import json

import pytest

from auftragsannahme import felder

TEXT = "Unsere Heizung ist aus. Anna Beispiel, Birkenweg 27, Tel. 0221 4710016"


def antwort(**aenderungen):
    """Eine gültige Modellantwort, bei der einzelne Felder geändert werden können."""
    werte = {
        "name": "Anna Beispiel",
        "adresse": "Birkenweg 27",
        "telefon": "0221 4710016",
        "problem": "Heizung ausgefallen",
        "dringlichkeit": "hoch",
    }
    return json.dumps(werte | aenderungen)


def stelle_ollama_nach(monkeypatch, antworten):
    """Ersetzt Ollama durch feste Antworten und merkt sich die Anweisungen."""
    anweisungen = []

    def frage_ollama(anweisung, text):
        anweisungen.append(anweisung)
        return antworten[len(anweisungen) - 1]

    monkeypatch.setattr(felder, "frage_ollama", frage_ollama)
    return anweisungen


def test_gueltige_antwort():
    ergebnis, grund = felder.pruefe_antwort(antwort(), TEXT)
    assert grund is None
    assert ergebnis.name == "Anna Beispiel"
    assert ergebnis.dringlichkeit == "hoch"


@pytest.mark.parametrize(
    "falsch",
    [
        "Das ist kein JSON",
        "{}",
        antwort(dringlichkeit="sehr hoch"),
        antwort(telefon="0221"),
        antwort(problem=" "),
        antwort(name="John Doe"),  # steht nicht in der Nachricht
        antwort(adresse="Hauptstraße 1"),
        antwort(telefon="0171 3920011"),
    ],
)
def test_ungueltige_antwort(falsch):
    ergebnis, grund = felder.pruefe_antwort(falsch, TEXT)
    assert ergebnis is None
    assert grund


def test_fehlende_angaben_werden_none():
    ergebnis, _ = felder.pruefe_antwort(antwort(name="null", adresse="", telefon=None), TEXT)
    assert (ergebnis.name, ergebnis.adresse, ergebnis.telefon) == (None, None, None)


def test_plus_49_zaehlt_wie_null():
    ergebnis, _ = felder.pruefe_antwort(antwort(telefon="+49 221 4710016"), TEXT)
    assert ergebnis.telefon == "+49 221 4710016"


def test_zweiter_versuch_bekommt_den_fehlergrund(monkeypatch):
    anweisungen = stelle_ollama_nach(monkeypatch, [antwort(name="John Doe"), antwort()])
    assert felder.lies_felder(TEXT).name == "Anna Beispiel"
    assert len(anweisungen) == 2
    assert "name steht so nicht in der E-Mail" in anweisungen[1]
    assert "John Doe" not in anweisungen[1]


def test_zweimal_ungueltig_heisst_manuell_pruefen(monkeypatch):
    anweisungen = stelle_ollama_nach(monkeypatch, ["kaputt", "kaputt"])
    assert felder.lies_felder(TEXT) is None
    assert len(anweisungen) == 2
