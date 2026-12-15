#!/usr/bin/env python3
"""Actualise data/ depuis les Perspectives de la population mondiale (ONU, WPP 2024).

Les séries viennent des extractions CSV publiques d'Our World in Data ;
la Banque mondiale ne sert qu'aux libellés français des pays.

Sortie : countries.csv, natural_balance.csv, _meta.json.
Le script échoue si les données sont manifestement incohérentes.
"""

import io
import json
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src import config  # noqa: E402

# la Banque mondiale rejette les User-Agent non ASCII (HTTP 403)
USER_AGENT = "demografia/1.0 (data pipeline for the Demografia app - personal project)"
TIMEOUT = 90
RETRIES = 3

# territoires couverts par le WPP mais absents du référentiel Banque mondiale
EXTRA_TERRITORIES = {
    "AIA": ("Anguilla", "Amériques"),
    "BES": ("Bonaire (Pays-Bas caribéens)", "Amériques"),
    "BLM": ("Saint-Barthélemy", "Amériques"),
    "COK": ("Îles Cook", "Océanie"),
    "ESH": ("Sahara occidental", "Afrique"),
    "FLK": ("Îles Malouines", "Amériques"),
    "GGY": ("Guernesey", "Europe"),
    "GLP": ("Guadeloupe", "Amériques"),
    "GUF": ("Guyane française", "Amériques"),
    "JEY": ("Jersey", "Europe"),
    "MSR": ("Montserrat", "Amériques"),
    "MTQ": ("Martinique", "Amériques"),
    "MYT": ("Mayotte", "Afrique"),
    "NIU": ("Niue", "Océanie"),
    "REU": ("La Réunion", "Afrique"),
    "SHN": ("Sainte-Hélène", "Afrique"),
    "SPM": ("Saint-Pierre-et-Miquelon", "Amériques"),
    "TKL": ("Tokelau", "Océanie"),
    "TWN": ("Taïwan", "Asie"),
    "VAT": ("Vatican", "Europe"),
    "WLF": ("Wallis-et-Futuna", "Océanie"),
}


def fetch_csv(url: str) -> pd.DataFrame:
    last_error = None
    for attempt in range(RETRIES):
        try:
            resp = requests.get(url, timeout=TIMEOUT, headers={"User-Agent": USER_AGENT})
            resp.raise_for_status()
            return pd.read_csv(io.BytesIO(resp.content))
        except (requests.RequestException, ValueError, pd.errors.ParserError) as exc:
            last_error = exc
            time.sleep(2**attempt)
    raise RuntimeError(f"impossible de télécharger {url} : {last_error}")


def wb_country_names(lang: str) -> dict[str, dict]:
    rows, page = [], 1
    while True:
        resp = requests.get(
            f"{config.WB_BASE_URL}/{lang}/country",
            params={"format": "json", "per_page": 400, "page": page},
            timeout=TIMEOUT,
            headers={"User-Agent": USER_AGENT},
        )
        resp.raise_for_status()
        meta, data = resp.json()
        rows.extend(data)
        if page >= int(meta["pages"]):
            break
        page += 1
    return {row["id"]: row for row in rows}


def build_countries(bd: pd.DataFrame) -> pd.DataFrame:
    en = wb_country_names("en")
    fr = wb_country_names("fr")

    known = bd.loc[bd["Code"].fillna("").str.fullmatch(r"[A-Z]{3}"), "Code"].unique()
    records = []
    for iso3 in known:
        if iso3 in en and en[iso3]["region"]["id"] != "NA":
            name_fr = fr[iso3]["name"] if iso3 in fr else en[iso3]["name"]
            records.append(
                {
                    "iso3": iso3,
                    "name_fr": name_fr,
                    "name_en": en[iso3]["name"],
                    "region_fr": fr[iso3]["region"]["value"] if iso3 in fr else "",
                    "is_aggregate": False,
                }
            )
        elif iso3 in EXTRA_TERRITORIES:
            name_fr, region = EXTRA_TERRITORIES[iso3]
            records.append(
                {
                    "iso3": iso3,
                    "name_fr": name_fr,
                    "name_en": en.get(iso3, {}).get("name", name_fr),
                    "region_fr": region,
                    "is_aggregate": False,
                }
            )

    records.append(
        {
            "iso3": config.WORLD_CODE,
            "name_fr": "Monde",
            "name_en": "World",
            "region_fr": "Monde",
            "is_aggregate": True,
        }
    )

    df = pd.DataFrame.from_records(records).sort_values("iso3").reset_index(drop=True)
    print(f"référentiel : {len(df)} entités "
          f"({int((~df['is_aggregate']).sum())} pays et territoires)")
    return df


