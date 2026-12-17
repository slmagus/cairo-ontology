# CAIRO: Capability-Aware AI Risk Ontology

CAIRO is an OWL 2 ontology for reasoning about **frontier and superintelligent AI**: the
**dangerous capabilities** such systems may have, the **risks** those capabilities enable or
amplify, the **thresholds** at which controls are required, and the **evaluations** and dated
**assessments** that measure capabilities.

It extends [AIRO](https://w3id.org/airo) (the AI Risk Ontology, CC BY 4.0) rather than replacing
it, and classifies risks with the [MIT AI Risk Repository](https://airisk.mit.edu/) taxonomies.

> **Status:** v0.1.0 draft. Registration of `https://w3id.org/cairo` is **pending**
> ([perma-id/w3id.org#7566](https://github.com/perma-id/w3id.org/pull/7566)). Until it's merged,
> use the files at <https://slmagus.github.io/cairo-ontology/>. Note that a 2025 computer-vision
> paper also uses the acronym CAIRO (arXiv 2504.16117).

## Why

Existing AI-risk ontologies (AIRO, IBM's Risk Atlas Nexus, AEGIS) focus on compliance risks of
deployed systems. Frontier-safety work describes a **capability → risk → threshold → control**
chain, but only in prose. CAIRO makes that chain queryable.

## Model

```mermaid
graph LR
  Cap["cairo:DangerousCapability<br/>⊑ airo:AICapability"]
  Risk["cairo:FrontierRisk<br/>⊑ airo:Risk"]
  Ctrl["airo:RiskControl<br/>(technical / security / governance / organisational)"]
  Thr[cairo:CapabilityThreshold]
  Eval[cairo:Evaluation]
  Asmt[cairo:CapabilityAssessment]
  Sys["airo:AISystem / airo:AIModel"]
  FW[cairo:SafetyFramework]
  MIT["MIT domain + causal<br/>(SKOS concepts)"]

  Cap -- "enablesRisk / amplifiesRisk<br/>⊑ airo:isRiskSourceFor" --> Risk
  Cap -- dependsOnCapability --> Cap
  Ctrl -- "airo:mitigatesRiskConcept<br/>airo:detectsRiskConcept" --> Risk
  Thr -- thresholdFor --> Cap
  Thr -- triggersControl --> Ctrl
  Thr -- definedIn --> FW
  Eval -- measuresCapability --> Cap
  Asmt -- assessedSystem --> Sys
  Asmt -- assessedCapability --> Cap
  Asmt -- usesEvaluation --> Eval
  Risk -- "mitDomain / causalEntity /<br/>causalIntent / causalTiming" --> MIT
```

**Key points:**
- **Capabilities that enable risks are risk sources.** `enablesRisk` and `amplifiesRisk` are subproperties of `airo:isRiskSourceFor`, so any capability that enables a risk is inferred to be an `airo:RiskSource`. AIRO tools see it as one without extra work.
- **Capability types:** autonomy, cyber offense, CBRN uplift, persuasion, AI R&D, situational awareness and deception.
- **Risk types:** misuse (also `airo:Misuse`), misalignment, loss of control, accident and structural.
- **Assessments are dated records.** Each one says that a given system showed a given level of a capability, measured by named evaluations. Ordered levels (None → Superhuman, via `cairo:levelRank`) let a query decide whether a threshold has been crossed.
- **Severity:** risks carry a summary `cairo:riskSeverity`. AIRO's `airo:hasSeverity` belongs on an `airo:Consequence`/`airo:Impact`, which you can still add for detail.
- **Capability tiers** run Narrow → General-purpose → Frontier → AGI → ASI.
- **Sources.** Any statement can cite a source with `cairo:evidencedBy`.

## Files

| Path | What |
|---|---|
| `ontology/cairo.ttl` | Classes and properties (imports AIRO) |
| `ontology/cairo-vocab.ttl` | SKOS value lists: tiers, levels, MIT domains and causal taxonomy, severity, likelihood, time horizons |
| `shapes/cairo-shapes.ttl` | SHACL data-quality rules |
| `examples/frontier-examples.ttl` | 33 **illustrative** entities: a fictional model, lab and safety framework. These are not claims about real systems. |
| `queries/cq*.rq` | Competency questions (see below) |
| `imports/airo.ttl` | Vendored AIRO 1.0 (CC BY 4.0, © ADAPT Centre, Trinity College Dublin) |
| `scripts/validate.py` | Validates data against the shapes |
| `docs/` | Design and implementation plan |

## Competency questions

1. Which risks does each capability enable or amplify?
2. Which controls mitigate or detect each risk?
3. Which capabilities does a capability depend on, transitively?
4. Which systems have *any* assessment at or above a capability threshold, and which controls does that trigger? (It doesn't yet check whether a newer assessment came in lower.)
5. Which frontier risks have no control that mitigates or eliminates them?

## Use

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python scripts\validate.py              # validate the examples
.venv\Scripts\python scripts\validate.py my-data.ttl  # validate your own data
.venv\Scripts\python -m pytest tests                  # run the test suite
```

Validation runs **without RDFS inference**. The ontology is merged into the data, so `sh:class`
still follows subclasses, but `rdfs:range` can't silently "fix" a link to the wrong type of
thing. Validation also flags any `cairo:` class, property or value that CAIRO doesn't declare,
which catches typos such as `cairo:MisuseRsk`. This check uses SHACL Advanced Features, so run pySHACL
with `advanced=True` (the script does this). Every `airo:Risk` needs an MIT domain and all three
causal classifications ("Other" is allowed). A risk with no control that mitigates or eliminates it is reported as a
**warning**, not an error.

## Not yet modelled

- MIT Repository subdomains (only the 7 domains are modelled)
- Actors in misuse scenarios beyond AIRO's stakeholders
- Probabilities. Likelihood and severity are categorical only.

## License

CC BY 4.0. AIRO is © its authors and reused under CC BY 4.0.
