"""Crée data/demo.duckdb, une base fictive pour développer sans attendre le scraping.

Les logements, prix et avis sont inventés. Les gares et les sites existent,
mais leurs coordonnées sont approximatives.
Ce script n'écrit que dans demo.duckdb : il ne touche jamais à la vraie base.
Lancement, depuis la racine du dépôt : python app/scripts/creer_demo.py
"""

import math
import random
from datetime import date, timedelta
from pathlib import Path

import duckdb

CHEMIN_DEMO = Path(__file__).resolve().parents[2] / "data" / "demo.duckdb"

# À ADAPTER : les noms de tables et de colonnes, à fixer avec l'équipe.
SCHEMA = """
DROP TABLE IF EXISTS fait_avis;
DROP TABLE IF EXISTS dim_logement;
DROP TABLE IF EXISTS dim_lieu;

CREATE TABLE dim_logement (
    id_logement    INTEGER PRIMARY KEY,
    nom            TEXT NOT NULL,
    quartier       TEXT,
    arrondissement INTEGER,
    latitude       DOUBLE,
    longitude      DOUBLE,
    superficie_m2  DOUBLE,
    prix_nuit      DOUBLE,
    description    TEXT,
    gare_proche    TEXT,
    gare_dist_m    INTEGER,
    site_proche    TEXT,
    site_dist_m    INTEGER
);

CREATE TABLE dim_lieu (
    id_lieu   INTEGER PRIMARY KEY,
    nom       TEXT NOT NULL,
    type      TEXT NOT NULL,       -- 'gare' ou 'site'
    latitude  DOUBLE,
    longitude DOUBLE
);

CREATE TABLE fait_avis (
    id_avis     INTEGER PRIMARY KEY,
    id_logement INTEGER NOT NULL REFERENCES dim_logement(id_logement),
    date_avis   DATE,
    note        DOUBLE,
    texte       TEXT
);
"""

LIEUX = [
    ("Saint-Paul", "gare", 48.8553, 2.3610),
    ("Abbesses", "gare", 48.8844, 2.3385),
    ("Bastille", "gare", 48.8531, 2.3692),
    ("Jacques Bonsergent", "gare", 48.8708, 2.3610),
    ("Cluny - La Sorbonne", "gare", 48.8510, 2.3440),
    ("Place de Clichy", "gare", 48.8835, 2.3273),
    ("Belleville", "gare", 48.8722, 2.3767),
    ("Montparnasse", "gare", 48.8422, 2.3210),
    ("La Motte-Picquet - Grenelle", "gare", 48.8490, 2.2985),
    ("Bercy", "gare", 48.8402, 2.3795),
    ("Buttes Chaumont", "gare", 48.8785, 2.3815),
    ("Place d'Italie", "gare", 48.8312, 2.3555),
    ("Tour Eiffel", "site", 48.8584, 2.2945),
    ("Louvre", "site", 48.8606, 2.3376),
    ("Notre-Dame", "site", 48.8530, 2.3499),
    ("Sacré-Cœur", "site", 48.8867, 2.3431),
    ("Arc de Triomphe", "site", 48.8738, 2.2950),
    ("Musée d'Orsay", "site", 48.8600, 2.3266),
    ("Centre Pompidou", "site", 48.8607, 2.3522),
]

# nom, quartier, arrondissement, latitude, longitude, m², prix, nombre d'avis,
# chances d'un commentaire positif (propreté, calme, accueil, emplacement, confort),
# description de l'annonce
LOGEMENTS = [
    ("Studio des Rosiers", "Marais", 4, 48.8575, 2.3590, 24, 145, 32,
     (.9, .3, .8, .95, .6), "Studio propre et lumineux, à deux pas du métro Saint-Paul."),
    ("Atelier de la Butte", "Montmartre", 18, 48.8860, 2.3400, 35, 160, 28,
     (.8, .8, .9, .9, .5), "Ancien atelier au calme, belle vue sur les toits, bien situé."),
    ("Loft du Faubourg", "Bastille", 11, 48.8535, 2.3715, 48, 190, 30,
     (.8, .1, .7, .9, .8), "Loft spacieux et très calme, proche du métro Bastille."),
    ("Rive du Canal", "Canal Saint-Martin", 10, 48.8720, 2.3650, 40, 150, 26,
     (.7, .5, .8, .85, .7), "Appartement confortable au bord du canal, quartier animé."),
    ("Deux-pièces Sorbonne", "Quartier latin", 5, 48.8490, 2.3470, 30, 170, 24,
     (.5, .5, .4, .95, .3), "Deux-pièces bien situé et propre, au cœur du Quartier latin."),
    ("Cour des Batignolles", "Batignolles", 17, 48.8870, 2.3190, 42, 135, 22,
     (.95, .95, .9, .6, .85), "Appartement sur cour, silencieux et confortable."),
    ("Terrasse de Belleville", "Belleville", 20, 48.8710, 2.3850, 38, 105, 25,
     (.6, .4, .85, .6, .6), "Grande terrasse, accueil chaleureux, quartier vivant."),
    ("Studio Gaîté", "Montparnasse", 14, 48.8400, 2.3240, 20, 98, 27,
     (.7, .6, .6, .85, .2), "Studio pratique et propre, proche de la gare Montparnasse."),
    ("Vue Tour Grenelle", "Grenelle", 15, 48.8490, 2.2900, 60, 62, 14,
     None, "Superbe appartement de luxe, très calme, métro à deux pas."),
    ("Duplex de Bercy", "Bercy", 12, 48.8380, 2.3840, 55, 165, 21,
     (.9, .7, .7, .7, .95), "Duplex spacieux et confortable, proche du métro Bercy."),
    ("Nid des Buttes", "Buttes-Chaumont", 19, 48.8800, 2.3900, 45, 58, 4,
     None, "Bel appartement."),
    ("Maison des Cailles", "Butte-aux-Cailles", 13, 48.8275, 2.3510, 50, 140, 0,
     None, "Petite maison au calme, propre et confortable."),
]

