import math

import pandas as pd
import streamlit as st

from src import config


@st.cache_data(show_spinner=False)
def load_countries() -> pd.DataFrame:
    return pd.read_csv(config.DATA_DIR / config.COUNTRIES_FILE, dtype={"iso3": str})


@st.cache_data(show_spinner=False)
def load_balance() -> pd.DataFrame:
    df = pd.read_csv(config.DATA_DIR / config.BALANCE_FILE, dtype={"iso3": str})
    df["year"] = df["year"].astype(int)
    return df


def estimates_last_year(df: pd.DataFrame) -> int:
    return int(df.loc[~df["projected"], "year"].max())


def flip_year(history: pd.DataFrame):
    """(année, "estimation" ou "projection") de la bascule durable en déficit.

    Durable = le solde reste négatif jusqu'au bout de la série. Un déficit
    ponctuel suivi d'un retour à l'excédent n'est pas une bascule.
    """
    if history.empty:
        return None
    hist = history.sort_values("year").set_index("year")
    bal = (hist["births"] - hist["deaths"]).dropna()
    if bal.empty:
        return None
    deficit = bal < 0
    flips = deficit & ~deficit.shift(fill_value=False)
    if not flips.any():
        return None
    last = flips[flips].index[-1]
    if not (bal.loc[last:] < 0).all():
        return None
    kind = "projection" if bool(hist.loc[last, "projected"]) else "estimation"
    return int(last), kind


def no_data_label(lang: str) -> str:
    return "n/a" if lang == "en" else "n. d."


def format_int(value, lang: str = "fr", default=None) -> str:
    if value is None or pd.isna(value):
        return no_data_label(lang) if default is None else default
    s = f"{int(round(float(value))):,}"
    return s if lang == "en" else s.replace(",", "\u00a0")


def format_float(value, lang: str = "fr", decimals: int = 1, default=None) -> str:
    if value is None or pd.isna(value):
        return no_data_label(lang) if default is None else default
    s = f"{float(value):.{decimals}f}"
    return s if lang == "en" else s.replace(".", ",")


def format_int_fr(value, default="n. d.") -> str:
    return format_int(value, "fr", default)


def format_float_fr(value, decimals: int = 1, default="n. d.") -> str:
    return format_float(value, "fr", decimals, default)


def nice_cap(values: pd.Series, floor: float = 100_000.0) -> float:
    finite = values.abs().dropna()
    cap = float(finite.quantile(0.98)) if not finite.empty else floor
    cap = max(cap, floor)
    magnitude = 10.0 ** int(math.log10(cap))
    return math.ceil(cap / magnitude * 10.0) / 10.0 * magnitude
