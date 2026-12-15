import pandas as pd
import streamlit as st

from src import config
from src.charts import compare_history_chart
from src.data import estimates_last_year, flip_year, load_balance, load_countries
from src.i18n import fmt_float, fmt_int, get_lang, name_column, t

try:
    balance = load_balance()
    countries = load_countries()
except FileNotFoundError as exc:
    st.error(t("missing_file", file=exc.filename))
    st.stop()

st.title(t("compare_title"))
st.markdown(t("compare_intro"))

data = balance.merge(
    countries[["iso3", "name_fr", "name_en", "is_aggregate"]], on="iso3", how="left"
)
territories = data[~data["is_aggregate"].fillna(True)]
last_est = estimates_last_year(data)
name_col = name_column()

latest_year = territories[territories["year"] == last_est]
options = latest_year.sort_values(name_col)[["iso3", name_col]]
names = dict(zip(options["iso3"], options[name_col], strict=True))
default_iso = [iso for iso in ("FRA", "DEU", "USA", "CHN") if iso in names]

widget_key = f"compare_iso_{get_lang()}"
if widget_key not in st.session_state:
    st.session_state[widget_key] = st.session_state.get("compare_iso", default_iso)

metric_labels = {
    "balance": t("compare_metric_balance"),
    "rate_1k": t("compare_metric_rate"),
}
metric_key = f"compare_metric_{get_lang()}"
if metric_key not in st.session_state:
    st.session_state[metric_key] = st.session_state.get("compare_metric", "balance")

col_territories, col_metric = st.columns([2, 1], vertical_alignment="bottom")
with col_territories:
    selected = st.multiselect(
        t("compare_territories"),
        options["iso3"].tolist(),
        format_func=lambda code: names[code],
        help=t("compare_territories_help"),
        max_selections=8,
        key=widget_key,
    )
with col_metric:
    metric = st.segmented_control(
        t("compare_metric"),
        ["balance", "rate_1k"],
        format_func=lambda code: metric_labels[code],
        key=metric_key,
        required=True,
    )
st.session_state["compare_iso"] = selected
st.session_state["compare_metric"] = metric

if not selected:
    st.info(t("compare_empty"), icon=":material/search:")
    st.stop()

selected_data = pd.concat(
    [territories[territories["iso3"] == iso] for iso in selected]
)
with st.container(border=True):
    st.plotly_chart(
        compare_history_chart(selected_data, metric, name_col),
        width="stretch",
        config=config.PLOTLY_CONFIG,
    )
    st.caption(t("compare_caption", year=last_est))

st.subheader(t("compare_table", year=last_est))
rows = []
for iso in selected:
    history = territories[territories["iso3"] == iso].sort_values("year")
    latest = history[history["year"] == last_est].iloc[0]
    flip = flip_year(history)
    if flip is None:
        flip_label = "–"
    else:
        year, kind = flip
        kind_label = t("kind_projection") if kind == "projection" else t("kind_estimation")
        flip_label = f"{year} ({kind_label})"
    rows.append(
        {
            t("col_territory"): names[iso],
            t("col_births"): fmt_int(latest["births"]),
            t("col_deaths"): fmt_int(latest["deaths"]),
            t("col_balance"): fmt_int(latest["balance"]),
            t("col_rate_short"): fmt_float(latest["rate_1k"], 2),
            t("col_population"): fmt_int(latest["population"]),
            t("col_flip"): flip_label,
        }
    )
st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
