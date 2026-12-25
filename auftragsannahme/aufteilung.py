"""Lädt die Testnachrichten und teilt sie in Training und Test auf."""

import random

import pandas as pd

from auftragsannahme.nachrichten_erzeugen import NACHRICHTEN_PFAD

TEST_ANLIEGEN_PRO_KATEGORIE = 3


def lade_nachrichten():
    return pd.read_json(NACHRICHTEN_PFAD, dtype={"telefon": str})


def teile_auf(nachrichten):
    """Legt pro Kategorie drei ganze Anliegen in den Test, der Rest ist Training.

    Gleiche Sätze kommen mehrfach vor. Würden wir einzelne Nachrichten zufällig
    verteilen, stünde derselbe Satz im Training und im Test.
    """
    zufall = random.Random(42)
    test_anliegen = []
    for _, gruppe in nachrichten.groupby("kategorie"):
        anliegen = sorted(gruppe["vorlage"].unique())
        test_anliegen += zufall.sample(anliegen, TEST_ANLIEGEN_PRO_KATEGORIE)

    ist_test = nachrichten["vorlage"].isin(test_anliegen)
    return nachrichten[~ist_test], nachrichten[ist_test]
