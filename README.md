# HandwerkFlow

**Auftragsannahme per E-Mail und Störungsprognose für Heizung und Sanitär**

Portfolio-Projekt für einen fiktiven Heizungs- und Sanitärbetrieb. Es ist ein Prototyp für den eigenen Rechner und nicht für den Echtbetrieb geprüft. Was das genau heißt, steht unter [Grenzen](#grenzen).

## Problem

Ein Handwerksbetrieb bekommt viele Kundennachrichten per E-Mail. Jemand muss sie lesen, einordnen und als Auftrag eintragen. Außerdem ist schwer zu planen, an welchen Tagen besonders viele Störungen gemeldet werden.

Das Projekt hat deshalb zwei Teile:

1. **Auftragsannahme:** Eine Nachricht wird einer Kategorie zugeordnet, die wichtigen Felder werden ausgelesen, und in einem Mini-ERP entsteht ein Auftrag mit Antwortentwurf. Ein Mensch gibt den Entwurf frei. Es wird nichts automatisch verschickt.
2. **Störungsprognose:** Aus öffentlichen Beschwerde- und Wetterdaten wird die Zahl der Störungsmeldungen für die nächsten 7 Tage vorhergesagt.

## Ablauf

**Teil 1: Auftragsannahme**

```text
Nachricht -> Kategorie -> Felder -> Prüfung -> Auftrag + Antwortentwurf -> Freigabe
             Stichwörter  Ollama    Pydantic   SQLite     Vorlage           Mensch
```

1. Eine Kundennachricht wird über die API eingereicht.
2. Stichwörter bestimmen die Kategorie, zum Beispiel "Störung Heizung" oder "Rechnung".
3. Ein lokales Sprachmodell liest Name, Adresse, Telefon, Problem und Dringlichkeit aus.
4. Die Antwort des Modells wird geprüft. Ist sie zweimal ungültig, wird der Auftrag als "manuell prüfen" markiert.
5. Kunde, Auftrag und Antwortentwurf werden gespeichert.
6. Ein Mensch liest den Entwurf und gibt ihn frei. Verschickt wird nichts.

**Teil 2: Störungsprognose**

1. Beschwerden (NYC 311) und Wetter (Open-Meteo) werden geladen und pro Tag zusammengefasst.
2. Ein Modell lernt aus den Jahren bis 2022 und wird auf dem Jahr 2024 mit einer einfachen Baseline verglichen.
3. Für die Vorhersage wird es mit allen Daten neu trainiert. Mit der Wettervorhersage schätzt es die nächsten 7 Tage.

## Ergebnisse auf einen Blick

Alle Zahlen stammen aus echten Läufen. Die Details stehen unter [Ergebnisse im Detail](#ergebnisse-im-detail).

| Aufgabe | Gemessen auf | Vergleichswert | Modell | Fazit |
| --- | --- | --- | --- | --- |
| Kategorie erkennen (Accuracy) | 59 Nachrichten | **0,780** (Stichwörter) | 0,559 (TF-IDF + Logistic Regression) | Modell schlägt die Baseline nicht, benutzt werden die Stichwörter |
| Dringlichkeit | 59 Nachrichten | 61,0 % (immer "niedrig") | **81,4 %** (`qwen2.5:7b`) | besser, aber 2 von 10 dringenden Nachrichten nicht erkannt |
| Name, Adresse, Telefon | 59 Nachrichten | keiner | je 100,0 % (`qwen2.5:7b`) | gilt nur für die einfachen, erfundenen Nachrichten |
| Problem in Stichworten | 59 Nachrichten | keiner | 54,2 % (`qwen2.5:7b`) | strenge Zählung, nur grobe Näherung |
| Störungsprognose (MAE, kleiner ist besser) | 356 Tage in 2024 | 431,1 (Vorwoche) | **230,3** (Gradient Boosting) | 46,6 % weniger Fehler, schätzt aber meist zu niedrig |

Alle Nachrichten sind synthetisch. Der MAE sagt, um wie viele Beschwerden pro Tag die Vorhersage im Schnitt danebenliegt. Im Testjahr gab es im Mittel 733,4 Beschwerden pro Tag.

## Startanleitung

Voraussetzungen:

- [Git](https://git-scm.com/downloads) zum Herunterladen des Projekts.
- Python 3.12 oder neuer. Getestet mit 3.14 und 3.15 unter Windows.
- [Ollama](https://ollama.com/download) für die Felderkennung. Das Sprachmodell ist 4,7 GB groß. Getestet mit Ollama 0.40.26 auf einer Grafikkarte mit 8 GB Speicher, dort dauert eine Nachricht etwa eine Sekunde. Ohne Grafikkarte wurde es nicht getestet.
- Internet für Installation, Daten und Wettervorhersage.

**1. Herunterladen und installieren**

```powershell
git clone https://github.com/AymenJamil02/HandwerkFlow.git
cd HandwerkFlow
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
ollama pull qwen2.5:7b
```

Meldet PowerShell beim Aktivieren, dass Skripts deaktiviert sind, hilft vorher `Set-ExecutionPolicy -Scope Process RemoteSigned` (Rückfrage mit J bestätigen). Das gilt nur für das offene Fenster und ist im zweiten Terminal noch einmal nötig.

Alle weiteren Befehle werden im Projektordner `HandwerkFlow` ausgeführt.

**2. Daten laden und Prognose-Modell trainieren**

```powershell
python -m prognose.daten_laden
python -m prognose.daten_pruefen
python -m prognose.training
```

**3. Mini-ERP starten**

```powershell
uvicorn erp.app:app
```

Im Browser zeigt http://127.0.0.1:8000/docs alle Endpunkte zum Ausprobieren.

**4. Beispielablauf in einem zweiten Terminal**

```powershell
.venv\Scripts\Activate.ps1
python -m erp.beispiel
```

**5. Tests**

```powershell
python -m pytest
```

Ergebnisse neu berechnen:

| Befehl | Ergebnis |
| --- | --- |
| `python -m auftragsannahme.klassifikation` | Stichwörter gegen TF-IDF + Logistic Regression |
| `python -m auftragsannahme.felder_auswerten` | Trefferquote pro Feld, braucht Ollama |
| `python -m prognose.baseline` | MAE der Baseline |
| `python -m prognose.modell` | MAE des Modells und Grafik |
| `python -m prognose.vorhersage` | Prognose für die nächsten 7 Tage |

## Projektstruktur

| Ordner | Inhalt |
| --- | --- |
| `prognose/` | Daten laden, Baseline, Modell, 7-Tage-Prognose |
| `auftragsannahme/` | Testnachrichten, Klassifikation, Felder auslesen |
| `erp/` | Mini-ERP mit FastAPI und SQLite |
| `tests/` | Tests mit pytest |
| `testdaten/` | Erfundene Kundennachrichten mit Labels |
| `bilder/` | Grafiken für dieses README |
| `data/` | Rohdaten, nicht im Git |

## Mini-ERP

Das Mini-ERP ist eine API mit FastAPI. Kunden und Aufträge liegen in einer SQLite-Datenbank (`erp.db`, nicht im Git).

| Endpunkt | Was passiert |
| --- | --- |
| `POST /nachrichten` | Nachricht einreichen: Kategorie, Felder, Auftrag und Antwortentwurf entstehen |
| `GET /auftraege` | Aufträge auflisten, dringende zuerst, optional nach Status gefiltert |
| `GET /auftraege/{id}/entwurf` | Nachricht und Antwortentwurf ansehen |
| `POST /auftraege/{id}/freigeben` | Entwurf von Hand freigeben |
| `POST /auftraege/{id}/erledigt` | Freigegebenen Auftrag abschließen |
| `GET /prognose` | Vorhergesagte Heizungsbeschwerden in New York für die nächsten 7 Tage |

- **Status:** Jeder Auftrag beginnt als `Entwurf`. Das Programm gibt nie selbst frei, das macht ein Mensch über die API. Danach geht `erledigt`, andere Wechsel lehnt die API ab. **Es wird nie etwas verschickt.**
- **Kategorie:** kommt aus der Keyword-Baseline, weil sie im Test besser war als das gelernte Modell.
- **Antwortentwurf:** kommt aus einer festen Vorlage, in die die erkannten Felder eingesetzt werden. Fehlen Name, Adresse oder Telefon, fragt der Entwurf danach.
- **Kunden:** Ein Kunde gilt als bekannt, wenn der Name und dazu Telefon oder Adresse übereinstimmen. Der Name allein reicht nicht.
- **Manuell prüfen:** Liefert die Felderkennung nichts Gültiges oder läuft Ollama nicht, wird der Auftrag trotzdem angelegt und mit `manuell_pruefen` markiert. So geht keine Nachricht verloren.
- **Gasgeruch:** wird zusätzlich mit festen Regeln erkannt, immer als dringend eingestuft und bekommt einen Sicherheitshinweis im Entwurf. Weil auch dieser Entwurf auf die Freigabe wartet, ersetzt das keinen Notdienst.
- **Prognose:** braucht Internet und das gespeicherte Modell (siehe [Prognose für die nächsten 7 Tage](#prognose-für-die-nächsten-7-tage)). Fehlt etwas davon, antwortet die API mit Fehler 503 und einer Erklärung. Ohne Internet dauert das einige Sekunden, weil jeder Abruf dreimal versucht wird.

### Beispielablauf

`erp/beispiel.py` spielt den ganzen Ablauf mit einer erfundenen Nachricht durch. Gestartet wird er wie in der [Startanleitung](#startanleitung).

Ausgabe eines echten Laufs am 25.12.2026 mit leerer Datenbank:

```text
Guten Tag,
seit heute Morgen ist unsere Heizung komplett ausgefallen, und wir haben zwei kleine Kinder.
Können Sie bitte schnell jemanden schicken?
Petra Lindner, Birkenweg 27, 12345 Musterstadt, Tel. 0221 4710016

> POST /nachrichten
kategorie: Störung Heizung
name: Petra Lindner
adresse: Birkenweg 27, 12345 Musterstadt
telefon: 0221 4710016
problem: Heizung ganz aus
dringlichkeit: hoch
status: Entwurf

> GET /auftraege/1/entwurf
Guten Tag Petra Lindner,

vielen Dank für Ihre Nachricht. Wir haben Ihre Störung an der Heizung aufgenommen.

Ihr Anliegen: Heizung ganz aus

Wir behandeln Ihre Nachricht als dringend.

Mit freundlichen Grüßen
Ihr Team vom Musterbetrieb Heizung und Sanitär

Entwurf freigeben? (j/n) j

> POST /auftraege/1/freigeben
status: freigegeben

> GET /prognose
2026-12-26: 1335 Beschwerden bei 2.3 °C
2026-12-27: 1015 Beschwerden bei 5.8 °C
2026-12-28: 1206 Beschwerden bei 5.5 °C
2026-12-29: 1389 Beschwerden bei 3.3 °C
2026-12-30: 1442 Beschwerden bei 1.9 °C
2026-12-31: 1575 Beschwerden bei 0.9 °C
2027-01-01: 1135 Beschwerden bei 1.2 °C
```

Die Prognose gilt für New York und hat mit dem Auftrag aus Musterstadt nichts zu tun. Sie zeigt nur, wie ein Betrieb seine Woche planen könnte.

## Ergebnisse im Detail

### Klassifikation der Nachrichten

Verglichen werden zwei Methoden:

- **Keyword-Baseline:** Die erste Kategorie, deren Stichwort im Text vorkommt, gewinnt. Ohne Treffer ist es Sonstiges.
- **TF-IDF + Logistic Regression:** Das Modell lernt aus den Trainingsnachrichten, welche Buchstabengruppen zu welcher Kategorie passen. Die Einstellung wurde per Kreuzvalidierung nur auf dem Training gewählt.

Pro Kategorie liegen drei ganze Anliegen im Test (59 Nachrichten), das Training kennt sie nicht (141 Nachrichten).

| Methode | Accuracy | Macro-F1 |
| --- | --- | --- |
| **Keyword-Baseline** | **0,780** | **0,744** |
| TF-IDF + Logistic Regression | 0,559 | 0,542 |

**Das gelernte Modell schlägt die Baseline nicht.** Mit nur 141 Trainingsnachrichten kennt es zu wenige Wörter, um neue Anliegen richtig einzuordnen. Für das Mini-ERP wird deshalb die Keyword-Baseline benutzt.

![Confusion Matrix für beide Methoden auf den Testnachrichten](bilder/konfusionsmatrix.png)

- Die Baseline ist schwach bei Wartung: Nur 1 von 9 Nachrichten wird erkannt, zum Beispiel fehlen Stichwörter für Legionellenprüfung und Wasserfilter.
- Bei einer zufälligen Aufteilung sähe es anders aus: Das Modell käme auf eine Accuracy von 0,881 und die Baseline auf 0,847. Dort steht aber für 56 von 59 Testnachrichten das gleiche Anliegen schon im Training. Dieses Ergebnis ist deshalb zu optimistisch.
- Der Test ist klein, eine Nachricht mehr oder weniger verändert die Accuracy um 1,7 Prozentpunkte.
- Die Stichwörter stammen nur aus den Trainingsnachrichten. Vorlagen und Stichwörter kommen aber aus demselben Projekt, bei echten Mails wäre die Baseline vermutlich schlechter.

### Felder auslesen

Ein lokales Sprachmodell (`qwen2.5:7b` mit [Ollama](https://ollama.com)) liest Name, Adresse, Telefon, Problem und Dringlichkeit aus der Nachricht. Die Texte verlassen den Rechner nicht.

1. Das Modell bekommt Anweisung, Nachricht und ein JSON-Schema.
2. Pydantic prüft die Antwort: gültiges JSON, alle Felder vorhanden, erlaubte Dringlichkeit, Telefonnummer mit mindestens 6 Ziffern.
3. Name, Adresse und Telefon müssen wirklich in der Nachricht stehen. Erfundene Angaben machen die Antwort ungültig.
4. Ist die Antwort ungültig, gibt es einen zweiten Versuch mit dem Grund des Fehlers.
5. Ist auch der ungültig, wird die Nachricht als "manuell prüfen" markiert.

Ergebnis auf den 59 Testnachrichten:

| Feld | Richtig | Trefferquote |
| --- | --- | --- |
| Name | 59 von 59 | 100,0 % |
| Adresse | 59 von 59 | 100,0 % |
| Telefon | 59 von 59 | 100,0 % |
| Dringlichkeit | 48 von 59 | 81,4 % |
| Problem (grobe Näherung) | 32 von 59 | 54,2 % |

Keine Nachricht musste manuell geprüft werden, und bei Name, Adresse und Telefon wurde nichts erfunden.

- **Name, Adresse, Telefon:** Die 100 % gelten nur für diese synthetischen Nachrichten. Dort stehen die Angaben immer sauber und ohne Tippfehler, echte Mails sind schwieriger.
- **Dringlichkeit:** Zum Vergleich: Wer immer niedrig sagt, liegt bei 36 von 59 richtig (61,0 %). 8 von 10 dringenden Nachrichten wurden erkannt. Wasser in der Wand wurde zweimal nur als mittel statt hoch eingestuft. Die Dringlichkeit muss deshalb immer ein Mensch prüfen.
- **Problem:** Die Zählung ist streng und erkennt andere Formulierungen nicht. "Renovierung Bad" zählt zum Beispiel nicht für "Angebot für Badsanierung". Manche Antworten sind aber wirklich zu ungenau, etwa nur "Kostenvoranschlag". Alle Antworten stehen in `testdaten/felder_test.json`.
- **Warum Punkt 3 nötig ist:** Bei einer Trainingsnachricht schrieb das Modell endlos weiter und lieferte danach in gültigem JSON den erfundenen Namen "John Doe". Eine reine Formprüfung hätte das nicht bemerkt.

So wird gezählt:

- **Name, Adresse, Telefon, Dringlichkeit:** müssen mit dem Label übereinstimmen. Groß- und Kleinschreibung, Leerzeichen und Satzzeichen sind egal, `+49` zählt wie `0`. Fehlt eine Angabe im Text, ist nur "leer" richtig.
- **Problem:** Freitext, deshalb nur eine grobe Näherung. Es zählt als richtig, wenn mindestens ein wichtiges Wort aus dem Label vorkommt.
- Eine Nachricht mit "manuell prüfen" zählt bei allen Feldern als falsch.
- Der Prompt darf nur mit den Trainingsnachrichten verbessert werden (`python -m auftragsannahme.felder_auswerten training`). Gemessen wird auf den 59 Testnachrichten.

### Störungsprognose

Die Daten sind nach Zeit aufgeteilt: Training bis 2022, Validierung 2023, Test 2024. Die Daten ab 2025 werden für die Bewertung nicht benutzt.

Die Baseline sagt für jeden Tag den Wert vom gleichen Wochentag der Vorwoche voraus. Gemessen wird der MAE, also um wie viele Beschwerden pro Tag die Vorhersage im Schnitt danebenliegt.

Das Modell ist ein `GradientBoostingRegressor`, trainiert mit den Daten bis 2022. Es bekommt Wochentag, Monat, Tagesmittel und Minimum der Temperatur, den Wert vor 7 Tagen und den Mittelwert der Tage 7 bis 13 davor. Neuere Werte bekommt es nicht, weil sie bei einer Vorhersage für 7 Tage noch nicht bekannt sind.

| Zeitraum | Bewertete Tage | Beschwerden pro Tag (Mittel) | MAE Baseline | MAE Modell |
| --- | --- | --- | --- | --- |
| Validierung 2023 | 365 von 365 | 633,8 | 322,4 | 166,9 |
| **Test 2024** | 356 von 366 | 733,4 | **431,1** | **230,3** |

![Echte Werte, Modell und Fehler pro Monat im Testjahr 2024](bilder/prognose_2024.png)

Verglichen wurden vier Einstellungen (Random Forest und dreimal Gradient Boosting). Ausgewählt wurde nur nach dem MAE auf 2023, das Testjahr wurde erst danach benutzt. Die besten drei lagen dort fast gleichauf (166,9 bis 168,3).

**Was das Modell nicht gut kann:**

- Es schätzt meistens zu niedrig, im Testjahr im Schnitt um 205 Beschwerden pro Tag. Besonders die Spitzen an kalten Tagen werden unterschätzt. Wahrscheinlicher Grund: Bei gleicher Kälte gibt es seit 2022 mehr Beschwerden als in den Jahren davor, und das Modell hat vor allem das alte Niveau gelernt.
- Von Juni bis September ist es nicht besser als die Baseline (MAE 27,5 gegen 27,0). Der Vorteil entsteht in den übrigen Monaten (333,4 gegen 636,6).
- Getestet wurde mit dem gemessenen Wetter. Eine echte Vorhersage nutzt die Wettervorhersage, die selbst Fehler hat. Der Fehler wird dann eher größer sein.

Im Testjahr fallen 10 Tage weg: 5 Tage ohne Daten und die 5 Tage genau eine Woche danach, weil dort der Vergleichswert fehlt. Die beiden Tage mit vermutlich nachgetragenen Meldungen (15.04. und 14.07.2024) sind enthalten. Ohne sie wäre der MAE der Baseline 424,3.

### Prognose für die nächsten 7 Tage

`python -m prognose.training` trainiert die ausgewählte Einstellung noch einmal mit allen geladenen Daten und speichert das Modell in `modelle/` (nicht im Git). `python -m prognose.vorhersage` lädt das Modell, die neuesten Beschwerden und die Wettervorhersage von Open-Meteo.

Beispiel aus einem echten Lauf am 25.12.2026, trainiert mit 4652 Tagen bis zum 23.12.2026:

| Datum | Temperatur Mittel | Temperatur Minimum | Vorhergesagte Beschwerden |
| --- | --- | --- | --- |
| 26.12.2026 | 2,3 °C | -0,3 °C | 1335 |
| 27.12.2026 | 5,8 °C | 3,6 °C | 1015 |
| 28.12.2026 | 5,5 °C | 3,2 °C | 1206 |
| 29.12.2026 | 3,3 °C | 1,6 °C | 1389 |
| 30.12.2026 | 1,9 °C | -0,4 °C | 1442 |
| 31.12.2026 | 0,9 °C | -0,7 °C | 1575 |
| 01.01.2027 | 1,2 °C | -0,4 °C | 1135 |

- Der gemessene MAE von 230,3 gehört zu dem Modell, das nur Daten bis 2022 kennt. Für das neu trainierte Modell gibt es noch keine Messung, weil es alle bekannten Daten schon gesehen hat.
- Die Prognose ist wahrscheinlich eher zu niedrig: An ähnlich kalten Tagen (0,5 bis 6 °C im Dezember und Januar seit Dezember 2025) lag der Median bei 1623 Beschwerden.
- Bei 311 fehlen die neuesten zwei Tage. Für die letzten beiden Prognosetage wird deshalb der Wert von vor 14 statt vor 7 Tagen benutzt. Auf 2023 hat das den Fehler nicht vergrößert (MAE 164,7 statt 166,9).

## Grenzen

**Das Projekt ist nicht für den Echtbetrieb geprüft.** Es wurde nie mit echten Kunden, echten Mails oder einem echten Betrieb getestet.

### Grenzen der Auftragsannahme

- **Alle Testnachrichten sind synthetisch.** Vorlagen, Labels und Stichwörter stammen aus demselben Projekt. Echte Mails sind vermutlich länger und unordentlicher, die Trefferquoten wären dort wahrscheinlich schlechter.
- **Der Test ist klein.** Bei 59 Nachrichten verändert eine einzige das Ergebnis um 1,7 Prozentpunkte.
- **Die Labels sind nicht von Hand geprüft.** Sie kommen aus den Vorlagen. Ein Skript für die Handprüfung von 40 Nachrichten gibt es, sie wurde aber noch nicht gemacht.
- **Wartung wird kaum erkannt.** Die Stichwörter finden nur 1 von 9 Wartungsnachrichten im Test.
- **Notfälle können übersehen werden.** 2 von 10 dringenden Nachrichten wurden nur als mittel eingestuft. Gasgeruch wird zusätzlich mit festen Regeln erkannt. Die Regeln wurden aber mit Kenntnis der Testtexte geschrieben und ersetzen keinen Notdienst.
- **Das Sprachmodell kann sich irren.** Geprüft wird, ob Name, Adresse und Telefon im Text stehen. Problem und Dringlichkeit lassen sich so nicht prüfen. Im Beispielablauf stammt die Formulierung "Heizung ganz aus" zum Beispiel aus dem Prompt und nicht aus der Nachricht.
- **Manipulierte Nachrichten wurden nicht getestet.** Eine Mail könnte Anweisungen an das Sprachmodell enthalten. Der Schaden ist begrenzt, weil die Antwort aus einer festen Vorlage kommt und ein Mensch sie freigibt.

### Grenzen der Störungsprognose

- **New York statt Deutschland.** Gebäude, Klima und Meldewege sind anders. Die Zahlen lassen sich nicht auf einen deutschen Betrieb übertragen, nur die Methode.
- **Beschwerden sind keine Reparaturaufträge.** Bei 311 melden Bewohner der Stadt fehlende Heizung oder fehlendes Warmwasser. Ein Ausfall in einem großen Haus kann viele Beschwerden auslösen.
- **Das Modell schätzt zu niedrig,** im Testjahr im Schnitt um 205 Beschwerden pro Tag. Von Juni bis September ist es nicht besser als die Baseline.
- **Der Test nutzt gemessenes Wetter.** In echt kommt der Fehler der Wettervorhersage dazu. Außerdem steht ein einziger Wetterpunkt (Central Park) für die ganze Stadt.
- **Das neu trainierte Modell für `/prognose` ist nicht gemessen.** Der MAE von 230,3 gehört zu dem Modell mit Daten bis 2022.

### Grenzen des Mini-ERP

- Es gibt keine Anmeldung. Wer die API erreicht, kann alles lesen und freigeben. Sie darf deshalb nur auf dem eigenen Rechner laufen.
- Falsch erkannte Felder und Entwürfe lassen sich noch nicht korrigieren, man kann sie nur nicht freigeben.
- Es gibt keine Verbindung zu einem Postfach und keinen Versand.
- Für echte Kundendaten fehlt der Datenschutz, zum Beispiel Zugriffsrechte und das Löschen alter Daten.

## Testnachrichten (synthetisch)

**Alle 200 Kundennachrichten in `testdaten/nachrichten.json` sind erfunden.** Ein Skript setzt sie aus Vorlagen zusammen. Namen und Adressen sind zufällig kombiniert, den Ort Musterstadt gibt es nicht. Die Telefonnummern stammen aus den Bereichen, die die [Bundesnetzagentur für Medienproduktionen freihält](https://bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/Nummerierung/DramaNumbers/artikel.html), sie gehören niemandem.

```powershell
python -m auftragsannahme.nachrichten_erzeugen
```

| Kategorie | Nachrichten | Was gehört dazu |
| --- | --- | --- |
| Störung Heizung | 45 | Heizung, Therme, Wärmepumpe, Heizkörper, Warmwasser |
| Störung Sanitär | 45 | Rohre, Abfluss, Toilette, Armaturen, Wasserschaden |
| Wartung | 30 | Regelmäßige Wartung, Prüfungen, Wartungsverträge |
| Angebot | 30 | Kunde möchte einen Preis für etwas Neues |
| Rechnung | 25 | Fragen zu Rechnung, Zahlung oder Mahnung |
| Sonstiges | 25 | Alles andere, zum Beispiel Termin verschieben, Lob, Bewerbung, Werbung |

Zu jeder Nachricht gibt es die richtigen Werte für Kategorie, Name, Adresse, Telefon, Problem und Dringlichkeit. Wie bei echten Mails fehlen manche Angaben: der Name in 27, die Adresse in 78 und die Telefonnummer in 72 Nachrichten. Ein Teil der Texte enthält Tippfehler, ist klein geschrieben oder ohne Umlaute.

Regeln für die Dringlichkeit:

- **hoch** (48 Nachrichten): Gefahr, Wasserschaden, kompletter Ausfall, oder der Kunde schreibt, dass es eilt
- **mittel** (44): etwas funktioniert nur eingeschränkt, oder es gibt eine Frist
- **niedrig** (108): kein Zeitdruck, oder der Kunde schreibt, dass es nicht eilt

Die 200 Nachrichten beruhen auf 60 Anliegen mit je drei Formulierungen. Gleiche Sätze kommen deshalb mehrfach vor. Das Feld `vorlage` speichert das Anliegen, damit Training und Test sauber getrennt sind.

Mit `python -m auftragsannahme.handpruefung` lassen sich 40 Nachrichten von Hand einordnen und mit den Labels vergleichen. Diese Handprüfung wurde noch nicht gemacht.

## Daten der Störungsprognose

Die Rohdaten liegen nicht im Git. `python -m prognose.daten_laden` schreibt `data/beschwerden.csv` (Beschwerden pro Tag) und `data/wetter.csv` (Temperatur pro Tag). `python -m prognose.daten_pruefen` sucht nach fehlenden Tagen, doppelten Tagen und leeren Werten.

Stand des Downloads: 25.12.2026, Zeitraum 11.03.2014 bis 23.12.2026 (4671 Tage).

- **Name des Beschwerdetyps:** Bis zum 10.03.2014 hieß der Typ `HEATING`, danach `HEAT/HOT WATER`. Die Daten beginnen deshalb erst am 11.03.2014. Ab August 2023 taucht vereinzelt die Schreibweise `Heat/Hot Water` auf, im Dezember 2026 gibt es nur noch diese. Das Skript zählt beide.
- **Fehlende Tage:** Bei den Beschwerden fehlen 6 Tage: 28.06.2019, 11. bis 14.04.2024 und 13.07.2024. An diesen Tagen fehlen alle Meldungen der zuständigen Behörde (HPD), von anderen Behörden gibt es dagegen Tausende (am 28.06.2019 allerdings auch weniger als sonst). Es ist also sehr wahrscheinlich ein Ausfall in den Daten und kein Tag mit null Beschwerden.
- **Sprung nach dem Ausfall:** Am 15.04.2024 stehen 2386 Beschwerden in den Daten, am Tag danach 368. Vermutlich wurden Meldungen nachgetragen.
- **Letzte Tage:** Die neuesten Tage sind bei 311 noch unvollständig. Der Download endet deshalb zwei Tage vor dem aktuellen Datum.
- **Wetter:** keine fehlenden Tage und keine leeren Werte.

## Quellen und Lizenzen

| Was | Quelle | Nutzung |
| --- | --- | --- |
| Beschwerden | NYC Open Data, 311 Service Requests: [2010 bis 2019](https://data.cityofnewyork.us/d/76ig-c548) und [ab 2020](https://data.cityofnewyork.us/d/erm2-nwe9) | Keine bestimmte Lizenz genannt. Laut [NYC Administrative Code § 23-502](https://nycadmincode.readthedocs.io/t23/c05/index.html) ohne Lizenzpflicht und ohne Nutzungsbeschränkung. |
| Wetter | [Weather data by Open-Meteo.com](https://open-meteo.com/) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), der kostenlose Zugang gilt nur für nicht kommerzielle Nutzung. |
| Sprachmodell | [qwen2.5:7b](https://ollama.com/library/qwen2.5:7b), lokal mit Ollama | Apache License 2.0 |
| Kundennachrichten | selbst erfunden, siehe [Testnachrichten](#testnachrichten-synthetisch) | keine echten Personendaten |

Änderungen an den Daten: Die Beschwerden werden pro Tag gezählt, bei den Wetterdaten sind nur die Spalten umbenannt.

## Tests

Die 35 Tests prüfen die Keyword-Klassifikation, die Prüfung der ausgelesenen Felder, die API und die Eingaben der Prognose. Sie laufen ohne Internet und ohne Ollama, beides wird durch feste Werte ersetzt. Wie gut das Sprachmodell und die Prognose sind, zeigen sie deshalb nicht. Das steht unter [Ergebnisse im Detail](#ergebnisse-im-detail).
