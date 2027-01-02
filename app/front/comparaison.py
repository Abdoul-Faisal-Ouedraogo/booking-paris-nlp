"""FRONT END : page Comparer (analyse inter-logements)."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from front import style
from middle import logements as mod_logements
from middle import textes


def graphique_themes(bilans):
    """Un point par logement sur chaque thème : part de mentions favorables."""
    figure = go.Figure()
    symboles = ["circle", "square", "diamond"]
    for k, (nom, bilan) in enumerate(bilans.items()):
        figure.add_scatter(
            x=bilan["part_favorable"],
            # Léger décalage vertical : deux valeurs égales restent visibles.
            y=[ligne + 0.3 * (k - (len(bilans) - 1) / 2) for ligne in range(len(bilan))], mode="markers", name=nom, text=bilan["theme"],
            marker={"size": 16, "color": style.COULEURS_COMPARAISON[k], "symbol": symboles[k],
                    "line": {"color": "#fff", "width": 2}},
            customdata=bilan[["favorables", "defavorables"]],
            hovertemplate="%{text} : %{x:.0f} % favorable<br>%{customdata[0]} pour, "
                          "%{customdata[1]} contre<extra>" + nom.replace("<", "") + "</extra>",
        )
    style.mise_en_forme(figure, 340)
    figure.update_xaxes(range=[-4, 104], ticksuffix=" %", tickvals=[0, 25, 50, 75, 100])
    figure.update_yaxes(autorange="reversed", tickvals=list(range(len(textes.THEMES))),
                        ticktext=list(textes.THEMES))
    figure.update_layout(legend={"orientation": "h", "y": 1.12, "x": 0})
    return figure


def afficher():
    style.appliquer()
    logements, avis = mod_logements.charger()
    st.title("Comparer des logements")

    avec_avis = logements[logements["nb_avis"] > 0].sort_values("nb_avis", ascending=False)
    choix = st.multiselect(
        "Logements à comparer (2 ou 3)", list(avec_avis.index), list(avec_avis.index[:3]),
        max_selections=3, format_func=lambda i: logements.loc[i, "nom"],
    )
    if len(choix) < 2:
        st.info("Choisissez au moins deux logements.")
        return

    distinctifs = textes.mots_distinctifs(avis, choix)
    for colonne, i in zip(st.columns(len(choix), gap="large"), choix):
        l = logements.loc[i]
        with colonne:
            style.plaque(l, petite=True)
            st.subheader(l["nom"], anchor=False)
            st.write(f"**{style.nombre(l['note_moyenne'], '/10', 1)}** ({l['nb_avis']} avis)  \n"
                     f"{style.nombre(l['prix_nuit'], ' €')} la nuit, "
                     f"{style.nombre(l['superficie_m2'], ' m²')}  \n"
                     f"Station à {style.nombre(l['gare_dist_m'], ' m')}")
            st.write("**Mots distinctifs :** " + (", ".join(distinctifs[i]) or "aucun"))
    st.caption("Ces mots reviennent plus dans les avis de ce logement "
               "que dans ceux des autres (méthode TF-IDF).")

    st.subheader("Qui l'emporte sur chaque thème ?")
    st.caption("Part de mentions favorables parmi les avis qui parlent du thème")
    bilans = {logements.loc[i, "nom"]: textes.bilan_themes(mod_logements.avis_de(avis, i))
              for i in choix}
    st.plotly_chart(graphique_themes(bilans), config={"displayModeBar": False})

    with st.expander("Voir les chiffres"):
        tableau = pd.concat([b.assign(logement=nom) for nom, b in bilans.items()])
        st.dataframe(
            tableau[["logement", "theme", "favorables", "defavorables", "part_favorable"]],
            hide_index=True,
            column_config={
                "logement": "Logement", "theme": "Thème", "favorables": "Favorables",
                "defavorables": "Défavorables",
                "part_favorable": st.column_config.NumberColumn("Part favorable", format="%.0f %%"),
            },
        )
