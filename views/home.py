import pandas as pd
import streamlit as st

from src import config
from src.charts import balance_history_chart
from src.data import estimates_last_year, load_balance, load_countries
from src.i18n import fmt_int, name_column, t

try:
    balance = load_balance()
    countries = load_countries()
except FileNotFoundError as exc:
    st.error(t("missing_file", file=exc.filename))
    st.stop()

data = balance.merge(
    countries[["iso3", "name_fr", "name_en", "is_aggregate"]], on="iso3", how="left"
)
world = data[data["iso3"] == config.WORLD_CODE].sort_values("year")
territories = data[~data["is_aggregate"].fillna(True)]
name_col = name_column()

last_est = estimates_last_year(data)
first_year = int(data["year"].min())
last_year = int(data["year"].max())
n_total = int(territories[territories["year"] == last_est]["iso3"].nunique())

st.title(t("home_title"))
st.markdown(
    t("home_intro", n_total=n_total, first_year=first_year, last_year=last_year)
)

world_row = world[world["year"] == last_est].iloc[0]
world_prev = world[world["year"] == last_est - 1].iloc[0]

year_slice = territories[territories["year"] == last_est]
n_deficit = int((year_slice["balance"] < 0).sum())
n_deficit_2000 = int(
    (territories[territories["year"] == 2000]["balance"] < 0).sum()
)
n_deficit_2050 = int(
    (territories[territories["year"] == 2050]["balance"] < 0).sum()
)

with st.grid(4, min_column_width=200, gap="small"):
    st.metric(
        t("metric_births", year=last_est),
        fmt_int(world_row["births"]),
        delta=fmt_int(world_row["births"] - world_prev["births"]),
        border=True,
    )
    st.metric(
        t("metric_deaths", year=last_est),
        fmt_int(world_row["deaths"]),
        delta=fmt_int(world_row["deaths"] - world_prev["deaths"]),
        delta_color="inverse",
        border=True,
    )
    st.metric(
        t("metric_balance", year=last_est),
        fmt_int(world_row["balance"]),
        delta=fmt_int(world_row["balance"] - world_prev["balance"]),
        help=t("help_balance"),
        border=True,
    )
    st.metric(
        t("metric_deficit", year=last_est),
        f"{n_deficit} / {len(year_slice)}",
        delta=t("delta_since_2000", delta=f"{n_deficit - n_deficit_2000:+d}"),
        delta_color="inverse",
        help=t("help_deficit"),
        border=True,
    )

world_flip = world[world["balance"] < 0]["year"].min()
if pd.notna(world_flip):
    share = round(n_deficit_2050 / len(year_slice) * 100)
    st.info(
        t(
            "world_flip_info",
            year=int(world_flip),
            n_2050=n_deficit_2050,
            share=share,
        )
    )

with st.container(border=True):
    st.plotly_chart(
        balance_history_chart(world),
        width="stretch",
        config=config.PLOTLY_CONFIG,
    )
    st.caption(t("chart_caption", year=last_est))

st.subheader(t("extremes", year=last_est))
ranked = year_slice.sort_values("balance", ascending=False)


def ranking_table(df):
    out = df.set_index(name_col)["balance"].map(fmt_int).rename(t("col_balance"))
    out.index.name = t("col_territory")
    return out


col_left, col_right = st.columns(2)
with col_left:
    st.markdown(f"**{t('top_surpluses')}**")
    st.dataframe(ranking_table(ranked.head(8)), width="stretch")
with col_right:
    st.markdown(f"**{t('top_deficits')}**")
    st.dataframe(ranking_table(ranked.tail(8).iloc[::-1]), width="stretch")

with st.expander(t("methodology"), icon=":material/info:"):
    st.markdown(
        "\n".join(
            [
                t("methodo_source"),
                t(
                    "methodo_period",
                    first=first_year,
                    last=last_est,
                    next=last_est + 1,
                    end=last_year,
                ),
                t("methodo_counts", n=n_total),
                t("methodo_rate"),
            ]
        )
    )
