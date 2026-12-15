from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
TIMEOUT = 180

SCRIPTS = [
    "app.py",
    "views/home.py",
    "views/world_map.py",
    "views/country.py",
    "views/compare.py",
]


@pytest.mark.parametrize("script", SCRIPTS)
def test_page_runs_without_exception(script):
    at = AppTest.from_file(str(ROOT / script), default_timeout=TIMEOUT)
    at.run()
    assert not at.exception


def test_home_page_displays_world_kpis():
    at = AppTest.from_file(str(ROOT / "views/home.py"), default_timeout=TIMEOUT)
    at.run()
    assert not at.exception
    assert len(at.metric) == 4
    labels = [m.label or "" for m in at.metric]
    assert any("Naissances monde" in label for label in labels)
    assert any("En déficit" in label for label in labels)


def test_country_page_switches_country():
    at = AppTest.from_file(str(ROOT / "views/country.py"), default_timeout=TIMEOUT)
    at.run()
    assert not at.exception
    box = at.selectbox[0]
    target = "Allemagne" if "Allemagne" in box.options else box.options[1]
    box.set_value(target)
    at.run()
    assert not at.exception


def test_country_page_shows_projection_flip():
    at = AppTest.from_file(str(ROOT / "views/country.py"), default_timeout=TIMEOUT)
    at.run()
    box = at.selectbox[0]
    box.set_value("France")
    at.run()
    assert not at.exception
    infos = [i.value for i in at.info]
    assert any("2027" in value and "scénario médian" in value for value in infos)


def test_map_page_switches_metric():
    at = AppTest.from_file(str(ROOT / "views/world_map.py"), default_timeout=TIMEOUT)
    at.run()
    assert not at.exception
    at.selectbox[0].set_value("absolute")
    at.run()
    assert not at.exception


def test_compare_page_runs_and_switches_metric():
    at = AppTest.from_file(str(ROOT / "views/compare.py"), default_timeout=TIMEOUT)
    at.run()
    assert not at.exception
    assert len(at.multiselect) == 1
    at.multiselect[0].set_value(["FRA", "DEU", "USA", "CHN", "IND"])
    at.run()
    assert not at.exception
    at.segmented_control[0].set_value("rate_1k")
    at.run()
    assert not at.exception


def test_compare_page_handles_empty_selection():
    at = AppTest.from_file(str(ROOT / "views/compare.py"), default_timeout=TIMEOUT)
    at.run()
    at.multiselect[0].set_value([])
    at.run()
    assert not at.exception
    assert any("territoire" in i.value for i in at.info)


def test_compare_selection_survives_language_switch():
    at = AppTest.from_file(str(ROOT / "views/compare.py"), default_timeout=TIMEOUT)
    at.run()
    at.multiselect[0].set_value(["FRA", "DEU", "USA", "CHN", "IND"])
    at.run()
    at.session_state["lang"] = "en"
    at.run()
    assert not at.exception
    assert at.multiselect[0].value == ["FRA", "DEU", "USA", "CHN", "IND"]


def test_map_page_projection_year():
    at = AppTest.from_file(str(ROOT / "views/world_map.py"), default_timeout=TIMEOUT)
    at.run()
    slider = at.select_slider[0]
    slider.set_value(2050)
    at.run()
    assert not at.exception
    assert any("projection" in c.value for c in at.caption)


def test_app_sidebar_shows_version():
    version = (ROOT / "VERSION").read_text().strip()
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=TIMEOUT)
    at.run()
    assert not at.exception
    assert any(f"v{version}" in c.value for c in at.sidebar.caption)


def test_app_sidebar_shows_social_links():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=TIMEOUT)
    at.run()
    assert not at.exception
    links = {button.value: button.proto.url for button in at.sidebar.link_button}
    assert links.get("LinkedIn") == "https://www.linkedin.com/in/maximendacleu"
    assert links.get("GitHub") == "https://github.com/maxin-dac"


def test_app_switches_to_english():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=TIMEOUT)
    at.session_state["lang"] = "en"
    at.run()
    assert not at.exception
    assert any("Data:" in c.value for c in at.sidebar.caption)


def test_home_page_in_english():
    at = AppTest.from_file(str(ROOT / "views/home.py"), default_timeout=TIMEOUT)
    at.session_state["lang"] = "en"
    at.run()
    assert not at.exception
    assert at.title[0].value == "A world in demographic transition"
    labels = [m.label or "" for m in at.metric]
    assert any("World births" in label for label in labels)
    assert any("In deficit" in label for label in labels)


def test_country_page_in_english():
    at = AppTest.from_file(str(ROOT / "views/country.py"), default_timeout=TIMEOUT)
    at.session_state["lang"] = "en"
    at.run()
    assert not at.exception
    box = at.selectbox[0]
    assert "France" in box.options
    box.set_value("France")
    at.run()
    assert not at.exception
    assert any("Europe & Central Asia" in c.value for c in at.caption)


def test_map_page_in_english():
    at = AppTest.from_file(str(ROOT / "views/world_map.py"), default_timeout=TIMEOUT)
    at.session_state["lang"] = "en"
    at.run()
    assert not at.exception
    assert at.title[0].value == "World map of the natural balance"
    at.selectbox[0].set_value("absolute")
    at.run()
    assert not at.exception


def test_map_selections_survive_language_switch():
    at = AppTest.from_file(str(ROOT / "views/world_map.py"), default_timeout=TIMEOUT)
    at.run()
    at.selectbox[0].set_value("absolute")
    at.select_slider[0].set_value(2050)
    at.run()
    at.session_state["lang"] = "en"
    at.run()
    assert not at.exception
    assert at.selectbox[0].value == "absolute"
    assert at.select_slider[0].value == 2050
    assert any("UN projection" in c.value for c in at.caption)


def test_country_selection_survives_language_switch():
    at = AppTest.from_file(str(ROOT / "views/country.py"), default_timeout=TIMEOUT)
    at.run()
    at.selectbox[0].set_value("France")
    at.run()
    at.session_state["lang"] = "en"
    at.run()
    assert not at.exception
    assert at.selectbox[0].value == "FRA"
    assert any("Europe & Central Asia" in c.value for c in at.caption)
