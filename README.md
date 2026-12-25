# Auftragsannahme per E-Mail und Störungsprognose für Heizung und Sanitär

Portfolio-Projekt für einen fiktiven Heizungs- und Sanitärbetrieb.

**Stand:** in Arbeit. Bisher steht nur die Projektstruktur.

## Problem

Ein Handwerksbetrieb bekommt viele Kundennachrichten per E-Mail. Jemand muss sie lesen, einordnen und als Auftrag eintragen. Außerdem ist schwer zu planen, an welchen Tagen besonders viele Störungen gemeldet werden.

Das Projekt hat deshalb zwei Teile:

1. **Auftragsannahme:** Eine Nachricht wird einer Kategorie zugeordnet, die wichtigen Felder werden ausgelesen, und in einem Mini-ERP entsteht ein Auftrag mit Antwortentwurf. Ein Mensch gibt den Entwurf frei. Es wird nichts automatisch verschickt.
2. **Störungsprognose:** Aus öffentlichen Beschwerde- und Wetterdaten wird die Zahl der Störungsmeldungen für die nächsten 7 Tage vorhergesagt.

## Projektstruktur

| Ordner | Inhalt |
| --- | --- |
| `prognose/` | Daten laden, Baseline, Modell, 7-Tage-Prognose |
| `auftragsannahme/` | Testnachrichten, Klassifikation, Felder auslesen |
| `erp/` | Mini-ERP mit FastAPI und SQLite |
| `tests/` | Tests mit pytest |
| `data/` | Rohdaten, nicht im Git |

## Installation

Benötigt Python 3.12 oder neuer. Getestet mit 3.14 und 3.15 unter Windows.

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Daten und Lizenzen

Folgt.

## Ergebnisse

Folgt. Hier stehen nur Zahlen aus echten Läufen.

## Grenzen

Folgt.
