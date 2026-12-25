"""Baut den Antwortentwurf aus festen Vorlagen und den erkannten Feldern."""

import re

TEXTE = {
    "Störung Heizung": "vielen Dank für Ihre Nachricht. Wir haben Ihre Störung an der Heizung aufgenommen.",
    "Störung Sanitär": "vielen Dank für Ihre Nachricht. Wir haben Ihre Störung im Bereich Sanitär aufgenommen.",
    "Wartung": "vielen Dank für Ihre Nachricht. Wir melden uns mit einem Terminvorschlag für die Wartung.",
    "Angebot": "vielen Dank für Ihr Interesse. Wir melden uns, um die Einzelheiten für ein Angebot zu besprechen.",
    "Rechnung": "vielen Dank für Ihre Nachricht. Wir prüfen Ihre Frage zur Rechnung und melden uns.",
    "Sonstiges": "vielen Dank für Ihre Nachricht. Wir kümmern uns darum und melden uns bei Ihnen.",
}

GAS_HINWEIS = """WICHTIG bei Gasgeruch: Bitte keine Schalter, Klingeln oder offenes Feuer benutzen, \
Fenster öffnen und das Haus sofort verlassen. Rufen Sie erst draußen den Notdienst Ihres \
Gasnetzbetreibers oder die 112 an."""

GRUSS = "Mit freundlichen Grüßen\nIhr Team vom Musterbetrieb Heizung und Sanitär"


def ist_gasgeruch(text):
    """Erkennt Gasgeruch mit festen Regeln, weil hier kein Modell raten soll."""
    return bool(re.search(r"gasgeruch|nach gas\b|(riech|stink)[^.!?]*\bgas\b", text.lower()))


def baue_entwurf(kategorie, felder, dringlichkeit, gasgeruch):
    """Setzt die erkannten Felder in die Vorlage ein. felder darf None sein."""
    name = felder.name if felder else None
    absaetze = [f"Guten Tag {name}," if name else "Guten Tag,"]
    if gasgeruch:
        absaetze.insert(0, GAS_HINWEIS)  # Sicherheit steht ganz oben
    absaetze.append(TEXTE[kategorie])

    if felder:
        absaetze.append(f"Ihr Anliegen: {felder.problem}")
    if dringlichkeit == "hoch":
        absaetze.append("Wir behandeln Ihre Nachricht als dringend.")

    if felder and kategorie != "Sonstiges":
        angaben = {"Ihr Name": felder.name, "Ihre Adresse": felder.adresse, "Ihre Telefonnummer": felder.telefon}
        fehlend = [angabe for angabe, wert in angaben.items() if not wert]
        if fehlend:
            absaetze.append(f"Uns fehlt noch: {', '.join(fehlend)}. Bitte antworten Sie kurz auf diese E-Mail.")

    return "\n\n".join(absaetze + [GRUSS])
