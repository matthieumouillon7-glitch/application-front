from pathlib import Path

import streamlit as st
import pandas as pd
import altair as alt


st.title("🎈 Mon tableau de bord")
st.write(
    "bienvenue sur cette présentation des tableaux de bord ML de matthieu mouillon [retour.human-station](https://www.human-station.com)."
)

@st.cache_data
def get_un_data(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path, sep=";", encoding="mac_iceland")
    return df.set_index("Groupe")  # type: ignore[no-any-return, unused-ignore]

csv_path = Path(__file__).resolve().with_name("data_rh_retraitee-2.csv")
if not csv_path.is_file():
    st.error(f"CSV introuvable : {csv_path}. Place le fichier à côté de .app.py.")
    st.stop()

if st.button("Recharger les données"):
    get_un_data.clear()

df = get_un_data(str(csv_path))
groupes = st.multiselect(
    "Choisissez les groupes",
    options=df.index.unique().tolist(),
)

if not groupes:
    st.info("Sélectionnez au moins un groupe.")
else:
    selection = df.loc[groupes].reset_index()
    dates = pd.to_datetime(
        selection["Timestamp"],
        format="%d/%m/%Y",
        errors="raise",
    )
    selection["mois"] = dates.dt.to_period("M").dt.to_timestamp()

    par_mois = (
        selection.groupby("mois", as_index=True)[["Search Volume", "Traffic"]]
        .sum()
    )
    par_mois["Moyenne"] = (
        par_mois["Search Volume"] / 10_000
        + par_mois["Traffic"] / 10_000
    ) / 2

    st.dataframe(par_mois)

    chart = (
        alt.Chart(par_mois)
        .mark_line(point=True)
        .encode(
            x=alt.X("mois:T", title="Mois"),
            y=alt.Y("Moyenne:Q", title="Moyenne mensuelle"),
        )
    )
    st.altair_chart(chart, width="stretch")