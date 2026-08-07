"""
recommender.py
---------------
Pure-Python replacement for the Cypher queries in the original tutorial.
Same scoring logic, same three signals (genre, director, company), same
combined weighting -- just graph traversal over an in-memory NetworkX
graph instead of round-tripping to a Neo4j server.

    Signal            Weight   Cypher equivalent (for reference)
    ---------------   ------   --------------------------------------
    Shared Genre        +1     (m)-[:HAS_GENRE]->(g)<-[:HAS_GENRE]-(o)
    Shared Director      +2     (m)-[:DIRECTED_BY]->(d)<-[:DIRECTED_BY]-(o)
    Shared Company       +1     (m)-[:PRODUCED_BY]->(c)<-[:PRODUCED_BY]-(o)
"""

from collections import Counter
import networkx as nx

from kg_builder import build_graph, movie_id
from data import MOVIES

DIRECTOR_WEIGHT = 2
GENRE_WEIGHT = 1
COMPANY_WEIGHT = 1


class CineGraphEngine:
    def __init__(self, movies: list[dict] | None = None):
        self.G = build_graph(movies if movies is not None else MOVIES)

    # -------------------------------------------------------------- lookup
    def search(self, query: str, limit: int = 10) -> list[str]:
        """Substring, case-insensitive search over movie titles."""
        q = query.lower().strip()
        titles = [
            attrs["Label"] for _, attrs in self.G.nodes(data=True)
            if attrs.get("ClassName") == "Movie" and q in attrs["Label"].lower()
        ]
        return sorted(titles)[:limit]

    def get_movie(self, title: str) -> dict | None:
        mid = movie_id(title)
        if mid not in self.G:
            return None
        attrs = self.G.nodes[mid]
        genres, director, companies = [], None, []
        for _, tgt, data in self.G.out_edges(mid, data=True):
            rel = data.get("RelationName")
            label = self.G.nodes[tgt]["Label"]
            if rel == "HAS_GENRE":
                genres.append(label)
            elif rel == "DIRECTED_BY":
                director = label
            elif rel == "PRODUCED_BY":
                companies.append(label)
        return {
            "title": attrs["Label"], "year": attrs.get("Year"),
            "genres": genres, "director": director, "companies": companies,
        }

    def list_movies(self) -> list[str]:
        return sorted(
            attrs["Label"] for _, attrs in self.G.nodes(data=True)
            if attrs.get("ClassName") == "Movie"
        )

    # ----------------------------------------------------- shared-signal count
    def _shared_counts(self, title: str, relation: str) -> Counter:
        """
        For the given movie, walk out to every node it reaches via `relation`,
        then walk back in to every OTHER movie that reaches the same node via
        the same relation. Mirrors the Cypher pattern:
            (m)-[:REL]->(x)<-[:REL]-(other)
        """
        mid = movie_id(title)
        counts: Counter = Counter()
        if mid not in self.G:
            return counts
        for _, attr_node, data in self.G.out_edges(mid, data=True):
            if data.get("RelationName") != relation:
                continue
            for other, _, data2 in self.G.in_edges(attr_node, data=True):
                if data2.get("RelationName") == relation and other != mid:
                    counts[other] += 1
        return counts

    def _to_ranked_list(self, counts: Counter, limit: int) -> list[dict]:
        ranked = sorted(counts.items(), key=lambda kv: (-kv[1], self.G.nodes[kv[0]]["Label"]))
        return [
            {"title": self.G.nodes[node]["Label"], "score": score}
            for node, score in ranked[:limit]
        ]

    # ------------------------------------------------------------ signals
    def recommend_by_genre(self, title: str, limit: int = 10) -> list[dict]:
        return self._to_ranked_list(self._shared_counts(title, "HAS_GENRE"), limit)

    def recommend_by_director(self, title: str, limit: int = 10) -> list[dict]:
        return self._to_ranked_list(self._shared_counts(title, "DIRECTED_BY"), limit)

    def recommend_by_company(self, title: str, limit: int = 10) -> list[dict]:
        return self._to_ranked_list(self._shared_counts(title, "PRODUCED_BY"), limit)

    # ------------------------------------------------------------ combined
    def recommend_combined(self, title: str, limit: int = 10) -> list[dict]:
        mid = movie_id(title)
        if mid not in self.G:
            return []

        genre_c = self._shared_counts(title, "HAS_GENRE")
        director_c = self._shared_counts(title, "DIRECTED_BY")
        company_c = self._shared_counts(title, "PRODUCED_BY")

        all_others = set(genre_c) | set(director_c) | set(company_c)
        rows = []
        for other in all_others:
            g, d, c = genre_c.get(other, 0), director_c.get(other, 0), company_c.get(other, 0)
            total = g * GENRE_WEIGHT + d * DIRECTOR_WEIGHT + c * COMPANY_WEIGHT
            rows.append({
                "title": self.G.nodes[other]["Label"],
                "total_score": total,
                "genre_score": g * GENRE_WEIGHT,
                "director_score": d * DIRECTOR_WEIGHT,
                "company_score": c * COMPANY_WEIGHT,
            })
        rows.sort(key=lambda r: (-r["total_score"], r["title"]))
        return rows[:limit]

    # -------------------------------------------------------------- explain
    def explain(self, title_a: str, title_b: str) -> dict:
        """What, specifically, connects two movies? Used for the 'why was
        this recommended' explanation the article calls out as a KG strength."""
        a, b = movie_id(title_a), movie_id(title_b)
        if a not in self.G or b not in self.G:
            return {}

        def neighbors_by_rel(mid, rel):
            return {self.G.nodes[t]["Label"] for _, t, d in self.G.out_edges(mid, data=True)
                    if d.get("RelationName") == rel}

        shared = {}
        for rel, key in [("HAS_GENRE", "shared_genres"), ("DIRECTED_BY", "shared_director"),
                          ("PRODUCED_BY", "shared_companies")]:
            overlap = neighbors_by_rel(a, rel) & neighbors_by_rel(b, rel)
            if overlap:
                shared[key] = sorted(overlap)
        return shared


if __name__ == "__main__":
    engine = CineGraphEngine()
    print(f"Loaded {len(engine.list_movies())} movies, "
          f"{engine.G.number_of_nodes()} nodes, {engine.G.number_of_edges()} edges\n")

    demo = "Inception"
    print(f"--- Combined recommendations for {demo} ---")
    for r in engine.recommend_combined(demo, limit=5):
        print(r)

    print(f"\n--- Why 'The Dark Knight' was recommended for {demo} ---")
    print(engine.explain(demo, "The Dark Knight"))
