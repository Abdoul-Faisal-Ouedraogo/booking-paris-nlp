# Projet NLP Text Mining : appartements Booking.com (région parisienne)

Projet M2 SISE, Université Lyon 2. Scraping des annonces et avis Booking.com, entrepôt de données DuckDB, analyse des textes, détection des annonces douteuses, application Streamlit déployée avec Docker.

## Structure

| Dossier | Contenu |
|---|---|
| `scraping/` | scripts qui récupèrent les annonces et les avis |
| `database/` | création du schéma en étoile, chargement des données |
| `analysis/` | NLP (sentiment, thèmes, mots-clés), score de crédibilité |
| `app/` | application Streamlit (`app/main.py`) |
| `data/` | base `booking.duckdb` (non versionnée, disponible sur le drive) |
| `rapport/` | sources LaTeX du rapport |

## Lancer l'application

Avec Docker :

```
docker build -t booking-nlp .
docker run -p 8501:8501 booking-nlp
```

Puis ouvrir http://localhost:8501.

Sans Docker :

```
pip install -r requirements.txt
streamlit run app/main.py
```
