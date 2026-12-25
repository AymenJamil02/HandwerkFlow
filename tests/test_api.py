"""Prüft die API ohne Internet und ohne Ollama. Beides wird durch feste Werte ersetzt."""

import pandas as pd
import pytest
import requests
from fastapi.testclient import TestClient

from auftragsannahme.felder import Felder
from erp import app as erp_app
from erp import datenbank

ANNA = Felder(
    name="Anna Beispiel",
    adresse="Birkenweg 27",
    telefon="0221 4710016",
    problem="Heizung ausgefallen",
    dringlichkeit="hoch",
)


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Jeder Test bekommt eine eigene leere Datenbank.
    monkeypatch.setattr(datenbank, "DB_PFAD", tmp_path / "test.db")
    monkeypatch.setattr(erp_app, "lies_felder", lambda text: ANNA)
    with TestClient(erp_app.app) as client:
        yield client


def reiche_ein(client, text="Unsere Heizung ist aus."):
    antwort = client.post("/nachrichten", json={"text": text})
    assert antwort.status_code == 201
    return antwort.json()


def wirft(fehler):
    """Baut eine Funktion, die immer diesen Fehler auslöst."""

    def funktion(*argumente):
        raise fehler

    return funktion


def test_nachricht_wird_zum_auftrag(client):
    auftrag = reiche_ein(client)
    assert auftrag["status"] == "Entwurf"
    assert auftrag["kategorie"] == "Störung Heizung"
    assert auftrag["name"] == "Anna Beispiel"
    assert auftrag["manuell_pruefen"] == 0

    entwurf = client.get(f"/auftraege/{auftrag['id']}/entwurf").json()
    assert entwurf["nachricht"] == "Unsere Heizung ist aus."
    assert entwurf["entwurf"].startswith("Guten Tag Anna Beispiel,")


def test_status_nur_in_der_richtigen_reihenfolge(client):
    pfad = f"/auftraege/{reiche_ein(client)['id']}"
    assert client.post(pfad + "/erledigt").status_code == 409  # noch nicht freigegeben
    assert client.post(pfad + "/freigeben").json()["status"] == "freigegeben"
    assert client.post(pfad + "/freigeben").status_code == 409
    assert client.post(pfad + "/erledigt").json()["status"] == "erledigt"


def test_liste_zeigt_dringende_zuerst(client, monkeypatch):
    for stufe in ["niedrig", "hoch", "mittel"]:
        felder = ANNA.model_copy(update={"dringlichkeit": stufe})
        monkeypatch.setattr(erp_app, "lies_felder", lambda text: felder)
        reiche_ein(client)
    liste = client.get("/auftraege").json()
    assert [auftrag["dringlichkeit"] for auftrag in liste] == ["hoch", "mittel", "niedrig"]
    assert client.get("/auftraege", params={"status": "erledigt"}).json() == []


def test_bekannter_kunde_wird_nicht_doppelt_angelegt(client):
    assert reiche_ein(client)["kunde_id"] == reiche_ein(client)["kunde_id"]


def test_ohne_ollama_wird_manuell_geprueft(client, monkeypatch):
    monkeypatch.setattr(erp_app, "lies_felder", wirft(requests.ConnectionError()))
    auftrag = reiche_ein(client)
    assert auftrag["manuell_pruefen"] == 1
    assert auftrag["dringlichkeit"] is None


def test_gasgeruch_ist_immer_dringend(client, monkeypatch):
    monkeypatch.setattr(erp_app, "lies_felder", lambda text: None)
    auftrag = reiche_ein(client, "Im Keller riecht es nach Gas.")
    assert auftrag["dringlichkeit"] == "hoch"
    assert auftrag["entwurf"].startswith("WICHTIG bei Gasgeruch")


def test_falsche_eingaben(client):
    assert client.post("/nachrichten", json={"text": "   "}).status_code == 422
    assert client.get("/auftraege/999/entwurf").status_code == 404


def test_prognose_liefert_7_tage(client, monkeypatch):
    tage = pd.date_range("2027-01-01", periods=7, name="datum")
    tabelle = pd.DataFrame({"temp_mittel": 2.5, "temp_min": -1.0, "prognose": 1200}, index=tage)
    monkeypatch.setattr(erp_app, "prognose_7_tage", lambda: tabelle)
    antwort = client.get("/prognose")
    assert antwort.status_code == 200
    assert len(antwort.json()) == 7
    assert antwort.json()[0] == {
        "datum": "2027-01-01",
        "temp_mittel": 2.5,
        "temp_min": -1.0,
        "prognose": 1200,
    }


@pytest.mark.parametrize(
    "fehler, meldung",
    [
        (FileNotFoundError(), "prognose.training"),
        (requests.ConnectionError(), "nicht erreichbar"),
        (ValueError("Daten fehlen"), "Daten fehlen"),
    ],
)
def test_prognose_meldet_probleme(client, monkeypatch, fehler, meldung):
    monkeypatch.setattr(erp_app, "prognose_7_tage", wirft(fehler))
    antwort = client.get("/prognose")
    assert antwort.status_code == 503
    assert meldung in antwort.json()["detail"]
