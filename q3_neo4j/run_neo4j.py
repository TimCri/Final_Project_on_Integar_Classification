#!/usr/bin/env python3
"""Question 3: load the graph, run every query and save the results.

Connects to the Docker database from `make neo4j-up` by default. Set NEO4J_URI,
NEO4J_USER and NEO4J_PASSWORD to use another server.
"""
import csv
import os
import re
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
from neo4j import GraphDatabase
from neo4j.exceptions import ServiceUnavailable

HERE = Path(__file__).resolve().parent
OUT = HERE / "output"
COLOURS = {"Integer": "#8ecae6", "Prime": "#ffb703", "Category": "#b7e4c7"}


def statements(path):
    """Yield (name, statement) for each ;-terminated statement in a file."""
    for block in path.read_text(encoding="utf-8").split(";\n"):
        name = re.search(r"^// name: (\w+)", block, re.M)
        code = "\n".join(l for l in block.splitlines() if not l.strip().startswith("//"))
        if code.strip():
            yield (name.group(1) if name else None), code.strip()


def connect():
    driver = GraphDatabase.driver(
        os.environ.get("NEO4J_URI", "bolt://localhost:7687"),
        auth=(os.environ.get("NEO4J_USER", "neo4j"),
              os.environ.get("NEO4J_PASSWORD", "integers369")))
    for _ in range(45):  # a new container needs a few seconds to start
        try:
            driver.verify_connectivity()
            return driver
        except ServiceUnavailable:
            time.sleep(2)
    raise SystemExit(
        "Cannot reach Neo4j. Open Docker Desktop, run `make neo4j-up`, then try again.\n"
        "To use Neo4j Aura instead, set NEO4J_URI, NEO4J_USER and NEO4J_PASSWORD.")


def show(value):
    return ", ".join(map(str, value)) if isinstance(value, list) else str(value)


def print_table(name, keys, rows):
    cells = [[show(v) for v in row] for row in rows]
    widths = [max(len(k), *(len(r[i]) for r in cells)) if cells else len(k)
              for i, k in enumerate(keys)]
    line = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    print(f"\n{name}\n{line}")
    print("|" + "|".join(f" {k:<{w}} " for k, w in zip(keys, widths)) + "|")
    print(line)
    for row in cells:
        print("|" + "|".join(f" {v:<{w}} " for v, w in zip(row, widths)) + "|")
    print(line)


def draw(paths, filename):
    """Draw the graph returned by Neo4j: classes, integers and primes in columns."""
    graph, columns = nx.DiGraph(), {"Category": {}, "Integer": {}, "Prime": {}}
    for path in paths:
        for rel in path.relationships:
            ends = []
            for node in (rel.start_node, rel.end_node):
                label = next(iter(node.labels))
                key = node.get("value", node.get("name"))
                columns[label][key] = (label, key)
                ends.append((label, key))
            graph.add_edge(*ends, text=str(rel.get("exponent", "")), kind=rel.type)
    position = {}
    for x, label in enumerate(columns):
        keys = sorted(columns[label])
        for i, key in enumerate(keys):
            position[(label, key)] = (x, -(i + 0.5) / len(keys))
    plt.figure(figsize=(11, 7))
    for label in columns:
        nx.draw_networkx_nodes(graph, position, nodelist=list(columns[label].values()),
                               node_color=COLOURS[label], edgecolors="#333333",
                               node_size=3600 if label == "Category" else 1300)
    nx.draw_networkx_labels(graph, position, {n: n[1] for n in graph}, font_size=9)
    for kind, colour in (("HAS_FACTOR", "#555555"), ("BELONGS_TO", "#2d6a4f")):
        nx.draw_networkx_edges(
            graph, position, edge_color=colour,
            node_size=4000 if kind == "BELONGS_TO" else 1600,
            edgelist=[(a, b) for a, b, d in graph.edges(data=True) if d["kind"] == kind])
    nx.draw_networkx_edge_labels(
        graph, position, label_pos=0.76, font_size=9,
        edge_labels={(a, b): d["text"] for a, b, d in graph.edges(data=True) if d["text"]})
    for x, title in enumerate(["Category\n(BELONGS_TO)", "Integer",
                               "Prime\n(HAS_FACTOR, labelled with exponent)"]):
        plt.text(x, 0.06, title, ha="center", fontweight="bold")
    plt.xlim(-0.3, 2.3)
    plt.ylim(-1.02, 0.16)
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(filename, dpi=160)
    plt.close()


def main():
    OUT.mkdir(exist_ok=True)
    with connect() as driver, driver.session() as session:
        for _, code in statements(HERE / "load.cypher"):
            session.run(code).consume()
        counts = session.run(
            "MATCH (x) WHERE x:Integer OR x:Prime OR x:Category "
            "RETURN labels(x)[0] AS label, count(*) AS nodes ORDER BY label")
        print_table("nodes_loaded", ["label", "nodes"], [r.values() for r in counts])

        for name, code in statements(HERE / "queries.cypher"):
            result = session.run(code)
            keys, records = result.keys(), list(result)
            if name == "graph":
                draw([r["path"] for r in records], OUT / "graph.png")
                print("\nGraph drawn from the database: q3_neo4j/output/graph.png")
            else:
                print_table(name, keys, [r.values() for r in records])

        rows = session.run("MATCH (i:Integer)-[:BELONGS_TO]->(c:Category) "
                           "RETURN i.value AS n, c.name AS class ORDER BY n, class")
        with open(OUT / "results.csv", "w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["n", "class"])
            writer.writerows(r.values() for r in rows)


if __name__ == "__main__":
    main()
