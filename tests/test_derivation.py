"""Tests unitaires de la logique métier (aucun réseau requis)."""

import pandas as pd
import pytest

from scripts.fetch_data import parse_jsonstat
from src.data import (
    add_rolling_12m,
    default_map_year,
    derive_metrics,
    first_deficit,
    format_float_fr,
    format_int_fr,
    last_crossover_to_deficit,
    nice_cap,
)

# --- derive_metrics -----------------------------------------------------------


def test_derive_metrics_basic():
    df = pd.DataFrame({"birth_rate": [10.0], "death_rate": [8.0], "population": [1000.0]})
    out = derive_metrics(df)
    assert out.loc[0, "natural_rate_1k"] == pytest.approx(2.0)
    assert out.loc[0, "births_abs"] == pytest.approx(10.0)
    assert out.loc[0, "deaths_abs"] == pytest.approx(8.0)
    assert out.loc[0, "balance_abs"] == pytest.approx(2.0)


def test_derive_metrics_missing_population_keeps_rates():
    df = pd.DataFrame({"birth_rate": [10.0], "death_rate": [8.0], "population": [None]})
    out = derive_metrics(df)
    assert out.loc[0, "natural_rate_1k"] == pytest.approx(2.0)
    assert out["births_abs"].isna().all()
    assert out["deaths_abs"].isna().all()
    assert out["balance_abs"].isna().all()


# --- add_rolling_12m -----------------------------------------------------------


def test_rolling_12m_sums():
    months = pd.period_range("2023-01", periods=24, freq="M")
    df = pd.DataFrame({"period": months, "births": 1.0, "deaths": 2.0})
    out = add_rolling_12m(df)
    # 11 premiers mois sans fenêtre complète
    assert out["births_12m"].isna().sum() == 11
    assert out.loc[11, "births_12m"] == 12
    assert out.loc[23, "deaths_12m"] == 24
    assert out.loc[11, "balance_12m"] == -12


def test_rolling_12m_fills_month_gaps():
    # un trou dans le calendrier : la série est ré-indexée en continu,
    # aucune fenêtre de 12 mois ne peut donc se constituer
    df = pd.DataFrame(
        {
            "period": pd.PeriodIndex(["2023-01", "2023-02", "2024-03"], freq="M"),
            "births": [1.0, 1.0, 1.0],
            "deaths": [1.0, 1.0, 1.0],
        }
    )
    out = add_rolling_12m(df)
    assert len(out) == 15  # 2023-01 -> 2024-03
    assert out["births_12m"].isna().all()
    assert out.loc[0, "period"] == pd.Period("2023-01", freq="M")


# --- bascules -------------------------------------------------------------------


def test_first_deficit():
    years = pd.Index([2000, 2001, 2002])
    births = pd.Series([100, 95, 90], index=years)
    deaths = pd.Series([90, 99, 95], index=years)
    assert first_deficit(births, deaths) == 2001
    # jamais de déficit quand les naissances restent au-dessus
    assert first_deficit(pd.Series([100, 100, 100], index=years),
                         pd.Series([90, 90, 90], index=years)) is None
    # cas limite : aucune donnée
    assert first_deficit(pd.Series([], dtype=float), pd.Series([], dtype=float)) is None


def test_last_crossover_to_deficit():
    years = pd.Index([2000, 2001, 2002, 2003, 2004])
    births = pd.Series([100, 95, 105, 100, 98], index=years)
    deaths = pd.Series([90, 99, 95, 102, 99], index=years)
    # soldes : +10, -4, +10, -2, -1 -> bascules en 2001 puis 2003
    assert last_crossover_to_deficit(births, deaths) == 2003


def test_crossovers_handle_missing_values():
    years = pd.Index([2000, 2001, 2002])
    births = pd.Series([100, None, 90], index=years)
    deaths = pd.Series([90, 99, 95], index=years)
    assert first_deficit(births, deaths) == 2002
    assert last_crossover_to_deficit(births, deaths) == 2002


# --- default_map_year -------------------------------------------------------------


def test_default_map_year_skips_incomplete_years():
    rows = []
    for year in (2023, 2024):
        for i in range(160):
            rows.append(
                {"iso3": f"P{i:03d}", "year": year, "is_aggregate": False,
                 "natural_rate_1k": 1.0}
            )
    for i in range(20):  # 2025 : trop peu de pays publiés
        rows.append(
            {"iso3": f"P{i:03d}", "year": 2025, "is_aggregate": False,
             "natural_rate_1k": 1.0}
        )
    assert default_map_year(pd.DataFrame(rows)) == 2024


def test_default_map_year_excludes_aggregates():
    rows = []
    for year in (2023, 2024):
        for i in range(150):
            rows.append(
                {"iso3": f"P{i:03d}", "year": year, "is_aggregate": False,
                 "natural_rate_1k": 1.0}
            )
    rows.append({"iso3": "WLD", "year": 2030, "is_aggregate": True, "natural_rate_1k": 1.0})
    assert default_map_year(pd.DataFrame(rows)) == 2024


def test_default_map_year_fallback_on_sparse_data():
    df = pd.DataFrame(
        [{"iso3": "AAA", "year": 1999, "is_aggregate": False, "natural_rate_1k": 1.0}]
    )
    assert default_map_year(df) == 1999


# --- formatage ----------------------------------------------------------------------


def test_format_int_fr():
    assert format_int_fr(604509) == "604\u202f509"
    assert format_int_fr(-2058) == "-2\u202f058"
    assert format_int_fr(663) == "663"
    assert format_int_fr(None) == "n. d."
    assert format_int_fr(float("nan")) == "n. d."


def test_format_float_fr():
    assert format_float_fr(1.05, 2) == "1,05"
    assert format_float_fr(-3.6) == "-3,6"
    assert format_float_fr(None) == "n. d."


def test_nice_cap_two_significant_digits():
    values = pd.Series([1_200_000, -3_400_000, 12_000_000])
    assert nice_cap(values, floor=100_000) == 12_000_000
    assert nice_cap(pd.Series([], dtype=float), floor=100_000) == 100_000


# --- parse_jsonstat (ETL Eurostat) ----------------------------------------------------


def test_parse_jsonstat_flat_structure():
    payload = {
        "id": ["geo", "time"],
        "size": [2, 2],
        "dimension": {
            "geo": {"category": {"index": {"FR": 0, "DE": 1}}},
            "time": {"category": {"index": {"2024": 0, "2025": 1}}},
        },
        "value": {"0": 10, "3": 40},
    }
    df = parse_jsonstat(payload)
    assert len(df) == 2
    fr = df[(df["geo"] == "FR") & (df["time"] == "2024")].iloc[0]
    de = df[(df["geo"] == "DE") & (df["time"] == "2025")].iloc[0]
    assert fr["value"] == 10
    assert de["value"] == 40
