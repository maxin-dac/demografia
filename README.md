# 📊 Demografia

> French version: [README.fr.md](README.fr.md)

**Making sense of the world's natural balance, country by country.**

Demografia tracks the **natural balance** - births minus deaths - of 236 countries and territories, from 1950 estimates to 2100 projections.

Bilingual interface 🇫🇷/🇬🇧 · 236 countries and territories · Official UN sources.

<p align="left">
  <img src="https://img.shields.io/badge/Streamlit-1.68%2B-FF4B4B?style=flat&logo=streamlit&logoColor=white" alt="Streamlit" />
  <img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/pandas-2.x-150458?style=flat&logo=pandas&logoColor=white" alt="pandas" />
  <img src="https://img.shields.io/badge/Plotly-5.x-636AFD?style=flat&logo=plotly&logoColor=white" alt="Plotly" />
  <img src="https://img.shields.io/badge/UN-WPP_2024-009EDB?style=flat" alt="United Nations WPP 2024" />
  <img src="https://img.shields.io/badge/World_Bank-labels-00693E?style=flat&logo=database&logoColor=white" alt="World Bank" />
  <img src="https://img.shields.io/badge/Docker-included-2496ED?style=flat&logo=docker&logoColor=white" alt="Docker" />
  <img src="https://img.shields.io/badge/CI-GitHub_Actions-2088FF?style=flat&logo=githubactions&logoColor=white" alt="CI" />
  <img src="https://img.shields.io/badge/Bilingual-FR_%7C_EN-008080?style=flat&logo=translate&logoColor=white" alt="Bilingual" />
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=flat&logo=opensourceinitiative&logoColor=white" alt="MIT license" />
</p>

![overview](screenshots/overview.png)

## Table of contents

