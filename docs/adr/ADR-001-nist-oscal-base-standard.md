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

### Situation of OSCAL (2026-11-16)

| Aspect | Finding | Source |
|---|---|---|
| Dissolution | The OSCAL Foundation informed the community on 2026-11-10 by e-mail. | [heise, 2026-11-12](https://www.heise.de/news/OSCAL-Foundation-loest-sich-auf-11522880.html) |
| Founding | "early 2025" | ibid. |
| Reason according to heise | It failed for lack of demand; FedRAMP processed more than 100 Rev5 authorisations in 2025 without a single submission using OSCAL. | ibid. |
| Largest new user | BSI IT-Grundschutz++ (catalogs in OSCAL); the BSI was surprised by the announcement. | ibid. |
| Future according to heise | Open; the specification is open source and enough forks exist. | ibid. |
| Trademark | The name OSCAL is protected as a trademark; a fork would need another name (holder not named, **n/v**). | ibid. |
| Specification at NIST | `usnistgov/OSCAL`: active, v1.2.3 (2026-08-07), 41 contributors, open issues in daily work. | `gh api`, 2026-11-16 |
| Foundation repository | `OSCAL-Foundation/OSCAL-Foundation`: last push 2025-05-07, 3 stars. | `gh api` |
| Toolkit | `oscal-compass/compliance-trestle`: Apache-2.0, last push 2026-11-16. | `gh api` |
| German anchor | BSI Grundschutz++ in `BSI-Bund/Stand-der-Technik-Bibliothek` (CC-BY-SA-4.0, last push 2026-10-30); talk "German BSI Baseline Manual goes OSCAL" at the NIST adopters workshop #46. | `gh api`, [NIST slides](https://csrc.nist.gov/csrc/media/Projects/open-security-controls-assessment-language/images-media/2026/oscal-monthly-workshop-46-NTTData/BSI-goes-OSCAL_NIST-Workshop-46.pptx.pdf) |

The Foundation was not the steward of the specification; the NIST repository shows that. Whether NIST
keeps its resources for OSCAL in the medium term is open (**n/v**; NIST CSWP 53 "Charting the Course
for NIST OSCAL" exists as an initial public draft and was not read).

Devil's advocate: the reason "lack of demand" matters. OSCAL is not self-propelling in the railway
sector, and the network effect hoped for from OSCAL (tools, community) is smaller than assumed. Against
it: BSI Grundschutz++ is a German public user of the same data model.

### Candidates

| # | Candidate | Type | Steward | Licence | Activity (2026-11-16) |
|---|---|---|---|---|---|
| 1 | **NIST OSCAL** (baseline) | data format and specification | NIST | NIST (GitHub API: NOASSERTION; `NOTICE.md`: CC0-1.0, **n/v** against the NIST `LICENSE.md`) | active, v1.2.3 |
| 2 | **Gemara** (OpenSSF) | 7-layer GRC model, CUE schemas, Go/Python/React SDK | OpenSSF (Linux Foundation); founding maintainers include Sonatype, Red Hat | Apache-2.0 | active, v1.6.0 (2026-09-30), 22 contributors |
| 3 | **OpenControl** | YAML schema and document builder (compliance-masonry) | community, US government context (18F) | n/v | `schemas` last push 2019-06-04 |
| 4 | **CISO Assistant** (intuitem) | GRC platform (risk, audit, compliance) | intuitem (company), open core | AGPL-3.0; CLA; `enterprise` directory | very active |
| 5 | **SCAP 1.4 / XCCDF / OVAL** | XML suite for technical configuration and vulnerability checks | NIST | NIST (SP 800-126r4, June 2026) | maintained |
| 6 | **Akoma Ntoso + LegalRuleML** | OASIS XML standards: legal text (AKN) and legal norms and rules (LRML) | OASIS | OASIS IPR (LRML: "RF on Limited Terms") | AKN since 2018; LRML 1.0 OASIS Standard since 2021-08-30 |
| 7 | **Catala** | programming language for legal logic | INRIA | Apache-2.0 | active |
| 8 | **OpenFisca** | rules-as-code engine | community and public bodies | AGPL-3.0 | active |
| 9 | **Rulemapping (RUML)** | method and SaaS workspace | Rulemapping Solutions GmbH (SPRIND-funded) | proprietary (terms of use) | active, commercial |
| 10 | **OPA/Rego, Cedar** | policy engines (technical policies) | CNCF (OPA), AWS project (Cedar) | Apache-2.0 | very active |
| 11 | **DMN** (OMG) | standard for decision tables and graphs | OMG | specification open; implementations n/v | n/v |
| 12 | **EuroSCAL / Clouditor, ComplyTime** | assessment engines (OSCAL-native) | Fraunhofer AISEC; ComplyTime community | Apache-2.0 | Clouditor last push 2026-10-05; complyctl active |
| 13 | **Own schema** (without a NIST base) | own build | the project | free | n/a |
| 14 | **OSCAL fork under another name** | fallback option | the project | NIST licence | n/a |

### Assessment per layer

● covered, ◐ partly, ○ not covered.

| Candidate | Catalog (L1) | Rules (L2) | Change (L3) | Assessment (L4) |
|---|:---:|:---:|:---:|:---:|
| 1 NIST OSCAL | ● Catalog, Profile, Mapping Collection | ○ not part of OSCAL (own, ADR-014/018) | ○ not part of OSCAL (own, ADR-019, VCS-native) | ● Assessment Plan, Results, POA&M |
| 2 Gemara | ◐ the control catalog (stable) requires testable assessment requirements; verbatim normative text belongs in the guidance catalog (**experimental**); no language field; cascade only `extends`/`imports` without a version reference | ○ | ○ | ● |
| 3 OpenControl | ◐ standards and certifications as YAML; according to the community, an OSCAL catalog roughly equals an OpenControl standard | ○ | ○ | ○ (document generator, no assessment models) |
| 4 CISO Assistant | ◐ 200+ frameworks in the platform; data format **n/v** | ○ platform logic, no rules format (**n/v**) | n/v | ● audit and assessment as product function (platform, no open exchange format, **n/v**) |
| 5 SCAP/XCCDF/OVAL | ○ checklists for technical configuration, not normative documents | ● for technical checks (OVAL definitions) | ○ | ◐ scan results (technical) |
| 6 Akoma Ntoso + LegalRuleML | ● AKN: structured legal text (verbatim by design) | ● LRML: norms, deontics, rules | ◐ versioning | ○ |
| 7 Catala | ○ | ● strong logic; ADR-016: ⌀ 3.22, "reference-only" | ○ | ○ |
| 8 OpenFisca | ○ | ◐ parameter YAML plus Python logic; ADR-016: ⌀ 3.44, not adopted | ○ | ○ |
| 9 Rulemapping | ○ | ◐ ADR-016: ⌀ 4.78, not adopted (proprietary) | ○ | ○ |
| 10 OPA/Rego, Cedar | ○ | ◐ technical policies; Rego as a foreign language (ADR-016) | ○ | ◐ policy evaluation as a building block |
| 11 DMN | ○ | ◐ decision tables, rather business process; depth **n/v** | ○ | ○ |
| 12 EuroSCAL/Clouditor, ComplyTime | ○ | ◐ ADR-016: Clouditor ⌀ 3.07, "not an L2 format" | ○ | ● OSCAL-native, reference for the railway assessment profile |
| 13 Own schema | ● free to design | ● free to design | ● free to design | ● free to design (highest own effort) |
| 14 OSCAL fork | as 1 | as 1 | as 1 | as 1 |

### Cross-cutting assessment

| Candidate | OSI licence | Steward, longevity | **Extensible without breaking the schema (core criterion)** | Fits the minimal stack (Python, YAML, JSON Schema) |
|---|:---:|:---:|:---:|:---:|
| 1 NIST OSCAL | ● (public-domain character **n/v**) | ◐ NIST active; community organisation dissolved; trademark | ● `props` with `ns`, `links`, `parts`; shown in the OSCAL4Rail examples | ● |
| 2 Gemara | ● Apache-2.0 | ◐ OpenSSF/LF stewardship; young project; 8 of 17 schemas "experimental" | ○ **tested:** four extension cases, all `field not allowed` (below) | ◐ CUE is the schema source; YAML authoring and a Python SDK exist |
| 3 OpenControl | n/v | ○ schemas unchanged since 2019 | n/v | ● |
| 4 CISO Assistant | ○ AGPL-3.0 plus CLA and open core (conflicts with Apache-2.0 when code is taken over) | ◐ company product, active | n/v (platform) | ○ platform (container deployment, backend and frontend) |
| 5 SCAP | ● | ● NIST, SCAP 1.4 updated in June 2026 | ● read from the schema: XCCDF has a `metadata` container for elements of foreign namespaces and supports `xml:lang` (not tested by validation) | ○ XML suite, heavyweight |
| 6 AKN + LRML | ● OASIS, RF on Limited Terms | ● OASIS standards | ● AKN, read from the schema: the element `proprietary`, "a metadata container of any additional metadata property that does not belong to the Akoma Ntoso properties"; AKN supports `xml:lang`; LRML n/v (not tested by validation) | ○ XML, heavyweight |
| 7 Catala | ● Apache-2.0 | ● INRIA | n/a (language, not a schema) | ○ OCaml compiler |
| 8 OpenFisca | ◐ AGPL-3.0 | ● community and public use | n/a (code) | ○ Python, but an engine is required |
| 9 Rulemapping | ○ proprietary | ◐ single vendor | ○ proprietary, specification unpublished (ADR-016) | ○ SaaS |
| 10 OPA/Cedar | ● Apache-2.0 | ● CNCF and AWS | n/a (languages) | ○ own languages (Rego, Cedar) |
| 11 DMN | n/v | ● OMG | n/v | ○ |
| 12 Clouditor/ComplyTime | ● Apache-2.0 | ◐ Fraunhofer, small community | ● OSCAL-native (inherits OSCAL) | ○ Go tooling |
| 13 Own schema | ● | ○ the project alone, no network effect | ● free to design | ● |
| 14 OSCAL fork | ● | ○ the project alone; a name change is needed | ● as OSCAL | ● |

### Advantages and disadvantages per candidate

**1. NIST OSCAL (baseline).** Advantages: covers L1 and L4 with validated models; JSON Schema available;
BSI Grundschutz++ as a large German user; the toolkit (trestle) is active; the round trip from the
catalog back to the source document is demonstrated. Disadvantages: no rules and no change model; the
community organisation is dissolved, demand according to heise is low; the name "OSCAL" is a protected
trademark (a fork would need a new name); schema complexity (nine models, of which SSP and component
definition are largely irrelevant here).

**2. Gemara (OpenSSF), detailed check of 2026-11-17.** Method: the repository `gemaraproj/gemara`
(HEAD of 2026-11-17) was read (`controlcatalog.cue`, `guidancecatalog.cue`, `metadata.cue`,
`collections.cue`, `mapping_inline.cue`, `evaluationlog.cue`) and Gemara's own test file
`good-lifecycle.yaml` was checked with `cue vet -c -d '#ControlCatalog'` (baseline valid, exit 0).

| Test | Change to the valid file | Result |
|---|---|---|
| T1 | additional field `x-o4r-verbatim` on a control | `field not allowed` (exit 1) |
| T2 | field `language: de` on the catalog | `field not allowed` (exit 1) |
| T3 | additional field `x-ext` in `metadata` | `field not allowed` (exit 1) |
| T4 | `props` (OSCAL style) on an assessment requirement | `field not allowed` (exit 1) |
| T5 | chapter number as ID (`5.2.1`) | valid (exit 0) |

The source has no extension mechanism: no `props`, no namespaces, no open structs. Extensions are
possible only by an upstream schema change or a sidecar file. For comparison, OSCAL4Rail uses `props`
with `ns` in OSCAL, which validate against the unchanged NIST schema.

| Requirement | Finding in Gemara | Rating |
|---|---|:---:|
| Verbatim normative text | a `Control` has `objective` and `assessment-requirements[].text`, i.e. formulated test conditions. The original text of regulations and standards belongs in the `GuidanceCatalog` (`type`: Standard, Regulation, Best Practice, Framework) with `statements[].text`; that schema is **experimental**. | ◐ |
| Stable IDs | `id` is a free string; chapter numbers work (T5). Uniqueness within the catalog is enforced; non-reuse of retired IDs was not found in the schema. | ◐ |
| Lifecycle | `state`: Active, Draft, Deprecated, Retired; `replaced-by` refers by `reference-id` and `entry-id`, **without a version**. Version only at artifact level (`metadata.version`). | ◐ |
| Multilingual | no language field; `language` is rejected (T2). | ○ |
| Applicability, rules | a list of named groups (strings), mandatory, at least one per requirement. No logic (no AND/OR, no typed thresholds, no exceptions). Not extensible (T4). | ○ |
| Cascade | `extends` and `imports` at catalog level, `extends` on guidelines; `mapping-references` in the metadata. No version-bound parent reference, no `deviates-from`. | ◐ |
| Change | lifecycle only; no diff or change schema. | ○ |
| Assessment | `EvaluationLog` (stable): `result` ∈ Not Run, Passed, Failed, Needs Review, Not Applicable, Unknown; `confidence-level`; `evidence`; `steps`. "Needs Review" and "Not Applicable" fit Meaningful Human Control and L4. AuditLog and EnforcementLog are experimental. | ● |
| Licence, maintenance | Apache-2.0; v1.6.0 (2026-09-30); last commit 2026-11-14; 22 contributors. | ● |
| Maturity | stable include Metadata, ControlCatalog, EvaluationLog, ThreatCatalog, CapabilityCatalog; experimental include GuidanceCatalog, Policy, MappingDocument, AuditLog, EnforcementLog, Lexicon. | ◐ |

Result for the core criterion: Gemara does **not** meet it. Everything OSCAL4Rail needs beyond the base
(verbatim beside the test condition, language, cascade with a version reference, rule logic, change)
would have to go upstream into Gemara or into a parallel sidecar format. For verbatim catalogs the
experimental guidance schema, not the stable control schema, would be the right home.

Findings from the Gemara whitepaper ([PDF, March 2026](https://openssf.org/wp-content/uploads/2026/03/04_OpenSSF_Gemara-Project_Whitepaper.pdf);
chapters 5.1 to 5.3, 8 and 9 read on 2026-11-17, the other chapters searched by keyword):

- **Closed schemas are intended.** Chapter 8.1 names as a shortcoming of earlier schema efforts "a
  specification which allows for customized fields"; customisation leads to tools with "foreknowledge
  of those fields". Tests T1 to T4 show the intended behaviour; a later extension mechanism is unlikely.
- **The intended way to extend is a contribution upstream.** Chapter 9: "The community-maintained
  schemas are open to extension or, in extreme cases, modification". For OSCAL4Rail each extension would
  have to go through the OpenSSF process.
- **OSCAL is named as a mapping target.** Chapter 8.1: "maintaining the ability to map to other formats,
  such as OSCAL"; chapter 3.1: Gemara builds on OSCAL and SCAP. This supports a lossy export (option B
  below), not a change of base (option C).
- **Layer 1 takes regulations in, but as guidance.** Chapter 5.2 names GDPR, CRA, HIPAA, ISO and PCI as
  examples of guidance; guidelines contain "explanatory context and recommendations", a reference
  model, not a verbatim model of normative text.
- **Stewardship.** Chapter 9 names Sonatype, Red Hat and CVS Health as founding maintainers.
- The whitepaper says nothing on multilingualism, version references or change (keyword search).

Limits of this check: schemas at HEAD only; roadmap and issues of the repository not read; policy,
mapping document and audit schemas seen by file name and status only; no question to the maintainers.

Value for OSCAL4Rail without a change: the result model (an enum including "Needs Review",
`confidence-level`, `evidence`) as a reference for the railway assessment profile; the lifecycle pattern
`state` plus `replaced-by` as a cross-check for ADR-016; `applicability-groups` as a simple, readable
predecessor of the applicability logic.

**3. OpenControl.** Advantages: simple YAML, historically a model for OSCAL; according to the community
discussion, "OSCAL Catalog ~= OpenControl Standard" and "OSCAL Profile ~= OpenControl Certification"
([compliance-masonry #343](https://github.com/opencontrol/compliance-masonry/issues/343)). Disadvantages:
`opencontrol/schemas` without a push since 2019-06-04; the community sees OSCAL as a more detailed
version of the OpenControl schemas; no assessment, rules or change model. Not a candidate.

**4. CISO Assistant.** Advantages: a mature GRC platform with 200+ frameworks, mapping, audit
workflows; quickly usable as an operating platform. Disadvantages: a platform, not a format; AGPL-3.0
with CLA and an open-core part; code or data model cannot be taken into an Apache-2.0 project without a
licence clarification. A consumer of catalogs, not a framework base; its use as a display or operating
layer over OSCAL4Rail catalogs is still to be checked.

**5. SCAP / XCCDF / OVAL.** Advantages: backed by NIST, SCAP 1.4 (SP 800-126r4) updated in June 2026;
established for technical check rules. Disadvantages: aimed at host and software configuration, not at
governance requirements or legal text; XML-heavy; no cascade model. Usable on the evidence side (a check
result in L4), not as the base.

**6. Akoma Ntoso + LegalRuleML (OASIS).** Advantages: international standards for legal text and legal
norms; AKN holds verbatim text in structure; LRML models norms and deontics; they fit Law-as-Code and
the EU and national levels of the cascade. Disadvantages: XML-heavy; no assessment layer; tools hard to
access for governance owners without a legal informatics background; extensibility n/v. A candidate for
the upstream (a legislator publishes AKN, OSCAL4Rail consumes it), not for replacing the main format.

**7. Catala, 8. OpenFisca, 9. Rulemapping.** Rules layer only; assessed in
[ADR-016](./ADR-016-rules-format-decision-criteria.md): Catala ⌀ 3.22, OpenFisca ⌀ 3.44, Rulemapping
⌀ 4.78 (not adopted).

**10. OPA/Rego, Cedar.** Advantages: mature policy engines, Apache-2.0, large communities.
Disadvantages: own languages; an owner without programming knowledge can hardly explain them; meant
for technical policies, not normative catalogs. Conceivable as an execution layer behind L2, not as the
format.

**11. DMN.** Advantages: an established OMG standard, tabular notation readable for domain experts;
can express applicability logic. Disadvantages: depth not checked (**n/v**); XML serialisation; no
catalog, assessment or change layer; no relation to OSCAL.

**12. EuroSCAL / Clouditor, ComplyTime.** Assessment engines on OSCAL. They do not replace OSCAL, they
depend on it; valuable as a reference for the railway assessment profile.

**13. Own schema without a NIST base.** Advantages: full control; no trademark question; the schema cut
exactly to cascade, verbatim and multilingualism. Disadvantages: drops the strategy not to reinvent
L1 and L4; no network effect; a break with the BSI Grundschutz++ ecosystem; maintenance and governance
entirely with the project; contradicts Occam's razor as long as NIST is active.

**14. OSCAL fork under another name.** Advantages: data and tools stay valid; covers the case that NIST
removes the repository. Disadvantages: a name change because of the trademark; the project would become a
co-steward of a specification fork; sensible only as a reserve, not as a starting point.

### Comparison with the building blocks of OSCAL4Rail

| Building block | Today (OSCAL) | Best alternative candidate | Gap on a change |
|---|---|---|---|
| Verbatim rule text | `parts` (`statement`, `prose`) | Akoma Ntoso (legal text) | no control and no assessment model |
| Stable IDs from the chapter number | free `id` | all (free IDs) | none |
| Cascade with a version reference | profile plus `props`/`links` with `ns` | none | to be built entirely |
| Multilingual | `props`/`parts` with `ns` (OSCAL4Rail convention) | XCCDF, Akoma Ntoso (`xml:lang`) | the catalog logic is missing there |
| Rules (L2) | own, linked by `link` | Catala, LegalRuleML | independent of OSCAL |
| Change (L3) | own, VCS-native (ADR-019) | none | independent of OSCAL |
| Assessment (L4) | Assessment Plan, Results, POA&M | Gemara EvaluationLog | extensibility, reference to the verbatim text |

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
