import pandas as pd
import streamlit as st

from src import config
from src.charts import balance_history_chart
from src.data import estimates_last_year, flip_year, load_balance, load_countries
from src.i18n import (
    fmt_float,
    fmt_int,
    get_lang,
    name_column,
    region_name,
    t,
)

try:
    balance = load_balance()
    countries = load_countries()
except FileNotFoundError as exc:
    st.error(t("missing_file", file=exc.filename))
    st.stop()

st.title(t("country_title"))
st.markdown(t("country_intro"))

data = balance.merge(
    countries[["iso3", "name_fr", "name_en", "region_fr", "is_aggregate"]],
    on="iso3",
    how="left",
)
territories = data[~data["is_aggregate"].fillna(True)]
last_est = estimates_last_year(data)
first_year = int(data["year"].min())
last_year = int(data["year"].max())
name_col = name_column()

options = (
    territories[territories["year"] == last_est]
    .sort_values(name_col)[["iso3", name_col]]
)
names = dict(zip(options["iso3"], options[name_col], strict=True))
widget_key = f"country_iso_{get_lang()}"
if "country_iso" in st.session_state and widget_key not in st.session_state:
    st.session_state[widget_key] = st.session_state["country_iso"]
choice_iso = st.selectbox(
    t("territory_label"),
    options["iso3"].tolist(),
    format_func=lambda code: names[code],
    help=t("territory_help"),
    key=widget_key,
)
st.session_state["country_iso"] = choice_iso
choice = names[choice_iso]

history = (
    territories[territories["iso3"] == choice_iso]
    .sort_values("year")
    .reset_index(drop=True)
)
latest = history[history["year"] == last_est].iloc[0]
previous = history[history["year"] == last_est - 1].iloc[0]
region = region_name(latest["region_fr"])

with st.grid(4, min_column_width=200, gap="small"):
    st.metric(
        t("births_year", year=last_est),
        fmt_int(latest["births"]),
        delta=fmt_int(latest["births"] - previous["births"]),
        border=True,
    )
    st.metric(
        t("deaths_year", year=last_est),
        fmt_int(latest["deaths"]),
        delta=fmt_int(latest["deaths"] - previous["deaths"]),
        delta_color="inverse",
        border=True,
    )
    st.metric(
        t("balance_year", year=last_est),
        fmt_int(latest["balance"]),
        delta=fmt_int(latest["balance"] - previous["balance"]),
        border=True,
    )
    st.metric(
        t("population_label"),
        fmt_int(latest["population"]),
        help=t("population_help"),
        border=True,
        height="stretch",
    )

flip = flip_year(history)
est = history[~history["projected"]].set_index("year")
est_balance = (est["births"] - est["deaths"]).dropna()

if flip is not None:
    year, kind = flip
    if year == int(history["year"].min()) and bool(est_balance.iloc[0] < 0):
        st.info(t("flip_since_start", name=choice, year=year))
    elif kind == "estimation":
        st.info(t("flip_estimation", name=choice, year=year))
    else:
        st.info(t("flip_projection", name=choice, year=year, last=last_est))
elif int(est_balance.iloc[-1]) < 0:
    st.info(t("deficit_now", name=choice, year=last_est))
elif int(est_balance.min()) < 0:
    last_dip = int(est_balance[est_balance < 0].index[-1])
    st.info(t("last_dip", name=choice, year=last_dip, last=last_est))
else:
    st.success(
        t("always_surplus", name=choice, first=first_year, last=last_year)
    )

birth_rate = latest["births"] / latest["population"] * 1000
death_rate = latest["deaths"] / latest["population"] * 1000
st.caption(
    t(
        "region_caption",
        region=region,
        birth_rate=fmt_float(birth_rate),
        death_rate=fmt_float(death_rate),
        year=last_est,
    )
)

with st.container(border=True):
    st.plotly_chart(
        balance_history_chart(history),
        width="stretch",
        config=config.PLOTLY_CONFIG,
    )
    st.caption(t("chart_caption", year=last_est))

with st.expander(t("raw_data"), icon=":material/table_chart:"):
    export = history.drop(columns=["is_aggregate"])
    st.dataframe(
        pd.DataFrame(
            {
                t("col_year"): history["year"],
                t("col_births"): history["births"].map(fmt_int),
                t("col_deaths"): history["deaths"].map(fmt_int),
                t("col_balance"): history["balance"].map(fmt_int),
                t("col_population"): history["population"].map(fmt_int),
                t("col_rate_short"): history["rate_1k"].map(
                    lambda v: fmt_float(v, 2)
                ),
                t("col_kind"): history["projected"].map(
                    lambda p: t("kind_projection") if p else t("kind_estimation")
                ),
            }
        ),
        width="stretch",
        hide_index=True,
    )
    st.download_button(
        t("download_label"),
        data=export.to_csv(index=False).encode("utf-8"),
        file_name=f"demografia_{history['iso3'].iloc[0].lower()}.csv",
        mime="text/csv",
        icon=":material/download:",
    )
