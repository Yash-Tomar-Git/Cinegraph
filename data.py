# """
# data.py
# -------
# Static movie dataset for CineGraph. Replaces the TMDB-5000 CSV + Neo4j
# load step from the original tutorial with a small, hand-curated set of
# well-known films chosen specifically so that genres / directors /
# production companies overlap in interesting ways (needed for the
# recommender to have something meaningful to traverse).

# Each record:
#     title      : str
#     year       : int
#     genres     : list[str]
#     director   : str                (single director, matches the article)
#     companies  : list[str]          (production companies)
# """

# MOVIES = [
#     {"title": "Inception", "year": 2010, "genres": ["Sci-Fi", "Action", "Thriller"],
#      "director": "Christopher Nolan", "companies": ["Warner Bros.", "Legendary Pictures", "Syncopy"]},
#     {"title": "Interstellar", "year": 2014, "genres": ["Sci-Fi", "Drama", "Adventure"],
#      "director": "Christopher Nolan", "companies": ["Paramount", "Warner Bros.", "Legendary Pictures", "Syncopy"]},
#     {"title": "The Dark Knight", "year": 2008, "genres": ["Action", "Crime", "Drama"],
#      "director": "Christopher Nolan", "companies": ["Warner Bros.", "Legendary Pictures", "Syncopy"]},
#     {"title": "The Prestige", "year": 2006, "genres": ["Drama", "Mystery", "Sci-Fi"],
#      "director": "Christopher Nolan", "companies": ["Warner Bros.", "Touchstone Pictures", "Syncopy"]},
#     {"title": "Dunkirk", "year": 2017, "genres": ["Action", "War", "Drama"],
#      "director": "Christopher Nolan", "companies": ["Warner Bros.", "Syncopy"]},
#     {"title": "Oppenheimer", "year": 2023, "genres": ["Drama", "History", "Biography"],
#      "director": "Christopher Nolan", "companies": ["Universal Pictures", "Syncopy"]},

#     {"title": "Catch Me If You Can", "year": 2002, "genres": ["Crime", "Drama"],
#      "director": "Steven Spielberg", "companies": ["DreamWorks", "Amblin Entertainment"]},
#     {"title": "Saving Private Ryan", "year": 1998, "genres": ["War", "Drama"],
#      "director": "Steven Spielberg", "companies": ["DreamWorks", "Amblin Entertainment", "Paramount"]},
#     {"title": "Bridge of Spies", "year": 2015, "genres": ["Drama", "Thriller", "History"],
#      "director": "Steven Spielberg", "companies": ["DreamWorks", "Fox 2000 Pictures", "Amblin Entertainment"]},

#     {"title": "The Wolf of Wall Street", "year": 2013, "genres": ["Crime", "Drama", "Comedy"],
#      "director": "Martin Scorsese", "companies": ["Paramount", "Red Granite Pictures"]},
#     {"title": "Shutter Island", "year": 2010, "genres": ["Mystery", "Thriller", "Drama"],
#      "director": "Martin Scorsese", "companies": ["Paramount", "Phoenix Pictures"]},
#     {"title": "The Departed", "year": 2006, "genres": ["Crime", "Drama", "Thriller"],
#      "director": "Martin Scorsese", "companies": ["Warner Bros.", "Plan B Entertainment"]},
#     {"title": "Killers of the Flower Moon", "year": 2023, "genres": ["Crime", "Drama", "History"],
#      "director": "Martin Scorsese", "companies": ["Apple Studios", "Paramount"]},

#     {"title": "Forrest Gump", "year": 1994, "genres": ["Drama", "Romance"],
#      "director": "Robert Zemeckis", "companies": ["Paramount"]},
#     {"title": "Cast Away", "year": 2000, "genres": ["Drama", "Adventure"],
#      "director": "Robert Zemeckis", "companies": ["20th Century Fox", "DreamWorks", "ImageMovers"]},

#     {"title": "Good Will Hunting", "year": 1997, "genres": ["Drama"],
#      "director": "Gus Van Sant", "companies": ["Miramax", "Be Gentlemen Films"]},

#     {"title": "The Martian", "year": 2015, "genres": ["Sci-Fi", "Adventure", "Drama"],
#      "director": "Ridley Scott", "companies": ["20th Century Fox", "Scott Free Productions"]},
#     {"title": "Gladiator", "year": 2000, "genres": ["Action", "Drama", "Adventure"],
#      "director": "Ridley Scott", "companies": ["DreamWorks", "Universal Pictures", "Scott Free Productions"]},

