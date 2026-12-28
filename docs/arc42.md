# OSCAL4Rail – Architecture Documentation (arc42)

> **Version:** 0.9.0 (2026-12-18 – synced with ADR-001…ADR-029, rebuilt in [#85](https://github.com/OpenRailAssociation/oscal4rail/issues/85))
> **License:** Apache-2.0 (the NIST OSCAL schemas under `schemas/nist/`: CC0-1.0)
> **Inspired by:** Arpad Vasarhelyi
>
> **Maintenance note:** Chapter 9 is the master list of all architecture decisions.
> Every ADR under [`docs/adr/`](adr/) MUST be entered in the table in §9. A CI check
> (`tools/check_arc42_adr_sync.py`, job `documentation`) enforces that every `ADR-*.md` has a
> row with its status, so this document stays current by construction. What is planned and
> not built is marked as **planned**.

---

## Table of Contents

1. [Introduction and Goals](#1-introduction-and-goals)
2. [Architecture Constraints](#2-architecture-constraints)
3. [System Scope and Context](#3-system-scope-and-context)
4. [Solution Strategy](#4-solution-strategy)
5. [Building Block View](#5-building-block-view)
6. [Runtime View](#6-runtime-view)
7. [Deployment View](#7-deployment-view)
8. [Cross-cutting Concepts](#8-cross-cutting-concepts)
9. [Architecture Decisions](#9-architecture-decisions)
10. [Quality Requirements](#10-quality-requirements)
11. [Risks and Technical Debt](#11-risks-and-technical-debt)
12. [Glossary](#12-glossary)

---

## 1. Introduction and Goals

### 1.1 Purpose

OSCAL4Rail is a 4-layer framework extending [NIST OSCAL](https://pages.nist.gov/OSCAL/) for railway governance and regulations.

Railway companies translate legal requirements into internal IT governance (Konzernrichtlinien, internal standards). These company-level adaptations are today scattered across PDFs and Word documents — interpreted individually, applied inconsistently, invisible to automated systems.

OSCAL4Rail makes railway governance **machine-readable, deterministic, and AI-agent-ready** through four layers:

1. **Catalog** — railway profile over [NIST OSCAL Control Layer](https://pages.nist.gov/OSCAL/learn/concepts/layer/control/) (Catalog + Profile). Extended with ID conventions, applicability model, multilingual support.
2. **Rules** — applicability logic in an OSCAL-native rules format ([ADR-018](adr/ADR-018-rules-format-oscal-native.md)); the [Rulemapping](https://rulemapping.org/) format was evaluated and not adopted ([ADR-016](adr/ADR-016-rules-format-decision-criteria.md)): which controls apply in which context? *Generic layer — reusable beyond railway. Not part of NIST OSCAL.*
3. **Change Impact** — structured, machine-readable change reports when regulations are updated, VCS-native on Git ([ADR-019](adr/ADR-019-change-layer-vcs-native.md)); the report is a NIST Mapping artifact. *Generic layer — reusable beyond railway. Not part of NIST OSCAL.*
4. **Assessment** — railway profile over the NIST `assessment-results` model of the [NIST OSCAL Assessment Layer](https://pages.nist.gov/OSCAL/learn/concepts/layer/assessment/) ([ADR-020](adr/ADR-020-assessment-layer-nist-profile.md)). Adds assessment structure that existing governance documents do not yet contain.

Beside the four layers, **profiles** select and classify requirements: each cascade level is a profile over the level above ([cascade-as-profiles.md](reference/cascade-as-profiles.md)), and a system's baseline is a profile generated from the rules and tailored by the organisation ([ADR-021](adr/ADR-021-profile-projection-and-tailoring.md)). Profiles never change the requirement text.

**What makes it "4Rail" — the Regulatory Cascade Model:**

The defining railway-specific innovation is the regulatory cascade with conformance constraints and impact propagation across 5–6 hierarchy levels:

```
International   ISO, EN standards (e.g. ISO 27001, EN 50126)   ← ISO, CEN/CENELEC
                    │ referenced by
EU              TSI, EU Directives (e.g. EU 2026/253)          ← ERA, EU Commission
                    │ specializes (must not contradict)
National        e.g. EBO, AEG (DE) / LEisenbG (CH)            ← EBA / BAV
                    │ concretizes
Agency          e.g. EBA-Verfügungen, BAV-Rundschreiben        ← Federal agency
                    │ adapts
Industry        e.g. BS-KI (CH), Ril 420 (DE), DIN norms      ← Industry bodies, DIN
                    │ implements
Company         e.g. Internal standards, guidelines            ← CIO, EA
                    │ operationalizes
System/Team     e.g. Architecture decisions, ADRs              ← Dev teams
```

Key properties:
- **Conformance flows downward**: each level may only specialize, never contradict its parent
- **Changes cascade**: when a TSI changes → national law adapts → industry standard adapts → company guidelines adapt → systems must update
- **Impact propagates**: "TSI 4.2.1 changed" → which national rules affected? → which company standards? → which IT systems?
- **Cross-border operations**: trains cross national boundaries — a single vehicle must comply with multiple national implementations of the same EU directive simultaneously
- **Multimodal and multi-domain**: regulations cover rail, bus, tram, cable cars, ships — as well as technical specifications for vehicles, infrastructure, procurement, maintenance, and passenger information
- **6–7 levels deep**: significantly deeper than most other regulated industries

Layers 2 (Rules) and 3 (Change Impact) are generic and reusable for other sectors (automotive, energy, banking). The cascade model with its conformance constraints is the railway-specific USP.

### 1.2 Goals

| Priority | Goal |
|----------|------|
| G-1 | Make internal IT governance of railway companies machine-readable and deterministic |
| G-2 | Model the regulatory cascade (EU → National → Agency → Industry → Company) with conformance constraints |
| G-3 | Support cross-border operations: one system complying with multiple national implementations simultaneously |
| G-4 | Verbatim quoting of every rule from its source document |
| G-5 | Schema validation against NIST OSCAL JSON Schema + railway-specific constraints |
| G-6 | Stable identifiers for rules to enable diff and change tracking across versions |
| G-7 | Applicability logic (Rules Layer): determine which controls apply in which context |
| G-8 | Change Impact: structured notifications when regulations are updated, with impact propagation across cascade levels |
| G-9 | Assessment: compliance verification by AI agents and human reviewers |
| G-10 | Extensibility across domains: vehicles, infrastructure, procurement, maintenance, passenger information. IT governance is the first step; the other domains follow, see [motivation](motivation.md) |
| G-11 | Multimodal: rail, bus, tram, cable cars, ships |
| G-12 | Multilingual support (DE/FR/IT/EN) |
| G-13 | Framework, not content: the machine-readable catalogs are provided by the owners who issue the rules, not by the project ([ADR-007](adr/ADR-007-tooling-foundation.md)) |

### 1.3 Stakeholders

| Role | Organisation | Interest |
|------|-------------|----------|
| Railway companies | SBB, DB, ÖBB, SNCF, ... | Publish internal governance as machine-readable catalogs; manage regulatory cascade |
| IT & Engineering departments | All railways | Comply with regulations across vehicles, infrastructure, procurement, maintenance, passenger info |
| Compliance teams | All railways | Track regulatory changes across cascade levels; cross-border conformance |
| Standards bodies | KKI, BAV (CH), EBA (DE), ERA (EU) | Potential future upstream: publish regulations in machine-readable format |
| AI agent developers | All railways | Consume catalogs for automated compliance verification |
| OpenRail Association | OpenRail | Host and maintain as OSS project |

---

## 2. Architecture Constraints

### 2.1 Technical Constraints

| ID | Constraint | Rationale |
|----|-----------|-----------|
| TC-1 | Output must be valid NIST OSCAL, pinned to a single version via `schemas/nist/manifest.json` (currently **v1.2.3**) | Interoperability with existing OSCAL tooling; version drift structurally excluded ([ADR-008](adr/ADR-008-reproducible-schema-acquisition.md)) |
| TC-2 | Requirement text taken over from a source is verbatim; it is never paraphrased | Auditability; the owner recognises their own text |
| TC-3 | Rule IDs derived from chapter numbers, not page numbers | Stability across document versions ([ADR-003](adr/ADR-003-chapter-number-as-stable-identifier.md)) |
| TC-4 | The framework tools are deterministic and use no LLM | Same input, same result ([ADR-002](adr/ADR-002-deterministic-extraction-without-llm.md), amendment 2026-12-03) |
| TC-5 | The catalog in version control is the leading source; documents are generated from it; extraction from documents gives a draft only | Code first, document second ([ADR-002](adr/ADR-002-deterministic-extraction-without-llm.md), amendment 2026-12-03) |
| TC-6 | NIST base schemas fetched reproducibly as release assets + SHA256, never hand-copied | Reproducible, exactly versioned, no drift ([ADR-008](adr/ADR-008-reproducible-schema-acquisition.md)) |
| TC-7 | YAML is the canonical serialization; JSON/XML are generated via official OSCAL tools, never hand-maintained | Single Source of Truth, owner/diff readability ([ADR-012](adr/ADR-012-canonical-serialization.md)) |
| TC-8 | The prerequisites of the framework tools are Python 3.10+ and Git; dependencies are pinned in `pyproject.toml` (`jsonschema`, `PyYAML`, `regex`) | Minimal, portable, inspectable ([ADR-007](adr/ADR-007-tooling-foundation.md), [ADR-019](adr/ADR-019-change-layer-vcs-native.md)) |
| TC-9 | Every OSCAL4Rail prop that NIST does not define carries the OSCAL4Rail namespace `https://oscal4rail.openrailassociation.org/ns` (sub-paths for the change report and the ADR-009 blocks) | The extension stays valid against the unchanged NIST schema ([ADR-023](adr/ADR-023-nist-metaschema-name-constraints.md), [ADR-024](adr/ADR-024-oscal4rail-namespace.md)) |

### 2.2 Organisational Constraints

| ID | Constraint | Rationale |
|----|-----------|-----------|
| OC-1 | License: Apache 2.0 | OpenRail Association OSS standard |
| OC-2 | NIST OSCAL base: CC0 1.0 (public domain) | No license conflict |
| OC-3 | Language of catalogs follows source document | One catalog per language ([ADR-004](adr/ADR-004-one-catalog-file-per-regulation-per-language.md), [ADR-017](adr/ADR-017-multilingual-reference-language.md)) |
| OC-4 | Framework ≠ Content: the framework defines structure, schemas, tools and methods; requirement text, vocabularies, values and approvals are the owner's | Only the owner can verify that the code says what they meant ([ADR-007](adr/ADR-007-tooling-foundation.md)) |
| OC-5 | Every commit carries a DCO sign-off; the repository is REUSE-compliant | OpenRail incubation practices ([CONTRIBUTING.md](../CONTRIBUTING.md)) |

### 2.3 Conventions

- Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`)
- Semantic Versioning for catalog releases (Major.Minor.Patch)
- GitHub Flow (feature branch → PR → merge to main)
- Every MUST clause of a specification or an ADR is entered in the contract register
  (`docs/contract-register.yaml`) with its enforcement and tests; `tools/check_contract_register.py`
  checks it in CI.

---

## 3. System Scope and Context

### 3.1 Business Context

```
                    REGULATORY CASCADE
                    ==================
┌──────────────┐
│  EU (ERA)    │──TSI──┐
└──────────────┘       │
┌──────────────┐       ▼
│  National    │──Law──┐    ┌─────────────────────────────────────────┐
│  (EBA/BAV)   │       │    │            OSCAL4Rail Framework          │
└──────────────┘       ▼    │                                         │
┌──────────────┐       ┌───▶│  Layer 1: Catalog (NIST OSCAL)          │
│  Industry    │──Std──┤    │  Layer 2: Rules (OSCAL-native, ADR-018) │──▶ AI agents (consumers)
│  (KKI)       │       │    │  Layer 3: Change Impact (NIST Mapping)  │──▶ Compliance teams
└──────────────┘       │    │  Layer 4: Assessment (NIST results)     │──▶ CI pipelines
┌──────────────┐       │    │  Profiles: cascade and system baseline  │
│  Company     │──Ril──┘    │                                         │──▶ Generated documents
│  (DB, SBB)   │            └─────────────────────────────────────────┘
└──────────────┘
```

The framework ships no regulation catalogs; organisations publish theirs in their own
repositories (OC-4). Cross-border: a train operating DE↔CH↔AT must comply with all three national
implementations of the same EU directive. OSCAL4Rail models this as parallel cascade branches sharing
a common EU parent.

### 3.2 Technical Context

| Interface | Direction | Format | Description |
|-----------|-----------|--------|-------------|
| Existing documents (PDF, Word, Excel) | Input | various | Starting point for a migration draft only; the owner checks and approves it ([ADR-002](adr/ADR-002-deterministic-extraction-without-llm.md)); the framework ships no extraction tool |
| OSCAL Catalog | Input/Output | YAML | The leading, owner-maintained requirement catalog |
| Rule-set (Layer 2) | Input/Output | YAML | OSCAL-native decision logic, separate linked artifact ([ADR-014](adr/ADR-014-rules-layer-placement.md), [ADR-018](adr/ADR-018-rules-format-oscal-native.md)) |
| Context, profile basis | Input | YAML | The system's context and the organisation's risk classes and authorities ([ADR-021](adr/ADR-021-profile-projection-and-tailoring.md)) |
| Profiles A and B | Output/Input | YAML | Generated baseline of a system (A) and its tailoring by the organisation (B) |
| Change report | Output | YAML | NIST `mapping-collection` between two Git refs ([ADR-019](adr/ADR-019-change-layer-vcs-native.md)) |
| Assessment results | Input/Output | YAML | NIST `assessment-results` with the railway profile ([ADR-020](adr/ADR-020-assessment-layer-nist-profile.md)) |
| Review document | Output | Markdown | Generated for the owner, with round-trip check ([ADR-026](adr/ADR-026-owner-approval-in-the-artifact.md)) |
| Validation report | Output | Markdown + YAML | Beside the validated file ([ADR-013](adr/ADR-013-validator-consolidation.md)) |
| NIST JSON Schema and metaschema modules | Validation | JSON Schema, XML | Pinned release v1.2.3, SHA-256-verified ([ADR-008](adr/ADR-008-reproducible-schema-acquisition.md), [ADR-023](adr/ADR-023-nist-metaschema-name-constraints.md)) |
| Git repository | Storage | Git | Version control, history, the change source of Layer 3 |
| `oscal-cli` (optional) | Validation | Java tool | One way to check the NIST metaschema constraints ([ADR-027](adr/ADR-027-nist-metaschema-check-and-known-upstream-findings.md)) |

---

## 4. Solution Strategy

### 4.1 Key Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Base standard | NIST OSCAL, pinned to one version via manifest (currently v1.2.3) | Mature, public domain, existing tooling; no drift ([ADR-001](adr/ADR-001-nist-oscal-base-standard.md), [ADR-008](adr/ADR-008-reproducible-schema-acquisition.md)) |
| Schema acquisition | Fetch official release assets + SHA256 verify (`tools/fetch_oscal_schemas.py`); `make schemas` as audit fallback (no how-to yet, TD-9) | Minimal, portable, reproducible ([ADR-008](adr/ADR-008-reproducible-schema-acquisition.md)) |
| Authoring | Code first: the catalog is the leading source; extraction from documents gives a draft only | The owner's approval makes a requirement valid ([ADR-002](adr/ADR-002-deterministic-extraction-without-llm.md)) |
| Canonical serialization | YAML leading; JSON/XML generated via official OSCAL tools | SSOT, owner/diff readability ([ADR-012](adr/ADR-012-canonical-serialization.md)) |
| Validation | One consolidated two-pass validator (`tools/validate.py`): NIST base + auto-mapped O4R constraints, report beside the file (MD+YAML) | Single CI pass/fail, coverage gaps observable ([ADR-013](adr/ADR-013-validator-consolidation.md)) |
| NIST name lists | Closed name lists derived from the pinned metaschema; `--nist-names` | NIST rules the JSON schema does not encode ([ADR-023](adr/ADR-023-nist-metaschema-name-constraints.md)) |
| NIST metaschema constraints | One offered way: `tools/oscal_cli_check.py` with `oscal-cli`, known upstream defects registered | Optional, not a prerequisite ([ADR-027](adr/ADR-027-nist-metaschema-check-and-known-upstream-findings.md)) |
| Tooling foundation | Lightweight Python core (`tools/*.py`); compliance-trestle as reference ecosystem | Minimal, portable, inspectable; `oscal-deep-diff` superseded for Layer 3 ([ADR-007](adr/ADR-007-tooling-foundation.md), [ADR-019](adr/ADR-019-change-layer-vcs-native.md)) |
| Agent interface | Consumer side: `compliance-trestle-mcp` is the preferred MCP building block for an assessment agent | Not part of the framework ([ADR-015](adr/ADR-015-oscal-agent-tooling-landscape.md)) |
| Cascade model | OSCAL Profile chain (not custom schema) | Each cascade level = one Profile selecting from upstream Catalog ([cascade-as-profiles.md](reference/cascade-as-profiles.md)) |
| System baseline | Profile A generated from rules and a complete context; organisational profile B with a decision record per deviation | One source for "what applies to a system" ([ADR-021](adr/ADR-021-profile-projection-and-tailoring.md)) |
| Cross-framework linking | OSCAL Control Mapping | Built-in coverage + gap-summary, also for divergent chapter numbering between languages |
| Change detection | VCS-native (Git refs) + OSCAL Mapping output | L3 interprets a Git change; classification from the L2 semantics axis ([ADR-019](adr/ADR-019-change-layer-vcs-native.md)) |
| Railway extensions | OSCAL props with the OSCAL4Rail namespace | Standard extension mechanism, no schema fork ([ADR-024](adr/ADR-024-oscal4rail-namespace.md)) |
| Rule identifier | Chapter number (e.g. `bs-ki-2.1`) | Stable across document versions ([ADR-003](adr/ADR-003-chapter-number-as-stable-identifier.md)) |
| Applicability model | OSCAL `props` with `class` attribute | Schema-compliant, extensible |
| Rules Layer placement | Separate linked logic artifact (`link rel="decision-logic"`), not inline | Catalog stays pure NIST OSCAL; logic format swappable ([ADR-014](adr/ADR-014-rules-layer-placement.md)) |
| Rules/catalog version coupling | Reuse NIST `metadata.version`; related artifacts MUST share the same value; equality enforced by the validator | Deterministic, auditable; no new schema construct ([ADR-014](adr/ADR-014-rules-layer-placement.md)) |
| Rules format selection | Weighted school-grade grid over 9 candidates; conclusion "build the own format"; specified OSCAL-native | Traceable evidence base; own format realized ([ADR-016](adr/ADR-016-rules-format-decision-criteria.md), [ADR-018](adr/ADR-018-rules-format-oscal-native.md)) |
| Lifecycle | One pattern for catalog, control and rule: optional status, absent = current, the four NIST words; retire, never delete | NIST-native; ids stay resolvable ([ADR-022](adr/ADR-022-lifecycle-nist-status.md), [ADR-025](adr/ADR-025-one-lifecycle-pattern-and-core-props.md)) |
| Owner approval | A NIST approval action in the artifact, bound to the version; mandatory with `--strict` | Meaningful Human Control without a forge dependency ([ADR-026](adr/ADR-026-owner-approval-in-the-artifact.md)) |
| Metadata model | One adaptive schema, 4 orthogonal dimensions (theme, cascade, applicability, lifecycle) | One schema for the whole sector ([ADR-009](adr/ADR-009-adaptive-metadata-model.md)) |
| Authority model | Configurable authority meta-model: parallel streams, typed many-to-many relations (**planned**, not implemented) | Reflects real rail authority ([ADR-010](adr/ADR-010-configurable-authority-meta-model.md)) |
| Corpus index | Single generated `index.json`, heads only (**planned**; implementation on an unmerged branch, #58) | Assessment over the corpus ([ADR-011](adr/ADR-011-generated-catalog-index.md)) |
| Version strategy | One file per regulation and language; Git history for diffs | Leverages existing tooling |

### 4.2 Quality Approach

- **Correctness:** verbatim text, never paraphrased; the review document is checked against the catalog (`generate_doc.py --verify`)
- **Validity:** every versioned artifact passes `validate.py --strict --nist-names` in CI
- **Determinism:** the tools produce byte-identical output for the same input (tests)
- **Traceability:** every MUST clause has a contract-register entry with its enforcement and tests
- **Verifiability by the owner:** review document, delta to the previous version, approval in the artifact

---

## 5. Building Block View

### 5.1 Level 1 – Layers, Profiles and Tools

```
┌────────────────────────────────────────────────────────────────────────────────┐
│                               OSCAL4Rail Framework                              │
├────────────────┬────────────────┬─────────────────┬────────────────────────────┤
│ L1 CATALOG     │ L2 RULES       │ L3 CHANGE       │ L4 ASSESSMENT              │
│ NIST catalog   │ rule-set       │ NIST mapping-   │ NIST assessment-results    │
│ + O4R props    │ (own root,     │ collection      │ + railway profile          │
│                │ OSCAL-native)  │ (VCS-native)    │                            │
├────────────────┴────────────────┴─────────────────┴────────────────────────────┤
│ PROFILES: cascade profiles · generated profile A · organisational profile B     │
├────────────────────────────────────────────────────────────────────────────────┤
│ SCHEMAS: schemas/nist (pinned) · schemas/oscal4rail (additive constraints)      │
├────────────────────────────────────────────────────────────────────────────────┤
│ TOOLS (Python core): validate · generate_doc · change · evaluate                │
│                     fetch_oscal_schemas · extract_nist_names · oscal_cli_check  │
│                     check_arc42_adr_sync · check_contract_register              │
└────────────────────────────────────────────────────────────────────────────────┘
        reference ecosystem, not a dependency: compliance-trestle, oscal-cli
```

### 5.2 Level 2 – Tools

| Component | Responsibility | Status |
|-----------|---------------|--------|
| `tools/validate.py` | Two-pass validator (NIST + OSCAL4Rail constraints by subtype); `--strict`, `--draft`, `--previous`, `--foreign`, `--nist-names`; report beside the file ([ADR-013](adr/ADR-013-validator-consolidation.md)) | exists |
| `tools/generate_doc.py` | Review document for the owner; `--verify` round-trip check; `--previous` marks the delta ([ADR-026](adr/ADR-026-owner-approval-in-the-artifact.md)) | exists |
| `tools/change.py` | Change report between two Git refs or two files, with rule-sets ([ADR-019](adr/ADR-019-change-layer-vcs-native.md)) | exists |
| `tools/evaluate.py` | Reference evaluator: `applies`, `status`, `profile` (generated profile A) ([ADR-018](adr/ADR-018-rules-format-oscal-native.md), [ADR-021](adr/ADR-021-profile-projection-and-tailoring.md)) | exists |
| `tools/metapath_subset.py` | Lint and evaluation of Metapath Subset v1 ([ADR-018](adr/ADR-018-rules-format-oscal-native.md)) | exists |
| `tools/fetch_oscal_schemas.py` | Fetch the pinned NIST schemas and metaschema modules; `--verify-only` ([ADR-008](adr/ADR-008-reproducible-schema-acquisition.md)) | exists |
| `tools/extract_nist_names.py`, `tools/nist_names.py` | Closed NIST name lists from the pinned metaschema; `--check` ([ADR-023](adr/ADR-023-nist-metaschema-name-constraints.md)) | exists |
| `tools/oscal_cli_check.py` | One way to check the NIST models with `oscal-cli`; registry of known upstream findings ([ADR-027](adr/ADR-027-nist-metaschema-check-and-known-upstream-findings.md)) | exists |
| `tools/check_arc42_adr_sync.py`, `tools/check_contract_register.py` | Documentation consistency checks | exist |
| `tools/o4r_common.py` | Shared definitions (namespace, pinned version, strict YAML loading) | exists |
| `oscal4rail` CLI (`validate`, `diff`, `assess`, `rules`) | One installable command over the tools | **planned** (v1.0.0) |
| `compliance-trestle` | Profile resolution and validation as a cross-check (CI job `profile-resolution`) | reference ecosystem |
| `oscal-deep-diff`, `trestle-mcp`, `trestle-oscal4rail` | Evaluated at Hack4Rail | not used ([ADR-007](adr/ADR-007-tooling-foundation.md)) |

### 5.3 Level 2 – Schemas

| Schema | Checks |
|--------|--------|
| `schemas/nist/*.json`, `schemas/nist/metaschema/` | NIST OSCAL v1.2.3, pinned with SHA-256 |
| `oscal4rail-catalog-constraints.schema.json` | catalog: IDs, mandatory props in the OSCAL4Rail namespace, statement, applicability, lifecycle |
| `oscal4rail-profile-cascade-constraints.schema.json` | cascade profiles |
| `oscal4rail-profile-projection-constraints.schema.json` | generated profile A and organisational profile B |
| `oscal4rail-profile-basis.schema.json`, `oscal4rail-context.schema.json` | profile basis (risk classes, authorities) and context |
| `oscal4rail-rules.schema.json` | rule-set |
| `oscal4rail-change.schema.json` | change report |
| `oscal4rail-assessment.schema.json` | assessment results |

### 5.4 Catalog Structure

```
catalog:
  metadata:        # title, version, props (country, language, source-document,
                   # cascade-level, optional lifecycle-status), actions (approval)
  groups:          # Chapter hierarchy
    - group:
      controls:    # One control per requirement
        - control:
          parts:   # statement (verbatim), guidance
          props:   # source-chapter, applicability per context, optional NIST status
          links:   # decision-logic, superseded-by
  back-matter:     # Linked resources
```

---

## 6. Runtime View

### 6.1 Authoring and Publishing a Catalog Version

```
1. The editor changes the catalog YAML (or starts from a migration draft, ADR-002).
2. validate.py --strict --draft <catalog>      → structure, constraints; a missing approval is a note
3. generate_doc.py --verify --previous <old> -o review.md <catalog>
                                               → review document with the delta, round-trip checked
4. The owner reads review.md and records the approval in metadata.actions (ADR-026).
5. Merge; on the default branch: validate.py --strict <catalog>  → a version without approval fails
```

### 6.2 Change Impact Detection (Layer 3)

```
1. change.py <base> <head> <catalog> [--rules-from ... --rules-to ...]
   reads both states from Git (git show <ref>:<path>); no diff is re-implemented (ADR-019 D1/D2).
2. Classify per control-id: existence, lifecycle, strength (from the L2 semantics), content.
3. Emit a complete version mapping: every control present in both states is one map
   (unchanged where nothing changed); added controls in the target gap summary (#72).
4. The report validates two-pass; the CLI exits non-zero on an invalid report.
5. Consumption is the consumer's (CI step, agent, owner automation), under its own policy (ADR-019 D4/D6).
```

### 6.3 Profile Projection and Tailoring

```
1. evaluate.py profile --rules <rule-set> --context <context> -o profile-a.yaml
   → profile A: the controls that apply, with the classification of their rules
     (and lifecycle: deprecated where a rule is deprecated)
2. The organisation writes profile B over A: each exclusion carries a decision record
   (risk or authority basis) in back-matter (ADR-021 D6).
3. validate.py --strict profile-a.yaml profile-b.yaml
   → A matches its rules and context; B's records are admissible (authority floor).
4. Profile resolution (cross-check): compliance-trestle resolves the profiles;
   the resolved statements are the upstream text verbatim (CI job profile-resolution).
```

### 6.4 Assessment (Layer 4)

```
1. A consumer (human, agent, automation) assesses a system against its resolved profile and records
   findings in NIST assessment-results with the railway profile (ADR-020).
2. validate.py --strict <result>  → the four-level verdict agrees with the NIST state; the human
   release level is declared.
3. evaluate.py status --rules ... --context ... --result <result>
   → satisfied / partially / not / open per applicable rule.
```

> **Illustrative.** An assessment agent is a consumer, not part of the framework. The MCP building
> block for agents is `compliance-trestle-mcp` ([ADR-015](adr/ADR-015-oscal-agent-tooling-landscape.md));
> this repository provides no MCP server.

---

## 7. Deployment View

The framework is not deployed; it is used from a Git repository.

### 7.1 Framework repository

```
GitHub OpenRailAssociation/oscal4rail
├── .github/workflows/
│   ├── ci.yml            jobs: validate (Python 3.10, 3.14), documentation, reuse,
│   │                     profile-resolution (compliance-trestle), oscal-cli (example of use)
│   ├── ci-security.yaml  zizmor (workflow security)
│   └── gh-pages.yml      documentation website
├── schemas/{nist, oscal4rail}/
├── tools/
├── catalogs/bs-ki/       historical proof of concept (Hack4Rail), outside the strict gate
├── examples/             synthetic examples of every layer
├── docs/                 specifications, ADRs, how-to guides, tutorial, this document
└── website/              the documentation site, generated from docs/
```

### 7.2 An adopting organisation

An organisation keeps its catalogs, rule-sets and profiles in its own repository, pins the framework
(for example as a Git submodule) and runs the same checks in its CI
([How-to: adopt in your organisation](how-to/adopt-in-your-organisation.md)). The framework repository
contains no real governance catalogs (OC-4).

---

## 8. Cross-cutting Concepts

### 8.1 Verbatim Quoting

Every `statement` part contains the **exact text** of the requirement: from the source document for a
migrated catalog, the owner's own text for a catalog written as code. No paraphrasing, no summarisation;
no framework tool changes it, and no profile changes it on resolution. This is a hard invariant.

### 8.2 Stable Identifiers

Control IDs are derived from the chapter number of the source document:

```
<regulation-prefix>-<chapter.section>[-<context>]

Examples:
  bs-ki-2.1                    # Aktuelle Uhrzeit (all contexts)
  bs-ki-3.6-fahrt              # Liniennummer in "Informationen zur Fahrt" context
```

Page numbers are NOT used as identifiers – they change with every reformatting. An ID is never reused;
a retired control keeps it ([ADR-022](adr/ADR-022-lifecycle-nist-status.md)).

### 8.3 Applicability Model

Every rule specifies its obligation per context as OSCAL `props`:

```yaml
- name: applicability
  ns: https://oscal4rail.openrailassociation.org/ns
  value: verbindlich | empfohlen | nicht-relevant
  class: <channel>.<transport-mode>
```

The vocabulary of the dimensions is declared by the catalog (`catalog-format.md` §6). Channels and
transport modes above are those of BS-KI, as an example.

### 8.4 Versioning

- One YAML file per regulation per language
- Git history holds every earlier version; the change report compares two refs
- Tags: `<regulation>/<version>` (e.g. `bs-ki/v1.0`)
- **Version coupling across layers:** related artifacts (catalog, rules, assessment)
  carry the same NIST `metadata.version` value; the validator checks a rule-set against its catalog
  ([ADR-014](adr/ADR-014-rules-layer-placement.md))
- **Approval:** a published version carries the owner's approval for exactly that version
  ([ADR-026](adr/ADR-026-owner-approval-in-the-artifact.md))

### 8.5 Serialization (YAML canonical)

YAML is the single canonical serialization for all OSCAL4Rail instance artifacts and tool outputs; it is
the SSOT and the only form edited or reviewed by hand. JSON and XML are **generated** via official OSCAL
tools, never hand-maintained; the XML export is not a verbatim source
([ADR-012](adr/ADR-012-canonical-serialization.md), [ADR-027](adr/ADR-027-nist-metaschema-check-and-known-upstream-findings.md)).

### 8.6 Reproducible Schemas (no drift)

NIST base schemas and metaschema modules are fetched as official release assets and verified against
stored SHA256 checksums, pinned to one release tag in `schemas/nist/manifest.json` (SSOT). A version
bump is a conscious, traceable commit. NIST base (`schemas/nist/`) and additive OSCAL4Rail constraints
(`schemas/oscal4rail/`) are kept strictly separate ([ADR-008](adr/ADR-008-reproducible-schema-acquisition.md)).

### 8.7 Adaptive Metadata and Configurable Authority

The metadata head decomposes into four orthogonal dimensions (theme, cascade level, applicability,
lifecycle), so one schema serves the whole sector and adapts per country, company and vehicle series
without forking ([ADR-009](adr/ADR-009-adaptive-metadata-model.md)); the core props are `cascade-level`
and the optional `lifecycle-status` ([ADR-025](adr/ADR-025-one-lifecycle-pattern-and-core-props.md)).
Authority is to be modeled as **parallel streams** with typed many-to-many relations that can express
overlap, redundancy and conflict ([ADR-010](adr/ADR-010-configurable-authority-meta-model.md); **planned**,
not implemented).

### 8.8 Catalog Index

A single generated `index.json` is to list one entry per catalog (heads only), derived from the catalogs'
`metadata` ([ADR-011](adr/ADR-011-generated-catalog-index.md); **planned**, implementation on an unmerged
branch, #58).

### 8.9 Multilingual Model

Multiple language versions are the **same** requirement in different languages, never an additional
rule: identity lives in the stable, chapter-based control ID. The framework never translates and never
judges equivalence. The owner may mark which language governs with an optional `reference-language`
prop (ISO 639 codes, or `all`). Language files reference each other with `alternate` links, checked by
the validator ([ADR-017](adr/ADR-017-multilingual-reference-language.md), [ADR-004](adr/ADR-004-one-catalog-file-per-regulation-per-language.md)).

### 8.10 Lifecycle

Catalog, control and rule share one lifecycle pattern: the status is optional, a missing status means
current, and the values are the four NIST words `experimental`, `deprecated`, `superseded`, `withdrawn`.
Nothing is deleted. Validity comes from the rules layer: a rule is in force without status or when
`deprecated`. A deprecated rule is *stale* for a system whose profile includes it (§12)
([ADR-022](adr/ADR-022-lifecycle-nist-status.md), [ADR-025](adr/ADR-025-one-lifecycle-pattern-and-core-props.md)).

### 8.11 Meaningful Human Control and Verifiability by Design

Only the owner can verify that the code says what they meant. The framework supports it with the
review document generated from the catalog and checked against it, the delta to the previous version,
the verbatim text, and an approval recorded in the artifact for one version. The framework checks the
form of an approval, never whether it is right; the organisation decides its approval process
([ADR-026](adr/ADR-026-owner-approval-in-the-artifact.md)).

---

## 9. Architecture Decisions

All architecture decisions are recorded as ADRs under [`docs/adr/`](adr/), one file per
ADR; the file is the authoritative text. **This table is the master list**: every ADR
file MUST appear here with the status its file declares, checked by
`tools/check_arc42_adr_sync.py`. Status vocabulary: Proposed, Accepted, Superseded,
Deprecated; merging an ADR accepts it, so every ADR in this table is Accepted, Superseded
or Deprecated. Relations between ADRs (amends, supersedes, refines) are stated in both ADRs
(see [docs/adr/README.md](adr/README.md)).

| ADR | Title | Status | Date |
|-----|-------|--------|------|
| [ADR-001](adr/ADR-001-nist-oscal-base-standard.md) | Use NIST OSCAL as base standard | Accepted | 2026-06-24 |
| [ADR-002](adr/ADR-002-deterministic-extraction-without-llm.md) | Deterministic extraction without LLM (amended 2026-12-03: code first, extraction only as a draft, framework tools without LLM) | Accepted | 2026-06-24; amended 2026-12-03 |
| [ADR-003](adr/ADR-003-chapter-number-as-stable-identifier.md) | Chapter number as stable identifier | Accepted | 2026-06-24 |
| [ADR-004](adr/ADR-004-one-catalog-file-per-regulation-per-language.md) | One catalog file per regulation per language | Accepted | 2026-06-24 |
| [ADR-005](adr/ADR-005-law-as-code-relationship.md) | Relationship to Law-as-Code Initiatives (SPRIND/Rulemapping/OpenCode) | Accepted | 2026-06-25 |
| [ADR-006](adr/ADR-006-oscal4rail-vs-rulemapping.md) | OSCAL4Rail and Rulemapping — Complementarity or Competition? | Accepted | 2026-06-25 |
| [ADR-007](adr/ADR-007-tooling-foundation.md) | Tooling foundation and Framework ≠ Content: lightweight Python core; compliance-trestle as reference ecosystem; oscal-deep-diff superseded for L3 by ADR-019 (amended 2026-12-02) | Accepted | 2026-12-02 |
| [ADR-008](adr/ADR-008-reproducible-schema-acquisition.md) | Reproducible Schema Acquisition and OSCAL Version Policy (pinned v1.2.3) | Accepted | 2026-09-29 |
| [ADR-009](adr/ADR-009-adaptive-metadata-model.md) | Adaptive Metadata Model (one schema, 4 orthogonal dimensions) | Accepted | 2026-10-01 |
| [ADR-010](adr/ADR-010-configurable-authority-meta-model.md) | Configurable Authority Meta-Model (parallel streams, many-to-many) | Accepted | 2026-10-01 |
| [ADR-011](adr/ADR-011-generated-catalog-index.md) | Generated Catalog Index (`index.json`) | Accepted | 2026-10-01 |
| [ADR-012](adr/ADR-012-canonical-serialization.md) | Canonical Serialization — YAML leading, JSON/XML generated | Accepted | 2026-10-16 |
| [ADR-013](adr/ADR-013-validator-consolidation.md) | Consolidated Validator (two-pass, auto-mapped O4R constraints, report beside file) | Accepted | 2026-10-20 |
| [ADR-014](adr/ADR-014-rules-layer-placement.md) | Rules-Layer Placement — separate linked logic artifact, version-coupled via `metadata.version` | Accepted | 2026-10-27 |
| [ADR-015](adr/ADR-015-oscal-agent-tooling-landscape.md) | OSCAL AI-Agent Tooling Landscape — Adopt vs. Reference | Accepted | 2026-12-02 |
| [ADR-016](adr/ADR-016-rules-format-decision-criteria.md) | Decision Criteria and Scoring Method for the Rules-Layer Format Selection (format specified in ADR-018) | Accepted | 2026-10-27 / 2026-10-29 |
| [ADR-017](adr/ADR-017-multilingual-reference-language.md) | Multilingual Model: same rule across languages, optional `reference-language` marker | Accepted | 2026-10-27 |
| [ADR-018](adr/ADR-018-rules-format-oscal-native.md) | Rules-Layer Format — OSCAL-native via `parameter/constraint/test` + Control Mapping; fields convention, Metapath Subset v1, status lifecycle axis | Accepted | 2026-11-05 |
| [ADR-019](adr/ADR-019-change-layer-vcs-native.md) | Change Impact Layer (L3) — VCS-native interpretation; the report is an OSCAL artifact (NIST Mapping Model) under the OSCAL4Rail schema; tools validate form not content | Accepted | 2026-11-05 |
| [ADR-020](adr/ADR-020-assessment-layer-nist-profile.md) | Assessment Layer (L4) — a Railway Profile over the NIST assessment-results model (not a fork): 4-level verdict dual-encoded with binary NIST state; human-control level declared and referenceable; AMC via recommended-means | Accepted | 2026-11-10 |
| [ADR-021](adr/ADR-021-profile-projection-and-tailoring.md) | Profile projection and tailoring: generated profile A from rules + complete context, organisational profile B with decision records; profile basis (risk classes, authorities); verbatim never touched; authority floor checked in L4 | Accepted | 2026-12-14 |
| [ADR-022](adr/ADR-022-lifecycle-nist-status.md) | Lifecycle: retire controls with the NIST `status` values, never delete them; control status and rule status are separate | Accepted | 2026-12-02 |
| [ADR-023](adr/ADR-023-nist-metaschema-name-constraints.md) | NIST metaschema name constraints: closed name lists derived from the pinned release (resolved metaschema modules, SHA-256), enforced in the NIST pass; NIST tooling is revisited when NIST provides it; no third-party dependency | Accepted | 2026-12-14 |
| [ADR-024](adr/ADR-024-oscal4rail-namespace.md) | One OSCAL4Rail namespace, `https://oscal4rail.openrailassociation.org/ns`, on a domain of the OpenRail Association; sub-paths for the change report and the ADR-009 blocks; unversioned; defined once in the tools; retired forms not recognised | Accepted | 2026-12-14 |
| [ADR-025](adr/ADR-025-one-lifecycle-pattern-and-core-props.md) | One lifecycle pattern for catalog, control and rule (optional status, absent = current, the four NIST words; rule status without `active`), read alike in the change and assessment layers; core props `cascade-level` (mandatory) and `lifecycle-status` | Accepted | 2026-12-15 |
| [ADR-026](adr/ADR-026-owner-approval-in-the-artifact.md) | The owner's approval of a catalog or rule-set version is a NIST `metadata.actions` approval in the artifact, bound to the version; no dependency on DCO, signed commits or forge approvals; mandatory with `--strict`; the review document marks the delta; the organisation decides its approval process | Accepted | 2026-12-15 |
| [ADR-027](adr/ADR-027-nist-metaschema-check-and-known-upstream-findings.md) | One way the framework brings to check the NIST models with `oscal-cli` (metaschema constraints, YAML/JSON/XML roundtrip with three documented normalizations); defects of the NIST metaschema are registered in `docs/upstream-findings.yaml`, a registration that matches nothing fails as unused; a warning does not fail; the decision records of ADR-021 D6 stay as they are | Accepted | 2026-12-18 |
| [ADR-028](adr/ADR-028-change-report-complete-version-mapping.md) | Every control present in both versions is one `map` of the change report, `unchanged` when nothing changed, so the report is always a complete valid NIST mapping; one set of compared fields and categories (`inverted`, `activated`, `experimental`, applicability as `content-changed`, fixed precedence) | Accepted | 2026-12-02 |
| [ADR-029](adr/ADR-029-assessment-result-model.md) | The assessment result model: one scale with NIST words, one verdict per finding naming its control, the mapping to the binary NIST state, the human release level as a result prop, the citation of an AMC or an alternative | Accepted | 2026-12-02 |

> **Note.** The Rules-Layer (Layer 2) format decision is settled: [ADR-016](adr/ADR-016-rules-format-decision-criteria.md)
> fixed the evaluation grid and concluded "build the own format, do not adopt";
> [ADR-018](adr/ADR-018-rules-format-oscal-native.md) is the own-format specification
> (OSCAL-native). The Change Impact Layer (Layer 3) is specified in
> [ADR-019](adr/ADR-019-change-layer-vcs-native.md): a VCS-native interpretation whose
> report is itself an OSCAL artifact (a NIST Mapping Model) under the OSCAL4Rail schema.

## 10. Quality Requirements

### 10.1 Quality Tree

```
Quality
├── Functional suitability / correctness
│   ├── QAS-01 Verbatim integrity
│   └── QAS-02 Complete change detection (L3)
├── Reliability / validity
│   ├── QAS-03 Invalid artifacts are rejected
│   └── QAS-04 Every merge to main is validated
├── Interoperability
│   ├── QAS-05 Artifacts work with standard OSCAL tools
│   └── QAS-06 Mappings and change reports coexist
├── Maintainability
│   ├── QAS-07 OSCAL version bump without drift
│   ├── QAS-08 A new OSCAL4Rail model without side effects
│   └── QAS-09 Documentation and decisions agree
├── Verifiability by the owner (MHC)
│   └── QAS-10 The owner can show that code = intent
├── Reproducibility
│   └── QAS-11 Same input, same output
└── Portability / adoption
    └── QAS-12 A new contributor validates locally
```

### 10.2 Quality Scenarios

From the architecture review of 2026-11-10, in the form source, stimulus, artifact, environment,
response, response measure; with the state on 2026-12-18.

| ID | Source | Stimulus | Artifact | Environment | Response | Response measure | State (2026-12-18) |
|---|---|---|---|---|---|---|---|
| QAS-01 | Editor | takes over a new version of a regulation | catalog YAML | migration | statement text equals the source verbatim | statements checkable against the source | partly: the review document is checked against the catalog (`generate_doc.py --verify`); a check against a hash of the source is TD-8 |
| QAS-02 | Owner | changes applicability, title, statement or lifecycle | catalog v(n) → v(n+1) | release | the change report contains every owner-relevant change | 0 missed changes at control level | met (#73, #74; `tests/test_change_detection.py`) |
| QAS-03 | Contributor | commits an artifact with an invalid ID, URI or structure | `validate.py` | local and CI | validation fails | every NIST constraint checked or reported as skipped | met for the JSON schema, the patterns and formats (#66) and the closed name lists (ADR-023); other metaschema constraints via `oscal-cli` (ADR-027) |
| QAS-04 | Contributor | opens a pull request | `main` | GitHub | the PR is blocked on a validation error | required check present | partly: the CI runs on every PR (#29); the ruleset requires the DCO check only |
| QAS-05 | Consumer | imports an artifact into trestle or `oscal-cli` | NIST artifacts | external tool | import without error | all NIST artifacts importable, deviations documented | met for `oscal-cli` with registered upstream defects (ADR-027); trestle resolves the projection examples |
| QAS-06 | Contributor | adds a cross-framework mapping | `mapping-collection` | `--strict` | checked against the matching schema | 0 false findings | met (#67) |
| QAS-07 | Maintainer | moves OSCAL 1.2.3 → 1.3.x | manifest, tools, docs | release | one commit, all places consistent | version only in the manifest | met (`schemas/nist/manifest.json`, `o4r_common.pinned_oscal_version`) |
| QAS-08 | Maintainer | adds an OSCAL4Rail schema | validator | development | a new schema without changes to existing paths | change local to dispatch and schema | met (subtype dispatch, #67) |
| QAS-09 | New reader | reads README → arc42 → ADR | documentation | onboarding | no contradictions | 0 contradictions to accepted ADRs | checked by the ADR sync and the contract register in CI; content consistency by review (#79, #85) |
| QAS-10 | Governance owner | is to approve a catalog | review document | sign-off | checks a readable document against intent, with the delta | approval bound to the version and traceable | met (ADR-026: approval action, `--previous`) |
| QAS-11 | CI or agent | generates a change report or profile A twice | `change.py`, `evaluate.py` | same input | byte-identical output | 0 diff | met (`test_cli_output_is_byte_identical_across_runs`, `test_cli_output_is_reproducible`) |
| QAS-12 | External contributor | clones the repository | tooling | fresh machine | setup and validation run | documented, pinned dependencies | met (`pyproject.toml`, #65; tutorial) |

---

## 11. Risks and Technical Debt

### 11.1 Risks

| ID | Risk | Probability | Impact | Mitigation | State |
|----|------|------------|--------|------------|-------|
| R-1 | Standards bodies renumber chapters | Low | High | Retire the old control with `superseded`, add the new one ([ADR-003](adr/ADR-003-chapter-number-as-stable-identifier.md), [ADR-022](adr/ADR-022-lifecycle-nist-status.md)) | open, accepted |
| R-2 | A migration draft from a PDF carries extraction errors | Medium | Medium | The owner checks the draft against the source before approval ([ADR-002](adr/ADR-002-deterministic-extraction-without-llm.md)) | open, accepted |
| R-3 | OSCAL schema version update breaks validation | Low | Medium | Pinned via `schemas/nist/manifest.json` (v1.2.3), conscious bump + checksum update ([ADR-008](adr/ADR-008-reproducible-schema-acquisition.md)) | mitigated |
| R-4 | Adoption without standards body buy-in | Medium | High | OpenRail Association as sponsor, demonstrate value first | open |
| R-5 | NIST stops maintaining OSCAL after the end of the OSCAL Foundation | Low | High | Pin; options and triggers for a reserve fork recorded, not decided ([ADR-001](adr/ADR-001-nist-oscal-base-standard.md)) | open |
| R-6 | Layout line breaks in verbatim text produce noise changes in L3 (review R-09) | Medium | Low | — | open, no issue |
| R-7 | Bus factor: two maintainers for the whole repository (review R-14) | Medium | Medium | Repository settings follow the OpenRail requirements (#60) | open |

The architecture review of 2026-11-10 found eighteen risks (R-01 to R-18, local working note). Resolved
since, with the issue that closed them: R-01 L3 blind for applicability (#73, #74); R-02 NIST pass
skipped patterns and formats (#66); R-03 every mapping checked as a change report (#67); R-04 no CI (#29);
R-06 rules not executable (`tools/evaluate.py`, `tools/metapath_subset.py`); R-07 documentation drift
(#79, #85); R-08 YAML 1.1 coercion (#83); R-10 load-bearing ADRs in Proposed (TD-7); R-11 two
namespaces (#80, ADR-024); R-12 SSOT violations in code (#83); R-13 no tests or declared dependencies
(#65); R-15 invalid L3 reports with exit code 0 (#72); R-16 lifecycle classification (#62, #73); R-17
change-report marker bypass (#63); R-18 consumer example routed only the first id (#64). Open: R-05
verbatim not checkable against the source (TD-8), R-09 (R-6 above), R-14 (R-7 above).

### 11.2 Technical Debt

| ID | Debt | Impact | Mitigation | State |
|----|------|--------|------------|-------|
| TD-1 | No automated cross-language consistency | Medium | `alternate` links are checked (CAT-19); that every control ID exists in every sibling file is not checked (`catalog-format.md` §8.7) | partly resolved |
| TD-2 | No artifact-validation CI pipeline | Low | `.github/workflows/ci.yml` validates every versioned artifact on every PR (#29) | resolved |
| TD-3 | `oscal-cli convert` YAML↔JSON↔XML roundtrip not yet verified end-to-end in this repo | Low | `tools/oscal_cli_check.py roundtrip`, run on the examples in the example CI, with three documented normalizations; the converted JSON and XML are not a verbatim source ([ADR-027](adr/ADR-027-nist-metaschema-check-and-known-upstream-findings.md) D5, #123) | resolved |
| TD-4 | Hard `oscal-version` enforcement deferred | – | Decided: the declared `oscal-version` is reported, not enforced (#124, [ADR-013](adr/ADR-013-validator-consolidation.md)); the row was removed with #124 and is kept here for the numbering | closed by decision |
| TD-5 | Version-equality check across layers | Medium | Rule-set against catalog enforced (A18-05); assessment against catalog and rules not verified | partly resolved |
| TD-6 | Rules-Layer format | – | Format selected and specified OSCAL-native ([ADR-016](adr/ADR-016-rules-format-decision-criteria.md) grid, [ADR-018](adr/ADR-018-rules-format-oscal-native.md) spec) | resolved |
| TD-7 | ADR-009/010/011 left in Proposed after their merge | – | Accepted: the merge of an ADR accepts it ([docs/adr/README.md](adr/README.md), #131); the core props of ADR-009 are enforced (#125) | resolved |
| TD-8 | Source provenance of a migrated catalog: the provenance props of catalog-format.md §4.1 overlap with the NIST `back-matter` resource (`citation`, `rlinks[].hashes`) and `links[].resource-fragment`; a migration draft cannot be checked against a hash of its source | Low | Kept as it is for now ([ADR-026](adr/ADR-026-owner-approval-in-the-artifact.md) D7, #77); revisit when a migration needs a hash check | open |
| TD-9 | The fallback of ADR-008 (building the NIST schemas from the metaschema with `make schemas`) is named but not described in a how-to | Low | After 1.0: describe the fallback path in a how-to ([ADR-008](adr/ADR-008-reproducible-schema-acquisition.md), action 4) | open, after 1.0 |
| TD-10 | ADR-010 (authority meta-model) is accepted but not implemented: no meta-schema, no reference profile, no validation | Medium | Implement or revisit the decision before v1.0.0 ([ADR-010](adr/ADR-010-configurable-authority-meta-model.md)) | open |
| TD-11 | ADR-011 (catalog index) is not merged | Low | Branch `feat/catalog-index-profile` (#58) | open |
| TD-12 | `--require-o4r` (strict coverage mode) | Low | Deferred ([ADR-013](adr/ADR-013-validator-consolidation.md), #42, v1.0.0) | open |

---

## 12. Glossary

| Term | Definition |
|------|-----------|
| OSCAL | Open Security Controls Assessment Language (NIST standard) |
| OSCAL4Rail | Framework for governance requirements as code, built on NIST OSCAL: four layers (catalog, rules, change, assessment) and profiles |
| Control | A single regulation rule in OSCAL terminology |
| Group | A chapter or section grouping controls |
| Statement | The verbatim rule text (primary content of a control) |
| Guidance | Supplementary text (Ausführungsbestimmungen, Anhänge) |
| Back-matter | Linked resources (transition documents, supplements) |
| Applicability | Obligation level (verbindlich/empfohlen) per channel × transport mode |
| BS-KI | Branchenstandard Kundeninformation (Swiss passenger info standard) |
| TSI | Technical Specification for Interoperability (EU railway standard) |
| KKI | Nationale Kommission Kundeninformation (CH standards body) |
| BAV | Bundesamt für Verkehr (Swiss Federal Office of Transport) |
| ERA | European Union Agency for Railways |
| AB | Ausführungsbestimmung (implementing regulation) |
| Control Mapping | OSCAL model for cross-referencing between catalogs |
| Canonical serialization | The single leading, hand-edited form (YAML); JSON/XML are generated ([ADR-012](adr/ADR-012-canonical-serialization.md)) |
| Decision logic | Applicability conditions (AND/OR, thresholds) in a separate linked artifact, not inline ([ADR-014](adr/ADR-014-rules-layer-placement.md)) |
| `metadata.version` | NIST version field reused to couple catalog/rules/assessment to the same version ([ADR-014](adr/ADR-014-rules-layer-placement.md)) |
| Authority stream | A parallel line of regulatory authority (statutory, normative, sectoral, corporate, vendor) ([ADR-010](adr/ADR-010-configurable-authority-meta-model.md)) |
| `index.json` | Generated corpus index (catalog heads only) for the Assessment Layer ([ADR-011](adr/ADR-011-generated-catalog-index.md)) |
| Two-pass validation | NIST base schema pass + additive O4R constraints pass in one validator run ([ADR-013](adr/ADR-013-validator-consolidation.md)) |
| Profile A, profile B | The profile generated for one system from the rules and a complete context (A), and the organisation's tailoring of it with a decision record per deviation (B) ([ADR-021](adr/ADR-021-profile-projection-and-tailoring.md)) |
| Approval | A NIST `metadata.actions` entry of type `approval` that records who approved which version, when ([ADR-026](adr/ADR-026-owner-approval-in-the-artifact.md)) |
| Cascade level | The level of the regulatory cascade a catalog belongs to, the core prop `cascade-level` ([ADR-025](adr/ADR-025-one-lifecycle-pattern-and-core-props.md)) |
| Contract register | `docs/contract-register.yaml`: every MUST clause with its enforcement and tests |
| Stale | A control or rule whose lifecycle is `deprecated` and that is relevant to a system by its resolved profile or its rule-set: it is still in force and will be withdrawn, so the system has to move away from it. The generated profile states it as `lifecycle: deprecated` ([profile-projection.md](reference/profile-projection.md) §3.3). `withdrawn` is not stale: a rule that is no longer in force does not apply, and whether it is met is irrelevant. `superseded` is not stale either: it is followed by `superseded-by` to its successor, and the successor is what is relevant ([rules-layer.md](reference/rules-layer.md) §4, [ADR-025](adr/ADR-025-one-lifecycle-pattern-and-core-props.md)). Not to be confused with *unused* |
| Unused (registry entry) | An entry in `docs/upstream-findings.yaml` that matches no finding of `oscal-cli` any more; it fails the check and is removed ([ADR-027](adr/ADR-027-nist-metaschema-check-and-known-upstream-findings.md) D3). Not to be confused with *stale* |
