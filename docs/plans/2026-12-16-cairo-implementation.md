# CAIRO Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build an OWL 2 ontology, extending AIRO, that links frontier/superintelligent AI capabilities to the risks they enable, the thresholds that trigger controls, and the evaluations that measure them. It ships with SHACL shapes, example data and automated validation.

**Architecture:** Turtle files in four layers: ontology (classes and properties), vocab (SKOS individuals), shapes (SHACL) and examples. A pytest suite loads them together with a vendored copy of AIRO. It runs pySHACL with RDFS inference and answers SPARQL competency queries. A known-bad fixture must fail validation.

**Tech Stack:** Turtle / OWL 2 / SKOS / SHACL; Python 3.14, rdflib, pyshacl, pytest in `.venv`.

**Spec:** `docs/design/2026-12-16-ai-capability-risk-ontology-design.md`

## Global Constraints

- Namespace `https://w3id.org/cairo#`, prefix `cairo:`. Flagged as a placeholder in the README.
- Never define a cairo term where AIRO has one. Reuse `airo:Risk`, `airo:RiskSource`, `airo:AICapability`, `airo:RiskControl`, `airo:mitigatesRiskConcept`, `airo:detectsRiskConcept`, `airo:hasSeverity`, `airo:hasLikelihood`, `airo:hasCapability`, `airo:isDevelopedBy`, `airo:AISystem`, `airo:GPAIModel`, `airo:Stakeholder`.
- Every cairo class and property has `rdfs:label` and `skos:definition`.
- Example individuals are labelled illustrative (`cairo:isIllustrative true`). No real lab thresholds or real model scores.
- AIRO is vendored at `imports/airo.ttl` (CC BY 4.0) and its attribution is kept.

## Review Focus

1. A risk with no MIT domain or causal classification. A SHACL violation is expected (Task 2, `bad.ttl`).
2. An assessment with no evaluation or no date. Expect a violation (Task 2).
3. `enablesRisk` pointing at something that isn't a risk. Expect a violation (Task 2).
4. A capability that enables a risk should be inferred to be an `airo:RiskSource`. Expect it to hold under RDFS inference (Task 1 test).
5. A risk with no control. Expect a *warning*, not a violation, so that real gaps show up without blocking (Task 2).

---

### Task 1: Tooling + ontology core

**Files:** create `requirements.txt` (rdflib, pyshacl, pytest), `imports/airo.ttl`, `ontology/cairo.ttl`, `tests/conftest.py`, `tests/test_ontology.py`

**Interfaces:** Produces the fixture `graph(*paths) -> rdflib.Graph` in `conftest.py`, which loads the given Turtle files plus AIRO. It also produces every class and property listed in the design doc's "Key modelling decisions":
- classes `DangerousCapability` (subclasses Autonomy, CyberOffense, CBRNUplift, Persuasion, AIRandD, SituationalAwareness, Deception), `FrontierRisk` (subclasses MisuseRisk, MisalignmentRisk, LossOfControlRisk, AccidentRisk, StructuralRisk), `CapabilityThreshold`, `Evaluation`, `CapabilityAssessment`, `SafetyFramework`, control subclasses
- properties `enablesRisk`, `amplifiesRisk`, `dependsOnCapability`, `thresholdFor`, `triggersControl`, `measuresCapability`, `assessedSystem`, `assessedCapability`, `assessedLevel`, `usesEvaluation`, `assessmentDate`, `hasCapabilityTier`, `mitDomain`, `causalEntity`, `causalIntent`, `causalTiming`, `hasTimeHorizon`, `evidencedBy`, `isIllustrative`

- [ ] Test `test_every_cairo_term_has_label_and_definition`, and `test_capability_enabling_risk_is_risk_source`, which checks for the inferred `airo:RiskSource` via a SPARQL `rdfs:subPropertyOf*` + `rdfs:domain` query. Run it and watch it fail.
- [ ] Write `cairo.ttl`. Run the tests and confirm they pass.

### Task 2: Vocab, shapes, bad fixture

**Files:** create `ontology/cairo-vocab.ttl`, `shapes/cairo-shapes.ttl`, `tests/fixtures/bad.ttl`, `tests/test_shapes.py`

- Vocab: CapabilityTier {Narrow, GeneralPurpose, Frontier, AGI, ASI}; CapabilityLevel {None, Low, Moderate, High, Critical, Superhuman}; the 7 MIT domains; CausalEntity {Human, AI, Other}; Intent {Intentional, Unintentional, Other}; Timing {PreDeployment, PostDeployment, Other}; Severity {Low, Moderate, High, Catastrophic, Existential} as `airo:Severity`; Likelihood {Remote, Unlikely, Possible, Likely} as `airo:Likelihood`; TimeHorizon {NearTerm, MidTerm, LongTerm}.
- Shapes: FrontierRisk has exactly 1 mitDomain, at most 1 of each causal dimension, at most 1 severity, and ≥1 incoming mitigation (Warning). CapabilityAssessment has exactly 1 system, capability, level and date, plus ≥1 evaluation. CapabilityThreshold has exactly 1 thresholdFor and 1 level. `enablesRisk` / `amplifiesRisk` values are `airo:Risk`. Evaluation has ≥1 measuresCapability.
- [ ] Tests: `test_bad_fixture_fails` checks that each Review Focus case 1–3 appears in the results. `test_missing_control_is_warning_only`. Run them and confirm they fail.
- [ ] Write the files. Run the tests and confirm they pass.

### Task 3: Examples + competency queries

**Files:** create `examples/frontier-examples.ttl`, `queries/cq1-risks-enabled-by-capability.rq`, `cq2-controls-for-risk.rq`, `cq3-precursor-chains.rq`, `cq4-thresholds-crossed.rq`, `cq5-unmitigated-risks.rq`, `tests/test_examples.py`

- About 20 illustrative entities: 7 capabilities, 6 risks, 6 controls, 3 evaluations, 2 thresholds, 1 fictional system plus an assessment that crosses a threshold, and sources (AIRO paper, MIT Repository arXiv 2408.12622, DeepMind arXiv 2403.13793, METR common elements).
- [ ] Tests: `test_examples_conform` checks there are no Violations. Each CQ returns ≥1 row, and cq4 returns the fictional system. Run them and confirm they fail.
- [ ] Write the files. Run the tests and confirm they pass.

### Task 4: README + validate script

**Files:** create `scripts/validate.py` (the CLI: loads everything, prints the SHACL report, exits non-zero on violation) and `README.md` (purpose, how it relates to AIRO and MIT, a Mermaid diagram, how to validate, the placeholder-namespace note).

- [ ] Run `python scripts/validate.py` and expect "Conforms: True". Run the full `pytest` suite and expect it to pass.
