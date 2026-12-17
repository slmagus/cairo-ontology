from pathlib import Path

import pytest
from rdflib import Graph, Namespace

ROOT = Path(__file__).resolve().parent.parent
CAIRO = Namespace("https://w3id.org/cairo#")
AIRO = Namespace("https://w3id.org/airo#")

AIRO_FILE = ROOT / "imports" / "airo.ttl"
ONTOLOGY = ROOT / "ontology" / "cairo.ttl"
VOCAB = ROOT / "ontology" / "cairo-vocab.ttl"
SHAPES = ROOT / "shapes" / "cairo-shapes.ttl"
EXAMPLES = ROOT / "examples" / "frontier-examples.ttl"
BAD = ROOT / "tests" / "fixtures" / "bad.ttl"
QUERIES = ROOT / "queries"


def load(*paths, data: str | None = None, with_airo: bool = True) -> Graph:
    """Load the given Turtle files (plus AIRO by default) into one graph."""
    g = Graph()
    if with_airo:
        g.parse(AIRO_FILE, format="turtle")
    for p in paths:
        g.parse(p, format="turtle")
    if data:
        g.parse(data=data, format="turtle")
    return g


@pytest.fixture
def graph():
    return load
