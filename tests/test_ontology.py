import owlrl
from rdflib import OWL, RDF, RDFS, URIRef
from rdflib.namespace import SKOS

from conftest import AIRO, CAIRO, ONTOLOGY, load

DECLARED = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty)


def cairo_terms(g):
    return {s for t in DECLARED for s in g.subjects(RDF.type, t) if str(s).startswith(str(CAIRO))}


def test_ontology_declares_terms_and_imports_airo():
    g = load(ONTOLOGY, with_airo=False)
    assert len(cairo_terms(g)) >= 30
    assert (None, OWL.imports, URIRef("https://w3id.org/airo")) in g


def test_every_cairo_term_has_label_and_definition():
    g = load(ONTOLOGY, with_airo=False)
    missing = [t for t in cairo_terms(g)
               if g.value(t, RDFS.label) is None or g.value(t, SKOS.definition) is None]
    assert missing == []


def test_reuses_airo_hierarchy():
    g = load(ONTOLOGY, with_airo=False)
    assert (CAIRO.DangerousCapability, RDFS.subClassOf, AIRO.AICapability) in g
    assert (CAIRO.FrontierRisk, RDFS.subClassOf, AIRO.Risk) in g
    assert (CAIRO.MisuseRisk, RDFS.subClassOf, AIRO.Misuse) in g
    assert (CAIRO.enablesRisk, RDFS.subPropertyOf, AIRO.isRiskSourceFor) in g
    assert (CAIRO.amplifiesRisk, RDFS.subPropertyOf, AIRO.isRiskSourceFor) in g


def test_capability_enabling_risk_is_risk_source():
    g = load(ONTOLOGY, data="""
        @prefix cairo: <https://w3id.org/cairo#> .
        @prefix ex: <https://example.org/> .
        ex:cap a cairo:CyberOffenseCapability ; cairo:enablesRisk ex:risk .
        ex:risk a cairo:MisuseRisk .
    """)
    owlrl.DeductiveClosure(owlrl.RDFS_Semantics).expand(g)
    cap, risk = URIRef("https://example.org/cap"), URIRef("https://example.org/risk")
    assert (cap, RDF.type, AIRO.RiskSource) in g
    assert (cap, RDF.type, AIRO.AICapability) in g
    assert (risk, RDF.type, AIRO.Risk) in g
