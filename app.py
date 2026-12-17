from html import escape
from pathlib import Path

import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

st.set_page_config(page_title="Coworkings à Paris", page_icon="📍", layout="wide")

FICHIER = Path(__file__).parent / "coworkings.csv"


@st.cache_data
def charger_donnees():
    # dtype=str sur le téléphone pour conserver le 0 initial
    return pd.read_csv(FICHIER, encoding="utf-8-sig", dtype={"Téléphone": str})


def creer_popup(lieu):
    """Contenu HTML affiché au clic sur un marker."""
    lignes = [f"<b>{escape(lieu['Nom'])}</b>", escape(lieu["Adresse"])]
    if pd.notna(lieu["Téléphone"]):
        lignes.append(f"Tél. : {escape(lieu['Téléphone'])}")
    if pd.notna(lieu["Accès"]):
        lignes.append(escape(lieu["Accès"]))
    if pd.notna(lieu["Site"]):
        lignes.append(f'<a href="{escape(lieu["Site"])}" target="_blank">Site web</a>')
    return folium.Popup("<br>".join(lignes), max_width=300)


def creer_carte(df):
    carte = folium.Map()

    # Rang de chaque lieu parmi ceux qui ont exactement les mêmes coordonnées
    rangs = df.groupby(["Latitude", "Longitude"]).cumcount()

    for (_, lieu), rang in zip(df.iterrows(), rangs):
        # Décalage d'environ 15 m si un marker occupe déjà cette position
        position = [lieu["Latitude"], lieu["Longitude"] + rang * 0.0002]
        folium.Marker(
            location=position,
            popup=creer_popup(lieu),
            tooltip=escape(lieu["Nom"]),
            icon=folium.Icon(color="blue", icon="briefcase"),
        ).add_to(carte)

    # Cadre la carte sur l'ensemble des markers
    carte.fit_bounds(
        [
            [df["Latitude"].min(), df["Longitude"].min()],
            [df["Latitude"].max(), df["Longitude"].max()],
        ],
        padding=(45, 45),
    )
    return carte


df = charger_donnees()

st.title("Espaces de coworking à Paris")
st.write(f"{len(df)} espaces. Cliquez sur un marker pour voir les détails.")

# returned_objects=[] : évite de relancer le script à chaque clic sur la carte
st_folium(creer_carte(df), height=700, use_container_width=True, returned_objects=[])

st.subheader("Liste des espaces")
st.dataframe(
    df,
    hide_index=True,
    column_config={
        "Latitude": st.column_config.NumberColumn(format="%.6f"),
        "Longitude": st.column_config.NumberColumn(format="%.6f"),
        "Site": st.column_config.LinkColumn(),
    },
)
