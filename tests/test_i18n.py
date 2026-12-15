import re
from pathlib import Path

import pandas as pd
import streamlit as st

from src.data import format_float, format_int
from src.i18n import (
    REGIONS_EN,
    TRANSLATIONS,
    get_lang,
    name_column,
    region_name,
    t,
)

ROOT = Path(__file__).resolve().parents[1]


def test_both_languages_define_the_same_keys():
    assert set(TRANSLATIONS) == {"fr", "en"}
    assert set(TRANSLATIONS["fr"]) == set(TRANSLATIONS["en"])


def test_placeholders_match_between_languages():
    pattern = re.compile(r"{(\w+)}")
    for key, fr_text in TRANSLATIONS["fr"].items():
        assert pattern.findall(fr_text) == pattern.findall(TRANSLATIONS["en"][key]), key


def test_every_region_of_the_referential_is_translated():
    df = pd.read_csv(ROOT / "data" / "countries.csv")

    def normalize(value):
        return str(value).replace("\u2019", "'")

    missing = {normalize(v) for v in df["region_fr"].dropna()} - set(REGIONS_EN)
    assert not missing


def test_french_by_default():
    assert get_lang() == "fr"
    assert t("nav_home") == "Accueil"
    assert name_column() == "name_fr"
    assert region_name("Europe et Asie centrale") == "Europe et Asie centrale"


def test_english_when_selected():
    st.session_state["lang"] = "en"
    try:
        assert get_lang() == "en"
        assert t("nav_home") == "Home"
        assert name_column() == "name_en"
        assert region_name("Europe et Asie centrale") == "Europe & Central Asia"
        assert region_name("Asie de l\u2019Est et Pacifique") == "East Asia & Pacific"
        assert region_name("Afrique") == "Africa"
        assert region_name("Monde") == "World"
    finally:
        st.session_state["lang"] = "fr"


def test_numbers_follow_the_language():
    assert format_int(604_509, "fr") == "604\u00a0509"
    assert format_int(604_509, "en") == "604,509"
    assert format_float(-3.6, "fr") == "-3,6"
    assert format_float(-3.6, "en") == "-3.6"
    assert format_int(None, "fr") == "n. d."
    assert format_int(None, "en") == "n/a"
