import streamlit as st

from src import config
from src.charts import world_choropleth
from src.data import estimates_last_year, load_balance, load_countries
from src.i18n import fmt_float, fmt_int, get_lang, name_column, t

try:
    balance = load_balance()
    countries = load_countries()
except FileNotFoundError as exc:
    st.error(t("missing_file", file=exc.filename))
    st.stop()

data = balance.merge(
    countries[["iso3", "name_fr", "name_en", "is_aggregate"]], on="iso3", how="left"
)
territories = data[~data["is_aggregate"].fillna(True)]
last_est = estimates_last_year(data)
name_col = name_column()

st.title(t("map_title"))
st.markdown(t("map_intro", year=last_est))

metric_labels = {"rate": t("metric_rate"), "absolute": t("metric_absolute")}
widget_key = f"map_metric_{get_lang()}"
if "map_metric" in st.session_state and widget_key not in st.session_state:
    st.session_state[widget_key] = st.session_state["map_metric"]

available_years = sorted(territories["year"].unique())

col_metric, col_year = st.columns([1, 2], vertical_alignment="bottom")
with col_metric:
    metric = st.selectbox(
        t("metric_label"),
        ["rate", "absolute"],
        format_func=lambda code: metric_labels[code],
        help=t("metric_help"),
        key=widget_key,
    )
with col_year:
    year = st.select_slider(
        t("year_label"),
        options=available_years,
        value=last_est,
        key="map_year",
    )
st.session_state["map_metric"] = metric

year_data = territories[
    territories["year"] == year
].dropna(subset=["balance"])

if year_data.empty:
    st.warning(t("no_data_year", year=year))
    st.stop()

with st.container(border=True):
    st.plotly_chart(
        world_choropleth(year_data, metric),
        width="stretch",
        config=config.PLOTLY_CONFIG,
    )
    period = t("period_proj") if year > last_est else t("period_est")
    st.caption(t("map_caption", period=period, year=year))

st.subheader(t("ranking", year=year))
ranked = year_data.sort_values("balance", ascending=False)


def ranking_table(df):
    out = df.set_index(name_col)[["balance", "rate_1k"]].copy()
    out[t("col_balance")] = out["balance"].map(fmt_int)
    out[t("col_rate")] = out["rate_1k"].map(lambda v: f"{fmt_float(v, 2)} ‰")
    out = out.drop(columns=["balance", "rate_1k"])
    out.index.name = t("col_territory")
    return out


col_left, col_right = st.columns(2)
with col_left:
    st.markdown(f"**{t('top_surpluses')}**")
    st.dataframe(ranking_table(ranked.head(10)), width="stretch")
with col_right:
    st.markdown(f"**{t('top_deficits')}**")
    st.dataframe(ranking_table(ranked.tail(10).iloc[::-1]), width="stretch")
