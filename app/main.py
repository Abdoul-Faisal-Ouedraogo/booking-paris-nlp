"""Point d'entrée de l'application.

Lancement, depuis la racine du dépôt : python -m streamlit run app/main.py
"""

import streamlit as st

from back import base
from front import carte, comparaison, credibilite, logement

st.set_page_config(page_title="Appartements parisiens", page_icon="🗼", layout="wide")

if not base.CHEMIN_BASE.exists():
    st.error(f"Base introuvable : {base.CHEMIN_BASE}. "
             "Lancez d'abord : python app/scripts/creer_demo.py")
    st.stop()

# Une page = une fonction afficher() dans un fichier de front/.
page_fiche = st.Page(logement.afficher, title="Fiche d'un logement", url_path="fiche")
st.session_state["page_fiche"] = page_fiche  # utilisé par les boutons "Voir la fiche"

page = st.navigation([
    st.Page(carte.afficher, title="Carte", url_path="carte", default=True),
    page_fiche,
    st.Page(comparaison.afficher, title="Comparer", url_path="comparer"),
    st.Page(credibilite.afficher, title="Crédibilité", url_path="credibilite"),
], position="top")

page.run()

if base.est_demo():
    st.caption("Données de démonstration : les logements, les prix et les avis sont fictifs.")
