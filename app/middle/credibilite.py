"""MIDDLE : score de crédibilité d'une annonce, de 0 à 100.

On part de 100 et on retire des points pour chaque signal observé.
Un score bas signale une annonce à vérifier, pas une fraude prouvée.
"""

import re

import pandas as pd

from middle import textes
from middle.logements import avis_de

# À ADAPTER : points retirés par signal, à justifier dans le rapport.
POINTS = {
    "prix": 25,
    "peu_avis": 15,
    "rafale": 20,
    "copies": 25,
    "alerte": 30,
    "promesse": 15,
}
# À ADAPTER : expressions qui évoquent une annonce trompeuse.
MOTS_ALERTE = ["arnaque", "n'existe pas", "annulé", "trompeu", "ne correspond pas", "faux"]


def nb_copies(avis):
    """Compte les avis presque identiques à un autre (80 % de mots communs)."""
    ensembles = [set(re.findall(r"\w+", t.lower())) for t in avis["texte"]]
    copies = 0
    for i, a in enumerate(ensembles):
        for j, b in enumerate(ensembles):
            if i != j and len(a) >= 5 and len(a & b) / len(a | b) >= 0.8:
                copies += 1
                break  # une seule ressemblance suffit
    return copies


def max_en_7_jours(avis):
    """Plus grand nombre d'avis publiés sur 7 jours consécutifs."""
    dates = avis["date_avis"].dropna().sort_values()
    return max((int(dates.between(d, d + pd.Timedelta(days=6)).sum()) for d in dates), default=0)


def signaux(logement, avis, prix_m2_median):
    """Liste les signaux observés : (points retirés, explication)."""
    trouves = []

    prix_m2 = logement["prix_nuit"] / logement["superficie_m2"]
    if prix_m2 < 0.5 * prix_m2_median:
        trouves.append((POINTS["prix"],
                        f"Prix très bas : {prix_m2:.1f} €/m² la nuit, ".replace(".", ",") +
                        f"contre {prix_m2_median:.1f} €/m² en médiane".replace(".", ",")))

    n = len(avis)
    if n < 5:
        trouves.append((POINTS["peu_avis"], f"Trop peu d'avis pour se faire une idée ({n})"))
    else:
        rafale = max_en_7_jours(avis)
        if rafale / n >= 0.5:
            trouves.append((POINTS["rafale"], f"{rafale} avis sur {n} publiés en 7 jours"))
        copies = nb_copies(avis)
        if copies / n >= 0.2:
            trouves.append((POINTS["copies"], f"{copies} avis sur {n} presque identiques à un autre"))

    if n:
        alertes = int(textes.contient(avis["texte"], MOTS_ALERTE).sum())
        if alertes:
            nom = "avis emploie" if alertes == 1 else "avis emploient"
            trouves.append((POINTS["alerte"],
                            f"{alertes} {nom} un mot d'alerte (arnaque, annulé, trompeur…)"))

    contredites = [p["theme"].lower() for p in textes.promesses(logement["description"], avis)
                   if p["verdict"] == "Contredit"]
    if contredites:
        trouves.append((POINTS["promesse"],
                        "Promesse contredite par les avis : " + ", ".join(contredites)))
    return trouves


def evaluer(logements, avis):
    """Renvoie le score et les signaux de chaque logement, du plus bas au plus haut."""
    mediane = (logements["prix_nuit"] / logements["superficie_m2"]).median()
    lignes = []
    for i, logement in logements.iterrows():
        trouves = signaux(logement, avis_de(avis, i), mediane)
        score = max(0, 100 - sum(points for points, _ in trouves))
        lignes.append({"id_logement": i, "score": score, "signaux": trouves})
    return pd.DataFrame(lignes).set_index("id_logement").sort_values("score")


def niveau(score):
    """Traduit le score en mots."""
    if score == 100:
        return "Aucun signal"
    if score >= 80:  # À ADAPTER : seuils
        return "Signal faible"
    return "À vérifier" if score >= 50 else "Douteuse"
