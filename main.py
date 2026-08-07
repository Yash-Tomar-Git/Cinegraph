"""
main.py
-------
FastAPI backend for CineGraph. Same endpoints as the original tutorial
(/recommend, /movies/search) plus a couple of small additions
(/movies/{title}, /explain, /graph) -- but backed by the in-memory
NetworkX graph in recommender.py instead of a Neo4j server. No .env,
no database credentials, nothing to stand up before you can run it.

Run with:
    uvicorn main:app --reload

Docs at:
    http://localhost:8000/docs
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from recommender import CineGraphEngine

app = FastAPI(title="CineGraph API", description="Movie recommendations via graph traversal, no ML training required.")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

engine = CineGraphEngine()


class Recommendation(BaseModel):
    title: str
    score: int


class CombinedRecommendation(BaseModel):
    title: str
    total_score: int
    genre_score: int
    director_score: int
    company_score: int


@app.get("/movies/search")
def search_movies(q: str):
    return {"results": engine.search(q)}


@app.get("/movies")
def list_movies():
    return {"movies": engine.list_movies()}


@app.get("/movies/{title}")
def movie_detail(title: str):
    movie = engine.get_movie(title)
    if not movie:
        raise HTTPException(status_code=404, detail=f"Movie '{title}' not found")
    return movie


@app.get("/recommend/genre", response_model=list[Recommendation])
def recommend_genre(movie: str, limit: int = 10):
    if not engine.get_movie(movie):
        raise HTTPException(status_code=404, detail=f"Movie '{movie}' not found")
    return engine.recommend_by_genre(movie, limit)


@app.get("/recommend/director", response_model=list[Recommendation])
def recommend_director(movie: str, limit: int = 10):
    if not engine.get_movie(movie):
        raise HTTPException(status_code=404, detail=f"Movie '{movie}' not found")
    return engine.recommend_by_director(movie, limit)


@app.get("/recommend/company", response_model=list[Recommendation])
def recommend_company(movie: str, limit: int = 10):
    if not engine.get_movie(movie):
        raise HTTPException(status_code=404, detail=f"Movie '{movie}' not found")
    return engine.recommend_by_company(movie, limit)


@app.get("/recommend")
def combined_recommendations(movie: str, limit: int = 10):
    if not engine.get_movie(movie):
        raise HTTPException(status_code=404, detail=f"Movie '{movie}' not found")
    results = engine.recommend_combined(movie, limit)
    return {"movie": movie, "recommendations": results}


@app.get("/explain")
def explain(movie_a: str, movie_b: str):
    if not engine.get_movie(movie_a) or not engine.get_movie(movie_b):
        raise HTTPException(status_code=404, detail="One or both movies not found")
    return engine.explain(movie_a, movie_b)


@app.get("/graph", response_class=HTMLResponse)
def graph_view():
    """Serves the interactive knowledge graph viewer directly in the browser."""
    with open("kg_viewer.html", "r", encoding="utf-8") as f:
        return f.read()