THEMES = ["propreté", "calme", "accueil", "emplacement", "confort"]

# Pour chaque thème : phrases positives, puis phrases négatives.
PHRASES = {
    "propreté": (
        ["Logement très propre", "Ménage impeccable", "Draps et salle de bain propres"],
        ["Salle de bain sale", "Beaucoup de poussière sous le lit", "Cuisine sale à l'arrivée"]),
    "calme": (
        ["Nuits très calmes", "Chambre silencieuse côté cour", "Quartier calme le soir"],
        ["Beaucoup de bruit la nuit", "Rue bruyante jusqu'à deux heures",
         "On entend le bruit des voisins"]),
    "accueil": (
        ["Accueil chaleureux", "Hôte sympathique et disponible", "Hôte accueillant, bons conseils"],
        ["Hôte injoignable à l'arrivée", "Aucune réponse à nos messages", "Accueil froid"]),
    "emplacement": (
        ["Métro tout proche", "Très bien situé pour visiter", "Commerces et restaurants à proximité"],
        ["Assez loin du centre", "Trajet long pour visiter", "Quartier mal desservi"]),
    "confort": (
        ["Lit confortable", "Appartement spacieux", "Cuisine bien équipée"],
        ["Lit inconfortable", "Studio trop petit", "Chauffage en panne", "Escalier étroit"]),
}

AVIS_COPIES = [
    "Superbe appartement, séjour parfait, je recommande vivement",
    "Superbe appartement, séjour parfait, je recommande vraiment vivement",
    "Appartement superbe, séjour parfait, je recommande vivement",
]
AVIS_ALERTE = [
    "Arnaque, l'adresse n'existe pas",
    "Réservation annulée la veille, aucun remboursement",
    "Photos trompeuses, le logement ne correspond pas",
    "Séjour correct mais hôte injoignable",
]


def distance_m(lat1, lon1, lat2, lon2):
    """Distance à vol d'oiseau en mètres (formule de haversine)."""
    lat1, lon1, lat2, lon2 = map(math.radians, (lat1, lon1, lat2, lon2))
    a = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * 6_371_000 * math.asin(math.sqrt(a))


def lieu_proche(lat, lon, type_lieu):
    """Renvoie le nom et la distance du lieu le plus proche."""
    distances = [(distance_m(lat, lon, l[2], l[3]), l[0]) for l in LIEUX if l[1] == type_lieu]
    distance, nom = min(distances)
    return nom, round(distance)


def avis_ordinaires(hasard, nombre, chances):
    """Invente des avis dont la note suit la part de commentaires positifs."""
    avis = []
    for _ in range(nombre):
        phrases, positifs = [], 0
        for i in hasard.sample(range(len(THEMES)), k=3):
            positif = hasard.random() < chances[i]
            positifs += positif
            phrases.append(hasard.choice(PHRASES[THEMES[i]][0 if positif else 1]))
        note = min(10, max(1, 4 + 5 * positifs / 3 + hasard.uniform(-0.8, 1)))
        jour = date(2025, 1, 1) + timedelta(days=hasard.randrange(700))
        avis.append((jour.isoformat(), round(note), ". ".join(phrases) + "."))
    return avis


def avis_suspects(nom, nombre):
    """Invente les deux cas douteux qui servent à tester le score."""
    if nom == "Vue Tour Grenelle":  # avis presque identiques, postés en quelques jours
        return [((date(2026, 11, 2) + timedelta(days=i // 3)).isoformat(), 10,
                 AVIS_COPIES[i % 3]) for i in range(nombre)]
    return [((date(2026, 9, 5) + timedelta(days=12 * i)).isoformat(), note, texte)
            for i, (note, texte) in enumerate(zip([1, 2, 3, 6], AVIS_ALERTE))][:nombre]


def main():
    hasard = random.Random(7)  # même graine = mêmes données à chaque lancement
    CHEMIN_DEMO.parent.mkdir(exist_ok=True)
    con = duckdb.connect(str(CHEMIN_DEMO))
    try:
        con.execute(SCHEMA)
        con.executemany(
            "INSERT INTO dim_lieu VALUES (?, ?, ?, ?, ?)",
            [(n, *lieu) for n, lieu in enumerate(LIEUX, 1)])
        id_avis = 0
        for i, (nom, quartier, arr, lat, lon, m2, prix, nb, chances, texte) in enumerate(LOGEMENTS, 1):
            con.execute(
                "INSERT INTO dim_logement VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (i, nom, quartier, arr, lat, lon, m2, prix, texte,
                 *lieu_proche(lat, lon, "gare"), *lieu_proche(lat, lon, "site")))
            avis = avis_ordinaires(hasard, nb, chances) if chances else avis_suspects(nom, nb)
            for un_avis in avis:
                id_avis += 1
                con.execute("INSERT INTO fait_avis VALUES (?, ?, ?, ?, ?)", (id_avis, i, *un_avis))
    finally:
        con.close()
    print(f"Base de démo créée : {CHEMIN_DEMO}")


if __name__ == "__main__":
    main()
