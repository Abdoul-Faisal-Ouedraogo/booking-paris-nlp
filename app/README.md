# Interface Streamlit

Quatre pages : Carte, Fiche d'un logement, Comparer, Crédibilité.
Les logements, les prix et les avis affichés sont fictifs, en attendant l'entrepôt.

## Lancer

Depuis la racine du dépôt :

```bash
python -m pip install streamlit plotly pandas scikit-learn duckdb
python app/scripts/creer_demo.py
python -m streamlit run app/main.py
```

`creer_demo.py` crée `data/demo.duckdb`. Ce fichier n'est pas publié sur GitHub.

## Organisation

| Dossier | Couche | Rôle |
|---|---|---|
| `main.py`, `front/` | Front end | Menu et pages |
| `middle/` | Middle | Filtres, analyse des textes, score de crédibilité |
| `back/base.py` | Back end | Toutes les requêtes SQL (DuckDB) |
| `scripts/creer_demo.py` | Outil | Base fictive |
| `static/` et `.streamlit/` (à la racine) | Réglages | Police et couleurs |

## Brancher l'entrepôt

1. Placer `booking.duckdb` dans `data/`.
2. Modifier `CHEMIN_BASE` dans `app/back/base.py`.
3. Adapter les requêtes du même fichier aux tables de l'entrepôt.
   Les colonnes attendues sont décrites dans `SCHEMA` (`scripts/creer_demo.py`).

## Limites connues

- Les thèmes reposent sur des listes de mots français (`middle/textes.py`) :
  « pas propre » est compté à tort comme favorable.
- Les seuils et les points du score de crédibilité sont à valider en équipe.

Police Archivo : licence OFL, voir `static/archivo-LICENSE.txt`.
