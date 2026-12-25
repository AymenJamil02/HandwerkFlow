"""Vergleicht die Keyword-Baseline mit TF-IDF und Logistic Regression.

Start aus dem Projektordner: python -m auftragsannahme.klassifikation
"""

from pathlib import Path

import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import ConfusionMatrixDisplay, accuracy_score, f1_score
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict, train_test_split
from sklearn.pipeline import make_pipeline

from auftragsannahme.aufteilung import lade_nachrichten, teile_auf
from auftragsannahme.keyword_baseline import keyword_kategorie, vereinfache
from auftragsannahme.nachrichten_erzeugen import ANZAHL


def baue_modell(textart, alpha):
    """TF-IDF macht aus Text Zahlen, Logistic Regression lernt daraus die Kategorie.

    alpha bremst das Modell: je größer, desto vorsichtiger lernt es.
    """
    einstellungen = {
        "Wörter": {"ngram_range": (1, 1)},
        "Wörter und Wortpaare": {"ngram_range": (1, 2)},
        "Buchstabengruppen": {"analyzer": "char_wb", "ngram_range": (3, 5)},
    }
    return make_pipeline(
        TfidfVectorizer(preprocessor=vereinfache, **einstellungen[textart]),
        LogisticRegression(alpha=alpha, class_weight="balanced", max_iter=1000),
    )


def bewerte(echt, vorhergesagt):
    """Gibt Accuracy und Macro-F1 zurück."""
    return accuracy_score(echt, vorhergesagt), f1_score(echt, vorhergesagt, average="macro")


def waehle_modell(training):
    """Vergleicht die Varianten per Kreuzvalidierung, nur mit Trainingsdaten."""
    # Auch hier bleiben gleiche Anliegen immer zusammen in einem Teil.
    aufteilung = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    bestes_f1 = 0
    for textart in ["Wörter", "Wörter und Wortpaare", "Buchstabengruppen"]:
        for alpha in [1, 0.1]:
            vorhergesagt = cross_val_predict(
                baue_modell(textart, alpha), training["text"], training["kategorie"],
                groups=training["vorlage"], cv=aufteilung,
            )
            accuracy, f1 = bewerte(training["kategorie"], vorhergesagt)
            print(f"  {textart:<21} alpha={alpha:<3}  Accuracy: {accuracy:.3f}  Macro-F1: {f1:.3f}")
            if f1 > bestes_f1:
                bestes_f1, beste_wahl = f1, (textart, alpha)
    return beste_wahl


def vergleiche(training, test, textart, alpha):
    """Misst Baseline und Modell auf denselben Testnachrichten."""
    modell = baue_modell(textart, alpha).fit(training["text"], training["kategorie"])
    vorhersagen = {
        "Keyword-Baseline": test["text"].map(keyword_kategorie),
        "TF-IDF + Logistic Regression": modell.predict(test["text"]),
    }
    for name, vorhergesagt in vorhersagen.items():
        accuracy, f1 = bewerte(test["kategorie"], vorhergesagt)
        print(f"  {name:<29} Accuracy: {accuracy:.3f}  Macro-F1: {f1:.3f}")
    return vorhersagen


def zeichne_konfusionsmatrix(echt, vorhersagen, pfad):
    """Zeichnet für jede Methode eine Matrix: Zeile = richtig, Spalte = vorhergesagt."""
    bild, achsen = plt.subplots(1, len(vorhersagen), figsize=(12, 5.5), layout="constrained")
    for achse, (name, vorhergesagt) in zip(achsen, vorhersagen.items()):
        ConfusionMatrixDisplay.from_predictions(
            echt, vorhergesagt, labels=list(ANZAHL), cmap="Blues", colorbar=False,
            xticks_rotation=45, ax=achse,
        )
        achse.set_title(name)
        achse.set_xlabel("Vorhergesagt")
        achse.set_ylabel("Richtig")
    Path(pfad).parent.mkdir(exist_ok=True)
    bild.savefig(pfad, dpi=150)
    plt.close(bild)


if __name__ == "__main__":
    nachrichten = lade_nachrichten()
    training, test = teile_auf(nachrichten)
    print(f"Training: {len(training)} Nachrichten, Test: {len(test)} Nachrichten")

    print("\nKreuzvalidierung auf dem Training:")
    textart, alpha = waehle_modell(training)
    print(f"Gewählt: {textart}, alpha={alpha}")

    print("\nTest mit unbekannten Anliegen:")
    vorhersagen = vergleiche(training, test, textart, alpha)
    zeichne_konfusionsmatrix(test["kategorie"], vorhersagen, "bilder/konfusionsmatrix.png")

    # Nur zum Vergleich: So gut sähe es bei einer zufälligen Aufteilung aus.
    zufall_training, zufall_test = train_test_split(
        nachrichten, test_size=len(test), stratify=nachrichten["kategorie"], random_state=42
    )
    print("\nZufällige Aufteilung (zu optimistisch):")
    vergleiche(zufall_training, zufall_test, textart, alpha)
