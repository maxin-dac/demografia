import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from src import config
from src.data import nice_cap
from src.i18n import fmt_float, fmt_int, get_lang, t


def _is_dark() -> bool:
    """Apparence active ; faux hors d'une exécution Streamlit (tests)."""
    try:
        return st.context.theme.type == "dark"
    except Exception:
        return False


def _tokens() -> dict:
    """Couleurs des graphiques, adaptées à l'apparence active."""
    if _is_dark():
        return {
            "template": "plotly_dark",
            "ink": "#E6E8F0",
            "grid": "rgba(255,255,255,0.12)",
            "hover_bg": "#1A1D27",
            "hover_border": "#2A2E3C",
            "land": "#242833",
            "lake": "#0E1015",
            "map_border": "#0E1015",
        }
    return {
        "template": "plotly_white",
        "ink": config.INK_COLOR,
        "grid": config.GRID_COLOR,
        "hover_bg": "#FFFFFF",
        "hover_border": "#E5E7F0",
        "land": config.NO_DATA_LAND,
        "lake": "#FFFFFF",
        "map_border": "#FFFFFF",
    }


def _style(fig: go.Figure) -> go.Figure:
    tokens = _tokens()
    fig.update_layout(
        template=tokens["template"],
        font={"family": config.FONT_FAMILY, "size": 13, "color": tokens["ink"]},
        margin={"l": 70, "r": 28, "t": 30, "b": 34},
        hovermode="x unified",
        hoverlabel={
            "bgcolor": tokens["hover_bg"],
            "bordercolor": tokens["hover_border"],
            "font": {
                "family": config.FONT_FAMILY,
                "size": 12,
                "color": tokens["ink"],
            },
        },
        showlegend=True,
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "x": 0,
            "bgcolor": "rgba(0,0,0,0)",
            "font": {"size": 12},
            "itemsizing": "constant",
        },
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor=tokens["grid"], zeroline=False, tickangle=0)
    return fig


def _line(x, y, name, color, *, dash=None, fill=None, legendgroup=None):
    return go.Scatter(
        x=x,
        y=y,
        name=name,
        mode="lines",
        line={"color": color, "width": 2.2, "dash": dash},
        fill=fill or "none",
        fillcolor=config.BALANCE_FILL,
        legendgroup=legendgroup or name,
        showlegend=name is not None,
        text=[fmt_int(v) for v in y],
        hovertemplate="%{text}<extra>" + (name or "") + "</extra>",
    )


def balance_history_chart(history: pd.DataFrame) -> go.Figure:
    history = history.sort_values("year")
    est = history[~history["projected"]]
    proj = history[history["projected"]]

    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.72, 0.28],
        vertical_spacing=0.06,
    )

    fig.add_trace(
        _line(est["year"], est["deaths"], t("legend_deaths"), config.DEATH_COLOR), 1, 1
    )
    fig.add_trace(
        _line(
            est["year"],
            est["births"],
            t("legend_births"),
            config.BIRTH_COLOR,
            fill="tonexty",
        ),
        1,
        1,
    )

    if not proj.empty and not est.empty:
        # le dernier point estimé est répété pour raccorder les deux segments
        joint = est.iloc[[-1]]
        proj_x = pd.concat([joint, proj])["year"]
        proj_deaths = pd.concat([joint["deaths"], proj["deaths"]])
        proj_births = pd.concat([joint["births"], proj["births"]])
        fig.add_trace(
            _line(proj_x, proj_deaths, None, config.DEATH_COLOR, dash="dot"), 1, 1
        )
        fig.add_trace(
            _line(
                proj_x,
                proj_births,
                None,
                config.BIRTH_COLOR,
                dash="dot",
                fill="tonexty",
            ),
            1,
            1,
        )

    balance = history["balance"]
    colors = [config.DEFICIT_COLOR if v < 0 else config.SURPLUS_COLOR for v in balance]
    fig.add_trace(
        go.Bar(
            x=history["year"],
            y=balance,
            name=t("legend_balance"),
            marker={"color": colors, "line": {"width": 0}},
            text=[fmt_int(v) for v in balance],
            hovertemplate="%{text}<extra>" + t("legend_balance") + "</extra>",
        ),
        2,
        1,
    )
    fig.add_hline(y=0, line_width=1, line_color=_tokens()["grid"], row=2, col=1)

    fig.update_yaxes(title_text=t("axis_people"), row=1, col=1)
    fig.update_yaxes(title_text=t("axis_balance"), row=2, col=1)
    fig.update_xaxes(range=[history["year"].min(), history["year"].max()])
    fig.update_layout(height=540)
    return _style(fig)


