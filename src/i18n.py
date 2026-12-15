"""Interface bilingue : français par défaut, anglais via le sélecteur latéral."""

import pandas as pd
import streamlit as st

from src.data import format_float, format_int

LANGUAGES = {"Français": "fr", "English": "en"}

REGIONS_EN = {
    "Monde": "World",
    "Afrique": "Africa",
    "Amériques": "Americas",
    "Amérique du Nord": "North America",
    "Amérique latine et Caraïbes": "Latin America & Caribbean",
    "Asie": "Asia",
    "Asie de l'Est et Pacifique": "East Asia & Pacific",
    "Asie du Sud": "South Asia",
    "Europe": "Europe",
    "Europe et Asie centrale": "Europe & Central Asia",
    "Moyen-Orient, Afrique du Nord, Afghanistan et Pakistan": (
        "Middle East, North Africa, Afghanistan & Pakistan"
    ),
    "Afrique subsaharienne": "Sub-Saharan Africa",
    "Océanie": "Oceania",
}

TRANSLATIONS = {
    "fr": {
        "page_title": "Demografia — naissances, décès et solde naturel",
        "baseline": "Naissances, décès et solde naturel dans le monde",
        "nav_home": "Accueil",
        "nav_map": "Carte mondiale",
        "nav_country": "Par pays",
        "nav_home_help": (
            "Vue d'ensemble : indicateurs mondiaux, série 1950-2100 et extrêmes "
            "de l'année."
        ),
        "nav_map_help": (
            "Carte choroplèthe interactive : taux ou solde par territoire, année "
            "par année."
        ),
        "nav_country_help": (
            "Historique d'un territoire, année de bascule et export CSV."
        ),
        "nav_compare_help": (
            "Superposer plusieurs territoires pour comparer leurs trajectoires."
        ),
        "nav_compare": "Comparer",
        "footer": (
            "v{version} · Données : Nations unies, Perspectives de la "
            "population mondiale (révision 2024)"
        ),
        "missing_file": "Fichier manquant : {file}. Lancez `python scripts/fetch_data.py`.",
        "home_title": "Le monde en transition démographique",
        "home_intro": (
            "Le **solde naturel** d'un territoire est la différence entre ses "
            "naissances et ses décès sur une année : positif, il fait croître la "
            "population ; négatif, il la réduit. Ce tableau de bord rassemble la "
            "série complète des Nations unies pour {n_total} pays et territoires, "
            "des estimations de {first_year} aux projections de {last_year}."
        ),
        "metric_births": "Naissances monde ({year})",
        "metric_deaths": "Décès monde ({year})",
        "metric_balance": "Solde monde ({year})",
        "metric_deficit": "En déficit ({year})",
        "help_balance": "Naissances moins décès sur l'année.",
        "help_deficit": "Pays et territoires où les décès dépassent les naissances.",
        "delta_since_2000": "{delta} depuis 2000",
        "world_flip_info": (
            "Toujours excédentaire aujourd'hui, la planète entière basculerait en "
            "déficit naturel vers **{year}** selon le scénario médian des Nations "
            "unies, qui en projette **{n_2050}** ({share} %) territoires en déficit "
            "dès 2050."
        ),
        "chart_caption": (
            "Trait plein : estimations onusiennes. Trait pointillé : projections du "
            "scénario médian (après {year}). Barres : solde naturel annuel."
        ),
        "extremes": "Extrêmes en {year}",
        "top_surpluses": "Plus forts excédents",
        "top_deficits": "Plus forts déficits",
        "methodology": "Données et méthodologie",
        "methodo_source": (
            "- Source : **Nations unies, *World Population Prospects* (révision "
            "2024)**, via l'extraction CSV publique d'[Our World in Data]"
            "(https://ourworldindata.org/grapher/births-and-deaths-projected-to-2100)."
        ),
        "methodo_period": (
            "- Estimations de {first} à {last} ; projections {next}-{end} selon le "
            "**scénario médian**, tracées en pointillés."
        ),
        "methodo_counts": (
            "- Naissances et décès sont les **effectifs annuels publiés par l'ONU** "
            "pour chacun des {n} pays et territoires couverts, pas des approximations."
        ),
        "methodo_rate": "- Le taux naturel est le solde ramené à 1 000 habitants.",
        "map_title": "Carte mondiale du solde naturel",
        "map_intro": (
            "En **teal**, les territoires où les naissances l'emportent sur les "
            "décès ; en **corail**, ceux où la population recule naturellement. "
            "Faites glisser le curseur : au-delà de {year}, la carte montre les "
            "projections du scénario médian des Nations unies."
        ),
        "metric_label": "Mesure affichée",
        "metric_rate": "Taux naturel (pour 1 000 habitants)",
        "metric_absolute": "Solde en nombre de personnes",
        "metric_help": (
            "Le taux (‰) permet de comparer des tailles très différentes ; le "
            "solde absolu montre le poids démographique réel."
        ),
        "year_label": "Année",
        "no_data_year": "Aucune donnée pour l'année {year}.",
        "period_est": "estimation",
        "period_proj": "projection ONU (scénario médian)",
        "map_caption": (
            "Valeurs pour {year} : {period}. Gris : pas de donnée. L'échelle est "
            "divergente et symétrique autour de zéro."
        ),
        "ranking": "Classement {year}",
        "country_title": "Par pays",
        "country_intro": (
            "Choisissez un territoire pour suivre le face-à-face entre ses "
            "naissances (teal) et ses décès (ardoise), l'année où les courbes se "
            "croisent — et celle où le scénario médian des Nations unies les fait "
            "se croiser."
        ),
        "compare_title": "Comparer des territoires",
        "compare_intro": (
            "Choisissez jusqu'à huit territoires pour superposer leurs "
            "trajectoires. Les traits pleins sont des estimations onusiennes, "
            "les pointillés les projections du scénario médian."
        ),
        "compare_territories": "Territoires",
        "compare_territories_help": (
            "Tapez pour rechercher ; huit territoires au maximum."
        ),
        "compare_metric": "Mesure comparée",
        "compare_metric_balance": "Solde (personnes)",
        "compare_metric_rate": "Taux (‰)",
        "compare_empty": (
            "Sélectionnez au moins un territoire pour afficher la comparaison."
        ),
        "compare_table": "Dernières valeurs ({year})",
        "compare_caption": (
            "Trait plein : estimations onusiennes. Pointillés : projections du "
            "scénario médian (après {year})."
        ),
        "col_flip": "Bascule",
        "territory_label": "Territoire",
        "territory_help": "Tapez pour rechercher.",
        "births_year": "Naissances ({year})",
        "deaths_year": "Décès ({year})",
        "balance_year": "Solde naturel ({year})",
        "population_label": "Population",
        "population_help": "Population totale en milieu d'année (estimation ONU).",
        "flip_since_start": (
            "**{name} est en déficit naturel depuis au moins {year}**, première "
            "année de la série onusienne."
        ),
        "flip_estimation": (
            "**{name} a basculé en déficit naturel en {year}** : depuis cette "
            "année, les décès y dépassent les naissances."
        ),
        "flip_projection": (
            "Toujours excédentaire en {last}, **{name} basculerait en déficit "
            "naturel vers {year}** selon le scénario médian des Nations unies."
        ),
        "deficit_now": "**{name} est en déficit naturel en {year}.",
        "last_dip": (
            "Excédentaire en {last}, **{name}** a toutefois connu des épisodes de "
            "déficit ponctuels — le dernier en {year}."
        ),
        "always_surplus": (
            "**{name}** reste excédentaire sur toute la période couverte "
            "({first}-{last}), y compris en projection."
        ),
        "region_caption": (
            "{region} · Taux bruts de natalité {birth_rate} et de mortalité "
            "{death_rate} pour 1 000 habitants en {year}."
        ),
        "raw_data": "Données brutes et téléchargement",
        "download_label": "Télécharger les données du territoire (CSV)",
        "col_territory": "Territoire",
        "col_balance": "Solde",
        "col_rate": "Taux (pour 1 000 hab.)",
        "col_year": "Année",
        "col_births": "Naissances",
        "col_deaths": "Décès",
        "col_population": "Population",
        "col_rate_short": "Taux (‰)",
        "col_kind": "Nature",
        "kind_estimation": "Estimation",
        "kind_projection": "Projection",
        "legend_deaths": "Décès",
        "legend_births": "Naissances",
        "legend_balance": "Solde",
        "axis_people": "Nombre de personnes",
        "axis_balance": "Solde",
        "colorbar_rate": "pour 1 000<br>habitants",
        "colorbar_people": "personnes",
        "hover_births": "Naissances : {value}",
        "hover_deaths": "Décès : {value}",
        "hover_balance": "Solde : {value}",
        "hover_rate": "Taux naturel : {value} pour 1 000",
        "hover_population": "Population : {value}",
    },
    "en": {
        "page_title": "Demografia — births, deaths and natural balance",
        "baseline": "Births, deaths and natural balance worldwide",
        "nav_home": "Home",
        "nav_map": "World map",
        "nav_country": "By country",
        "nav_home_help": (
            "Overview: world indicators, the 1950-2100 series and the year's "
            "extremes."
        ),
        "nav_map_help": (
            "Interactive choropleth: rate or balance by territory, year by year."
        ),
        "nav_country_help": (
            "History of one territory, its flip year and a CSV export."
        ),
        "nav_compare_help": (
            "Overlay several territories to compare their trajectories."
        ),
        "nav_compare": "Compare",
        "footer": (
            "v{version} · Data: United Nations, World Population Prospects "
            "(2024 revision)"
        ),
        "missing_file": "Missing file: {file}. Run `python scripts/fetch_data.py`.",
        "home_title": "A world in demographic transition",
        "home_intro": (
            "A territory's **natural balance** is the difference between its "
            "births and deaths over a year: positive, it grows the population; "
            "negative, it shrinks it. This dashboard brings together the full "
            "United Nations series for {n_total} countries and territories, from "
            "{first_year} estimates to {last_year} projections."
        ),
        "metric_births": "World births ({year})",
        "metric_deaths": "World deaths ({year})",
        "metric_balance": "World balance ({year})",
        "metric_deficit": "In deficit ({year})",
        "help_balance": "Births minus deaths over the year.",
        "help_deficit": "Countries and territories where deaths outnumber births.",
        "delta_since_2000": "{delta} since 2000",
        "world_flip_info": (
            "Still in surplus today, the entire planet would tip into natural "
            "deficit around **{year}** under the UN medium scenario, which "
            "projects **{n_2050}** ({share} %) territories in deficit as early "
            "as 2050."
        ),
        "chart_caption": (
            "Solid line: UN estimates. Dashed line: medium-scenario projections "
            "(after {year}). Bars: annual natural balance."
        ),
        "extremes": "Extremes in {year}",
        "top_surpluses": "Largest surpluses",
        "top_deficits": "Largest deficits",
        "methodology": "Data and methodology",
        "methodo_source": (
            "- Source: **United Nations, *World Population Prospects* (2024 "
            "revision)**, via the public CSV extract from [Our World in Data]"
            "(https://ourworldindata.org/grapher/births-and-deaths-projected-to-2100)."
        ),
        "methodo_period": (
            "- Estimates from {first} to {last}; projections {next}-{end} under "
            "the **medium scenario**, shown as dashed lines."
        ),
        "methodo_counts": (
            "- Births and deaths are the **actual annual counts published by the "
            "UN** for each of the {n} countries and territories covered, not "
            "approximations."
        ),
        "methodo_rate": "- The natural rate is the balance per 1,000 inhabitants.",
        "map_title": "World map of the natural balance",
        "map_intro": (
            "In **teal**, territories where births outweigh deaths; in **coral**, "
            "those where the population is naturally shrinking. Drag the slider: "
            "beyond {year}, the map shows the UN medium-scenario projections."
        ),
        "metric_label": "Displayed metric",
        "metric_rate": "Natural rate (per 1,000 inhabitants)",
        "metric_absolute": "Balance in number of people",
        "metric_help": (
            "The rate (‰) makes very different sizes comparable; the absolute "
            "balance shows the real demographic weight."
        ),
        "year_label": "Year",
        "no_data_year": "No data for {year}.",
        "period_est": "estimate",
        "period_proj": "UN projection (medium scenario)",
        "map_caption": (
            "Values for {year}: {period}. Grey: no data. The scale is divergent "
            "and symmetric around zero."
        ),
        "ranking": "Ranking for {year}",
        "country_title": "By country",
        "country_intro": (
            "Pick a territory to follow the face-off between its births (teal) "
            "and deaths (slate), the year the curves cross — and the year the UN "
            "medium scenario makes them cross."
        ),
        "compare_title": "Compare territories",
        "compare_intro": (
            "Pick up to eight territories to overlay their trajectories. Solid "
            "lines are UN estimates, dashed lines the medium-scenario projections."
        ),
        "compare_territories": "Territories",
        "compare_territories_help": "Type to search; up to eight territories.",
        "compare_metric": "Compared metric",
        "compare_metric_balance": "Balance (people)",
        "compare_metric_rate": "Rate (‰)",
        "compare_empty": (
            "Select at least one territory to display the comparison."
        ),
        "compare_table": "Latest values ({year})",
        "compare_caption": (
            "Solid line: UN estimates. Dashed line: medium-scenario projections "
            "(after {year})."
        ),
        "col_flip": "Tipping",
        "territory_label": "Territory",
        "territory_help": "Type to search.",
        "births_year": "Births ({year})",
        "deaths_year": "Deaths ({year})",
        "balance_year": "Natural balance ({year})",
        "population_label": "Population",
        "population_help": "Total mid-year population (UN estimate).",
        "flip_since_start": (
            "**{name} has been in natural deficit since at least {year}**, the "
            "first year of the UN series."
        ),
        "flip_estimation": (
            "**{name} tipped into natural deficit in {year}**: since that year, "
            "deaths have outnumbered births."
        ),
        "flip_projection": (
            "Still in surplus in {last}, **{name} would tip into natural deficit "
            "around {year}** under the UN medium scenario."
        ),
        "deficit_now": "**{name} is in natural deficit in {year}.",
        "last_dip": (
            "In surplus in {last}, **{name}** nevertheless saw occasional deficit "
            "episodes — the last one in {year}."
        ),
        "always_surplus": (
            "**{name} stays in surplus over the whole period covered "
            "({first}-{last}), including in projection."
        ),
        "region_caption": (
            "{region} · Crude birth rate {birth_rate} and death rate "
            "{death_rate} per 1,000 inhabitants in {year}."
        ),
        "raw_data": "Raw data and download",
        "download_label": "Download the territory data (CSV)",
        "col_territory": "Territory",
        "col_balance": "Balance",
        "col_rate": "Rate (per 1,000 inh.)",
        "col_year": "Year",
        "col_births": "Births",
        "col_deaths": "Deaths",
        "col_population": "Population",
        "col_rate_short": "Rate (‰)",
        "col_kind": "Type",
        "kind_estimation": "Estimate",
        "kind_projection": "Projection",
        "legend_deaths": "Deaths",
        "legend_births": "Births",
        "legend_balance": "Balance",
        "axis_people": "Number of people",
        "axis_balance": "Balance",
        "colorbar_rate": "per 1,000<br>inhabitants",
        "colorbar_people": "people",
        "hover_births": "Births: {value}",
        "hover_deaths": "Deaths: {value}",
        "hover_balance": "Balance: {value}",
        "hover_rate": "Natural rate: {value} per 1,000",
        "hover_population": "Population: {value}",
    },
}


def get_lang() -> str:
    try:
        return st.session_state.get("lang", "fr")
    except Exception:
        # hors d'une exécution Streamlit (tests unitaires des graphiques)
        return "fr"


def t(key: str, **kwargs) -> str:
    text = TRANSLATIONS[get_lang()][key]
    return text.format(**kwargs) if kwargs else text


def name_column() -> str:
    return "name_en" if get_lang() == "en" else "name_fr"


def region_name(value) -> str:
    if value is None or pd.isna(value):
        return ""
    key = str(value).replace("\u2019", "'")
    if get_lang() == "en":
        return REGIONS_EN.get(key, key)
    return str(value)


def fmt_int(value, default=None) -> str:
    return format_int(value, get_lang(), default)


def fmt_float(value, decimals: int = 1, default=None) -> str:
    return format_float(value, get_lang(), decimals, default)
