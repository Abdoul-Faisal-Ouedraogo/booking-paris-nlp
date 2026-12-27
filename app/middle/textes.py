"""MIDDLE : analyse des textes. Chaque résultat s'explique par des mots."""

import re

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

# À ADAPTER : début des mots qui signalent un thème, en positif et en négatif.
# "calme" repère aussi "calmes" ; "silenc" repère "silence" et "silencieux".
THEMES = {
    "Propreté": (["propre", "impeccable"], ["sale", "poussière"]),
    "Calme": (["calme", "silenc"], ["bruit", "bruyant"]),
    "Accueil": (["chaleureu", "sympathique", "accueillant"],
                ["injoignable", "aucune réponse", "accueil froid"]),
    "Emplacement": (["proche", "bien situé", "proximité", "deux pas"],
                    ["loin", "trajet long", "mal desservi"]),
    "Confort": (["confortable", "spacieu", "bien équipé"],
                ["inconfortable", "trop petit", "en panne", "étroit"]),
}

# À ADAPTER : mots trop courants pour être utiles, liste à compléter.
MOTS_VIDES = [
    "au", "aux", "avec", "bien", "ce", "ces", "cette", "dans", "de", "des", "deux", "du", "elle", "en",
    "est", "et", "il", "je", "jusqu", "la", "le", "les", "mais", "ne", "nos", "nous", "on",
    "ou", "par", "pas", "pour", "que", "qui", "sous", "sur", "tout", "très", "trop", "un",
    "une", "vous",
]


def contient(textes, debuts):
    """Indique, pour chaque texte, s'il contient l'une des expressions."""
    # \b = début de mot : "confortable" n'est pas repéré dans "inconfortable".
    motif = r"\b(?:" + "|".join(re.escape(d) for d in debuts) + ")"
    return textes.str.contains(motif, case=False, regex=True)


def bilan_themes(avis):
    """Compte, par thème, les avis favorables et défavorables."""
    lignes = []
    for theme, (positifs, negatifs) in THEMES.items():
        favorables = int(contient(avis["texte"], positifs).sum())
        defavorables = int(contient(avis["texte"], negatifs).sum())
        total = favorables + defavorables
        lignes.append({
            "theme": theme,
            "favorables": favorables,
            "defavorables": defavorables,
            "part_favorable": 100 * favorables / total if total else None,
        })
    return pd.DataFrame(lignes)


def promesses(description, avis):
    """Compare les qualités annoncées dans la description avec les avis."""
    bilan = bilan_themes(avis).set_index("theme")
    lignes = []
    for theme, (positifs, _) in THEMES.items():
        if not contient(pd.Series([description or ""]), positifs).iloc[0]:
            continue  # l'annonce ne promet rien sur ce thème
        b = bilan.loc[theme]
        total = b["favorables"] + b["defavorables"]
        if total < 3:  # À ADAPTER : trop peu d'avis pour conclure
            verdict = "À vérifier"
        elif b["part_favorable"] >= 70:
            verdict = "Confirmé"
        elif b["part_favorable"] < 40:
            verdict = "Contredit"
        else:
            verdict = "Avis partagés"
        lignes.append({
            "theme": theme, "verdict": verdict,
            "favorables": int(b["favorables"]), "total": int(total),
        })
    return lignes


def mots_et_notes(avis, n=5, minimum=4):
    """Écart de note entre les avis qui contiennent un mot et les autres.

    Un écart de -2 signifie que les avis contenant ce mot sont notés
    2 points plus bas, en moyenne, que les avis qui ne le contiennent pas.
    """
    lignes = []
    mots_par_avis = avis["texte"].str.lower().str.findall(r"[^\W\d_]{3,}").map(set)
    vocabulaire = set().union(*mots_par_avis) - set(MOTS_VIDES)
    for mot in sorted(vocabulaire):
        present = mots_par_avis.map(lambda mots: mot in mots)
        if minimum <= present.sum() < len(avis):
            ecart = avis.loc[present, "note"].mean() - avis.loc[~present, "note"].mean()
            lignes.append({"mot": mot, "ecart": ecart, "nb_avis": int(present.sum())})
    if not lignes:
        return pd.DataFrame(columns=["mot", "ecart", "nb_avis"])
    df = pd.DataFrame(lignes).sort_values("ecart")
    return pd.concat([df[df["ecart"] < 0].head(n), df[df["ecart"] > 0].tail(n)])


def mots_distinctifs(avis, ids, n=6):
    """Mots qui distinguent chaque logement des autres (TF-IDF)."""
    # Un document = tous les avis d'un logement.
    documents = [" ".join(avis.loc[avis["id_logement"] == i, "texte"]) for i in ids]
    modele = TfidfVectorizer(stop_words=MOTS_VIDES, token_pattern=r"[^\W\d_]{3,}")
    try:
        poids = modele.fit_transform(documents).toarray()
    except ValueError:  # aucun mot exploitable
        return {i: [] for i in ids}
    mots = modele.get_feature_names_out()
    # On retire le poids moyen des autres logements : reste ce qui est propre à chacun.
    resultat = {}
    for ligne, i in enumerate(ids):
        autres = [k for k in range(len(ids)) if k != ligne]
        ecart = poids[ligne] - poids[autres].mean(axis=0)
        meilleurs = ecart.argsort()[::-1][:n]
        resultat[i] = [mots[k] for k in meilleurs if ecart[k] > 0]
    return resultat
