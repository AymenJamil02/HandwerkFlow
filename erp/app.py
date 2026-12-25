"""Mini-ERP: nimmt Nachrichten entgegen, legt Aufträge an und wartet auf die Freigabe.

Start aus dem Projektordner: uvicorn erp.app:app
Danach im Browser öffnen: http://127.0.0.1:8000/docs
"""

from contextlib import asynccontextmanager
from datetime import date
from typing import Literal

import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from auftragsannahme.felder import lies_felder
from auftragsannahme.keyword_baseline import keyword_kategorie
from erp import datenbank
from erp.antwort import baue_entwurf, ist_gasgeruch
from prognose.vorhersage import prognose_7_tage


@asynccontextmanager
async def beim_start(app):
    datenbank.erstelle_tabellen()
    yield


app = FastAPI(title="Mini-ERP Heizung und Sanitär", lifespan=beim_start)


class Nachricht(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)  # nur Leerzeichen zählt als leer

    text: str = Field(min_length=1, max_length=5000)


class Prognosetag(BaseModel):
    datum: date
    temp_mittel: float
    temp_min: float
    prognose: int


def hole_auftrag(auftrag_id):
    auftrag = datenbank.lade_auftrag(auftrag_id)
    if auftrag is None:
        raise HTTPException(404, f"Auftrag {auftrag_id} gibt es nicht")
    return auftrag


def wechsle_status(auftrag_id, von, nach):
    auftrag = hole_auftrag(auftrag_id)
    if not datenbank.aendere_status(auftrag_id, von, nach):
        raise HTTPException(409, f"Nicht möglich, der Status ist: {auftrag['status']}")
    return hole_auftrag(auftrag_id)


@app.post("/nachrichten", status_code=201)
def nachricht_einreichen(nachricht: Nachricht):
    """Ordnet die Nachricht ein, liest die Felder aus und legt einen Auftrag an."""
    try:
        felder = lies_felder(nachricht.text)
    except requests.RequestException:
        # Ohne Ollama geht keine Nachricht verloren, ein Mensch muss sie nur selbst lesen.
        felder = None

    kategorie = keyword_kategorie(nachricht.text)
    gasgeruch = ist_gasgeruch(nachricht.text)
    dringlichkeit = felder.dringlichkeit if felder else None
    if gasgeruch:
        dringlichkeit = "hoch"

    entwurf = baue_entwurf(kategorie, felder, dringlichkeit, gasgeruch)
    auftrag_id = datenbank.speichere_auftrag(nachricht.text, kategorie, felder, dringlichkeit, entwurf)
    return hole_auftrag(auftrag_id)


@app.get("/auftraege")
def auftraege_auflisten(status: Literal["Entwurf", "freigegeben", "erledigt"] | None = None):
    """Listet alle Aufträge auf, die dringenden zuerst."""
    return datenbank.liste_auftraege(status)


@app.get("/auftraege/{auftrag_id}/entwurf")
def entwurf_ansehen(auftrag_id: int):
    """Zeigt Nachricht und Antwortentwurf nebeneinander, damit man vergleichen kann."""
    auftrag = hole_auftrag(auftrag_id)
    return {feld: auftrag[feld] for feld in ["id", "status", "manuell_pruefen", "nachricht", "entwurf"]}


@app.post("/auftraege/{auftrag_id}/freigeben")
def freigeben(auftrag_id: int):
    """Markiert den Entwurf als freigegeben. Es wird nichts verschickt."""
    return wechsle_status(auftrag_id, von="Entwurf", nach="freigegeben")


@app.post("/auftraege/{auftrag_id}/erledigt")
def erledigen(auftrag_id: int):
    """Schließt einen freigegebenen Auftrag ab."""
    return wechsle_status(auftrag_id, von="freigegeben", nach="erledigt")


@app.get("/prognose")
def prognose() -> list[Prognosetag]:
    """Heizungsbeschwerden pro Tag in New York für die nächsten 7 Tage."""
    try:
        tage = prognose_7_tage()
    except FileNotFoundError:
        raise HTTPException(503, "Modell fehlt, bitte zuerst python -m prognose.training ausführen")
    except requests.RequestException:
        raise HTTPException(503, "Wetter- oder Beschwerdedaten sind gerade nicht erreichbar")
    except ValueError as fehler:
        raise HTTPException(503, str(fehler))
    return tage.reset_index().to_dict("records")
