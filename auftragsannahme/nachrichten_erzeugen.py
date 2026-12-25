"""Erzeugt 200 erfundene Kundennachrichten mit den richtigen Labels.

Start aus dem Projektordner: python -m auftragsannahme.nachrichten_erzeugen
"""

import json
import random
from pathlib import Path

from auftragsannahme import vorlagen as v

NACHRICHTEN_PFAD = Path("testdaten/nachrichten.json")

# Störungen kommen in so einem Betrieb häufiger vor als zum Beispiel Rechnungsfragen.
ANZAHL = {
    "Störung Heizung": 45,
    "Störung Sanitär": 45,
    "Wartung": 30,
    "Angebot": 30,
    "Rechnung": 25,
    "Sonstiges": 25,
}


def tippfehler(text):
    """Baut einen Tippfehler in ein zufälliges längeres Wort ein."""
    woerter = text.split(" ")
    lange = [i for i, wort in enumerate(woerter) if len(wort) >= 5 and wort.isalpha()]
    if not lange:
        return text
    i = random.choice(lange)
    wort = woerter[i]
    stelle = random.randrange(1, len(wort) - 2)
    art = random.choice(["vertauscht", "fehlt", "doppelt"])
    if art == "vertauscht":
        wort = wort[:stelle] + wort[stelle + 1] + wort[stelle] + wort[stelle + 2 :]
    elif art == "fehlt":
        wort = wort[:stelle] + wort[stelle + 1 :]
    else:
        wort = wort[:stelle] + wort[stelle] + wort[stelle:]
    woerter[i] = wort
    return " ".join(woerter)


def veraendere_schreibweise(text):
    """Macht einen Teil der Texte unsauber, so wie echte Mails."""
    if random.random() < 0.35:
        for _ in range(random.randint(1, 3)):
            text = tippfehler(text)
    if random.random() < 0.15:
        text = text.lower()
    if random.random() < 0.10:
        for umlaut, ersatz in [("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")]:
            text = text.replace(umlaut, ersatz)
    return text


def erfinde_name():
    vorname, nachname = random.choice(v.VORNAMEN), random.choice(v.NACHNAMEN)
    formen = [f"{vorname} {nachname}", f"{vorname[0]}. {nachname}", f"Familie {nachname}"]
    return random.choices(formen, weights=[80, 10, 10])[0]


def erfinde_adresse():
    strasse = f"{random.choice(v.STRASSEN)} {random.randint(1, 120)}"
    if random.random() < 0.15:
        strasse += random.choice("abc")
    return strasse if random.random() < 0.4 else f"{strasse}, {v.ORT}"


def erfinde_telefon():
    vorwahl, anfang, stellen = random.choice(v.TELEFONNUMMERN)
    nummer = anfang + "".join(random.choice("0123456789") for _ in range(stellen))
    formen = [f"{vorwahl} {nummer}", f"{vorwahl}/{nummer}", f"{vorwahl}{nummer}", f"+49 {vorwahl[1:]} {nummer}"]
    return random.choice(formen)


def waehle_zusatz(kategorie, dringlichkeit):
    """Wählt einen Zusatzsatz und passt die Dringlichkeit an, wenn der Satz sie ändert."""
    zufall = random.random()
    if kategorie.startswith("Störung"):
        if dringlichkeit == "hoch" and zufall < 0.4:
            return random.choice(v.EILT), "hoch"
        if dringlichkeit == "mittel" and zufall < 0.25:
            return random.choice(v.EILT), "hoch"
        if dringlichkeit == "mittel" and zufall < 0.45:
            return random.choice(v.EILT_NICHT), "niedrig"
    if kategorie != "Sonstiges" and zufall > 0.6:
        return random.choice(v.NEUTRAL), dringlichkeit
    return "", dringlichkeit


def baue_nachricht(kategorie, anliegen):
    """Setzt eine Nachricht aus Bausteinen zusammen und gibt Text und Labels zurück."""
    vorlage, dringlichkeit, problem, formulierungen = anliegen
    zusatz, dringlichkeit = waehle_zusatz(kategorie, dringlichkeit)
    satz = random.choice(formulierungen).format(seit=random.choice(v.SEIT))
    ton = random.choice(["förmlich", "locker", "knapp"])

    # Nicht jeder Kunde gibt alles an. Fehlende Angaben haben das Label None.
    name = erfinde_name() if random.random() < 0.85 else None
    adresse = erfinde_adresse() if random.random() < 0.65 else None
    telefon = erfinde_telefon() if random.random() < 0.65 else None

    # Name, Adresse und Telefon bleiben ohne Tippfehler, damit Text und Label übereinstimmen.
    absaetze = [veraendere_schreibweise(f"{satz} {zusatz}".strip())]
    kontakt = []
    if adresse:
        kontakt.append(random.choice(v.ADRESSE_IM_TEXT).format(adresse))
    if telefon:
        kontakt.append(random.choice(v.TELEFON_IM_TEXT).format(telefon))
    random.shuffle(kontakt)

    name_im_text = name is not None and random.random() < 0.3
    if name_im_text:
        # "Mein Name ist Familie Vogt" würde niemand schreiben.
        ist_familie = name.startswith("Familie")
        vorstellung = "Hier schreibt {}." if ist_familie else random.choice(v.NAME_IM_TEXT)
        kontakt.insert(0, vorstellung.format(name))
    if kontakt:
        absaetze.append(random.choice([" ", "\n"]).join(kontakt))
    if random.random() < 0.3:
        absaetze.reverse()  # Kontaktdaten stehen vor dem Problem

    gruss = random.choice(v.GRUESSE[ton])
    if name and not name_im_text:
        gruss = f"{gruss}\n{name}".strip()
    teile = [random.choice(v.ANREDEN[ton])] + absaetze + [gruss]

    return {
        "text": "\n\n".join(teil for teil in teile if teil),
        "kategorie": kategorie,
        "name": name,
        "adresse": adresse,
        "telefon": telefon,
        "problem": problem,
        "dringlichkeit": dringlichkeit,
        "vorlage": vorlage,
    }


def erzeuge_nachrichten():
    nachrichten = []
    for kategorie, anzahl in ANZAHL.items():
        for nummer in range(anzahl):
            # Der Reihe nach, damit jedes Anliegen etwa gleich oft vorkommt.
            anliegen = v.ANLIEGEN[kategorie][nummer % len(v.ANLIEGEN[kategorie])]
            nachrichten.append(baue_nachricht(kategorie, anliegen))
    random.shuffle(nachrichten)
    return [{"id": nummer, **nachricht} for nummer, nachricht in enumerate(nachrichten, start=1)]


if __name__ == "__main__":
    random.seed(42)  # gleicher Startwert, also immer dieselben 200 Nachrichten
    nachrichten = erzeuge_nachrichten()
    NACHRICHTEN_PFAD.parent.mkdir(exist_ok=True)
    inhalt = json.dumps(nachrichten, ensure_ascii=False, indent=2)
    NACHRICHTEN_PFAD.write_text(inhalt + "\n", encoding="utf-8", newline="\n")
    print(f"{len(nachrichten)} Nachrichten gespeichert: {NACHRICHTEN_PFAD.as_posix()}")
