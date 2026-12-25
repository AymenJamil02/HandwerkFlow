"""Textbausteine für die erfundenen Kundennachrichten.

Jedes Anliegen besteht aus: Kurzname, Dringlichkeit, Problem (Label) und mehreren
Formulierungen. {seit} wird später durch eine Zeitangabe ersetzt.

Regeln für die Dringlichkeit:
  hoch     Gefahr, Wasserschaden, kompletter Ausfall, oder der Kunde schreibt, dass es eilt
  mittel   etwas funktioniert nur eingeschränkt, oder es gibt eine Frist
  niedrig  kein Zeitdruck, oder der Kunde schreibt, dass es nicht eilt
"""

ANLIEGEN = {
    "Störung Heizung": [
        ("heizung_ausfall", "hoch", "Heizung komplett ausgefallen", [
            "Unsere Heizung ist {seit} komplett ausgefallen, die ganze Wohnung ist kalt.",
            "Bei uns geht {seit} gar nichts mehr, alle Heizkörper sind eiskalt.",
            "Die Heizung springt {seit} nicht mehr an und wir sitzen hier im Kalten.",
        ]),
        ("kein_warmwasser", "hoch", "Kein warmes Wasser", [
            "Wir haben {seit} kein warmes Wasser mehr, weder in der Küche noch im Bad.",
            "Aus allen Hähnen kommt {seit} nur noch kaltes Wasser, duschen geht so nicht.",
            "Das Warmwasser ist {seit} weg, die Therme macht keinen Mucks.",
        ]),
        ("waermepumpe_ausfall", "hoch", "Wärmepumpe ausgefallen", [
            "Unsere Wärmepumpe läuft {seit} nicht mehr, im Haus sind es nur noch 15 Grad.",
            "Die Wärmepumpe hat sich {seit} abgeschaltet und startet nicht neu, das Haus kühlt aus.",
            "Nach dem Stromausfall startet unsere Wärmepumpe nicht mehr, alles ist kalt.",
        ]),
        ("gasgeruch", "hoch", "Gasgeruch an der Therme", [
            "Im Keller riecht es {seit} nach Gas, direkt neben der Therme.",
            "Ich habe {seit} Gasgeruch im Heizungsraum und traue mich nicht, die Therme anzumachen.",
            "Neben unserer Gastherme riecht es komisch, ich glaube das ist Gas.",
        ]),
        ("heizkoerper_kalt", "mittel", "Einzelner Heizkörper wird nicht warm", [
            "Der Heizkörper im Schlafzimmer wird {seit} nicht mehr warm, die anderen laufen normal.",
            "Im Kinderzimmer bleibt ein Heizkörper kalt, obwohl er voll aufgedreht ist.",
            "Ein Heizkörper wird bei uns nur noch oben lauwarm, unten bleibt er kalt.",
        ]),
        ("fehlermeldung", "mittel", "Therme zeigt Fehlermeldung", [
            "Unsere Therme zeigt {seit} einen Fehlercode an, sie heizt aber noch.",
            "Am Display der Heizung steht {seit} eine Störung. Warm wird es noch, aber die Meldung geht nicht weg.",
            "Die Gastherme blinkt {seit} rot, nach einem Neustart läuft sie wieder für ein paar Stunden.",
        ]),
        ("druckverlust", "mittel", "Heizung verliert Druck", [
            "Der Druck an der Heizung fällt ständig ab, ich muss alle paar Tage Wasser nachfüllen.",
            "Das Manometer an der Heizung steht {seit} im roten Bereich, obwohl ich schon Wasser nachgefüllt habe.",
            "Unsere Anlage verliert {seit} Druck, die Heizkörper werden nur noch halb warm.",
        ]),
        ("heizkoerper_tropft", "mittel", "Heizkörper tropft", [
            "Am Ventil vom Heizkörper im Wohnzimmer tropft es {seit}, ich habe einen Eimer daruntergestellt.",
            "Ein Heizkörper im Flur ist undicht, {seit} tropft es langsam in eine Schale.",
            "Unter dem Heizkörper im Bad ist {seit} immer eine kleine Pfütze.",
        ]),
        ("geraeusche", "mittel", "Laute Geräusche in der Heizung", [
            "Die Heizung macht {seit} laute Klopfgeräusche, nachts kann man kaum schlafen.",
            "Unsere Heizkörper gluckern und rauschen {seit} sehr laut.",
            "Der Heizkessel im Keller brummt {seit} so laut, dass man es im ersten Stock hört.",
        ]),
        ("thermostat", "mittel", "Heizung lässt sich nicht regeln", [
            "Das Thermostat im Wohnzimmer reagiert nicht mehr, der Heizkörper läuft immer auf voller Stufe.",
            "Wir können die Heizung {seit} nicht mehr herunterdrehen, es ist viel zu heiß in der Wohnung.",
            "Der Drehregler am Heizkörper ist abgebrochen, jetzt lässt er sich nicht mehr einstellen.",
        ]),
        ("fussbodenheizung", "mittel", "Fußbodenheizung teilweise kalt", [
            "Die Fußbodenheizung im Bad bleibt {seit} kalt, in den anderen Räumen geht sie.",
            "In einem Zimmer wird der Boden {seit} nicht mehr warm, wir haben Fußbodenheizung im ganzen Haus.",
            "Unsere Fußbodenheizung heizt {seit} nur noch das halbe Wohnzimmer.",
        ]),
    ],
    "Störung Sanitär": [
        ("rohrbruch", "hoch", "Rohrbruch", [
            "Bei uns ist ein Rohr geplatzt, das Wasser läuft durch die Küche!",
            "Wir haben einen Rohrbruch im Keller, das Wasser steht schon ein paar Zentimeter hoch.",
            "Aus der Wand im Bad spritzt Wasser, da muss eine Leitung kaputt sein.",
        ]),
        ("toilette_verstopft", "hoch", "Einzige Toilette verstopft", [
            "Unsere einzige Toilette ist {seit} verstopft, es geht gar nichts mehr.",
            "Das WC läuft beim Spülen fast über und wir haben nur dieses eine.",
            "Die Toilette ist komplett dicht, auch mit dem Pömpel geht nichts. Eine zweite haben wir nicht.",
        ]),
        ("rueckstau", "hoch", "Abwasser drückt im Keller hoch", [
            "Im Keller kommt {seit} Abwasser aus dem Bodenablauf hoch, es stinkt furchtbar.",
            "Bei uns drückt das Abwasser im Keller aus dem Gully, alles ist nass.",
            "Das Schmutzwasser läuft nicht mehr ab und steht jetzt im Waschkeller.",
        ]),
        ("nasse_wand", "hoch", "Wasserfleck an der Wand", [
            "An der Wand neben der Dusche ist {seit} ein nasser Fleck, der immer größer wird.",
            "Von der Decke im Flur tropft Wasser, darüber liegt das Badezimmer.",
            "Hinter der Küchenzeile ist die Wand {seit} richtig nass, da muss irgendwo Wasser austreten.",
        ]),
        ("abfluss_verstopft", "mittel", "Abfluss verstopft", [
            "Der Abfluss in der Küche ist {seit} verstopft, das Wasser läuft nur ganz langsam ab.",
            "Beim Duschen steht das Wasser {seit} knöcheltief, der Abfluss ist wohl zu.",
            "Unser Waschbecken läuft kaum noch ab, Rohrreiniger hat nichts gebracht.",
        ]),
        ("wasserhahn_tropft", "mittel", "Wasserhahn tropft", [
            "Der Wasserhahn im Bad tropft {seit}, auch wenn man ihn ganz fest zudreht.",
            "In der Küche tropft {seit} die Armatur.",
            "Unser Hahn am Waschbecken lässt sich nicht mehr richtig schließen und tropft die ganze Nacht.",
        ]),
        ("spuelung_laeuft", "mittel", "Toilettenspülung läuft ständig nach", [
            "Die Spülung am WC hört {seit} nicht mehr auf zu laufen.",
            "Unser Spülkasten läuft ständig nach, man hört es die ganze Zeit rauschen.",
            "Nach dem Spülen läuft bei der Gästetoilette {seit} minutenlang Wasser nach.",
        ]),
        ("wasserdruck", "mittel", "Zu wenig Wasserdruck", [
            "Aus der Dusche kommt {seit} nur noch ein dünner Strahl.",
            "Wir haben {seit} im ganzen Haus kaum noch Wasserdruck.",
            "Der Wasserdruck in der Küche ist {seit} so schwach, dass ein Topf ewig braucht.",
        ]),
        ("siphon_undicht", "mittel", "Undichte Stelle unter dem Waschbecken", [
            "Unter dem Waschbecken tropft es {seit} aus dem Siphon, ich habe eine Schüssel daruntergestellt.",
            "Der Anschluss unter der Spüle ist nicht mehr dicht, es sammelt sich immer etwas Wasser in der Schale.",
            "Im Unterschrank vom Waschtisch ist es {seit} feucht, der Siphon tropft.",
        ]),
        ("geruch_abfluss", "mittel", "Geruch aus dem Abfluss", [
            "Aus dem Abfluss in der Dusche stinkt es {seit}.",
            "Im Gäste-WC riecht es {seit} nach Kanal, auch nach dem Putzen.",
            "Unser Küchenabfluss riecht {seit} sehr unangenehm, laufen tut er aber normal.",
        ]),
        ("absperrhahn", "mittel", "Absperrventil defekt", [
            "Der Absperrhahn für die Waschmaschine lässt sich nicht mehr zudrehen.",
            "Das Eckventil unter der Spüle sitzt fest, ich bekomme es nicht bewegt.",
            "Der Haupthahn im Keller klemmt, im Notfall könnten wir das Wasser nicht abstellen.",
        ]),
    ],
    "Wartung": [
        ("jahreswartung", "niedrig", "Jährliche Heizungswartung", [
            "Ich möchte gerne einen Termin für die jährliche Wartung unserer Heizung machen.",
            "Bei unserer Gasheizung steht wieder die Jahreswartung an.",
            "Es ist mal wieder so weit, die Heizung müsste gewartet werden.",
        ]),
        ("wartung_waermepumpe", "niedrig", "Wartung der Wärmepumpe", [
            "Unsere Wärmepumpe ist jetzt zwei Jahre alt und soll gewartet werden.",
            "Machen Sie auch die Wartung von Wärmepumpen? Unsere wäre in diesem Jahr dran.",
            "Für unsere Luftwärmepumpe bräuchten wir einen Wartungstermin.",
        ]),
        ("therme_reinigen", "niedrig", "Therme reinigen", [
            "Unsere Gastherme müsste mal wieder gereinigt und durchgesehen werden.",
            "Der Schornsteinfeger meinte, wir sollten die Therme bei Gelegenheit reinigen lassen.",
            "Könnten Sie bei uns die Therme sauber machen und einstellen? Sie läuft ohne Probleme.",
        ]),
        ("wartungsvertrag", "niedrig", "Wartungsvertrag abschließen", [
            "Wir würden gerne einen Wartungsvertrag für unsere Heizung abschließen.",
            "Gibt es bei Ihnen Wartungsverträge? Ich möchte nicht jedes Jahr selbst daran denken müssen.",
            "Ich habe das Haus meiner Eltern übernommen und möchte den Wartungsvertrag auf mich umschreiben.",
        ]),
        ("wasserfilter", "niedrig", "Wasserfilter wechseln", [
            "Der Wasserfilter am Hausanschluss müsste gewechselt werden, das letzte Mal ist lange her.",
            "Könnten Sie beim nächsten Besuch auch den Filter in der Wasserleitung tauschen?",
            "Wir brauchen jemanden, der den Hauswasserfilter reinigt und prüft.",
        ]),
        ("wintercheck", "niedrig", "Heizungscheck vor dem Winter", [
            "Bevor es kalt wird, soll sich bitte jemand die Heizung einmal ansehen. Sie läuft aber normal.",
            "Bieten Sie einen Heizungscheck vor dem Winter an? Dann würde ich gerne einen Termin machen.",
            "Ich möchte die Heizungsanlage vor der kalten Jahreszeit durchchecken und entlüften lassen.",
        ]),
        ("legionellen", "mittel", "Legionellenprüfung mit Frist", [
            "Für unser Mietshaus muss bis Ende des Monats die Legionellenprüfung gemacht werden.",
            "Die Hausverwaltung braucht bis Monatsende den Nachweis über die Legionellenprüfung.",
            "Bei uns ist die Prüfung vom Trinkwasser fällig, die Frist läuft in zwei Wochen ab.",
        ]),
        ("wartung_vermieter", "niedrig", "Wartung für mehrere Wohnungen", [
            "Ich vermiete sechs Wohnungen mit Gasthermen und möchte alle zusammen warten lassen.",
            "Wir sind eine kleine Hausverwaltung und suchen jemanden, der die Heizungen in drei Häusern regelmäßig wartet.",
            "In unserem Mehrfamilienhaus sollen alle Etagenheizungen an einem Tag gewartet werden.",
        ]),
        ("hebeanlage", "niedrig", "Wartung der Hebeanlage", [
            "Die Hebeanlage im Keller sollte mal wieder gewartet werden, sie funktioniert aber.",
            "Wir haben eine Pumpe für das Abwasser im Keller, die laut Anleitung einmal im Jahr geprüft werden soll.",
            "Können Sie unsere Hebeanlage warten? Die letzte Prüfung war vor zwei Jahren.",
        ]),
        ("gasleitung_pruefen", "niedrig", "Gasleitung prüfen", [
            "Unsere Gasleitung ist über zwölf Jahre nicht geprüft worden, das würde ich gerne nachholen lassen.",
            "Ich möchte die Gasleitungen im Haus vorsorglich auf Dichtheit prüfen lassen.",
            "Machen Sie auch die regelmäßige Prüfung von Gasleitungen? Bei uns wäre sie fällig.",
        ]),
    ],
    "Angebot": [
        ("neue_heizung", "niedrig", "Angebot für neue Heizung", [
            "Unsere Ölheizung ist 28 Jahre alt und wir denken über eine neue Heizung nach. Was würde das ungefähr kosten?",
            "Wir möchten im nächsten Jahr die Heizung austauschen und hätten gerne ein Angebot.",
            "Können Sie uns einen Kostenvoranschlag für einen neuen Heizkessel machen?",
        ]),
        ("waermepumpe_einbau", "niedrig", "Angebot für Wärmepumpe", [
            "Wir überlegen, auf eine Wärmepumpe umzusteigen. Machen Sie dafür Angebote?",
            "Was kostet bei Ihnen der Einbau einer Wärmepumpe in ein Einfamilienhaus mit 140 Quadratmetern?",
            "Ich hätte gerne eine Beratung und einen Preis für eine Luftwärmepumpe, am besten mit Infos zur Förderung.",
        ]),
        ("badsanierung", "niedrig", "Angebot für Badsanierung", [
            "Wir wollen unser Bad komplett sanieren, ungefähr 8 Quadratmeter. Können Sie dafür ein Angebot erstellen?",
            "Unser Badezimmer ist von 1985 und soll neu gemacht werden. Mit welchen Kosten müssen wir rechnen?",
            "Für die Renovierung von unserem Bad suchen wir noch einen Betrieb und vergleichen gerade Preise.",
        ]),
        ("barrierefreie_dusche", "niedrig", "Angebot für barrierefreie Dusche", [
            "Meine Mutter kommt nicht mehr gut in die Badewanne, wir hätten gerne einen Preis für eine ebenerdige Dusche.",
            "Bauen Sie auch Wannen zu Duschen um? Ich bräuchte ein Angebot, auch für die Pflegekasse.",
            "Wir möchten die Badewanne durch eine barrierefreie Dusche ersetzen lassen. Was kostet so etwas?",
        ]),
        ("heizkoerper_tausch", "niedrig", "Angebot für neue Heizkörper", [
            "Wir möchten fünf alte Heizkörper gegen neue tauschen und bitten um ein Angebot.",
            "Was würde es kosten, im Wohnzimmer zwei größere Heizkörper einzubauen?",
            "Im Bad soll statt dem alten Heizkörper ein Handtuchheizkörper hin. Können Sie mir einen Preis nennen?",
        ]),
        ("gaeste_wc", "niedrig", "Angebot für Gäste-WC", [
            "Wir planen im Erdgeschoss ein Gäste-WC und brauchen dafür ein Angebot.",
            "Unter der Treppe soll eine kleine Toilette eingebaut werden, geht das überhaupt und was kostet es?",
            "Für den Einbau von einem Gäste-WC mit Waschbecken hätte ich gerne einen Kostenvoranschlag.",
        ]),
        ("fussbodenheizung_neu", "niedrig", "Angebot für Fußbodenheizung", [
            "Beim Umbau wollen wir eine Fußbodenheizung im Erdgeschoss haben. Was kostet das pro Quadratmeter?",
            "Kann man in einem Altbau nachträglich Fußbodenheizung einbauen? Wenn ja, hätten wir gerne ein Angebot.",
            "Wir bitten um ein Angebot für eine Fußbodenheizung auf 60 Quadratmetern.",
        ]),
        ("enthaertung", "niedrig", "Angebot für Enthärtungsanlage", [
            "Unser Wasser ist sehr kalkhaltig. Was kostet eine Enthärtungsanlage mit Einbau?",
            "Wir interessieren uns für eine Anlage gegen Kalk im Wasser und hätten gerne einen Preis.",
            "Können Sie uns ein Angebot für eine Wasserenthärtung im Zweifamilienhaus schicken?",
        ]),
        ("solarthermie", "niedrig", "Angebot für Solarthermie", [
            "Wir möchten unser Warmwasser in Zukunft mit Solar machen. Können Sie uns dafür ein Angebot schicken?",
            "Lohnt sich Solarthermie auf einem Garagendach? Ich hätte gerne eine Einschätzung mit Preis.",
            "Ich suche einen Betrieb, der Solarkollektoren für die Heizung einbaut, und bitte um einen Kostenvoranschlag.",
        ]),
        ("rohre_erneuern", "niedrig", "Angebot für neue Wasserleitungen", [
            "In unserem Altbau sollen die alten Wasserleitungen erneuert werden, dafür brauchen wir ein Angebot.",
            "Wir haben noch Bleirohre im Haus und möchten sie austauschen lassen. Was kostet das ungefähr?",
            "Bevor wir die Küche neu machen, sollen die Rohre ausgetauscht werden. Machen Sie dafür einen Festpreis?",
        ]),
    ],
    "Rechnung": [
        ("rechnung_fehlt", "niedrig", "Rechnung nicht erhalten", [
            "Sie waren vor drei Wochen bei uns, aber ich habe noch keine Rechnung bekommen.",
            "Für die Reparatur an der Heizung fehlt mir noch die Rechnung.",
            "Können Sie mir die Rechnung für den letzten Einsatz bitte per Mail schicken? Es kam nichts an.",
        ]),
        ("betrag_zu_hoch", "niedrig", "Rechnungsbetrag zu hoch", [
            "Die Rechnung ist höher als im Angebot vereinbart, können Sie das bitte prüfen?",
            "Auf der Rechnung stehen vier Arbeitsstunden, der Monteur war aber nur knapp zwei Stunden da.",
            "Ich finde den Betrag für den Tausch vom Wasserhahn sehr hoch und hätte gerne eine Erklärung.",
        ]),
        ("doppelt_bezahlt", "niedrig", "Rechnung doppelt bezahlt", [
            "Ich habe die Rechnung aus Versehen zweimal überwiesen und bitte um Rückzahlung.",
            "Mir ist aufgefallen, dass Ihr Betrag doppelt von meinem Konto abgegangen ist.",
            "Meine Frau und ich haben beide die Rechnung bezahlt. Wie bekommen wir das Geld zurück?",
        ]),
        ("ratenzahlung", "niedrig", "Ratenzahlung gewünscht", [
            "Ist es möglich, die Rechnung für die neue Heizung in Raten zu bezahlen?",
            "Der Betrag ist für mich gerade viel auf einmal, kann ich ihn in drei Teilen zahlen?",
            "Wir würden die Badrechnung gerne in Raten abzahlen, wenn das bei Ihnen geht.",
        ]),
        ("mahnung", "mittel", "Mahnung trotz Zahlung", [
            "Ich habe heute eine Mahnung bekommen, die Rechnung ist aber schon lange bezahlt.",
            "Sie haben mir eine Mahnung mit Frist bis nächste Woche geschickt, ich habe aber nie eine Rechnung gesehen.",
            "Wieso bekomme ich eine Mahnung? Laut Kontoauszug habe ich vor zehn Tagen überwiesen.",
        ]),
        ("falsche_anschrift", "niedrig", "Falsche Anschrift auf der Rechnung", [
            "Auf der Rechnung steht noch mein alter Name, bitte stellen Sie sie neu aus.",
            "Die Rechnung muss auf die Eigentümergemeinschaft laufen und nicht auf mich privat.",
            "Bei der Rechnungsanschrift ist ein Fehler drin, ich brauche sie korrigiert für die Buchhaltung.",
        ]),
        ("lohnanteil", "niedrig", "Arbeitskosten getrennt ausweisen", [
            "Für die Steuererklärung brauche ich die Rechnung mit getrennt ausgewiesenen Arbeitskosten.",
            "Können Sie den Lohnanteil auf der Rechnung extra aufführen? Das Finanzamt will das so.",
            "Mein Steuerberater sagt, auf Ihrer Rechnung fehlt der Anteil für Arbeit und Material.",
        ]),
        ("position_unklar", "niedrig", "Unklare Position auf der Rechnung", [
            "Was ist mit der Position Kleinmaterial auf der Rechnung gemeint?",
            "Auf der Rechnung ist zweimal Anfahrt berechnet, war das wirklich so?",
            "Ich verstehe einen Punkt auf der Rechnung zur Heizungswartung nicht.",
        ]),
        ("mehr_zeit", "mittel", "Zahlungsfrist verlängern", [
            "Die Rechnung ist am Freitag fällig, das schaffe ich leider nicht. Kann ich zwei Wochen später zahlen?",
            "Können Sie die Zahlungsfrist etwas verlängern? Sie endet schon in drei Tagen.",
            "Mein Gehalt kommt erst am Monatsende, die Rechnung soll aber bis übermorgen bezahlt sein.",
        ]),
    ],
    "Sonstiges": [
        ("ausbildung", "niedrig", "Frage nach Ausbildung oder Praktikum", [
            "Mein Sohn macht nächstes Jahr seinen Schulabschluss und interessiert sich für eine Ausbildung bei Ihnen.",
            "Bieten Sie Praktikumsplätze für Schüler an? Ich würde gerne zwei Wochen reinschauen.",
            "Ich bin gelernter Anlagenmechaniker und wollte fragen, ob Sie gerade Leute einstellen.",
        ]),
        ("oeffnungszeiten", "niedrig", "Frage nach Öffnungszeiten", [
            "Haben Sie zwischen Weihnachten und Neujahr geöffnet?",
            "Wann kann ich bei Ihnen im Büro vorbeikommen? Auf der Webseite habe ich keine Zeiten gefunden.",
            "Sind Sie samstags auch erreichbar oder nur unter der Woche?",
        ]),
        ("lob", "niedrig", "Lob für den Einsatz", [
            "Ich wollte mich nur für die schnelle Hilfe letzte Woche bedanken, die Heizung läuft wieder super.",
            "Ihr Mitarbeiter war sehr freundlich und hat alles sauber hinterlassen. Vielen Dank dafür!",
            "Kompliment an Ihr Team, das neue Bad ist wirklich schön geworden.",
        ]),
        ("termin_verschieben", "mittel", "Termin verschieben", [
            "Ich muss den Termin am Donnerstag leider absagen, geht es auch in der Woche danach?",
            "Morgen sollte jemand zur Wartung kommen, ich bin aber krank. Können wir das verschieben?",
            "Können wir den Termin übermorgen auf den Nachmittag legen? Vorher ist niemand zu Hause.",
        ]),
        ("werbung", "niedrig", "Werbung", [
            "Wir haben ein tolles Angebot für Ihre Firma: neue Fahrzeugbeschriftung zum halben Preis.",
            "Möchten Sie bei Google ganz oben stehen? Wir machen Ihre Webseite fit und beraten Sie gerne.",
            "Als Großhändler für Arbeitskleidung möchten wir Ihnen unseren neuen Katalog vorstellen.",
        ]),
        ("beschwerde", "niedrig", "Beschwerde über den Service", [
            "Ihr Monteur kam zwei Stunden zu spät und hat nicht einmal angerufen. Das finde ich nicht in Ordnung.",
            "Ich habe schon dreimal auf Ihren Anrufbeantworter gesprochen und keiner meldet sich zurück.",
            "Nach Ihrem Besuch war der ganze Flur dreckig, das hätte ich so nicht erwartet.",
        ]),
        ("vergessen", "niedrig", "Gegenstand liegen geblieben", [
            "Ihr Mitarbeiter hat gestern eine Tasche mit Werkzeug bei uns vergessen.",
            "Bei uns liegt noch eine Taschenlampe von Ihrem Monteur, wollen Sie die abholen?",
            "Ich glaube, Ihr Kollege hat aus Versehen unseren Kellerschlüssel mitgenommen.",
        ]),
        ("neue_kontaktdaten", "niedrig", "Neue Kontaktdaten", [
            "Wir sind umgezogen, bitte ändern Sie unsere Adresse in Ihren Unterlagen.",
            "Ich habe eine neue Telefonnummer, können Sie die bitte bei sich eintragen?",
            "Bitte löschen Sie meine alten Kontaktdaten und nehmen Sie die neuen auf.",
        ]),
        ("einzugsgebiet", "niedrig", "Frage nach dem Einzugsgebiet", [
            "Kommen Sie auch in die Nachbarorte oder arbeiten Sie nur in der Stadt?",
            "Ich ziehe bald aufs Land, ungefähr 25 Kilometer entfernt. Würden Sie da noch hinkommen?",
            "Bis wie weit fahren Sie eigentlich raus?",
        ]),
    ],
}

