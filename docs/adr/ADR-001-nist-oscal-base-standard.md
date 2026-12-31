# ADR-001: Use NIST OSCAL as base standard

| Field | Entry |
|---|---|
| **ADR number** | 001 |
| **Status** | Accepted |
| **Summary of the decision** | The catalog of OSCAL4Rail is the NIST OSCAL Catalog model, unchanged; railway-specific information is added through the extension points of OSCAL (`props`, `parts`, `links`), never by changing the NIST schema. The decision covers the catalog (Layer 1) and, by extension, the NIST models the framework uses elsewhere; it does not decide the format of the rules or the change layer, which OSCAL does not provide. |
| **Affected** | Layer 1 (catalog) and every layer that uses a NIST model; `schemas/nist/`; `tools/validate.py` |
| **Deciders** | Jens Grote, Simon Freihart |
| **Date** | 2026-06-24, at Hack4Rail 2026 |
| **Last review and reviewer** | n/a (restructured 2026-12-18, #131; the alternatives and the Pugh matrix are a reconstruction for the deciders to review) |
| **Issue** | [#84](https://github.com/OpenRailAssociation/oscal4rail/issues/84), [#131](https://github.com/OpenRailAssociation/oscal4rail/issues/131) |

## Decision and rationale

**D1. The catalog is the NIST OSCAL Catalog model.** Reason: it is a published, validatable
format with a formal JSON Schema and existing tools (C1, C2).

**D2. Railway-specific information uses the extension points of OSCAL.** Props, parts and links
carry it; the NIST schema itself is not changed, so every OSCAL4Rail catalog stays a valid NIST
catalog. Reason: OSCAL was designed for IT security controls and needs extensions for railway
regulation (C3); extending through its own mechanism keeps the catalogs readable by NIST tools.
The namespace of the extensions is decided in [ADR-023](./ADR-023-nist-metaschema-name-constraints.md)
and [ADR-024](./ADR-024-oscal4rail-namespace.md).

**Not decided here:** the format of the rules (Layer 2) and of the change report (Layer 3), for
which OSCAL has no model ([ADR-018](./ADR-018-rules-format-oscal-native.md),
[ADR-019](./ADR-019-change-layer-vcs-native.md)); the pinned OSCAL version
([ADR-008](./ADR-008-reproducible-schema-acquisition.md)).

## Context and problem

- **C1.** Railway regulations need a machine-readable format that is interoperable, validatable
  and extensible (original record, below).
- **C2.** NIST OSCAL publishes a Catalog, a Profile and a Mapping model in the control layer and an
  Assessment Plan, Assessment Results and POA&M model in the assessment layer, each with a JSON
  Schema ([NIST OSCAL layers](https://pages.nist.gov/OSCAL/learn/concepts/layer/)).
- **C3.** OSCAL was designed for IT security controls; railway regulation needs extensions through
  `props` (original record).
- **C4.** The community organisation around OSCAL, the OSCAL Foundation, announced its dissolution on
  2026-11-10 ([heise, 2026-11-12](https://www.heise.de/news/OSCAL-Foundation-loest-sich-auf-11522880.html)).
  The specification is maintained by NIST in `usnistgov/OSCAL` (release v1.2.3 of 2026-08-07, active
  on 2026-11-16). This happened after the decision and is a reason for its review, not part of it.
- **C5.** The fact sheet of the hackathon names the existing alternatives: "Manual PDF reading,
  proprietary compliance tools, no open standard for railway regulations exists." It names as out
  of the question: "Proprietary formats (vendor lock-in), pure LLM extraction without validation
  (non-deterministic, not auditable)." ([`whomakestherules/FACTSHEET.md`](https://github.com/OpenRail-Playground/A38/blob/f3f82d7/whomakestherules/FACTSHEET.md), commit `f3f82d7`)

## Purpose

We make this decision in order to

- build on a published format instead of defining our own,
- keep every OSCAL4Rail catalog readable and checkable by existing OSCAL tools,
- add what railway regulation needs without forking the standard.

## Constraints and decision criteria

### Constraints

- The requirement text is taken over verbatim; the format must hold it unchanged.
- The framework tools stay minimal: Python, YAML, JSON Schema ([ADR-007](./ADR-007-tooling-foundation.md)).
- No proprietary format. The hackathon fact sheet records as out of the question: "Proprietary
  formats (vendor lock-in)" (C5).

### Decision criteria

| ID | Criterion | Weight | Definition |
|---|---|---|---|
| K1 | Extensible without breaking the schema | 3 | railway additions (verbatim text, language, cascade, applicability) stay valid against the unchanged base schema |
| K2 | Covers the catalog | 3 | hierarchical requirements with verbatim text, selection and tailoring |
| K3 | Covers the assessment | 2 | a model for assessment plans and results |
| K4 | Open and maintained | 2 | an open licence and a steward who maintains the specification |
| K5 | Fits the minimal stack | 2 | usable with Python, YAML and JSON Schema |
| K6 | Existing tools | 1 | tools for validation and conversion exist |

## Alternatives

The alternatives were evaluated on 2026-11-16/17, after the OSCAL Foundation announced its
dissolution (C4), for the four layers of OSCAL4Rail: catalog (L1), machine-readable rules (L2),
change (L3) and assessment (L4). The evaluation is recorded here in full. It was an assessment on
the basis of the named sources, not a decision; what could not be checked against a primary source is
marked **n/v** (not verified).

### Requirements used for the evaluation

Derived from the four layers and the invariants of the framework; they apply independently of the
candidate.

| Area | Requirements (short form) |
|---|---|
| **Catalog (L1)** | hierarchical controls; **verbatim** rule text; stable IDs from the chapter number; profiles and tailoring and cascade references (international, EU, national, agency, industry, company, system); mapping between catalogs; multilingual; validatable by JSON Schema |
| **Machine-readable rules (L2)** | machine-evaluable applicability logic (nested, AND/OR, typed thresholds, exceptions); **separation of verbatim text and logic**; deterministic and explainable (no LLM in the path); versioned |
| **Change (L3)** | structured diff between versions at control level; lifecycle (new, changed, replaced, removed); impact propagation across cascade levels; delta verification by the owner |
| **Assessment (L4)** | plan, result, plan of action; compatible with agents; Meaningful Human Control (a person decides); evidence; railway assessment scales |
| **Cross-cutting** | **Core criterion (set by the owner, 2026-11-17): extensible without breaking the schema.** OSCAL4Rail additions (verbatim, language, cascade, rules, change) stay valid against the **unchanged base schema**. Also: OSI licence (compatible with Apache-2.0); a steward with longevity; minimal dependencies, portable (Python, YAML, JSON Schema). *Not* a criterion: how widely OSCAL is used in the railway sector. |

The full analysis (the situation of OSCAL, the candidates, the assessment per layer and the advantages and
disadvantages per candidate) is in [OSCAL and its alternatives: analysis of 2026-11-16/17](../experiments/oscal-alternatives-analysis.md).

### Strategic options (proposed for discussion, not decided)

| Option | Description | Effort | Risk | Effect on the layers |
|---|---|:---:|:---:|---|
| **A. Stay with OSCAL, take precautions** | pin the NIST schema by version (ADR-008), mirror the specification, document the preparation of a fork, observe the development at NIST | low | low to medium (NIST's focus is open) | L1 and L4 unchanged; L2 and L3 unaffected |
| **B. A plus an exchange with Gemara** | OSCAL4Rail to Gemara only as a **lossy export** (control, evaluation); verbatim, language, cascade versions, rules and change are lost | medium | low | an exchange path for L1 and L4, no way back without loss |
| **C. Change to Gemara as the base** | catalog and assessment in Gemara schemas, OSCAL as an export | high | **very high: fails the core criterion** (closed schemas, tested) | all layers affected |
| **D. Own schema** | an own format for L1 and L4 | very high | high | all layers affected |
| **E. Prepare a reserve fork** | a fork of the OSCAL schema under an own name as an emergency path, triggered by defined events | low (preparation only) | low | L1 and L4 if triggered |

Possible triggers for option E (proposed): `usnistgov/OSCAL` is archived or declared unmaintained; no
release for 12 months; a change of licence; the BSI changes its data model.

The management summary of the evaluation recommended for the owner's decision: stay with OSCAL; pin
the standard version and keep a local copy (partly done); define the reserve, with triggers such as an
archiving by NIST or a year without a release; observe Gemara and use its evaluation model as a
template for the assessment layer.

D1 and D2 keep OSCAL as the base, which is the core of option A; the pin exists
([ADR-008](./ADR-008-reproducible-schema-acquisition.md)). Mirroring the specification, the preparation of
a fork (E) and an exchange with Gemara (B) are **not decided** by this ADR.

### Not verified and open

1. NIST's commitment to maintain OSCAL after the end of the Foundation (**n/v**; CSWP 53 not read).
2. The holder of the trademark "OSCAL" and what it means for the name of the project (heise names the
   protection, not the holder).
3. Gemara: the roadmap and the issues of the repository; whether the community would take OSCAL4Rail
   extensions in can only be clarified by asking the maintainers.
4. The core criterion for the other candidates: only OSCAL and Gemara are tested by validation. For
   XCCDF and Akoma Ntoso the extension point is read from the schema, not tested; LegalRuleML,
   OpenControl, DMN and CISO Assistant are not checked.
5. The licence of the NIST OSCAL schemas: the GitHub API reports NOASSERTION; check against the NIST
   `LICENSE.md`.
6. No candidate provides a change schema; ADR-019 holds independently of the OSCAL question. A check of
   the AKN versioning is open.
7. The licence of OpenControl, DMN implementations and the data format of CISO Assistant are not
   checked further; whether CISO Assistant imports OSCAL is n/v.
8. The name "OSCAL4Rail": whether the trademark concerns the project name is a legal question for the
   OpenRail Association. Two names were proposed in case of a renaming, RailOCAL and OpenRailCAL, neither
   checked under trademark law (RailOCAL is very similar to "OSCAL"; OpenRailCAL needs the consent of
   the Association). The name is also part of the namespace URI ([ADR-024](./ADR-024-oscal4rail-namespace.md)),
   the CLI and the package; on a renaming the namespace URI stays unchanged, otherwise every catalog
   breaks.
9. The premise (dissolution, its reason, the trademark) rests on one source (heise).

### Summary of the alternatives

| Alternative | Advantages | Disadvantages | Assessment |
|---|---|---|---|
| **A. NIST OSCAL** | catalog and assessment models with JSON Schema; extension points `props`, `parts`, `links`; tools | no rules or change model; designed for IT security; community organisation dissolved | **chosen** |
| B. Gemara (OpenSSF) | catalog and assessment layers; Apache-2.0 | closed schemas (tested); schemas in CUE | fails K1 |
| C. Akoma Ntoso with LegalRuleML (OASIS) | legal text verbatim by design; norms and rules | XML suites, no assessment model | a candidate for the upstream |
| D. OpenControl | YAML standards and certifications | schemas unchanged since 2019; no assessment model | not maintained |
| E. An own schema (datum) | free to design | no ecosystem; every tool to be built; maintained by the project alone | the reference of the Pugh matrix |
| F. A proprietary compliance tool or format | ready to use | vendor lock-in | excluded by a constraint (C5), not scored |

### Pugh matrix

Datum: **E**, an own schema, the simplest solution that would work. `+` better, `S` same, `-` worse
than the datum; the weighted sum is the sum of the weights of the `+` minus the sum of the weights
of the `-`.

| Criterion | Weight | E (datum) | A OSCAL | B Gemara | C AKN + LRML | D OpenControl |
|---|---|---|---|---|---|---|
| K1 Extensible without breaking the schema | 3 | S | S | - | S | S |
| K2 Covers the catalog | 3 | S | + | S | + | S |
| K3 Covers the assessment | 2 | S | + | + | - | - |
| K4 Open and maintained | 2 | S | + | + | + | S |
| K5 Fits the minimal stack | 2 | S | S | - | - | S |
| K6 Existing tools | 1 | S | + | + | + | S |
| **Weighted sum** | | **0** | **+8** | **0** | **+2** | **-2** |

Reading and limits:

- **Reconstruction.** The original record, written during the 24-hour hackathon, names no
  alternatives; the fact sheet of the hackathon names F and the general options (C5). The evaluation
  above was made on 2026-11-16/17, after the decision; the scores of the matrix are derived from it on
  2026-12-18. They make the reasoning visible; they were not the basis of the decision of 2026-06-24.
  The deciders review them.
- **Sensitivity.** Without K1, Gemara reaches +3 and OSCAL stays at +8. With K4 weighted 1, OSCAL
  reaches +7. A stays first.
- K1 for C is read from the Akoma Ntoso schema (`proprietary`), for D not checked (open point 4); both
  are scored `S`, since the datum, an own schema, is free to design.
- Not in the matrix because they cover no catalog: Catala, OpenFisca, Rulemapping, OPA/Rego and Cedar,
  DMN, SCAP, the assessment engines. CISO Assistant is a platform, not a format. A fork of OSCAL under
  another name equals A in every criterion and is a fallback (option E), not an alternative.

## Consequences

**Specifications.** `catalog-format.md` defines the catalog as a NIST catalog with OSCAL4Rail
props, parts and links.

**Tools and tests.** `tools/validate.py` checks every artifact against the pinned NIST schema
first, then against the OSCAL4Rail constraints ([ADR-013](./ADR-013-validator-consolidation.md)).

**Easier.** OSCAL tools read the catalogs; the Assessment Layer builds on a NIST model
([ADR-020](./ADR-020-assessment-layer-nist-profile.md)).

**Harder or riskier.** The rules and the change layer have to be specified by the framework; the
framework depends on NIST maintaining the specification (C4).

**Review trigger.** NIST stops maintaining the specification (the triggers of option E), or a
candidate meets K1 and covers catalog and assessment.

## Links

- [NIST OSCAL](https://pages.nist.gov/OSCAL/), [`usnistgov/OSCAL`](https://github.com/usnistgov/OSCAL)
- [Gemara](https://github.com/gemaraproj/gemara), [Gemara whitepaper](https://openssf.org/wp-content/uploads/2026/03/04_OpenSSF_Gemara-Project_Whitepaper.pdf)
- [heise: OSCAL Foundation is dissolving](https://www.heise.de/en/news/OSCAL-Foundation-is-dissolving-11523165.html),
  [BSI Stand-der-Technik-Bibliothek](https://github.com/BSI-Bund/Stand-der-Technik-Bibliothek),
  [NIST CSWP 53 (IPD)](https://csrc.nist.gov/pubs/cswp/53/charting-the-course-for-nist-oscal/ipd)
- [OpenControl](https://github.com/opencontrol), [CISO Assistant](https://github.com/intuitem/ciso-assistant-community),
  [NIST SCAP](https://csrc.nist.gov/projects/security-content-automation-protocol/),
  [XCCDF 1.2 schema](https://csrc.nist.gov/schema/xccdf/1.2/xccdf_1.2.xsd),
  [Akoma Ntoso schema 1.0](https://docs.oasis-open.org/legaldocml/akn-core/v1.0/os/part2-specs/schemas/akomantoso30.xsd),
  [LegalRuleML Core 1.0](https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/legalruleml-core-spec-v1.0.html),
  [Catala](https://github.com/CatalaLang/catala), [OpenFisca](https://openfisca.org/en/),
  [OPA](https://github.com/open-policy-agent/opa), [Cedar](https://github.com/cedar-policy/cedar)
- [ADR-008](./ADR-008-reproducible-schema-acquisition.md), [ADR-013](./ADR-013-validator-consolidation.md),
  [ADR-023](./ADR-023-nist-metaschema-name-constraints.md), [ADR-024](./ADR-024-oscal4rail-namespace.md)

## Original record

First recorded as an embedded summary in the arc42 of the hackathon repository
[`OpenRail-Playground/A38`](https://github.com/OpenRail-Playground/A38) (commit `f3f82d7`), moved
into `docs/arc42.md` §9 of this repository (commit c67db98, 2026-10-12) and into this file on
2026-12-02 ([#84](https://github.com/OpenRailAssociation/oscal4rail/issues/84)). The summary as it
stood there, unchanged:

> **Context:** We need a machine-readable format for railway regulations that is interoperable, validatable, and extensible.
>
> **Decision:** Use NIST OSCAL Catalog model as the base format.
>
> **Consequences:** (+) Public domain, existing tooling, formal JSON Schema. (-) Originally designed for IT security controls, requires railway-specific extensions via `props`.