- [The project](#the-project)
- [Questions the project answers](#questions-the-project-answers)
- [What the app shows](#what-the-app-shows)
- [Reading the numbers](#reading-the-numbers)
- [Live demo](#live-demo)
- [Local installation](#local-installation)
- [Docker](#docker)
- [Data sources](#data-sources)
- [Data refresh](#data-refresh)
- [Methodological principles](#methodological-principles)
- [Assumed limitations](#assumed-limitations)
- [Project structure](#project-structure)
- [Documentation and tests](#documentation-and-tests)
- [Author](#author)
- [License](#license)

## The project

A territory's population grows naturally when births outnumber deaths, and shrinks when they don't. That tipping point is already behind much of Europe and East Asia, and it is spreading to other regions of the world.

Demografia puts these dynamics one click away: one indicator, one map, one country, and you can see in seconds where the population is still growing "naturally" and where it has started to decline.

## Questions the project answers

Is a territory gaining or losing inhabitants through births and deaths alone? Demografia answers that question for 236 countries and territories, drawing on the series published by the United Nations since 1950.

The world map identifies territories whose natural balance remains positive, those that have entered decline, and how that frontier moves from one year to the next. Comparisons can be made by rate, to neutralise differences in size, or by volume, to measure the actual scale of each trend. The associated rankings show how the picture shifts from one decade to the next.

The country page establishes when deaths lastingly overtake births in each territory, separates isolated dips from a genuine reversal, and presents UN projections through 2100. The compare page sets up to eight territories side by side to see which tips first and at what pace.

Scope is stated explicitly as well. The natural balance excludes migration: a population may grow despite a negative balance, or shrink despite a positive one. Figures after 2023 are projections based on assumptions, not forecasts. Every indicator is defined in the app so readers know precisely what they are looking at.

## What the app shows

| Page | Content |
| --- | --- |
| **Home** | Key world indicators, births/deaths chart from 1950 to 2100, the year's extremes, methodology |
| **World map** | Interactive choropleth (rate per 1,000 inhabitants or absolute balance), year slider 1950-2100, rankings |
| **By country** | History of each territory, dashed projections, tipping-year detection, CSV export |
| **Compare** | Up to eight territories overlaid (balance or rate), a table of latest values and tipping years |

## Reading the numbers

| Marker | Meaning |
| --- | --- |
| **Births / deaths** | Annual counts of a population, for a given calendar year |
| **Natural balance** | Births minus deaths: positive, it grows the population; negative, it shrinks it |
| **Natural rate (‰)** | The balance per 1,000 inhabitants, to compare territories of very different sizes |
| **Crude birth / death rates** | Births (or deaths) per 1,000 inhabitants, over the same year - "By country" page |
| **Estimates / projections** | UN retrospective series up to 2023; medium scenario beyond, drawn as dashed lines |
| **Tipping year** | The year the balance becomes durably negative (an isolated dip does not count) |
| **Map colours** | Teal: births dominate · coral: deaths dominate · white: around zero · grey: no data |

## Live demo

<a href="https://demografia.streamlit.app" target="_blank"><img src="https://img.shields.io/badge/▶_Live_Demo-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Live Demo" /></a> on Streamlit Community Cloud.

## Local installation

```bash
git clone https://github.com/maxin-dac/demografia.git
cd demografia
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The app is served on <http://localhost:8501>.

## Docker

```bash
docker build -t demografia .
docker run --rm -p 8501:8501 demografia
```

## Data sources

| Source | Content |
| --- | --- |
| [United Nations - *World Population Prospects 2024*](https://population.un.org/wpp), via the public CSV extracts from [Our World in Data](https://ourworldindata.org/grapher/births-and-deaths-projected-to-2100) | Births, deaths and population by country: 1950-2023 estimates and 2024-2100 projections (medium scenario) |
| [World Bank](https://data.worldbank.org) | Country labels in French and English (no demographic data) |

## Data refresh

```bash
python scripts/fetch_data.py
```

The script downloads the UN extracts, recomputes the derived indicators and then **validates** the result (countries covered, series depth, balance consistency, orders of magnitude): it fails rather than writing doubtful data.

The [`Data refresh`](.github/workflows/update-data.yml) workflow runs the same command twice a year and commits the result.

## Methodological principles

- The app invents no data. Births and deaths are the annual counts published by the UN for each country and territory. The balance is their difference, and the rate is that same balance per 1,000 inhabitants. The source file's regional aggregates are discarded, except for the world total (`WLD` code), which is
reserved for the home-page indicators.
- The preparation script merges estimates and projections, then checks the result before writing the CSVs: number of countries covered, series depth, `births − deaths = balance` consistency, orders of magnitude for the world in 2023. On any inconsistency it stops without writing anything.

## Assumed limitations

- Values after 2023 are **projections**, not forecasts: they rest on fertility, mortality and migration assumptions, and are clearly flagged in the interface (dashed lines, notes). The scenario shown is the medium one.
- The **2026 revision** of the World Population Prospects was postponed to 2027 by the UN: the 2024 revision remains the most recent.
- The natural balance **ignores migration**: a population can grow despite a negative balance (immigration) or shrink despite a positive one (emigration).
- Borders and territory definitions differ between sources, so figures can differ slightly from other demographic sites.

## Project structure

```text
demografia/
├── app.py                  # navigation, visual identity, language, social links
├── views/                  # pages: home, world map, by country, compare
├── src/
│   ├── config.py           # palette, paths, source URLs
│   ├── data.py             # loading (Streamlit cache) + business logic
│   ├── charts.py           # Plotly charts (lines, projections, map)
│   └── i18n.py             # bilingual FR/EN interface, country names, formats
├── scripts/fetch_data.py   # ETL: download, derivation, validation
├── data/                   # frozen UN CSVs, refreshed by GitHub Actions
├── tests/                  # pytest: logic, i18n, ETL, charts, AppTest
├── docs/ARCHITECTURE.md    # decisions and extension guide
├── .streamlit/config.toml  # theme: colors, native font, spacing
├── Dockerfile              # application image
├── VERSION                 # bumped on every push to main
├── README.md / README.fr.md
└── .github/workflows/      # CI (lint, tests, release) and data refresh
```

## Documentation and tests

- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) - structural decisions, modules, ETL in detail (in French).
- `pytest` - test suite: business logic, bilingualism, ETL, charts, and Streamlit pages run end to end through `AppTest`, without network access.
- `ruff` - linting.

```bash
pip install -r requirements.txt -r requirements-dev.txt
ruff check .
python -m pytest
```

## Author

Maxime NDACLEU - Data Analyst & BI

<p align="left">
<a href="https://github.com/maxin-dac"><img src="https://img.shields.io/badge/GitHub-maxin--dac-181717?style=flat&logo=github&logoColor=white" alt="GitHub" /></a>
<a href="https://www.linkedin.com/in/maximendacleu"><img src="https://img.shields.io/badge/LinkedIn-maximendacleu-0A66C2?style=flat&logo=linkedin&logoColor=white" alt="LinkedIn" /></a>
</p>

## License

Code under the [MIT license](LICENSE). Data: United Nations (*World Population Prospects*, free reuse with attribution) and the World Bank for country labels.
