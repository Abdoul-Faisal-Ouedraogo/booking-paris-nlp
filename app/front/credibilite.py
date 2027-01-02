"""FRONT END : page Crédibilité (annonces à vérifier)."""

import streamlit as st

from front import style
from middle import credibilite
from middle import logements as mod_logements


def afficher():
    style.appliquer()
    logements, avis = mod_logements.charger()
    st.title("Quelles annonces vérifier ?")
    st.write("Chaque annonce part de 100 points et en perd pour chaque signal observé. "
             "Un score bas invite à vérifier : il ne prouve pas une fraude.")

    scores = credibilite.evaluer(logements, avis)
    tout = st.toggle("Afficher aussi les annonces sans signal")
    a_montrer = scores if tout else scores[scores["score"] < 100]
    st.caption(f"{int((scores['score'] < 100).sum())} annonces sur {len(scores)} "
               "présentent au moins un signal")

    for i, ligne in a_montrer.iterrows():
        l = logements.loc[i]
        with st.container(border=True):
            c1, c2, c3 = st.columns([1.2, 3.8, 1], gap="medium", vertical_alignment="center")
            c1.metric(credibilite.niveau(ligne["score"]), f"{ligne['score']}/100")
            with c2:
                st.markdown(f"**{l['nom']}**, {l['quartier']}")
                for points, raison in ligne["signaux"]:
                    st.markdown(f"- {raison} (−{points})")
                if not ligne["signaux"]:
                    st.write("Aucun signal observé.")
            if c3.button("Voir la fiche", key=f"fiche_{i}"):
                st.session_state["logement"] = int(i)
                st.switch_page(st.session_state["page_fiche"])

    with st.expander("Comment le score est calculé"):
        p = credibilite.POINTS
        st.markdown(
            f"- Prix au m² inférieur à la moitié de la médiane : −{p['prix']}\n"
            f"- Moins de 5 avis : −{p['peu_avis']}\n"
            f"- Au moins la moitié des avis publiés en 7 jours : −{p['rafale']}\n"
            f"- Au moins 20 % d'avis presque identiques : −{p['copies']}\n"
            f"- Mots d'alerte dans les avis : −{p['alerte']}\n"
            f"- Promesse de l'annonce contredite par les avis : −{p['promesse']}"
        )
