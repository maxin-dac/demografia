import pandas as pd

from scripts.fetch_data import build_countries, build_series


def owid_bd():
    return pd.DataFrame(
        {
            "Entity": ["France", "France", "France", "France", "World", "World"],
            "Code": ["FRA", "FRA", "FRA", "FRA", "OWID_WRL", "OWID_WRL"],
            "Year": [2022, 2023, 2024, 2025, 2023, 2024],
            "Deaths": [664553.0, 616096.0, None, None, 61651610.0, None],
            "Births": [695934.0, 638891.0, None, None, 132110264.0, None],
            "Projected deaths (Projected)": [None, None, 621770.0, 626469.0, None, 63000000.0],
            "Projected births (Projected)": [None, None, 635995.0, 634528.0, None, 132000000.0],
        }
    )


def owid_pop():
    return pd.DataFrame(
        {
            "Entity": ["France", "France", "World", "World"],
            "Code": ["FRA", "FRA", "OWID_WRL", "OWID_WRL"],
            "Year": [2023, 2024, 2023, 2024],
            "Population": [68170000.0, None, 8091734933.0, None],
            "Population (Projected)": [None, 68270000.0, None, 8100000000.0],
        }
    )


def test_build_series_merges_estimates_and_projections():
    countries = pd.DataFrame(
        {"iso3": ["FRA", "WLD"], "is_aggregate": [False, True]}
    )
    series = build_series(owid_bd(), owid_pop(), countries)
    fra = series[series["iso3"] == "FRA"].sort_values("year").reset_index(drop=True)

    assert list(fra["year"]) == [2022, 2023, 2024, 2025]
    assert fra.loc[2, "births"] == 635995
    assert fra.loc[3, "deaths"] == 626469
    assert fra.loc[0, "balance"] == 695934 - 664553
    assert list(fra["projected"]) == [False, False, True, True]
    assert fra.loc[1, "population"] == 68170000
    assert fra.loc[2, "population"] == 68270000

    wld = series[series["iso3"] == "WLD"]
    assert len(wld) == 2
    assert wld.iloc[0]["balance"] == 132110264 - 61651610


def test_build_series_rate_per_thousand():
    countries = pd.DataFrame({"iso3": ["FRA"], "is_aggregate": [False]})
    series = build_series(owid_bd(), owid_pop(), countries)
    fra_2023 = series[(series["iso3"] == "FRA") & (series["year"] == 2023)].iloc[0]
    expected = (638891 - 616096) / 68170000 * 1000
    assert fra_2023["rate_1k"] == round(expected, 2)


def test_build_countries(monkeypatch):
    fake = {
        "FRA": {
            "id": "FRA",
            "name": "France",
            "region": {"id": "LCN", "value": "Europe & Asie centrale"},
        },
    }
    monkeypatch.setattr("scripts.fetch_data.wb_country_names", lambda lang: fake)

    bd = pd.DataFrame({"Code": ["FRA", "TWN"]})
    countries = build_countries(bd)

    fra = countries[countries["iso3"] == "FRA"].iloc[0]
    assert fra["name_fr"] == "France"
    assert fra["region_fr"] == "Europe & Asie centrale"
    assert not fra["is_aggregate"]

    # absent du référentiel Banque mondiale, Taïwan passe par EXTRA_TERRITORIES
    twn = countries[countries["iso3"] == "TWN"].iloc[0]
    assert twn["name_fr"] == "Taïwan"
    assert twn["region_fr"] == "Asie"
    assert not twn["is_aggregate"]

    wld = countries[countries["iso3"] == "WLD"].iloc[0]
    assert wld["is_aggregate"]
    assert wld["name_fr"] == "Monde"
