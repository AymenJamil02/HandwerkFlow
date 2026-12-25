"""Speichert Kunden und Aufträge in einer SQLite-Datenbank."""

import sqlite3
from contextlib import contextmanager
from datetime import datetime

from auftragsannahme.felder import nur_zeichen

DB_PFAD = "erp.db"

TABELLEN = """
CREATE TABLE IF NOT EXISTS kunden (
    id INTEGER PRIMARY KEY,
    name TEXT,
    adresse TEXT,
    telefon TEXT
);
CREATE TABLE IF NOT EXISTS auftraege (
    id INTEGER PRIMARY KEY,
    kunde_id INTEGER REFERENCES kunden(id),
    eingegangen_am TEXT NOT NULL,
    nachricht TEXT NOT NULL,
    kategorie TEXT NOT NULL,
    problem TEXT,
    dringlichkeit TEXT,
    manuell_pruefen INTEGER NOT NULL,
    entwurf TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Entwurf'
        CHECK (status IN ('Entwurf', 'freigegeben', 'erledigt')),
    freigegeben_am TEXT
);
"""

AUFTRAG_MIT_KUNDE = """
SELECT auftraege.*, kunden.name, kunden.adresse, kunden.telefon
FROM auftraege LEFT JOIN kunden ON kunden.id = auftraege.kunde_id
"""


@contextmanager
def verbinde():
    """Öffnet die Datenbank, speichert am Ende alles und schließt sie wieder."""
    db = sqlite3.connect(DB_PFAD)
    db.row_factory = sqlite3.Row  # Spalten über ihren Namen ansprechen
    db.execute("PRAGMA foreign_keys = ON")
    try:
        with db:  # bei einem Fehler wird nichts halb gespeichert
            yield db
    finally:
        db.close()


def erstelle_tabellen():
    with verbinde() as db:
        db.executescript(TABELLEN)


def jetzt():
    return datetime.now().isoformat(sep=" ", timespec="seconds")


def finde_oder_erstelle_kunde(db, name, adresse, telefon):
    """Gibt die Kundennummer zurück oder None, wenn gar keine Angaben da sind."""
    if not (name or adresse or telefon):
        return None
    # Der Name allein reicht nicht, es gibt Menschen mit gleichem Namen.
    # Deshalb muss auch Telefon oder Adresse passen.
    for kunde in db.execute("SELECT * FROM kunden"):
        gleicher_name = name and nur_zeichen(kunde["name"] or "") == nur_zeichen(name)
        gleiches_telefon = telefon and nur_zeichen(kunde["telefon"] or "") == nur_zeichen(telefon)
        gleiche_adresse = adresse and nur_zeichen(kunde["adresse"] or "") == nur_zeichen(adresse)
        if gleicher_name and (gleiches_telefon or gleiche_adresse):
            return kunde["id"]

    # Die Fragezeichen verhindern, dass Text aus einer E-Mail als SQL ausgeführt wird.
    neu = db.execute(
        "INSERT INTO kunden (name, adresse, telefon) VALUES (?, ?, ?)", (name, adresse, telefon)
    )
    return neu.lastrowid


def speichere_auftrag(nachricht, kategorie, felder, dringlichkeit, entwurf):
    """Legt Kunde und Auftrag an. felder ist None, wenn ein Mensch prüfen muss."""
    with verbinde() as db:
        kunde_id = None
        if felder:
            kunde_id = finde_oder_erstelle_kunde(db, felder.name, felder.adresse, felder.telefon)
        neu = db.execute(
            """INSERT INTO auftraege (kunde_id, eingegangen_am, nachricht, kategorie, problem,
                                      dringlichkeit, manuell_pruefen, entwurf)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                kunde_id, jetzt(), nachricht, kategorie, felder.problem if felder else None,
                dringlichkeit, felder is None, entwurf,
            ),
        )
        return neu.lastrowid


def lade_auftrag(auftrag_id):
    with verbinde() as db:
        zeile = db.execute(AUFTRAG_MIT_KUNDE + "WHERE auftraege.id = ?", (auftrag_id,)).fetchone()
        return dict(zeile) if zeile else None


def liste_auftraege(status=None):
    """Listet Aufträge auf, die dringenden zuerst."""
    with verbinde() as db:
        zeilen = db.execute(
            AUFTRAG_MIT_KUNDE
            + """WHERE ? IS NULL OR auftraege.status = ?
                 ORDER BY CASE dringlichkeit
                     WHEN 'hoch' THEN 1 WHEN 'mittel' THEN 3 WHEN 'niedrig' THEN 4
                     ELSE 2 END, auftraege.id""",  # unbekannte Dringlichkeit weit oben
            (status, status),
        )
        return [dict(zeile) for zeile in zeilen]


def aendere_status(auftrag_id, von, nach):
    """Ändert den Status nur, wenn der alte Status passt. Gibt zurück, ob es geklappt hat."""
    with verbinde() as db:
        geaendert = db.execute(
            "UPDATE auftraege SET status = ? WHERE id = ? AND status = ?", (nach, auftrag_id, von)
        )
        if nach == "freigegeben" and geaendert.rowcount == 1:
            db.execute("UPDATE auftraege SET freigegeben_am = ? WHERE id = ?", (jetzt(), auftrag_id))
        return geaendert.rowcount == 1
