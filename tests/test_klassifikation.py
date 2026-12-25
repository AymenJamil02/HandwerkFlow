import pytest

from auftragsannahme.aufteilung import lade_nachrichten, teile_auf
from auftragsannahme.keyword_baseline import keyword_kategorie


@pytest.mark.parametrize(
    "text, kategorie",
    [
        ("Unsere Heizung bleibt kalt.", "Störung Heizung"),
        ("Die Toilette ist verstopft.", "Störung Sanitär"),
        ("Ich möchte die jährliche Wartung vereinbaren.", "Wartung"),
        ("Bitte machen Sie mir ein Angebot für ein neues Bad.", "Angebot"),
        ("Auf der Rechnung stimmt der Betrag nicht.", "Rechnung"),
        ("Vielen Dank, Ihr Team war sehr freundlich.", "Sonstiges"),
    ],
)
def test_jede_kategorie_wird_erkannt(text, kategorie):
    assert keyword_kategorie(text) == kategorie


def test_rechnung_gewinnt_vor_heizung():
    assert keyword_kategorie("Frage zur Rechnung für die Heizung") == "Rechnung"


def test_umlaute_und_grossschreibung_sind_egal():
    assert keyword_kategorie("HEIZKOERPER KALT") == keyword_kategorie("Heizkörper kalt") == "Störung Heizung"


def test_kein_anliegen_in_training_und_test():
    # Sonst würde der Test Sätze enthalten, die das Modell schon kennt.
    training, test = teile_auf(lade_nachrichten())
    assert len(training) + len(test) == 200
    assert set(training["vorlage"]).isdisjoint(test["vorlage"])
