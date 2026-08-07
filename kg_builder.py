"""
kg_builder.py
-------------
Builds the CineGraph knowledge graph with NetworkX (no external database)
and can export it as a single, self-contained HTML file you can open
directly in a browser -- no server required.

Schema (mirrors the original Neo4j tutorial exactly):

    (Movie)-[:DIRECTED_BY]->(Director)
    (Movie)-[:HAS_GENRE]->(Genre)
    (Movie)-[:PRODUCED_BY]->(Company)

Node IDs are stable, prefixed strings (never a raw auto-increment ID),
so the same movie/director/genre/company always resolves to the same
node no matter how many times the graph is rebuilt:

    MOVIE::Inception
    DIRECTOR::Christopher Nolan
    GENRE::Sci-Fi
    COMPANY::Warner Bros.
"""

import json
import os
import networkx as nx

CLASS_COLORS = {
    "Movie": "#E8B84B",
    "Director": "#C24D4D",
    "Genre": "#3FA796",
    "Company": "#6C7FD8",
}
DEFAULT_COLOR = "#9AA0A6"


def movie_id(title: str) -> str:
    return f"MOVIE::{title}"


def director_id(name: str) -> str:
    return f"DIRECTOR::{name}"


def genre_id(name: str) -> str:
    return f"GENRE::{name}"


def company_id(name: str) -> str:
    return f"COMPANY::{name}"


def build_graph(movies: list[dict]) -> nx.DiGraph:
    G = nx.DiGraph()

    for m in movies:
        mid = movie_id(m["title"])
        G.add_node(mid, ClassName="Movie", Label=m["title"], Year=m["year"])

        did = director_id(m["director"])
        if did not in G:
            G.add_node(did, ClassName="Director", Label=m["director"])
        G.add_edge(mid, did, RelationName="DIRECTED_BY")

        for genre in m["genres"]:
            gid = genre_id(genre)
            if gid not in G:
                G.add_node(gid, ClassName="Genre", Label=genre)
            G.add_edge(mid, gid, RelationName="HAS_GENRE")

        for company in m["companies"]:
            cid = company_id(company)
            if cid not in G:
                G.add_node(cid, ClassName="Company", Label=company)
            G.add_edge(mid, cid, RelationName="PRODUCED_BY")

    return G


# ---------------------------------------------------------------------------
# HTML export -- a single self-contained file, opens directly in any browser
# ---------------------------------------------------------------------------

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>CineGraph &mdash; Knowledge Graph Viewer</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/vis-network/9.1.9/dist/vis-network.min.js"></script>
<style>
  :root {{
    --bg: #14110F;
    --panel: #1D1916;
    --panel-line: #322B24;
    --gold: #E8B84B;
    --ink: #F3ECE0;
    --muted: #A9A099;
  }}
  * {{ box-sizing: border-box; }}
  html, body {{ margin:0; padding:0; height:100%; background:var(--bg); font-family: 'Georgia', 'Times New Roman', serif; }}
  #filmstrip {{ height:10px; background-image: repeating-linear-gradient(90deg, #0a0908 0 8px, transparent 8px 20px); background-color:#000; }}
  #topbar {{ display:flex; align-items:center; gap:18px; padding:16px 24px; background:var(--panel); border-bottom:1px solid var(--panel-line); }}
  #topbar h1 {{ margin:0; font-size:22px; letter-spacing:0.06em; color:var(--gold); font-weight:normal; }}
  #topbar .tag {{ font-family: Helvetica, Arial, sans-serif; font-size:11px; letter-spacing:0.12em; text-transform:uppercase; color:var(--muted); }}
  #search {{ margin-left:auto; padding:8px 14px; border-radius:20px; border:1px solid var(--panel-line); background:#0f0d0b; color:var(--ink); width:240px; font-family: Helvetica, Arial, sans-serif; font-size:13px; }}
  #search:focus {{ outline:none; border-color:var(--gold); }}
  #legend {{ display:flex; gap:20px; flex-wrap:wrap; padding:10px 24px; background:#100E0C; font-family: Helvetica, Arial, sans-serif; font-size:12px; color:var(--muted); }}
  .swatch {{ display:inline-block; width:10px; height:10px; border-radius:50%; margin-right:6px; vertical-align:middle; }}
  #network {{ width:100%; height:calc(100% - 132px); }}
  #info {{ position:fixed; right:20px; top:150px; width:280px; background:var(--panel); color:var(--ink); border:1px solid var(--panel-line);
           border-radius:6px; padding:16px; font-family: Helvetica, Arial, sans-serif; font-size:13px; display:none; }}
  #info h3 {{ margin:0 0 8px 0; font-size:15px; font-family: Georgia, serif; color: var(--gold); }}
