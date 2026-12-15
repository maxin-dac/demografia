import pandas as pd

from src.data import estimates_last_year, flip_year, format_float_fr, format_int_fr, nice_cap


def history(est_pairs, proj_pairs):
    rows = []
    for year, b, d in est_pairs:
        rows.append({"year": year, "births": b, "deaths": d, "balance": b - d,
                     "projected": False})
    for year, b, d in proj_pairs:
        rows.append({"year": year, "births": b, "deaths": d, "balance": b - d,
                     "projected": True})
    return pd.DataFrame(rows)


def test_estimates_last_year():
    df = pd.DataFrame({"year": [2022, 2023, 2024, 2100],
                       "projected": [False, False, True, True]})
    assert estimates_last_year(df) == 2023


def test_flip_year_from_estimates():
    df = history(
        [(2000, 100, 90), (2001, 95, 99), (2002, 90, 95)],
        [(2030, 80, 85), (2050, 70, 90)],
    )
    assert flip_year(df) == (2001, "estimation")


def test_flip_year_from_projection():
    df = history(
        [(2020, 100, 90), (2023, 100, 95)],
        [(2024, 100, 97), (2030, 90, 97), (2031, 89, 96), (2050, 70, 95)],
    )
    assert flip_year(df) == (2030, "projection")


def test_flip_year_ignores_temporary_deficit():
    df = history(
        [(1994, 100, 150), (1995, 110, 95), (2023, 120, 100)],
        [(2050, 100, 120), (2100, 80, 120)],
    )
    assert flip_year(df) == (2050, "projection")


def test_flip_year_never_negative():
    df = history([(1950, 200, 100), (2023, 150, 120)], [(2100, 100, 100)])
    assert flip_year(df) is None


def test_flip_year_deficit_since_first_year():
    df = history(
        [(1950, 90, 100), (2000, 80, 110)],
        [(2100, 50, 130)],
    )
    assert flip_year(df) == (1950, "estimation")


def test_flip_year_empty():
    df = history([], [])
    assert flip_year(df) is None


def test_format_int_fr():
    assert format_int_fr(604509) == "604\u00a0509"
    assert format_int_fr(-2058) == "-2\u00a0058"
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
