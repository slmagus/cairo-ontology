import sys

from rdflib import Graph, Namespace
from rdflib.namespace import SH

from conftest import BAD, CAIRO, ROOT, VOCAB, load

sys.path.insert(0, str(ROOT / "scripts"))
from validate import validate_graph  # noqa: E402

EX = Namespace("https://example.org/")


def run(data: Graph):
    """Validate without RDFS inference (so rdfs:range can't mask wrong types);
    sh:class still follows rdfs:subClassOf because the ontology is mixed into the data graph."""
    conforms, report, _ = validate_graph(data)
    results = {(report.value(r, SH.focusNode), report.value(r, SH.resultPath),
                report.value(r, SH.resultSeverity))
               for r in report.subjects(SH.resultSeverity, None)}
    return conforms, results


def test_bad_fixture_fails_on_each_review_focus_case():
    conforms, results = run(load(BAD, with_airo=False))
    assert conforms is False
    assert (EX.riskNoDomain, CAIRO.mitDomain, SH.Violation) in results
    assert (EX.assessmentNoEval, CAIRO.usesEvaluation, SH.Violation) in results
    assert (EX.assessmentNoEval, CAIRO.assessmentDate, SH.Violation) in results
    assert (EX.capPointsAtNonRisk, CAIRO.enablesRisk, SH.Violation) in results


def test_missing_control_is_warning_only():
    conforms, results = run(load(with_airo=False, data="""
        @prefix cairo: <https://w3id.org/cairo#> .
        @prefix ex: <https://example.org/> .
        ex:lonelyRisk a cairo:AccidentRisk ;
            cairo:mitDomain cairo:MIT7_AISystemSafety ;
            cairo:causalEntity cairo:CausalEntity_AI ;
            cairo:causalIntent cairo:Intent_Unintentional ;
            cairo:causalTiming cairo:Timing_PostDeployment .
    """))
    assert conforms is True
    severities = {sev for focus, _, sev in results if focus == EX.lonelyRisk}
    assert severities == {SH.Warning}


def test_vocab_levels_are_ranked_and_conform():
    conforms, results = run(load(VOCAB, with_airo=False))
    assert conforms is True, results
    g = load(VOCAB, with_airo=False)
    ranks = sorted(int(r) for r in g.objects(None, CAIRO.levelRank))
    assert ranks == [0, 1, 2, 3, 4, 5]


def test_missing_causal_classification_is_violation():
    _, results = run(load(BAD, with_airo=False))
    for p in (CAIRO.causalEntity, CAIRO.causalIntent, CAIRO.causalTiming):
        assert (EX.riskNoCausal, p, SH.Violation) in results


def test_plain_airo_risk_used_by_cairo_is_checked():
    _, results = run(load(BAD, with_airo=False))
    assert (EX.plainAiroRisk, CAIRO.mitDomain, SH.Violation) in results


def test_undeclared_cairo_terms_are_violations():
    _, results = run(load(BAD, with_airo=False))
    focus = {f for f, _, sev in results if sev == SH.Violation}
    assert EX.typoRisk in focus and EX.typoRisk2 in focus
    # the typo'd class must be reported even though no other shape targets ex:typoRisk
    msgs = run_messages(load(BAD, with_airo=False))
    assert any("MisuseRsk" in m for m in msgs) and any("causalIntnet" in m for m in msgs)


def test_untyped_assessment_is_checked():
    _, results = run(load(BAD, with_airo=False))
    assert (EX.untypedAssessment, CAIRO.usesEvaluation, SH.Violation) in results
    assert (EX.untypedAssessment, CAIRO.assessmentDate, SH.Violation) in results


def run_messages(data):
    _, report, _ = validate_graph(data)
    return [str(m) for m in report.objects(None, SH.resultMessage)]
