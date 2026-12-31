<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# OSCAL and its alternatives: analysis of 2026-11-16/17

The analysis behind [ADR-001](../adr/ADR-001-nist-oscal-base-standard.md): the situation of OSCAL after the
announcement of the dissolution of the OSCAL Foundation, the candidates, the assessment per layer and the
advantages and disadvantages per candidate. The decision, the requirements, the summary of the alternatives
and the Pugh matrix are in the ADR. What could not be checked against a primary source is marked **n/v**
(not verified).

## Situation of OSCAL (2026-11-16)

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

## Candidates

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

## Assessment per layer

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

## Cross-cutting assessment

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

## Advantages and disadvantages per candidate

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
[ADR-016](../adr/ADR-016-rules-format-decision-criteria.md): Catala ⌀ 3.22, OpenFisca ⌀ 3.44, Rulemapping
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

## Comparison with the building blocks of OSCAL4Rail

| Building block | Today (OSCAL) | Best alternative candidate | Gap on a change |
|---|---|---|---|
| Verbatim rule text | `parts` (`statement`, `prose`) | Akoma Ntoso (legal text) | no control and no assessment model |
| Stable IDs from the chapter number | free `id` | all (free IDs) | none |
| Cascade with a version reference | profile plus `props`/`links` with `ns` | none | to be built entirely |
| Multilingual | `props`/`parts` with `ns` (OSCAL4Rail convention) | XCCDF, Akoma Ntoso (`xml:lang`) | the catalog logic is missing there |
| Rules (L2) | own, linked by `link` | Catala, LegalRuleML | independent of OSCAL |
| Change (L3) | own, VCS-native (ADR-019) | none | independent of OSCAL |
| Assessment (L4) | Assessment Plan, Results, POA&M | Gemara EvaluationLog | extensibility, reference to the verbatim text |
