"""FRONT END : couleurs et éléments visuels communs à toutes les pages."""

from html import escape

import streamlit as st

BLEU = "#1f5fbf"
ORANGE = "#d9480f"
GRIS = "#8796a3"
ENCRE = "#1b2a3a"
COULEURS_COMPARAISON = [BLEU, "#c98500", "#b0407a"]  # lisibles par les daltoniens
DEGRADE_NOTES = ["#a9c8f0", "#4f8bdc", "#1f5fbf", "#0e2f66"]

CSS = """
<style>
.stMainBlockContainer { padding-top: 5rem; }
.plaque {
  display: inline-block; background: #17499a; color: #fff; text-align: center;
  padding: .55rem 1.5rem .7rem; border-radius: 3px;
  border: 5px solid #1d6b4c; box-shadow: inset 0 0 0 1px #fff;
}
.plaque .arr { display: block; font-size: .95rem; font-weight: 500; line-height: 1.3; }
.plaque .rue { display: block; font-size: 1.75rem; font-weight: 700; line-height: 1.15; }
.plaque.petite { padding: .35rem 1rem .5rem; border-width: 4px; }
.plaque.petite .arr { font-size: .85rem; }
.plaque.petite .rue { font-size: 1.15rem; }
.verdict { display: grid; grid-template-columns: 7.5rem 8rem 1fr; gap: .75rem;
  padding: .55rem 0; border-top: 1px solid #cfd8df; }
.verdict b { font-weight: 650; }
.constat { font-size: 1.3rem; line-height: 1.45; max-width: 46rem; margin: 0 0 .5rem; }
.avis { padding: .7rem 0; border-top: 1px solid #cfd8df; max-width: 46rem; }
.avis small { color: #566573; }
mark { background: #ffe08a; color: inherit; padding: 0 .1em; }
@media (max-width: 640px) { .verdict { grid-template-columns: 1fr; gap: 0; } }
</style>
"""


def appliquer():
    """Charge le style une fois par affichage de page."""
    st.html(CSS)


def plaque(logement, petite=False):
    """Affiche le quartier comme une plaque de rue parisienne."""
    numero = int(logement["arrondissement"])
    suffixe = "er" if numero == 1 else "e"
    # escape() empêche un texte venu d'Internet d'injecter du code dans la page.
    st.html(
        f'<div class="plaque{" petite" if petite else ""}">'
        f'<span class="arr">{numero}<sup>{suffixe}</sup> Arr<sup>t</sup></span>'
        f'<span class="rue">{escape(logement["quartier"])}</span></div>'
    )


def nombre(valeur, unite="", decimales=0):
    """Écrit un nombre à la française, ou un tiret s'il est inconnu."""
    if valeur is None or valeur != valeur:  # NaN est différent de lui-même
        return "–"
    return f"{valeur:.{decimales}f}".replace(".", ",") + unite


def mise_en_forme(figure, hauteur):
    """Réglages communs aux graphiques."""
    figure.update_layout(
        height=hauteur, margin={"l": 0, "r": 10, "t": 10, "b": 0}, separators=", ",
        font={"family": "Archivo, sans-serif", "size": 14, "color": ENCRE},
    )
    figure.update_xaxes(gridcolor="#e3e9ed", zeroline=False)
    figure.update_yaxes(gridcolor="#e3e9ed", zeroline=False)
    return figure
