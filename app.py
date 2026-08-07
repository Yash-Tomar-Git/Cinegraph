"""
app.py
------
Streamlit frontend for CineGraph. Same UI structure as the original
tutorial (search box -> dropdown -> tabs for Combined / Genre / Director
/ Company), talking to the local FastAPI backend.

Run with:
    streamlit run app.py

(Make sure `uvicorn main:app --reload` is running first, in another
terminal, so this has an API to call.)
"""

import os
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="CineGraph", page_icon="🎬", layout="centered")
st.title("🎬 CineGraph Movie Recommender")
st.caption("Graph-traversal recommendations — genre, director, and production company signals. No ML training required.")

with st.expander("View the knowledge graph"):
    st.write(f"Open the interactive graph directly: [{API_URL}/graph]({API_URL}/graph)")
    st.write("Or open `kg_viewer.html` from the project folder directly in your browser — no server needed.")

search_query = st.text_input("Search for a movie", placeholder="e.g. Inception, Dune, Gladiator...")

movie_selected = None
if search_query:
    try:
        res = requests.get(f"{API_URL}/movies/search", params={"q": search_query}, timeout=5)
        suggestions = res.json().get("results", [])
    except requests.exceptions.ConnectionError:
        st.error(f"Can't reach the API at {API_URL}. Is `uvicorn main:app --reload` running?")
        suggestions = []

    if suggestions:
        movie_selected = st.selectbox("Select a movie", suggestions)
    else:
        st.info("No movies matched that search.")

if movie_selected:
    detail = requests.get(f"{API_URL}/movies/{movie_selected}", timeout=5).json()
    st.subheader(f"{detail['title']} ({detail.get('year', '—')})")
    st.write(f"**Director:** {detail.get('director', '—')}")
    st.write(f"**Genres:** {', '.join(detail.get('genres', []))}")
    st.write(f"**Production companies:** {', '.join(detail.get('companies', []))}")

    st.divider()

    tab1, tab2, tab3, tab4 = st.tabs(["⭐ Combined", "🎭 By Genre", "🎬 By Director", "🏢 By Company"])

    with tab1:
        res = requests.get(f"{API_URL}/recommend", params={"movie": movie_selected}, timeout=5)
        recs = res.json().get("recommendations", [])
        if not recs:
            st.write("No connected movies found yet — try another title.")
        for i, rec in enumerate(recs, 1):
            st.write(f"**{i}. {rec['title']}** — total score: {rec['total_score']}")
            st.caption(
                f"genre +{rec['genre_score']} · director +{rec['director_score']} · company +{rec['company_score']}"
            )
            explain = requests.get(
                f"{API_URL}/explain", params={"movie_a": movie_selected, "movie_b": rec["title"]}, timeout=5
            ).json()
            bits = []
            if explain.get("shared_director"):
                bits.append(f"same director ({explain['shared_director'][0]})")
            if explain.get("shared_genres"):
                bits.append(f"shares {', '.join(explain['shared_genres'])}")
            if explain.get("shared_companies"):
                bits.append(f"shares {', '.join(explain['shared_companies'])}")
            if bits:
                st.caption("Why: " + "; ".join(bits))
            st.divider()

    with tab2:
        for i, rec in enumerate(requests.get(f"{API_URL}/recommend/genre", params={"movie": movie_selected}, timeout=5).json(), 1):
            st.write(f"**{i}.** {rec['title']} — {rec['score']} shared genre(s)")

    with tab3:
        for i, rec in enumerate(requests.get(f"{API_URL}/recommend/director", params={"movie": movie_selected}, timeout=5).json(), 1):
            st.write(f"**{i}.** {rec['title']} — same director")

    with tab4:
        for i, rec in enumerate(requests.get(f"{API_URL}/recommend/company", params={"movie": movie_selected}, timeout=5).json(), 1):
            st.write(f"**{i}.** {rec['title']} — {rec['score']} shared companies")