def build_series(bd: pd.DataFrame, pop: pd.DataFrame, countries: pd.DataFrame) -> pd.DataFrame:
    bd.loc[bd["Entity"] == "World", "Code"] = config.WORLD_CODE
    pop.loc[pop["Entity"] == "World", "Code"] = config.WORLD_CODE

    bd = bd.rename(
        columns={
            "Births": "births_est",
            "Deaths": "deaths_est",
            "Projected births (Projected)": "births_proj",
            "Projected deaths (Projected)": "deaths_proj",
        }
    )
    pop = pop.rename(
        columns={
            "Population": "population_est",
            "Population (Projected)": "population_proj",
        }
    )[["Code", "Year", "population_est", "population_proj"]]

    df = bd.merge(pop, left_on=["Code", "Year"], right_on=["Code", "Year"], how="left")

    df["births"] = df["births_est"].fillna(df["births_proj"])
    df["deaths"] = df["deaths_est"].fillna(df["deaths_proj"])
    df["population"] = df["population_est"].fillna(df["population_proj"])
    df["balance"] = df["births"] - df["deaths"]
    df["rate_1k"] = df["balance"] / df["population"] * 1000
    df["projected"] = df["births_est"].isna()

    df = df.rename(columns={"Code": "iso3", "Year": "year"})
    df = df.merge(countries[["iso3"]], on="iso3", how="inner")
    for col in ("births", "deaths", "balance", "population"):
        df[col] = df[col].round(0).astype("Int64")
    df["rate_1k"] = df["rate_1k"].round(2)
    df = df[
        ["iso3", "year", "births", "deaths", "balance", "population", "rate_1k", "projected"]
    ]
    df = df.sort_values(["iso3", "year"]).reset_index(drop=True)
    return df


def validate(series: pd.DataFrame, countries: pd.DataFrame) -> None:
    problems = []
    n_countries = int((~countries["is_aggregate"]).sum())
    if n_countries < 200:
        problems.append(f"{n_countries} pays couverts (attendu >= 200)")
    for iso3 in ("FRA", "WLD"):
        if iso3 not in set(series["iso3"]):
            problems.append(f"{iso3} absent des séries")
    years_per_country = series.groupby("iso3")["year"].nunique()
    if int(years_per_country.min()) < 150:
        problems.append(f"séries trop courtes (min {int(years_per_country.min())} années)")
    gap = (series["births"] - series["deaths"] - series["balance"]).abs().max()
    if gap > 1:
        problems.append(f"naissances - décès != solde (écart max {gap})")
    world_2023 = series[
        (series["iso3"] == config.WORLD_CODE) & (series["year"] == 2023)
    ].iloc[0]
    if pd.isna(world_2023["population"]):
        problems.append("population mondiale 2023 manquante")
    if not 100e6 < world_2023["births"] < 200e6:
        problems.append(f"naissances monde 2023 invraisemblables ({world_2023['births']:.0f})")
    if not 40e6 < world_2023["deaths"] < 100e6:
        problems.append(f"décès monde 2023 invraisemblables ({world_2023['deaths']:.0f})")
    if problems:
        raise SystemExit("validation échouée :\n  - " + "\n  - ".join(problems))
    print(f"validation : OK ({len(series)} lignes, {n_countries} pays et territoires)")


def main() -> None:
    bd = fetch_csv(config.OWID_BIRTHS_DEATHS_URL)
    pop = fetch_csv(config.OWID_POPULATION_URL)
    print(f"téléchargé : {len(bd)} lignes naissances/décès, {len(pop)} lignes population")

    countries = build_countries(bd)
    series = build_series(bd, pop, countries)
    validate(series, countries)

    data_dir = config.DATA_DIR
    data_dir.mkdir(parents=True, exist_ok=True)
    countries.to_csv(data_dir / config.COUNTRIES_FILE, index=False)
    series.to_csv(data_dir / config.BALANCE_FILE, index=False)
    meta = {
        "generated_at_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "source": {
            "name": "Nations unies, World Population Prospects 2024",
            "urls": [
                config.OWID_BIRTHS_DEATHS_URL,
                config.OWID_POPULATION_URL,
            ],
            "names": "libellés français : Banque mondiale",
            "scenario": "médian",
        },
        "countries_and_territories": int((~countries["is_aggregate"]).sum()),
        "estimates_last_year": int(series.loc[~series["projected"], "year"].max()),
        "projections_last_year": int(series["year"].max()),
    }
    (data_dir / config.META_FILE).write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"données écrites dans {data_dir.resolve()}")


if __name__ == "__main__":
    main()
