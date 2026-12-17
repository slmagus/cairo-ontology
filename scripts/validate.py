"""Validate CAIRO data against the CAIRO SHACL shapes.

Usage:
    python scripts/validate.py                 # validates examples/frontier-examples.ttl
    python scripts/validate.py my-data.ttl ... # validates your own Turtle files

Exit code: 0 if the data conforms (warnings allowed), 1 if any violation is found.
"""
import sys
from pathlib import Path

from pyshacl import validate as shacl_validate
from rdflib import Graph

ROOT = Path(__file__).resolve().parent.parent
BACKGROUND = [ROOT / "imports" / "airo.ttl", ROOT / "ontology" / "cairo.ttl", ROOT / "ontology" / "cairo-vocab.ttl"]
SHAPES = ROOT / "shapes" / "cairo-shapes.ttl"
DEFAULT_DATA = [ROOT / "examples" / "frontier-examples.ttl"]


def validate_graph(data: Graph):
    """Return (conforms, report_graph, report_text).

    The ontology, AIRO and vocab are merged into the data graph and validated WITHOUT RDFS
    inference: sh:class still follows rdfs:subClassOf, but rdfs:range can't hide wrong types."""
    merged = Graph()
    for p in BACKGROUND:
        merged.parse(p, format="turtle")
    merged += data
    shapes = Graph().parse(SHAPES, format="turtle")
    return shacl_validate(merged, shacl_graph=shapes, inference="none", allow_warnings=True,
                          advanced=True)


def main(argv: list[str]) -> int:
    paths = [Path(a) for a in argv] or DEFAULT_DATA
    data = Graph()
    for p in paths:
        data.parse(p, format="turtle")
    conforms, _, text = validate_graph(data)
    print(text)
    return 0 if conforms else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
