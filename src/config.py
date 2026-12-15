from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"

OWID_BIRTHS_DEATHS_URL = (
    "https://ourworldindata.org/grapher/births-and-deaths-projected-to-2100.csv"
)
OWID_POPULATION_URL = (
    "https://ourworldindata.org/grapher/population-with-un-projections.csv"
)
WB_BASE_URL = "https://api.worldbank.org/v2"

COUNTRIES_FILE = "countries.csv"
BALANCE_FILE = "natural_balance.csv"
META_FILE = "_meta.json"

WORLD_CODE = "WLD"

BIRTH_COLOR = "#0E9384"
DEATH_COLOR = "#3F4756"
SURPLUS_COLOR = "#0E9384"
DEFICIT_COLOR = "#D64550"
INK_COLOR = "#26292F"
MUTED_COLOR = "#686E7C"
GRID_COLOR = "#ECEEF2"
NO_DATA_LAND = "#E3E6EC"
BALANCE_FILL = "rgba(14, 147, 132, 0.10)"

FONT_FAMILY = "system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"

# Séries du comparateur multi-pays : ordre fixe, couleurs distinguables ensemble.
COMPARE_COLORS = [
    "#4F46E5",
    "#0E9384",
    "#D64550",
    "#B7791F",
    "#2C7FB8",
    "#6B46C1",
    "#C2410C",
    "#3F4756",
]

COLORSCALE_BALANCE = [
    [0.00, "#B23A48"],
    [0.15, "#D97A82"],
    [0.35, "#F2C9C5"],
    [0.50, "#FBFBF9"],
    [0.65, "#BFE3DC"],
    [0.85, "#46A693"],
    [1.00, "#0E7C6E"],
]

# Barre d'outils Plotly réduite à l'essentiel (pas de logo, pas de sélection).
PLOTLY_CONFIG = {
    "displaylogo": False,
    "displayModeBar": "hover",
    "modeBarButtonsToRemove": ["select2d", "lasso2d", "autoScale2d"],
}

RATE_MAP_CAP = 25.0
