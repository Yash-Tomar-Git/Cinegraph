# CineGraph

<img width="971" height="751" alt="image" src="https://github.com/user-attachments/assets/44dca712-90a2-42b8-a472-fe5c1caa20ad" />

A pure-Python re-implementation of the "Movie Recommender Using a Knowledge
Graph" tutorial (Neo4j + FastAPI + Streamlit), with **Neo4j replaced by an
in-memory NetworkX graph** — no external database, no cloud signup, no
credentials to manage. Same graph schema, same scoring logic, same API
shape, same Streamlit UI.

## What changed vs. the original tutorial

| Original                        | Here                                      |
|----------------------------------|--------------------------------------------|
| Neo4j AuraDB (cloud database)     | NetworkX `DiGraph` (in-memory, pure Python) |
| Cypher queries                    | Python graph traversal (`recommender.py`)   |
| TMDB 5000 CSV                     | Small hand-curated dataset (`data.py`)      |
| `.env` with DB credentials        | Nothing to configure                        |
| —                                  | Standalone HTML knowledge-graph viewer      |

The graph shape is identical:

```
(Movie)-[:DIRECTED_BY]->(Director)
(Movie)-[:HAS_GENRE]->(Genre)
(Movie)-[:PRODUCED_BY]->(Company)
```

...and the scoring is identical: +1 per shared genre, +2 for a shared
director, +1 per shared production company, summed into a combined score.

## Files

- `data.py` — the movie dataset
- `kg_builder.py` — builds the graph with NetworkX; also exports the standalone HTML viewer
- `recommender.py` — `CineGraphEngine`: graph traversal replacing the Cypher queries
- `main.py` — FastAPI backend (same endpoint shape as the original tutorial, plus `/graph`)
- `app.py` — Streamlit frontend
- `kg_viewer.html` — **pre-built, self-contained HTML graph viewer — open directly in any browser, no server needed**

## Running it

```bash
pip install -r requirements.txt
```

**View the knowledge graph — no server required:**

Just open `kg_viewer.html` directly in your browser (double-click it, or `open kg_viewer.html`).
Click a node to see its details; use the search box to jump to a movie/director/genre/company.

**Run the full app (API + UI):**

Two terminals:

```bash
# Terminal 1
uvicorn main:app --reload

# Terminal 2
streamlit run app.py
```

Streamlit opens at `http://localhost:8501`, the API docs are at
`http://localhost:8000/docs`, and the graph viewer is also served live at
`http://localhost:8000/graph`.

## Regenerating the graph viewer

If you edit `data.py`, rebuild the HTML file with:

```bash
python kg_builder.py
```

## Extending it

Adding a new signal (e.g. actors, like your parts-KG diagnostic-edge
pattern) means: add the field to `data.py`, add one `G.add_edge(...)` call
in `kg_builder.build_graph()`, and one new `_shared_counts(title, "ACTED_IN")`
call in `recommender.py`. No schema migration, no Cypher to rewrite —
that's the LPG-in-Python tradeoff in practice.