#     {"title": "Blade Runner 2049", "year": 2017, "genres": ["Sci-Fi", "Drama", "Mystery"],
#      "director": "Denis Villeneuve", "companies": ["Warner Bros.", "Alcon Entertainment", "Scott Free Productions"]},
#     {"title": "Dune", "year": 2021, "genres": ["Sci-Fi", "Adventure", "Drama"],
#      "director": "Denis Villeneuve", "companies": ["Warner Bros.", "Legendary Pictures"]},
#     {"title": "Arrival", "year": 2016, "genres": ["Sci-Fi", "Drama", "Mystery"],
#      "director": "Denis Villeneuve", "companies": ["Paramount", "FilmNation Entertainment"]},

#     {"title": "La La Land", "year": 2016, "genres": ["Drama", "Romance", "Musical"],
#      "director": "Damien Chazelle", "companies": ["Summit Entertainment", "Black Label Media"]},
#     {"title": "Whiplash", "year": 2014, "genres": ["Drama", "Music"],
#      "director": "Damien Chazelle", "companies": ["Sony Pictures Classics", "Blumhouse Productions"]},

#     {"title": "Mad Max: Fury Road", "year": 2015, "genres": ["Action", "Adventure", "Sci-Fi"],
#      "director": "George Miller", "companies": ["Warner Bros.", "Village Roadshow Pictures"]},
# ]


"""
Extract structured movie info from the TMDB 5000 movies dataset.

Produces a list of dicts like:
[{"title": "Avatar", "year": 2009, "genres": ["Action", "Adventure", "Fantasy", "Science Fiction"],
  "director": "James Cameron", "companies": ["Ingenious Film Partners", ...]}, ...]

NOTE: tmdb_5000_movies.csv does NOT contain director info.
Director lives in tmdb_5000_credits.csv (in the 'crew' JSON column, job == "Director").
If you have that file too, put it alongside this script (or update CREDITS_PATH below)
and directors will be merged in automatically. Otherwise "director" will be None.
"""

import ast
import json
import pandas as pd

MOVIES_PATH = "/data/Translation/MovieRecommender/tmdb_5000_movies.csv"
CREDITS_PATH = "/data/Translation/MovieRecommender/tmdb_5000_credits.csv"# optional, set to None if you don't have it


def parse_json_list(raw, key="name"):
    """Safely parse TMDB's stringified list-of-dicts columns."""
    if pd.isna(raw):
        return []
    try:
        items = json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        try:
            items = ast.literal_eval(raw)
        except (ValueError, SyntaxError):
            return []
    return [item.get(key) for item in items if key in item]


def get_director(crew_raw):
    if pd.isna(crew_raw):
        return None
    try:
        crew = json.loads(crew_raw)
    except (json.JSONDecodeError, TypeError):
        try:
            crew = ast.literal_eval(crew_raw)
        except (ValueError, SyntaxError):
            return None
    for member in crew:
        if member.get("job") == "Director":
            return member.get("name")
    return None


def load_movies(director_name="Christopher Nolan", movies_path=MOVIES_PATH, credits_path=CREDITS_PATH):
    df = pd.read_csv(movies_path)

    df["genres_list"] = df["genres"].apply(lambda x: parse_json_list(x, "name"))
    df["companies_list"] = df["production_companies"].apply(lambda x: parse_json_list(x, "name"))
    df["year"] = pd.to_datetime(df["release_date"], errors="coerce").dt.year

    director_map = {}
    if credits_path:
        try:
            credits_df = pd.read_csv(credits_path)
            credits_df["director"] = credits_df["crew"].apply(get_director)
            # credits file usually has 'movie_id' matching movies' 'id'
            id_col = "movie_id" if "movie_id" in credits_df.columns else "id"
            director_map = dict(zip(credits_df[id_col], credits_df["director"]))
        except FileNotFoundError:
            pass  # no credits file available, directors will be None

    # Add director column
    df["director"] = df["id"].map(director_map)

    # Filter by director
    if director_name:
        df = df[df["director"] == director_name]
        
    records = []
    for _, row in df.iterrows():
        year = int(row["year"]) if pd.notna(row["year"]) else None
        records.append({
            "title": row["title"],
            "year": year,
            "genres": row["genres_list"],
            "director": row["director"],
            "companies": row["companies_list"],
        })
    return records


# Module-level variable so this can be imported elsewhere as:
#   from data import MOVIES
MOVIES = load_movies(director_name="Martin Scorsese")


if __name__ == "__main__":
    # Example: filter to Christopher Nolan films, like the sample in the request
    # nolan_films = [m for m in MOVIES if m["director"] == "Christopher Nolan"]
    # print(json.dumps(nolan_films, indent=2))

    print(f"\nTotal movies extracted: {len(MOVIES)}")
