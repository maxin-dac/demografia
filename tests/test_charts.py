import pandas as pd

from src import config
from src.charts import (
    balance_history_chart,
    compare_history_chart,
    world_choropleth,
)


def history_df():
    rows = []
    for year, b, d in [(2020, 1000, 950), (2021, 900, 940), (2022, 800, 870)]:
        rows.append({"year": year, "births": b, "deaths": d, "balance": b - d,
                     "projected": False})
    for year, b, d in [(2023, 850, 890), (2024, 820, 900)]:
        rows.append({"year": year, "births": b, "deaths": d, "balance": b - d,
                     "projected": True})
    return pd.DataFrame(rows)


def test_balance_history_chart_traces():
    fig = balance_history_chart(history_df())
    names = [trace.name for trace in fig.data if trace.name]
    assert names == ["Décès", "Naissances", "Solde"]

    deaths, births = fig.data[0], fig.data[1]
    balance = [t for t in fig.data if t.type == "bar"][0]
    assert deaths.line.color == config.DEATH_COLOR
    assert births.line.color == config.BIRTH_COLOR
    assert births.fill == "tonexty"
    assert deaths.legendgroup == "Décès"
    assert set(balance.marker.color) == {config.SURPLUS_COLOR, config.DEFICIT_COLOR}


def dotted(fig):
    return [
        t for t in fig.data
        if hasattr(t, "line") and t.line and t.line.dash == "dot"
    ]


def test_balance_history_chart_dashed_projections():
    df = history_df()
    fig = balance_history_chart(df)

    proj_lines = dotted(fig)
    assert len(proj_lines) == 2

    # la projection repart du dernier point estimé
    assert list(proj_lines[0].x) == [2022, 2023, 2024]
    assert list(proj_lines[0].y) == [870, 890, 900]
    assert [t.showlegend for t in proj_lines] == [False, False]

    # les barres couvrent toute la période
    balance_trace = [t for t in fig.data if t.type == "bar"][0]
    assert list(balance_trace.x) == [2020, 2021, 2022, 2023, 2024]


def test_balance_history_chart_without_projection():
    df = history_df()
    df = df[~df["projected"]]
    fig = balance_history_chart(df)
    assert len(fig.data) == 3
    assert dotted(fig) == []


def map_df():
    return pd.DataFrame(
        {
            "iso3": ["FRA", "DEU", "ITA"],
            "name_fr": ["France", "Allemagne", "Italie"],
            "year": [2023, 2023, 2023],
            "births": [678_000, 740_000, 380_000],
            "deaths": [632_000, 1_050_000, 650_000],
            "balance": [46_000, -310_000, -270_000],
            "rate_1k": [0.67, -3.6, -4.6],
            "population": [68_000_000, 84_000_000, 59_000_000],
        }
    )


def test_world_choropleth_rate_scale_symmetric():
    fig = world_choropleth(map_df(), "rate")
    trace = fig.data[0]
    assert tuple(trace.locations) == ("FRA", "DEU", "ITA")
    assert trace.zmin == -trace.zmax
    assert trace.zmax == config.RATE_MAP_CAP
    assert "France" in trace.text[0]
    assert "Taux naturel" in trace.text[0]


def test_world_choropleth_absolute_scale():
    df = map_df()
    fig = world_choropleth(df, "absolute")
    trace = fig.data[0]
    assert trace.zmin == -trace.zmax
    assert trace.zmax >= df["balance"].abs().max()


def test_world_choropleth_no_data_land():
    fig = world_choropleth(map_df(), "rate")
    assert fig.layout.geo.landcolor == config.NO_DATA_LAND
    assert fig.layout.geo.showframe is False


def compare_df():
    rows = []
    for iso3, name, values in [
        ("FRA", "France", [(2020, 700, 650), (2021, 690, 660), (2022, 680, 670)]),
        ("DEU", "Allemagne", [(2020, 800, 900), (2021, 790, 910), (2022, 780, 920)]),
    ]:
        for year, births, deaths in values:
            rows.append(
                {
                    "iso3": iso3,
                    "name_fr": name,
                    "year": year,
                    "births": births,
                    "deaths": deaths,
                    "balance": births - deaths,
                    "rate_1k": (births - deaths) / 100_000 * 1000,
                    "projected": False,
                }
            )
    rows.append(
        {
            "iso3": "FRA",
            "name_fr": "France",
            "year": 2023,
            "births": 670,
            "deaths": 680,
            "balance": -10,
            "rate_1k": -0.1,
            "projected": True,
        }
    )
    return pd.DataFrame(rows)


def test_compare_history_chart_one_line_per_territory():
    fig = compare_history_chart(compare_df(), "balance", "name_fr")
    visible = [trace for trace in fig.data if trace.showlegend is not False]
    assert [trace.name for trace in visible] == ["France", "Allemagne"]
    assert [trace.line.color for trace in visible] == config.COMPARE_COLORS[:2]
    assert visible[0].legendgroup == "France"

    proj_lines = dotted(fig)
    assert len(proj_lines) == 1
    assert list(proj_lines[0].x) == [2022, 2023]
    assert proj_lines[0].showlegend is False


def test_compare_history_chart_rate_metric():
    fig = compare_history_chart(compare_df(), "rate_1k", "name_fr")
    assert fig.layout.yaxis.title.text == "Taux (‰)"
    hover = fig.data[0].text[0]
    assert "," in hover  # décimales formatées à la française
