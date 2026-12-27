"""FRONT END : page Carte (vue d'ensemble)."""

import plotly.graph_objects as go
import streamlit as st

from back import base
from front import style
from middle import credibilite
from middle import logements as mod_logements
from middle import textes


def ouvrir_fiche(id_logement):
    """Mémorise le logement choisi, puis change de page."""
    st.session_state["logement"] = int(id_logement)
    st.switch_page(st.session_state["page_fiche"])


def constat(logements, avis):
    """Résume le corpus en une phrase calculée à partir des textes."""
    if avis.empty:
        return
    bilan = textes.bilan_themes(avis).set_index("theme")
    reproche, qualite = bilan["defavorables"].idxmax(), bilan["favorables"].idxmax()
    st.html(
        f'<p class="constat">{len(logements)} logements, {len(avis)} avis. '
        f'Thème le plus critiqué : <b>{reproche.lower()}</b>, '
        f'dans {bilan.loc[reproche, "defavorables"]} avis. '
        f'Thème le plus apprécié : <b>{qualite.lower()}</b>, '
        f'dans {bilan.loc[qualite, "favorables"]} avis.</p>'
    )


def dessiner_carte(df, montrer_gares, montrer_sites):
    """Construit la carte : lieux d'abord, logements par-dessus."""
    figure = go.Figure()
    lieux = base.get_lieux()
    for affiche, type_lieu, nom, couleur in [
        (montrer_gares, "gare", "Gares et stations", style.GRIS),
        (montrer_sites, "site", "Sites touristiques", "#1d6b4c"),
    ]:
        if affiche:
            points = lieux[lieux["type"] == type_lieu]
            figure.add_scattermap(
                lat=points["latitude"], lon=points["longitude"], text=points["nom"],
                name=nom, marker={"size": 9, "color": couleur},
                hovertemplate="%{text}<extra></extra>",
            )

    sans_note = df[df["note_moyenne"].isna()]
    avec_note = df[df["note_moyenne"].notna()]
    for points, nom, marqueur in [
        (sans_note, "Logements sans avis", {"size": 18, "color": "#ffffff"}),
        (avec_note, "Logements", {
            "size": 20, "color": avec_note["note_moyenne"], "cmin": 4, "cmax": 10,
            "colorscale": style.DEGRADE_NOTES,
            "colorbar": {"title": "Note", "thickness": 12, "len": 0.6},
        }),
    ]:
        if points.empty:
            continue
        # Disque sombre plus large, qui sert de contour au logement
        figure.add_scattermap(
            lat=points["latitude"], lon=points["longitude"], hoverinfo="skip",
            showlegend=False, marker={"size": marqueur["size"] + 5, "color": style.ENCRE},
        )
        infos = [[i, l["nom"], style.nombre(l["note_moyenne"], decimales=1),
                  l["nb_avis"], style.nombre(l["prix_nuit"])] for i, l in points.iterrows()]
        figure.add_scattermap(
            lat=points["latitude"], lon=points["longitude"], name=nom,
            showlegend=False, marker=marqueur, customdata=infos,
            hovertemplate="<b>%{customdata[1]}</b><br>Note : %{customdata[2]} "
                          "(%{customdata[3]} avis)<br>%{customdata[4]} € la nuit<extra></extra>",
        )
    figure.update_layout(
        map={"style": "carto-positron", "zoom": 11.2,
             "center": {"lat": df["latitude"].mean(), "lon": df["longitude"].mean()}},
        height=560, margin={"l": 0, "r": 0, "t": 0, "b": 0},
        legend={"orientation": "h", "y": 0.01, "x": 0.01, "yanchor": "bottom",
                "bgcolor": "rgba(255,255,255,.9)"},
    )
    return figure


def afficher():
    style.appliquer()
    logements, avis = mod_logements.charger()
    st.title("Ce que les avis disent des appartements parisiens")
    constat(logements, avis)

    # Filtres sur une seule ligne
    f1, f2, f3, f4 = st.columns([2, 2, 2, 2], gap="medium")
    note_min = f1.slider("Note minimale", 0.0, 10.0, 0.0, 0.5)
    prix_max = f2.slider("Prix maximal par nuit (€)", 0, 500, 500, 10)
    gare_max = f3.slider("Distance maximale à une gare (m)", 100, 3000, 3000, 100)
    affichage = f4.multiselect("Afficher aussi", ["Gares", "Sites touristiques"],
                               ["Sites touristiques"], placeholder="Rien")

    df = mod_logements.filtrer(logements, note_min, prix_max, gare_max)
    if df.empty:
        st.warning("Aucun logement ne correspond à ces filtres. Élargissez un des critères.")
        return

    gauche, droite = st.columns([3, 2], gap="medium")
    with gauche:
        positions = df.dropna(subset=["latitude", "longitude"])
        if positions.empty:
            st.info("Aucun de ces logements n'a de coordonnées.")
        else:
            clic = st.plotly_chart(
                dessiner_carte(positions, "Gares" in affichage, "Sites touristiques" in affichage),
                on_select="rerun", selection_mode="points", key="carte",
            )
            for point in clic.selection.points:
                if point.get("customdata"):  # les gares et sites n'en ont pas
                    ouvrir_fiche(point["customdata"][0])
    with droite:
        # Le score est calculé sur tous les logements, sinon les filtres changeraient la médiane.
        scores = credibilite.evaluer(logements, avis)["score"]
        tableau = df.assign(score=scores).sort_values("note_moyenne", ascending=False)
        choix = st.dataframe(
            tableau[["nom", "note_moyenne", "score", "prix_nuit"]],
            hide_index=True, height=520, on_select="rerun", selection_mode="single-row",
            key="tableau",
            column_config={
                "nom": st.column_config.TextColumn("Logement", width=160),
                "note_moyenne": st.column_config.ProgressColumn(
                    "Note", min_value=0, max_value=10, format="%.1f", width=110),
                "score": st.column_config.NumberColumn("Crédibilité", format="%d/100", width=90),
                "prix_nuit": st.column_config.NumberColumn("Prix", format="%d €", width=65),
            },
        )
        st.caption("Cochez une ligne ou cliquez sur un point de la carte pour ouvrir la fiche.")
        if choix.selection.rows:
            ouvrir_fiche(tableau.index[choix.selection.rows[0]])
