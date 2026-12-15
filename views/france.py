"""Page « France » : reproduction du graphique des Échos (cumul 12 mois)."""

import streamlit as st

from src.charts import balance_history_chart, month_label
from src.data import (
    add_rolling_12m,
    first_deficit,
    format_int_fr,
    last_crossover_to_deficit,
    load_france_monthly,
)

try:
    france = load_france_monthly()
except FileNotFoundError as exc:
    st.error(str(exc))
    st.stop()

st.title("France : le point de bascule")

st.markdown(
    "C'est le graphique qui a donné naissance à ce projet : les naissances et "
    "les décès de la France cumulés sur **12 mois glissants**, comme le publiait "
    "*Les Échos* d'après l'état civil de l'INSEE. Les deux courbes se sont "
    "croisées récemment — le solde naturel est passé sous zéro."
)

roll = add_rolling_12m(france)
indexed = roll.set_index("period")
last_period = roll["period"].iloc[-1]

# --- Indicateurs : 12 derniers mois -----------------------------------------
first_deficit_month = first_deficit(indexed["births_12m"], indexed["deaths_12m"])
last_crossover = last_crossover_to_deficit(indexed["births_12m"], indexed["deaths_12m"])

col1, col2, col3 = st.columns(3)
col1.metric(
    "Naissances, 12 derniers mois",
    format_int_fr(roll["births_12m"].iloc[-1]),
    help=f"Cumul {month_label(last_period - 11)} → {month_label(last_period)}.",
)
col2.metric(
    "Décès, 12 derniers mois",
    format_int_fr(roll["deaths_12m"].iloc[-1]),
    help=f"Cumul {month_label(last_period - 11)} → {month_label(last_period)}.",
)
col3.metric(
    "Solde naturel (12 mois glissants)",
    format_int_fr(roll["balance_12m"].iloc[-1]),
    delta=(
        format_int_fr(
            roll["balance_12m"].iloc[-1] - roll["balance_12m"].iloc[-13]
        )
        if len(roll) >= 13
        else None
    ),
    help="Écart par rapport au cumul des 12 mois précédents.",
)

if last_crossover is not None:
    st.info(
        f"**Le cumul sur 12 mois a basculé en déficit en "
        f"{month_label(last_crossover)}** — depuis, les décès excèdent les "
        f"naissances. Première occurrence déficitaire : "
        f"{month_label(first_deficit_month) if first_deficit_month else 'n. d.'}."
    )

# --- Graphiques : fenêtres d'affichage ---------------------------------------
window_option = st.radio(
    "Fenêtre d'affichage",
    ["Depuis 2000", "20 dernières années", "10 dernières années"],
    horizontal=True,
)
max_period = roll["period"].max()
if window_option == "20 dernières années":
    cutoff = max_period - 240
elif window_option == "10 dernières années":
    cutoff = max_period - 120
else:
    cutoff = roll["period"].min()
display = roll[roll["period"] >= cutoff].copy()
display["label"] = display["period"].map(month_label)
display["monthly_balance"] = display["births"] - display["deaths"]

tab_rolling, tab_monthly = st.tabs(["Cumul 12 mois glissants", "Détail mensuel"])

with tab_rolling:
    st.plotly_chart(
        balance_history_chart(
            display,
            births="births_12m",
            deaths="deaths_12m",
            balance="balance_12m",
            label="label",
        ),
        width="stretch",
    )
    st.caption(
        "La zone grise matérialise l'écart entre naissances et décès : c'est le "
        "solde naturel. Quand la courbe rouge passe sous la noire, il devient "
        "négatif."
    )

with tab_monthly:
    st.plotly_chart(
        balance_history_chart(
            display,
            births="births",
            deaths="deaths",
            balance="monthly_balance",
            label="label",
        ),
        width="stretch",
    )
    st.caption(
        "Valeurs mensuelles brutes de l'état civil : la mortalité est "
        "saisonnière (pic hivernal), la natalité est plus stable. Le passage "
        "à un solde négatif s'explique surtout par la baisse des naissances."
    )

st.markdown("---")
st.caption(
    "Source : Eurostat — séries `demo_fmonth` (naissances) et `demo_mmonth` "
    f"(décès), d'après l'état civil de l'INSEE. Dernier mois disponible : "
    f"**{month_label(last_period)}**. L'offre Eurostat accuse environ un an de "
    "retard sur les publications de l'INSEE ; les derniers mois sont provisoires "
    "et susceptibles d'être révisés."
)

with st.expander("Données mensuelles et téléchargement"):
    table = display[["date", "births", "deaths", "monthly_balance", "births_12m", "deaths_12m"]].rename(
        columns={
            "date": "Mois",
            "births": "Naissances (mois)",
            "deaths": "Décès (mois)",
            "monthly_balance": "Solde (mois)",
            "births_12m": "Naissances (12 mois)",
            "deaths_12m": "Décès (12 mois)",
        }
    )
    st.dataframe(table.tail(36).set_index("Mois"), width="stretch")
    csv = (
        roll[["date", "births", "deaths", "births_12m", "deaths_12m", "balance_12m"]]
        .rename(columns={"date": "mois"})
        .to_csv(index=False)
        .encode("utf-8")
    )
    st.download_button(
        "Télécharger la série France complète (CSV)",
        data=csv,
        file_name="demografia_france_mensuel.csv",
        mime="text/csv",
    )