# Angaben für {seit}
SEIT = [
    "seit gestern", "seit gestern Abend", "seit heute früh", "seit heute Nacht",
    "seit zwei Tagen", "seit dem Wochenende", "seit Montag", "seit ein paar Tagen",
]

# Zusätze, die die Dringlichkeit verändern
EILT = [
    "Das ist wirklich dringend!",
    "Bitte melden Sie sich so schnell wie möglich, es eilt sehr.",
    "Wir haben ein kleines Baby zu Hause, bitte kommen Sie noch heute.",
    "Können Sie heute noch jemanden schicken? Es ist dringend.",
    "Meine Mutter ist 84 und wohnt hier, wir brauchen sofort Hilfe.",
]
EILT_NICHT = [
    "Es eilt aber nicht.",
    "Das hat keine Eile, nächsten Monat reicht völlig.",
    "Kein Stress, irgendwann in den nächsten Wochen passt.",
    "Ist nicht dringend, ich wollte es nur schon mal melden.",
]

# Zusätze ohne Einfluss auf die Dringlichkeit
NEUTRAL = [
    "Über eine kurze Rückmeldung würde ich mich freuen.",
    "Können Sie sich bitte bei mir melden?",
    "Wie geht es jetzt weiter?",
    "Am besten erreichen Sie mich nachmittags.",
    "Vielen Dank schon mal.",
    "Ich bin schon länger Kunde bei Ihnen.",
]