</style>
</head>
<body>
<div id="filmstrip"></div>
<div id="topbar">
  <h1>CineGraph</h1>
  <span class="tag">Knowledge Graph Viewer</span>
  <input id="search" placeholder="Find a movie, director, genre...">
</div>
<div id="legend">{legend_html}</div>
<div id="network"></div>
<div id="info"></div>
<div id="filmstrip"></div>

<script>
const nodesData = {nodes_json};
const edgesData = {edges_json};

const nodes = new vis.DataSet(nodesData);
const edges = new vis.DataSet(edgesData);
const container = document.getElementById('network');
const data = {{ nodes: nodes, edges: edges }};
const options = {{
  nodes: {{ shape: 'dot', font: {{ color: '#F3ECE0', size: 13, face: 'Helvetica' }}, borderWidth: 1.5 }},
  edges: {{ arrows: 'to', color: {{ color: '#4a433c', highlight: '#E8B84B' }}, font: {{ color: '#A9A099', size: 9, strokeWidth: 0, face: 'Helvetica' }}, smooth: {{ type: 'continuous' }} }},
  physics: {{ solver: 'forceAtlas2Based', forceAtlas2Based: {{ gravitationalConstant: -70, springLength: 110, avoidOverlap: 0.6 }}, stabilization: {{ iterations: 200 }} }},
  interaction: {{ hover: true, tooltipDelay: 100 }}
}};
const network = new vis.Network(container, data, options);

network.on("click", function(params) {{
  const info = document.getElementById('info');
  if (params.nodes.length > 0) {{
    const n = nodes.get(params.nodes[0]);
    info.style.display = 'block';
    info.innerHTML = '<h3>' + n.label + '</h3>' +
      '<div><b>Type:</b> ' + n.group + '</div>' +
      (n.title ? '<div style="margin-top:8px;color:#A9A099;">' + n.title.replace(/\\n/g,'<br>') + '</div>' : '');
  }} else {{
    info.style.display = 'none';
  }}
}});

document.getElementById('search').addEventListener('input', function(e) {{
  const q = e.target.value.toLowerCase().trim();
  if (!q) return;
  const match = nodesData.find(n => (n.label || '').toLowerCase().includes(q));
  if (match) {{
    network.selectNodes([match.id]);
    network.focus(match.id, {{ scale: 1.3, animation: true }});
  }}
}});
</script>
</body>
</html>
"""


def export_html(G: nx.DiGraph, out_path: str = "kg_viewer.html") -> str:
    nodes_json_list = []
    for node_id, attrs in G.nodes(data=True):
        class_name = attrs.get("ClassName", "Unknown")
        color = CLASS_COLORS.get(class_name, DEFAULT_COLOR)
        degree = G.degree(node_id)
        extra = f"Year: {attrs['Year']}" if attrs.get("Year") else class_name
        nodes_json_list.append({
            "id": node_id,
            "label": attrs.get("Label", node_id),
            "group": class_name,
            "color": color,
            "title": extra,
            "value": 12 + degree * 2,
        })

    edges_json_list = []
    for src, tgt, attrs in G.edges(data=True):
        edges_json_list.append({
            "from": src, "to": tgt,
            "label": attrs.get("RelationName", ""),
        })

    classes_present = sorted({a.get("ClassName", "Unknown") for _, a in G.nodes(data=True)},
                              key=lambda c: list(CLASS_COLORS.keys()).index(c) if c in CLASS_COLORS else 99)
    legend_html = "".join(
        f'<span><span class="swatch" style="background:{CLASS_COLORS.get(c, DEFAULT_COLOR)}"></span>{c}</span>'
        for c in classes_present
    )

    html = HTML_TEMPLATE.format(
        legend_html=legend_html,
        nodes_json=json.dumps(nodes_json_list),
        edges_json=json.dumps(edges_json_list),
    )
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    return out_path


if __name__ == "__main__":
    from data import MOVIES
    G = build_graph(MOVIES)
    path = export_html(G, "kg_viewer.html")
    print(f"Nodes: {G.number_of_nodes()}  Edges: {G.number_of_edges()}")
    print(f"Wrote {path}")
