"""Einfache Baseline: Die erste Kategorie, deren Stichwort im Text vorkommt, gewinnt."""

# Die Stichwörter stammen nur aus den Trainingsnachrichten.
# Die Reihenfolge ist wichtig: "Rechnung für die Heizung" soll Rechnung werden.
STICHWOERTER = {
    "Rechnung": ["rechnung", "mahnung", "betrag", "zahlen", "in raten"],
    "Angebot": ["angebot", "kostenvoranschlag", "preis", "kosten", "kostet"],
    "Wartung": ["wartung", "gewartet", "warten", "reinigen", "check", "geprüft"],
    "Störung Heizung": ["heizung", "heizkörper", "therme", "wärmepumpe", "warmwasser", "warmes wasser"],
    "Störung Sanitär": ["wasser", "abfluss", "toilette", "wc", "rohr", "waschbecken", "spül", "siphon"],
}


def vereinfache(text):
    """Kleinschreibung und einheitliche Umlaute, damit "Kueche" und "Küche" gleich sind."""
    text = text.lower()
    for umlaut, ersatz in [("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")]:
        text = text.replace(umlaut, ersatz)
    return text


def keyword_kategorie(text):
    text = vereinfache(text)
    for kategorie, stichwoerter in STICHWOERTER.items():
        if any(vereinfache(wort) in text for wort in stichwoerter):
            return kategorie
    return "Sonstiges"
