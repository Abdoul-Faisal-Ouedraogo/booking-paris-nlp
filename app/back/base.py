"""BACK END : accès à la base. Tout le SQL du projet se trouve ici."""

from pathlib import Path

import duckdb
import pandas as pd

# parents[2] = racine du dépôt (back/ -> app/ -> racine).
# À ADAPTER : remplacez demo.duckdb par booking.duckdb quand l'entrepôt sera prêt.
CHEMIN_BASE = Path(__file__).resolve().parents[2] / "data" / "demo.duckdb"


def est_demo():
    """Indique si l'application lit la base fictive."""
    return CHEMIN_BASE.name == "demo.duckdb"


def lire(sql, params=()):
    """Exécute une requête SQL et renvoie le résultat dans un tableau pandas."""
    if not CHEMIN_BASE.exists():
        raise FileNotFoundError(f"Base introuvable : {CHEMIN_BASE}")

    # read_only : l'application lit la base, elle ne peut pas la modifier.
    con = duckdb.connect(str(CHEMIN_BASE), read_only=True)
    try:
        return con.execute(sql, params).df()
    finally:
        con.close()  # exécuté même si la requête échoue


def get_logements():
    """Renvoie un logement par ligne, avec sa note moyenne et son nombre d'avis."""
    # LEFT JOIN conserve aussi les logements qui n'ont aucun avis.
    return lire("""
        SELECT l.*, AVG(a.note) AS note_moyenne, COUNT(a.id_avis) AS nb_avis
        FROM dim_logement AS l
        LEFT JOIN fait_avis AS a ON a.id_logement = l.id_logement
        GROUP BY ALL
        ORDER BY l.nom
    """)


def get_avis():
    """Renvoie tous les avis, du plus récent au plus ancien."""
    avis = lire("""
        SELECT id_avis, id_logement, date_avis, note, texte
        FROM fait_avis
        ORDER BY date_avis DESC, id_avis
    """)
    avis["date_avis"] = pd.to_datetime(avis["date_avis"])
    avis["texte"] = avis["texte"].fillna("")
    return avis


def get_lieux():
    """Renvoie les gares et les sites touristiques."""
    return lire("SELECT nom, type, latitude, longitude FROM dim_lieu")