ANREDEN = {
    "förmlich": ["Sehr geehrte Damen und Herren,", "Guten Tag,", "Sehr geehrtes Team,"],
    "locker": ["Hallo,", "Hi,", "Moin,", "Hallo zusammen,"],
    "knapp": [""],
}
GRUESSE = {
    "förmlich": ["Mit freundlichen Grüßen", "Freundliche Grüße"],
    "locker": ["Viele Grüße", "LG", "Danke und Gruß", "Schönen Tag noch"],
    "knapp": ["", "Gruß", "MfG"],
}

NAME_IM_TEXT = ["Mein Name ist {}.", "Ich heiße {}.", "Hier schreibt {}."]
ADRESSE_IM_TEXT = ["Adresse: {}", "Unsere Adresse ist {}.", "Anschrift: {}", "Unsere Anschrift: {}"]
TELEFON_IM_TEXT = ["Tel. {}", "Meine Nummer ist {}.", "Sie erreichen mich unter {}.", "Rückruf bitte an {}."]

VORNAMEN = [
    "Sabine", "Thomas", "Aylin", "Markus", "Petra", "Jonas", "Fatima", "Stefan", "Katharina",
    "Mehmet", "Ute", "Lukas", "Olga", "Dieter", "Nina", "Karim", "Renate", "Tobias", "Ewa", "Jürgen",
]
NACHNAMEN = [
    "Krüger", "Yilmaz", "Schönfeld", "Brandt", "Nowak", "Hartmann", "El Amrani", "Böhm", "Lindner",
    "Peters", "Weiß", "Demir", "Schulte-Berg", "Kowalski", "Vogt", "Jäger", "Franke", "Ivanova", "Roth", "Maier",
]
STRASSEN = [
    "Lindenweg", "Ahornstraße", "Am Mühlbach", "Gartenstraße", "Kastanienallee", "Birkenweg",
    "Schulstraße", "Am Alten Markt", "Rosenweg", "Bergstraße", "Feldstr.", "Wiesenstr.",
]
ORT = "12345 Musterstadt"

# Diese Nummern hält die Bundesnetzagentur für Medien frei, sie gehören niemandem.
# Der fehlende Rest wird zufällig ergänzt: (Vorwahl, Anfang der Nummer, fehlende Stellen)
TELEFONNUMMERN = [
    ("0171", "39200", 2),
    ("0176", "040690", 2),
    ("0221", "4710", 3),
    ("030", "23125", 3),
]
