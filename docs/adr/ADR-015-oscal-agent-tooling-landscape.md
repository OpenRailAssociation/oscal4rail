# ADR-015: OSCAL AI-Agent Tooling Landscape — Adopt vs. Reference

| Field | Entry |
|---|---|
| **ADR number** | 015 |
| **Status** | Accepted |
| **Summary of the decision** | Of the OSCAL tools for AI agents, `oscal-compass` is adopted as the living reference ecosystem: `compliance-trestle-mcp` is the preferred MCP building block for a downstream assessment agent, and its skill-portability pattern is a reference for enablement skills. The two `mcp-server-for-oscal` repositories are references only (one archived, one a single-maintainer fork). No tool covers the rules layer, the change layer or the regulatory cascade, so the scope of the framework stays as it is. |
| **Relations** | refines [ADR-007](./ADR-007-tooling-foundation.md) |
| **Affected** | Consumers of the framework (assessment agents); enablement skills; no framework tool |
| **Deciders** | Jens Grote, Simon Freihart |
| **Date** | 2026-10-27 (proposed); 2026-12-02 (accepted) |
| **Last review and reviewer** | n/a (restructured 2026-12-18, #131; the earlier form is in the Git history; the weights of the Pugh matrix are a reconstruction for the deciders to review) |
| **Issue** | [#82](https://github.com/OpenRailAssociation/oscal4rail/issues/82), [#131](https://github.com/OpenRailAssociation/oscal4rail/issues/131) |

## Decision and rationale

**D1. `awslabs/mcp-server-for-oscal` is a historical reference.** It is archived; two of its patterns
(a SHA-256 hash manifest of bundled content, the ordering of a four-level validation pipeline) are kept
as references.

**D2. `dfkunstler/mcp-server-for-oscal` is a reference only.** A single-maintainer fork is not an
acceptable supply-chain dependency.

**D3. `oscal-compass` is adopted as the living reference ecosystem.** `compliance-trestle-mcp` is the
preferred MCP building block for a downstream assessment agent; the OpenAPM `apm.yml` skill-portability
pattern is a reference for enablement skills, subject to a licence check per asset.

**D4. The framework scope stays unchanged.** No tool covers L2, L3 or the cascade (gap analysis below).

The decision as recorded follows below.

### Decision as recorded (2026-10-27)

1. **`awslabs/mcp-server-for-oscal` → Reference only (historical).** Archived; not a
   dependency. Keep two of its design patterns as references because they serve the
   OSCAL4Rail "verifiability by design" principle:
   - the **SHA-256 hash-manifest integrity check** of bundled content at startup, and
   - the **4-level validation pipeline** ordering (well-formedness → JSON Schema →
     Trestle → oscal-cli).
2. **`dfkunstler/mcp-server-for-oscal` → Reference only.** Code reference acceptable; a
   single-maintainer, 0-star fork is not an acceptable supply-chain dependency.
3. **`oscal-compass` → Adopt as the living reference ecosystem.** It is the de-facto
   successor in the field and shares our trestle foundation:
   - `compliance-trestle-mcp` is the preferred MCP building block for a downstream
     assessment agent (consumer project), superseding the archived AWS server. This
     confirms and updates ADR-007's agent-integration choice with verified 2026-10 data.
   - The `agentic-agile-authoring` **OpenAPM/`apm.yml` skill-portability pattern** is
     adopted as a reference for OSCAL4Rail's owner-enablement skills (harness-agnostic
     skill + declared MCP dependencies), subject to a license check per asset.
4. **Framework scope unchanged (confirms ADR-007).** Two independent OSCAL-agent tools
   cover L1/L4 and leave L2, L3 and the Regulatory Cascade uncovered. The OSCAL4Rail
   differentiators are therefore correctly scoped; no re-scoping is warranted.

## Context and problem

### Problem statement

ADR-007 chose `compliance-trestle` + `oscal-deep-diff` as the tooling foundation and
named `compliance-trestle-mcp` as the AI-agent integration path. Since then, a second
OSCAL-for-AI-agents tool entered the field (`awslabs/mcp-server-for-oscal`) and the
landscape shifted. This ADR records a verified snapshot of the OSCAL AI-agent tooling
landscape (as of 2026-10-27) and decides, per tool, whether OSCAL4Rail **adopts** it as a
dependency/reference or only treats it as a **historical reference**.

Two questions drive this decision:

1. Which existing OSCAL-agent tool, if any, should a downstream assessment agent
   (a *consumer* of OSCAL4Rail catalogs, out of scope for this framework repo, but the
   motivating use case) build on, rather than re-implementing OSCAL plumbing?
2. Does any existing tool already cover the OSCAL4Rail differentiators (Layer 2 Rules,
   Layer 3 Change Impact, Regulatory Cascade), which would force a re-scoping of this
   framework (cf. ADR-007 Framework ≠ Content)?

### Verified Landscape (2026-10-27)

Sources: GitHub API (`gh api`), PyPI JSON API. All facts below were read from the
primary sources, not inferred.

#### A) `awslabs/mcp-server-for-oscal` — ARCHIVED

- License Apache-2.0; Python ≥3.11; pins NIST **OSCAL 1.2.1**; depends on
  `compliance-trestle ≥4.0.1` (same foundation as OSCAL4Rail, ADR-007).
- Repository is **archived** (`isArchived: true`), frozen at `v0.4.0` (2026-04-02); no
  deprecation/successor note in its README.
- Covers all 8 NIST models (query/list/validate), a 4-level validation pipeline
  (well-formedness → JSON Schema → Trestle → oscal-cli), SQLite FTS5 full-text search,
  and a SHA-256 hash-manifest integrity check of bundled content at startup.
- Cloud coupling: `boto3`, `strands-agents`; the `query_oscal_documentation` RAG tool
  requires an AWS Bedrock Knowledge Base (conditionally registered). Core tools run
  locally without remote services.

#### B) `dfkunstler/mcp-server-for-oscal` — single-maintainer fork

- Non-archived fork of (A); owns the PyPI package `mcp-server-for-oscal` and has advanced
  it to **v0.7.1** (2026-10-26) while awslabs stayed at v0.4.0. PyPI `project_urls` now
  point to this fork.
- Personal account, 0 stars, no organizational governance → **bus factor 1**, no SLA.
  (Plausibly the original AWS maintainer continuing privately — *not verified*.)

#### C) `oscal-compass` — CNCF Sandbox project

- CNCF Sandbox since 2024-06-21 (`.project` metadata); vendor-neutral; project leads
  `degenaro`, `butler54`; 30 repositories; Slack + ADOPTERS.
- `compliance-trestle` (287★, active 2026-10-26) — the OSCAL toolkit OSCAL4Rail already
  builds on (ADR-007).
- `compliance-trestle-mcp` (Apache-2.0, Python) — a thin MCP wrapper over trestle
  (`uvx --from compliance-trestle-mcp trestle-mcp`); no cloud coupling.
- `agentic-agile-authoring` (Apache-2.0, Python, active 2026-10-25) — an ecosystem of
  **portable authoring skills** (`SKILL.md` + `apm.yml`) for the OSCAL lifecycle
  (framework onboarding → catalog → component-definition → assessment → POA&M),
  installable across agent harnesses via **OpenAPM** (`apm-cli`), which also wires each
  skill's declared MCP servers into the harness's native config.

### Gap Analysis against the OSCAL4Rail 4-Layer Model

Both independent OSCAL-agent tools (A and the oscal-compass stack) cover the same NIST
ground and leave the same gaps:

| OSCAL4Rail Layer | Covered by existing agent tooling? | Consequence |
|---|---|---|
| L1 Catalog | Yes (NIST-native: query/list controls, groups, schema) | Do not re-build. Our value = Railway Profile / Constraints on top. |
| L2 Rules (Applicability) | **No** | **Differentiator holds** (own L2 format per ADR-016; not Rulemapping adoption). |
| L3 Change Impact | **No** | **Differentiator holds** (structured diff / cascade propagation). |
| L4 Assessment | Yes (NIST-native: Assessment Plan/Results/POA&M) | Do not re-build. Our value = Railway evaluation scales + MHC. |
| Regulatory Cascade | Only flat cross-framework `Mapping Collection`; **no cascade semantics** (specializes/concretizes/propagation) | **Differentiator holds.** |
| Verbatim / round-trip / owner sign-off | **No** | **Differentiator holds** (verifiability by design). |

## Purpose

We make this decision in order to

- tell a consumer which agent tooling to build on instead of re-implementing OSCAL plumbing,
- check whether any tool already covers what the framework adds,
- avoid a supply-chain dependency on an archived or single-maintainer tool.

## Constraints and decision criteria

### Constraints

- An assessment agent is a consumer of the framework and out of its scope (ADR-007).
- A dependency must be maintained and licence-compatible with Apache-2.0.

### Decision criteria

The criteria of the recorded matrix, with weights:

| ID | Criterion | Weight | Definition |
|---|---|---|---|
| K1 | Liveness and backing | 3 | maintained by an organisation, active |
| K2 | Licence compatible with Apache-2.0 | 2 | can be used and referenced by the framework |
| K3 | Trestle foundation | 2 | shares the reference ecosystem of ADR-007 |
| K4 | No cloud coupling | 2 | runs without a cloud provider's services |
| K5 | Railway additions covered | 1 | covers L2, L3 or the cascade |
| K6 | Enablement pattern | 1 | skills portable across harnesses |

## Alternatives

| Alternative | Advantages | Disadvantages | Assessment |
|---|---|---|---|
| A. `awslabs/mcp-server-for-oscal` (datum) | useful patterns | archived; cloud-coupled; monolith | historical reference |
| B. `dfkunstler/mcp-server-for-oscal` | active fork | one maintainer; inherits the cloud dependencies | reference only |
| **C. `oscal-compass` (compliance-trestle-mcp, agentic-agile-authoring)** | CNCF sandbox, organisation-backed; trestle-native; skill portability | does not cover the railway additions | **adopted as reference ecosystem** |

The verified landscape and the gap analysis follow below.

### Pugh matrix

Datum: **A**, the archived AWS server, as in the recorded matrix below. `+` better, `S` same, `-` worse than the datum; the weighted sum is the sum of the weights of the `+` minus the sum of the weights of the `-`.

| Criterion | Weight | A (datum) | B | C |
|---|---|---|---|---|
| K1 Liveness and backing | 3 | S | S | + |
| K2 Licence compatible with Apache-2.0 | 2 | S | S | S |
| K3 Trestle foundation | 2 | S | S | + |
| K4 No cloud coupling | 2 | S | S | + |
| K5 Railway additions covered | 1 | S | S | S |
| K6 Enablement pattern | 1 | S | S | + |
| **Weighted sum** | | **0** | **0** | **+8** |

Reading and limits:

- **Weights reconstructed.** The criteria and the `+`/`S`/`-` marks are from the recorded matrix; the
  weights were added on 2026-12-18. They do not change the order. The deciders review them.
- In the recorded matrix the reference column and B carry `−` for the enablement pattern (a monolith);
  in this matrix the datum is `S` by definition, so B is `S` against it.
- The landscape is a snapshot of 2026-10-27 (acceptance note).

### Pugh matrix as recorded (reference = `awslabs/mcp-server-for-oscal`, archived)

| Criterion | awslabs (ref) | dfkunstler fork | oscal-compass |
|---|---|---|---|
| Liveness / backing | 0 | S (active, 1 person) | + (CNCF, org) |
| License compatibility (→ Apache-2.0) | 0 | S | S |
| Trestle foundation (= our stack) | 0 | S | + |
| No cloud coupling | 0 (boto3/Bedrock) | S (inherits AWS deps) | + (trestle-native) |
| Railway USP covered (L2/L3/Cascade) | 0 | S | S (also not — stays our value) |
| Enablement pattern (skill portability) | − (monolith) | − | + (OpenAPM/apm.yml) |
| **Net** | reference | ~0 | **strongly +** |

## Consequences

### Consequences as recorded

**Positive:**
- Avoids re-implementing L1/L4 OSCAL plumbing in the consumer project; reuses the same
  trestle foundation end-to-end.
- Replaces a dead dependency (AWS, archived) with an org-backed, vendor-neutral one.
- Gains a concrete, proven skill-portability pattern for owner enablement.
- Independent corroboration that the Railway USP (L2/L3/Cascade) is real, not assumed.

**Negative / risks (Devil's Advocate):**
- `oscal-compass` is at CNCF **Sandbox** maturity (lowest tier) — no production SLA; and
  `compliance-trestle-mcp` has low adoption (2★). Mitigation: it is a thin wrapper over
  the well-adopted `compliance-trestle` (287★), so the blast radius of the wrapper is small.
- OpenAPM (`apm-cli`, microsoft/apm) is an additional external dependency for the
  enablement tooling; evaluate before committing (Occam's Razor — do not add it to the
  framework core, only to the enablement layer).
- License vigilance: adopt design patterns/structure as reference; do not copy code or
  assets without a per-asset license check (REUSE/`LICENSES/`).

Status on 2026-12-18: the two spikes are open (acceptance note). The cross-link from ADR-007
exists (`refined-by` in ADR-007).

### Follow-ups (as recorded)

- Spike: run `compliance-trestle-mcp` locally against the BS-KI catalog and record the
  tool surface (ties into ADR-007 evaluation methodology).
- Spike: install one `agentic-agile-authoring` skill via `apm-cli` into a harness to
  assess the `apm.yml` MCP-wiring model for our enablement skills.
- Cross-link this ADR from ADR-007 (tooling foundation) and from the README ADR index.

**Review trigger.** `compliance-trestle-mcp` is archived or changes its licence, or a tool appears that covers L2, L3 or the cascade.

## References

### Sources

- NIST OSCAL — https://pages.nist.gov/OSCAL/
- `awslabs/mcp-server-for-oscal` (archived) — https://github.com/awslabs/mcp-server-for-oscal
- `oscal-compass` (CNCF Sandbox) — https://oscal-compass.dev/ ·
  https://github.com/oscal-compass
- `compliance-trestle` — https://github.com/oscal-compass/compliance-trestle
- `compliance-trestle-mcp` — https://github.com/oscal-compass/compliance-trestle-mcp
- `agentic-agile-authoring` — https://github.com/oscal-compass/agentic-agile-authoring
- OpenAPM (`apm-cli`) — https://github.com/microsoft/apm
- ADR-006 (OSCAL4Rail vs. Rulemapping — complementarity), ADR-016 (rules-format decision: build own L2 format, RUML not adopted), ADR-007 (Tooling Foundation / Framework ≠ Content)

## Amendments

> **Acceptance note (2026-12-02, [#82](https://github.com/OpenRailAssociation/oscal4rail/issues/82)).
> Accepted without change of the decision with the merge of the v0.9 pull request
> ([#127](https://github.com/OpenRailAssociation/oscal4rail/pull/127)).** The decision (adopt `oscal-compass` as the living
> reference ecosystem, reference only for the two `mcp-server-for-oscal` repositories,
> framework scope unchanged) is what [ADR-007](./ADR-007-tooling-foundation.md) as amended
> on 2026-12-02 builds on. The landscape is a snapshot of 2026-10-27 and is not re-verified
> by this note, except for the trestle version: the current `compliance-trestle` release is
> 5.2.1, based on OSCAL 1.2.1 (see the compatibility note in ADR-007). The two spikes under
> Follow-ups remain open.
