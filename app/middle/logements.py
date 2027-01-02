"""MIDDLE : préparation et filtrage des logements."""

from back import base


def charger():
    """Renvoie les logements et leurs avis. Le numéro du logement devient l'index."""
    return base.get_logements().set_index("id_logement"), base.get_avis()


def filtrer(logements, note_min, prix_max, gare_max):
    """Applique les trois filtres. Une valeur inconnue n'exclut pas le logement."""
    garde = (
        (logements["note_moyenne"].fillna(10) >= note_min)
        & (logements["prix_nuit"].fillna(0) <= prix_max)
        & (logements["gare_dist_m"].fillna(0) <= gare_max)
    )
    return logements[garde]


def avis_de(avis, id_logement):
    """Garde les avis d'un seul logement."""
    return avis[avis["id_logement"] == id_logement]
