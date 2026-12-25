"""Beispielablauf: Nachricht einreichen, Entwurf ansehen, freigeben, Prognose abrufen.

Zuerst in einem zweiten Terminal starten: uvicorn erp.app:app
Danach aus dem Projektordner: python -m erp.beispiel
"""

import requests

URL = "http://127.0.0.1:8000"

# Erfundene Nachricht, die Telefonnummer ist für Medienproduktionen reserviert.
NACHRICHT = """Guten Tag,
seit heute Morgen ist unsere Heizung komplett ausgefallen, und wir haben zwei kleine Kinder.
Können Sie bitte schnell jemanden schicken?
Petra Lindner, Birkenweg 27, 12345 Musterstadt, Tel. 0221 4710016"""


def rufe_auf(methode, pfad, **daten):
    print(f"\n> {methode} {pfad}")
    antwort = requests.request(methode, URL + pfad, timeout=300, **daten)
    antwort.raise_for_status()
    return antwort.json()


if __name__ == "__main__":
    print(NACHRICHT)
    auftrag = rufe_auf("POST", "/nachrichten", json={"text": NACHRICHT})
    for feld in ["kategorie", "name", "adresse", "telefon", "problem", "dringlichkeit", "status"]:
        print(f"{feld}: {auftrag[feld]}")

    pfad = f"/auftraege/{auftrag['id']}"
    print(rufe_auf("GET", pfad + "/entwurf")["entwurf"])

    if input("\nEntwurf freigeben? (j/n) ") == "j":
        print("status:", rufe_auf("POST", pfad + "/freigeben")["status"])

    for tag in rufe_auf("GET", "/prognose"):
        print(f"{tag['datum']}: {tag['prognose']} Beschwerden bei {tag['temp_mittel']} °C")