def _map_hover(row: pd.Series) -> str:
    lang = get_lang()
    name = row["name_en"] if lang == "en" and "name_en" in row.index else row["name_fr"]
    return "<br>".join(
        [
            f"<b>{name}</b>",
            f"<i>{int(row['year'])}</i>",
            t("hover_births", value=fmt_int(row["births"])),
            t("hover_deaths", value=fmt_int(row["deaths"])),
            t("hover_balance", value=fmt_int(row["balance"])),
            t("hover_rate", value=fmt_float(row["rate_1k"])),
            t("hover_population", value=fmt_int(row["population"])),
        ]
    )


def compare_history_chart(
    history: pd.DataFrame, metric: str, name_col: str
) -> go.Figure:
    """Une ligne par territoire comparé, pointillés pour les projections.

    `metric` vaut `balance` (effectif), `births`, `deaths` ou `rate_1k`.
    """
    fig = go.Figure()
    is_rate = metric == "rate_1k"
    fmt = (lambda v: fmt_float(v, 2)) if is_rate else fmt_int

    for i, (_, hist) in enumerate(history.groupby("iso3", sort=False)):
        hist = hist.sort_values("year")
        name = hist[name_col].iloc[0]
        color = config.COMPARE_COLORS[i % len(config.COMPARE_COLORS)]
        est = hist[~hist["projected"]]
        proj = hist[hist["projected"]]
        hover = "%{text}<extra>" + str(name) + "</extra>"

        if not est.empty:
            fig.add_trace(
                go.Scatter(
                    x=est["year"],
                    y=est[metric],
                    name=name,
                    mode="lines",
                    line={"color": color, "width": 2.2},
                    text=[fmt(v) for v in est[metric]],
                    hovertemplate=hover,
                    legendgroup=name,
                )
            )
        if not proj.empty:
            joint = est.iloc[[-1]] if not est.empty else proj.iloc[[]]
            x = pd.concat([joint["year"], proj["year"]])
            y = pd.concat([joint[metric], proj[metric]])
            fig.add_trace(
                go.Scatter(
                    x=x,
                    y=y,
                    name=None,
                    mode="lines",
                    line={"color": color, "width": 2.2, "dash": "dot"},
                    text=[fmt(v) for v in y],
                    hovertemplate=hover,
                    legendgroup=name,
                    showlegend=False,
                )
            )

    fig.add_hline(y=0, line_color=_tokens()["grid"], line_width=1)
    fig.update_yaxes(title_text=t("col_rate_short") if is_rate else t("axis_balance"))
    fig.update_layout(height=480)
    return _style(fig)


def world_choropleth(df_year: pd.DataFrame, metric: str) -> go.Figure:
    tokens = _tokens()
    if metric == "rate":
        values = df_year["rate_1k"]
        cap = config.RATE_MAP_CAP
        colorbar_title = t("colorbar_rate")
    else:
        values = df_year["balance"]
        cap = nice_cap(values)
        colorbar_title = t("colorbar_people")

    fig = go.Figure(
        go.Choropleth(
            locations=df_year["iso3"],
            locationmode="ISO-3",
            z=values,
            zmin=-cap,
            zmax=cap,
            colorscale=config.COLORSCALE_BALANCE,
            text=[_map_hover(row) for _, row in df_year.iterrows()],
            hoverinfo="text",
            colorbar={
                "title": {"text": colorbar_title, "font": {"size": 11}},
                "len": 0.75,
                "thickness": 14,
                "outlinewidth": 0,
                "tickfont": {"size": 10},
            },
            marker={"line": {"color": tokens["map_border"], "width": 0.4}},
        )
    )
    fig.update_layout(
        template=tokens["template"],
        geo={
            "projection": {"type": "natural earth"},
            "showframe": False,
            "showcoastlines": False,
            "landcolor": tokens["land"],
            "showlakes": True,
            "lakecolor": tokens["lake"],
            "bgcolor": "rgba(0,0,0,0)",
            "lonaxis": {"range": [-165, 180]},
            "lataxis": {"range": [-55, 75]},
        },
        margin={"l": 0, "r": 0, "t": 0, "b": 0},
        height=560,
        font={"family": config.FONT_FAMILY, "size": 13, "color": tokens["ink"]},
        hoverlabel={
            "bgcolor": tokens["hover_bg"],
            "bordercolor": tokens["hover_border"],
            "font": {"family": config.FONT_FAMILY, "size": 12},
        },
        paper_bgcolor="rgba(0,0,0,0)",
    )
    return fig
