# Capability-Aware AI Risk Ontology (CAIRO) — Design

Status: approved in conversation on 2026-12-16 ("proceed with AIRO design").

## Intent

Existing AI-risk ontologies (AIRO, IBM Risk Atlas Nexus, AEGIS) model compliance-style
risks for deployed AI systems. Frontier-safety work (lab safety frameworks, dangerous-capability
evals, catastrophic-pathway papers) describes a *capability → risk → threshold → mitigation*
chain, but only in prose. CAIRO puts that chain into a machine-readable form and builds on AIRO,
so it works with existing tooling and fits into the AIRO / DPV ecosystem.

## Goals

- Model **dangerous capabilities** (autonomy, cyber offense, CBRN uplift, persuasion,
  AI R&D / self-improvement, situational awareness, deception) as first-class things that
  **enable** or **amplify** risks.
- Model **frontier risks** (misuse, misalignment, loss of control, accidents, structural), each
  classified with the **MIT AI Risk Repository** causal taxonomy (entity, intent, timing) and
  domain.
- Model **capability thresholds** that trigger **controls**, and **evaluations** that measure
  capabilities, plus dated **capability assessments** of specific systems.
- Represent capability tiers up to **superintelligence (ASI)**.
- Provide **provenance**: any claim can point to the source that backs it.
- Make it checkable: SHACL shapes, example data, competency queries, a validation script.

## Non-goals

- Not a complete catalogue of every AI risk. The MIT Repository already does that; we link to it.
- Not a likelihood or probability model. Likelihood and severity are categorical labels.
- No claims about real labs' actual thresholds or real models' scores. Example data is
  illustrative and labelled as such.

## Anti-goals

- Inventing a parallel vocabulary where AIRO already has a term.
- Asserting contested empirical claims as facts without an `evidencedBy` source.

## Approaches considered

1. **Extend AIRO (chosen).** Reuse `airo:Risk`, `airo:RiskSource`, `airo:AICapability`,
   `airo:RiskControl` and `airo:mitigatesRiskConcept`. Severity on a risk uses `cairo:riskSeverity`, because AIRO's `hasSeverity` has a Consequence/Impact domain (a fix from the final review), and add a
   thin layer of frontier-specific terms. *Trade-off:* this inherits AIRO's EU-AI-Act framing, but
   AIRO's core risk model is generic enough.
2. **Standalone OWL from scratch.** Simpler to read, but it reinvents AIRO and can't be combined
   with AIRO, DPV or Risk Atlas data.
3. **LinkML schema (like Risk Atlas Nexus).** Good for code generation, but the user asked for an
   ontology, and LinkML can be generated from OWL later if needed.

## Key modelling decisions

- `cairo:enablesRisk` and `cairo:amplifiesRisk` are subproperties of `airo:isRiskSourceFor`.
  A capability that enables a risk is therefore inferred to be an `airo:RiskSource`, and
  AIRO-aware tools see it as one with no extra work.
- `cairo:DangerousCapability` ⊑ `airo:AICapability`. It has one subclass per capability domain.
- `cairo:FrontierRisk` ⊑ `airo:Risk`. `cairo:MisuseRisk` is also ⊑ `airo:Misuse`.
- `cairo:dependsOnCapability` (capability → capability) models precursor chains, for example
  self-exfiltration needs both cyber and situational-awareness capabilities.
- `cairo:CapabilityAssessment` is a reified, dated observation: system × capability × level,
  measured by evaluation(s). Systems don't directly "have" a level, because levels change over time.
- MIT taxonomy values are SKOS concepts: 7 domains, 3 causal dimensions.
- Controls use `airo:RiskControl`, with cairo subclasses (technical, security, governance,
  organisational) and `cairo:triggersControl` from thresholds.

## Deliverables

- `ontology/cairo.ttl`: OWL 2 ontology that imports AIRO.
- `ontology/cairo-vocab.ttl`: SKOS concept schemes and named individuals (tiers, levels, MIT
  taxonomy, severities, likelihoods, time horizons).
- `shapes/cairo-shapes.ttl`: SHACL shapes.
- `examples/frontier-examples.ttl`: about 20 illustrative entities.
- `queries/*.rq`: competency questions as SPARQL.
- `scripts/validate.py` and `tests/`: parse, SHACL-validate, and run queries. A known-bad file must fail.
- `README.md` with a Mermaid diagram.

## Left to the builder (my calls, flagged)

- Namespace: `https://w3id.org/cairo#` is a **placeholder**. It must be registered at w3id.org
  (or swapped) before publication.
- AIRO is vendored locally (CC BY 4.0, attribution kept) so validation works offline.
- Python + rdflib + pySHACL for tooling, in a project-local virtual environment.
