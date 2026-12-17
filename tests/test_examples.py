import owlrl
from rdflib import RDF, Literal, Namespace
from rdflib.namespace import DCTERMS
from rdflib.namespace import SH

from conftest import CAIRO, EXAMPLES, ONTOLOGY, QUERIES, VOCAB, load
from test_shapes import run

CX = Namespace("https://w3id.org/cairo/examples#")


def query(name):
    g = load(ONTOLOGY, VOCAB, EXAMPLES)
    return list(g.query((QUERIES / name).read_text(encoding="utf-8")))


def test_examples_have_no_violations():
    conforms, results = run(load(EXAMPLES, with_airo=False))
    violations = [r for r in results if r[2] == SH.Violation]
    assert conforms is True and violations == []


def test_every_example_individual_is_marked_illustrative():
    g = load(EXAMPLES, with_airo=False)
    sources = set(g.subjects(RDF.type, DCTERMS.BibliographicResource))
    subjects = {s for s in g.subjects() if str(s).startswith(str(CX))} - sources
    unmarked = [s for s in subjects if (s, CAIRO.isIllustrative, Literal(True)) not in g]
    assert len(subjects) >= 20 and unmarked == []
    # real, citable sources must NOT be flagged as invented
    assert sources and not any((s, CAIRO.isIllustrative, None) in g for s in sources)


def test_mit_source_title_is_exact():
    g = load(EXAMPLES, with_airo=False)
    assert str(g.value(CX.MITRiskRepository, DCTERMS.title)) == (
        "The AI Risk Repository: A Comprehensive Meta-Review, Database, and Taxonomy of Risks "
        "From Artificial Intelligence")


def test_risk_severity_does_not_make_risks_consequences():
    from conftest import AIRO
    g = load(ONTOLOGY, VOCAB, EXAMPLES)
    owlrl.DeductiveClosure(owlrl.RDFS_Semantics).expand(g)
    assert (CX.BioweaponMisuse, CAIRO.riskSeverity, None) in g
    assert (CX.BioweaponMisuse, RDF.type, AIRO.Consequence) not in g
    assert (CX.BioweaponMisuse, RDF.type, AIRO.Impact) not in g


def test_cq1_risks_enabled_by_capability():
    rows = query("cq1-risks-enabled-by-capability.rq")
    assert (CX.BioProtocolUplift, CAIRO.enablesRisk, CX.BioweaponMisuse) in [tuple(r)[:3] for r in rows]


def test_cq2_controls_for_risk():
    rows = {(r.risk, r.control) for r in query("cq2-controls-for-risk.rq")}
    assert (CX.SelfExfiltration, CX.WeightSecurity) in rows


def test_cq3_precursor_chains_are_transitive():
    rows = {(r.capability, r.precursor) for r in query("cq3-precursor-chains.rq")}
    # direct: AutonomousReplication -> CyberIntrusion, StrategicDeception -> SelfKnowledge
    assert (CX.AutonomousReplication, CX.CyberIntrusion) in rows
    assert (CX.StrategicDeception, CX.SelfKnowledge) in rows
    # transitive: AutonomousReplication -> StrategicDeception -> SelfKnowledge
    assert (CX.AutonomousReplication, CX.SelfKnowledge) in rows


def test_cq4_only_crossed_thresholds():
    rows = {(r.system, r.threshold) for r in query("cq4-thresholds-crossed.rq")}
    assert rows == {(CX.ExampleFrontierModel, CX.CyberCriticalThreshold)}


def test_cq5_unmitigated_risks():
    rows = {r.risk for r in query("cq5-unmitigated-risks.rq")}
    assert rows == {CX.PowerConcentration}


EXTRA = """
@prefix cairo: <https://w3id.org/cairo#> .
@prefix airo: <https://w3id.org/airo#> .
@prefix ex: <https://example.org/> .
ex:eliminatedRisk a cairo:AccidentRisk ;
    cairo:mitDomain cairo:MIT7_AISystemSafety ; cairo:causalEntity cairo:CausalEntity_AI ;
    cairo:causalIntent cairo:Intent_Unintentional ; cairo:causalTiming cairo:Timing_PreDeployment .
ex:removeFeature a cairo:OrganisationalControl ; airo:eliminatesRiskConcept ex:eliminatedRisk .
ex:doubleTyped a cairo:MisuseRisk , cairo:FrontierRisk .
"""


def test_eliminating_control_counts_as_control():
    _, results = run(load(with_airo=False, data=EXTRA))
    assert not any(f == Namespace("https://example.org/").eliminatedRisk for f, _, _ in results)
    g = load(ONTOLOGY, VOCAB, EXAMPLES, data=EXTRA)
    rows = [r.risk for r in g.query((QUERIES / "cq5-unmitigated-risks.rq").read_text(encoding="utf-8"))]
    assert Namespace("https://example.org/").eliminatedRisk not in rows


def test_cq5_rows_are_distinct():
    g = load(ONTOLOGY, VOCAB, EXAMPLES, data=EXTRA)
    rows = [r.risk for r in g.query((QUERIES / "cq5-unmitigated-risks.rq").read_text(encoding="utf-8"))]
    assert len(rows) == len(set(rows))


def test_misuse_risk_explains_airo_misuse_difference():
    from rdflib.namespace import SKOS
    g = load(ONTOLOGY, with_airo=False)
    note = str(g.value(CAIRO.MisuseRisk, SKOS.scopeNote) or "")
    assert "airo:Misuse" in note and "intended purpose" in note
