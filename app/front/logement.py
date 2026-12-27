"""FRONT END : page Fiche (analyse intra-logement)."""

import re
from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from front import style
from middle import logements as mod_logements
from middle import textes


def graphique_mots(mots):
    """Barres vers la gauche : le mot accompagne des notes basses. À droite : hautes."""
    figure = go.Figure(go.Bar(
        x=mots["ecart"], y=mots["mot"], orientation="h", customdata=mots["nb_avis"],
        marker={"color": [style.ORANGE if e < 0 else style.BLEU for e in mots["ecart"]],
                "cornerradius": 4},
        text=[f"{e:+.1f}".replace(".", ",") for e in mots["ecart"]],
        textposition="outside", cliponaxis=False,
        hovertemplate="« %{y} » : %{x:+.1f} point, présent dans %{customdata} avis<extra></extra>",
    ))
    style.mise_en_forme(figure, 60 + 28 * len(mots))
    limite = mots["ecart"].abs().max() * 1.25
    figure.update_xaxes(range=[-limite, limite], showticklabels=False, showgrid=False)
    figure.update_yaxes(showgrid=False)
    figure.update_layout(bargap=0.35)
    return figure


def graphique_temps(avis):
    """Un point par avis, et la moyenne de chaque trimestre."""
    dates = avis.dropna(subset=["date_avis"])
    moyenne = dates.set_index("date_avis")["note"].resample("QS").mean().dropna()
    figure = go.Figure()
    figure.add_scatter(
        x=dates["date_avis"], y=dates["note"], mode="markers", name="Un avis",
        marker={"color": style.GRIS, "size": 8, "opacity": 0.5},
        hovertemplate="%{x|%d/%m/%Y} : %{y}/10<extra></extra>",
    )
    # La moyenne est placée au milieu du trimestre (45 jours après son début).
    figure.add_scatter(
        x=moyenne.index + pd.Timedelta(days=45), y=moyenne, mode="lines+markers",
        name="Moyenne du trimestre", line={"color": style.BLEU, "width": 2}, marker={"size": 8},
        hovertemplate="Moyenne du trimestre : %{y:.1f}/10<extra></extra>",
    )
    style.mise_en_forme(figure, 320)
    figure.update_yaxes(range=[0, 10.5], title="Note")
    figure.update_xaxes(tickformat="%m/%Y", showgrid=False)
    figure.update_layout(legend={"orientation": "h", "y": 1.12, "x": 0})
    return figure


def afficher_promesses(logement, avis):
    """Met la description de l'annonce en face des avis."""
    st.subheader("L'annonce tient-elle ses promesses ?")
    st.write(f"« {logement['description']} »" if logement["description"] else "Pas de description.")
    lignes = textes.promesses(logement["description"], avis)
    if not lignes:
        st.caption("L'annonce ne promet rien sur les thèmes suivis.")
        return
    icones = {"Confirmé": "✓", "Contredit": "✕", "Avis partagés": "≈", "À vérifier": "?"}
    html = ""
    for l in lignes:
        detail = (f"{l['favorables']} mentions favorables sur {l['total']}"
                  if l["total"] else "aucun avis n'en parle")
        couleur = style.ORANGE if l["verdict"] == "Contredit" else style.ENCRE
        html += (f'<div class="verdict"><b>{l["theme"]}</b>'
                 f'<span style="color:{couleur}">{icones[l["verdict"]]} {l["verdict"]}</span>'
                 f"<span>{detail}</span></div>")
    st.html(html)


def surligner(texte, recherche):
    """Protège le texte, puis surligne le mot cherché."""
    if not recherche:
        return escape(texte)
    morceaux = re.split(f"({re.escape(recherche)})", texte, flags=re.IGNORECASE)
    # re.split avec parenthèses place les mots trouvés aux positions impaires.
    return "".join(f"<mark>{escape(m)}</mark>" if k % 2 else escape(m)
                   for k, m in enumerate(morceaux))


def afficher_avis(avis):
    """Liste les avis, avec recherche par mot."""
    st.subheader("Lire les avis")
    recherche = st.text_input("Chercher un mot", placeholder="bruit, métro, propre…").strip()
    trouves = avis[avis["texte"].str.contains(recherche, case=False, regex=False)]
    st.caption(f"{len(trouves)} avis sur {len(avis)}, du plus récent au plus ancien")
    with st.container(height=420, border=False):
        st.html("".join(
            f'<div class="avis"><b>{style.nombre(a.note)}/10</b> '
            f'<small>{a.date_avis:%d/%m/%Y}</small><br>{surligner(a.texte, recherche)}</div>'
            if a.date_avis == a.date_avis else
            f'<div class="avis"><b>{style.nombre(a.note)}/10</b><br>'
            f"{surligner(a.texte, recherche)}</div>"
            for a in trouves.itertuples()) or "<p>Aucun avis ne contient ce mot.</p>")


def afficher():
    style.appliquer()
    logements, tous_avis = mod_logements.charger()

    ids = list(logements.index)
    memorise = st.session_state.get("logement")
    choix = st.selectbox(
        "Logement", ids, index=ids.index(memorise) if memorise in ids else 0,
        format_func=lambda i: logements.loc[i, "nom"],
    )
    st.session_state["logement"] = choix
    logement = logements.loc[choix]
    avis = mod_logements.avis_de(tous_avis, choix)

    gauche, droite = st.columns([1, 2], gap="large", vertical_alignment="center")
    with gauche:
        style.plaque(logement)
    with droite:
        st.title(logement["nom"], anchor=False)
        st.write(
            f"{style.nombre(logement['superficie_m2'], ' m²')}, "
            f"{style.nombre(logement['prix_nuit'], ' €')} la nuit. "
            f"À {style.nombre(logement['gare_dist_m'], ' m')} de la station {logement['gare_proche']} "
            f"et {style.nombre(logement['site_dist_m'], ' m')} du site le plus proche "
            f"({logement['site_proche']}), à vol d'oiseau."
        )
        st.write(f"**Note moyenne : {style.nombre(logement['note_moyenne'], '/10', 1)}** "
                 f"({logement['nb_avis']} avis)")

    afficher_promesses(logement, avis)
    if avis.empty:
        st.info("Ce logement n'a pas encore d'avis : il n'y a rien à analyser.")
        return

    col1, col2 = st.columns(2, gap="large")
    with col1:
        st.subheader("Les mots liés à la note")
        mots = textes.mots_et_notes(avis)
        if mots.empty:
            st.info("Pas assez d'avis variés pour relier les mots aux notes.")
        else:
            st.caption("Écart de note, en points, entre les avis qui contiennent le mot et les autres. "
                       "C'est un lien, pas une preuve de cause.")
            st.plotly_chart(graphique_mots(mots), config={"displayModeBar": False})
    with col2:
        st.subheader("La note au fil du temps")
        if avis["date_avis"].notna().any():
            st.plotly_chart(graphique_temps(avis), config={"displayModeBar": False})
        else:
            st.info("Les avis de ce logement ne sont pas datés.")
    afficher_avis(avis)
