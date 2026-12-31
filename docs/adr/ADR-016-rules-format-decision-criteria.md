# ADR-016: Decision Criteria and Scoring Method for the Rules-Layer Format Selection

| Field | Entry |
|---|---|
| **ADR number** | 016 |
| **Status** | Accepted |
| **Summary of the decision** | The rules-layer format candidates are compared on one fixed grid: twelve criteria (K1 to K12, K8 dropped), weights 3 and 2, school grades 1 to 6, the weighted grade average decides, lower is better, no knock-outs fixed in advance. All nine candidates are assessed. The outcome: no candidate is adopted as the format of the rules layer (build, not adopt); named parts of EuroSCAL, OpenFisca, EASA AMC, Catala and Blawx are reused per layer. The own format is specified in ADR-018. |
| **Relations** | amends [ADR-005](./ADR-005-law-as-code-relationship.md); amends [ADR-006](./ADR-006-oscal4rail-vs-rulemapping.md); refined-by [ADR-018](./ADR-018-rules-format-oscal-native.md) |
| **Affected** | Layer 2 (rules format); the evidence base of ADR-018 |
| **Deciders** | Jens Grote |
| **Date** | 2026-10-27 (grid); 2026-10-29 (analyses complete, K4 un-parked) |
| **Last review and reviewer** | n/a (restructured 2026-12-18, #131; the earlier form is in the Git history) |
| **Issue** | [#13](https://github.com/OpenRailAssociation/oscal4rail/issues/13) to [#22](https://github.com/OpenRailAssociation/oscal4rail/issues/22), [#131](https://github.com/OpenRailAssociation/oscal4rail/issues/131) |

## Decision and rationale

**D1. One grid for every candidate.** Twelve criteria with measurement points and weights (high 3,
medium 2); K8 (owner feasibility) dropped because YAML is canonical
([ADR-012](./ADR-012-canonical-serialization.md)); K4 (schema validatability) parked until the tool
evaluation and un-parked on 2026-10-29. Reason: every analysis is comparable and the final decision
traceable.

**D2. School grades, weighted average, lower is better, no knock-outs in advance.** Whether a single
grade becomes a knock-out is decided after the results; the decision looks at the grades per criterion,
not only the average (Goodhart caveat).

**D3. Build, not adopt.** All nine candidates are assessed; no candidate is adopted as the L2 format.
Named parts are reused per layer (review outcome below). Rulemapping (⌀ 4.78) is not adopted.

**Not decided here:** the format itself and its specification
([ADR-018](./ADR-018-rules-format-oscal-native.md), #8).

### Decision as recorded (2026-10-29)

Adopt the **scoring method** (school grades 1–6, lower is better; weights 3/2;
⌀ = Σ(weight × grade) / Σ(weight); no pre-set knock-outs) and the **criteria K1–K12** above
(K4 un-parked 2026-10-29, K8 dropped) as the grid for the rules-format candidate analyses
(#14–#22). **All nine candidates are assessed and the review outcome is recorded** (see
*Review outcome*): **no candidate is adopted as the L2 format (build, not adopt); named parts
of EuroSCAL, OpenFisca, EASA, Catala and Blawx are reused per layer.** The **format selection
and own-format specification remain a separate, later ADR** (#8) for which this ADR is the
evidence base.

## Context and problem

### Problem statement

The Rules Layer (Layer 2) answers "under which conditions does a control apply, and
with which obligation?". [ADR-014](./ADR-014-rules-layer-placement.md) already fixed
the structural questions (separate linked logic artifact, version coupling via
`metadata.version`). What remains is choosing the **format** of that logic.

Before analyzing candidates (Rulemapping/RUML #14, Catala #15, GEMARA #16,
ComplyTime #17, OECD #18, EuroSCAL #19, Blawx #20, OpenFisca #21, EASA AMC #22), we
fix a common, weighted evaluation grid so every analysis is comparable and the final
decision is traceable (Definition of Done, Pugh-style structured comparison, but with
an explicit school-grade scale rather than relative +/−).

This separates two things we must never conflate (confirmed with the owner):

- **Format / standard** (e.g. a logic schema) is scored by the grid below.
- **Hosted tool / SaaS** (e.g. an authoring workspace) belongs to the separate
  tool/verification story (same class as
  [ADR-015](./ADR-015-oscal-agent-tooling-landscape.md)), **not** this grid.

### Overarching principle (not a criterion)

Meaningful Human Control is the framework's overarching, untouchable principle and is
**not** a scored criterion and **not** a per-step gate: the tools and verifiers
deliver *deterministic, documented, prepared* data (conditions visible, conflicts
surfaced as data); the human decides what to derive from it and bears responsibility,
including if they automate that derivation downstream.

## Purpose

We make this decision in order to

- compare the candidate formats on equal footing, without a confirmation bias from ADR-006,
- make the format decision traceable to evidence per criterion,
- keep format and tool on separate axes.

## Constraints and decision criteria

### Scoring method

- Each criterion is graded on the German **school-grade scale 1–6**: **1 = very good**
  (fully met) … **6 = insufficient** (not met). **Lower is better.**
- Each criterion carries a **weight**: **high = 3**, **medium = 2**.
- **Score per candidate = weighted grade average** — like a **school report where main
  subjects count more**: **⌀ = Σ (weight × grade) / Σ (weight)**. The result stays on the
  **1.0–6.0 grade scale** and the **lowest average wins.** (Σ(weight × grade) is only the
  intermediate numerator; the raw sum must not be read on its own — a medium criterion
  scored 6 would otherwise outweigh a high criterion scored 1. Normalising by Σ(weight)
  removes that distortion and also keeps candidates comparable when the set of scored
  criteria differs, e.g. K4 parked or an n/a.)
- **No knock-out criteria are fixed up front.** A single 6 does **not** auto-fail a
  candidate for now. Whether a 6 (or a specific criterion such as K6/K9) becomes a
  knock-out is decided *after* seeing the results (deliberate, to avoid premature
  hardening; may be hardened later).

> Caveat (Goodhart / Devil's Advocate): even a weighted average can mask a failed
> criterion. Because knock-outs are not pre-set, the final decision ADR must look at the
> per-criterion grades, not only the average.

### Criteria K1 to K12

> K4 is **parked** until the tool evaluation is done (decision 2026-10-27): whether a
> candidate's schema is actually published and CI-usable depends on findings the tool
> evaluation must establish first. K8 (owner feasibility) was **dropped**: format
> readability is already guaranteed by YAML as canonical format
> ([ADR-012](./ADR-012-canonical-serialization.md)), and the framework is deliberately
> tool-agnostic about how an owner authors catalogs/rules.

| # | Criterion | Weight | What it measures (measurement points) |
|---|-----------|:------:|----------------------------------------|
| **K1** | Decision-logic power | 3 | Arbitrary **nesting**; boolean **AND/OR** (and XOR); **negation**; **thresholds as a typed value** (not free text); **exceptions / overrides** (permission vs. prohibition). Reference cases: an organisation's architecture-review criteria (nested AND/OR + exceptions), BS-KI 2.1 (threshold ≥ 800 + "kann verzichtet werden"). |
| **K2** | Verbatim separation under co-location | 3 | Logic and verbatim rule text are **structurally separate** (logic never duplicates/overwrites the `statement`), yet the logic **may be co-located at the same control** (not forced into a separate external file only). Verbatim invariant ([catalog-format.md §3](../reference/catalog-format.md)) stays intact. |
| **K3** | OSCAL attachment | 3 | Referenceable from a control (`link`/`back-matter`) without forking NIST. Includes the **lateral (non-conflicting) relation axis** (equivalent-to / subset-of / depends-on / complements) via the NIST **Mapping Collection** ([cascade-as-profiles.md §6](../reference/cascade-as-profiles.md)). |
| **K4** | Schema validatability (CI) | *(parked)* | Published, machine-readable schema (JSON Schema/XSD); CI-capable; covers the K1 constructs. **Parked until the tool evaluation.** |
| **K5** | Stable, semantic IDs (temporal axis) | 3 | **Stability** across versions (same ID for the same requirement); **no re-use** of IDs (not even after retirement); **lifecycle** new / changed / replaced / retired: changed = same ID + version bump; replaced = **predecessor/successor** chain referencing **ID + version** of the old/new control; retired = explicit status + from which version/date, **no** successor. **Semantic** (chapter-based, not page/counter). References valid only on equal ID **and** version (per ADR-014). |
| **K6** | Openness / license | 2 | **OSI-approved** license (verbatim OpenRail guideline: "Use a license which is approved by the Open Source Initiative (OSI)"); open, published standard. O4R compatibility (Apache-2.0) only relevant on code/asset adoption, not on format reference. |
| **K7** | Agent / machine evaluability | 2 | Logic lives in the **OSCAL model** (not a foreign/proprietary format); **canonically YAML** (ADR-012), losslessly machine-processable; **programmatically traversable** without interpreting free text (no prose-only rules). Distinct from K12 (K7 = processable in the standard; K12 = result is deterministic/auditable). |
| **K9** | Stewardship & long-term health | 3 | Org/foundation-backed (not a one-person fork); an official standard steward (NIST, OSI, SPRIND, OpenSSF, …); active maintenance; adoption. Lesson from ADR-015 (archived repo, one-person fork). |
| **K10** | Cascade compatibility (vertical axis) | 3 | Same pattern as K5, on the hierarchical axis: a directed, **versioned** parent/child relation referencing the **parent control's ID + version**; specialization, where a deliberate deviation is **explicit and versioned** (`deviates-from` with parent ID + version), never silent; stability/lifecycle over levels per K5. |
| **K11** | Norm conflict (horizontal axis) | 2 | Conflicts between **competing** requirements are **representable as data**, versioned (ID + version), same pattern as K5/K10, not silently resolved. The format only **surfaces** the conflict; "which applies when" is the **Assessment layer (L4)**, and the human decides. |
| **K12** | Determinism & auditability | 3 | Same input yields reproducibly the same result (no LLM interpretation in the path); **explainable** (which branch/condition fired); conflicts **surfaced as data**; result **documentable/auditable** (for sign-off, diff, re-verification). This is the layer's reason to exist: "here you have deterministic results." |

#### The four relation axes (completeness check, MECE)

Relations between requirements are covered on four axes, all using the **same pattern**
(directed, versioned reference carrying ID + version, as data in YAML/OSCAL):

| Axis | Relation | Where |
|------|----------|-------|
| temporal | predecessor / successor | K5 |
| vertical | parent / child, `deviates-from` | K10 |
| horizontal (conflicting) | competing requirements | K11 (surface only; resolution in L4) |
| lateral (non-conflicting) | equivalent-to / subset-of / depends-on / complements | NIST Mapping Collection, via K3 |

### Decision criteria

The criteria K1 to K12, their weights and the scoring method are recorded above; they were fixed
before the candidates were scored.

## Alternatives

The candidates and their verdicts are recorded in the scoreboard and the analyses below. In short:

| Alternative | Assessment |
|---|---|
| Adopt EuroSCAL / Clouditor (#19), ⌀ 3.07 | not an L2 format; value as an L4 assessment reference |
| Adopt Catala (#15), ⌀ 3.22 | reference only; optional executable upstream |
| Adopt OpenFisca (#21), ⌀ 3.44 | not adopted; parameter and temporal-value reference |
| Adopt Blawx (#20), ⌀ 3.78 | not adopted; foreign engine, single-person fork |
| Adopt Rulemapping / RUML (#14), ⌀ 4.78 | not adopted; proprietary single-vendor SaaS |
| GEMARA (#16), ComplyTime (#17), OECD Law-as-Code (#18), EASA AMC (#22) | assessed, not scored: not an L2 format |
| **Build an own, OSCAL-native format** | **chosen** (specified in ADR-018) |

### Why there is no Pugh matrix

This ADR uses no Pugh matrix. Its comparison is the weighted grading grid recorded below: every
candidate is graded per criterion on a 1-to-6 scale, which is finer than the `+`/`S`/`-` of a Pugh
matrix against a datum. A second, Pugh-style scoring of the same candidates would add nothing and could
contradict the grades. The datum of a Pugh matrix would be the own format, which the grid does not grade;
ADR-018 compares the own format's design options with a Pugh matrix of its own.

### Candidate scores (complete — 9/9)

> All nine candidates (#14–#22) are scored/assessed against the grid above,
> with verbatim evidence. K4 remains **parked** (un-park decision deferred until
> more candidates are scored). Scores use the **weighted grade average**
> ⌀ = Σ(weight × grade) / Σ(weight) over the scored criteria, on the **1.0–6.0 scale**;
> **lower is better**. The final format selection is a **separate, later ADR**; these
> scores inform it.

#### Scoreboard (fills up as candidates are analyzed)

Grades per criterion; "–" = parked (K4); **⌀ = weighted grade average** Σ(W×G)/Σ(W) on
the 1.0–6.0 scale (school report, main subjects weigh more); lower is better.

**Rows sorted by ⌀ (ascending; lower is better); assessed-but-not-scored candidates
(n/a) listed last.**

| Candidate (issue) | K1 | K2 | K3 | K4 | K5 | K6 | K7 | K9 | K10 | K11 | K12 | **⌀** | Verdict |
|-------------------|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:---:|:---:|:---:|:-----:|---------|
| EuroSCAL / Clouditor (#19) | 3 | 2 | 2 | – | 2 | 1 | 4 | 2 | 6 | 5 | 4 | **3.07** | scored; not an L2 format but close (OSCAL-native); high value as an L4 assessment reference → #26/#27 |
| Catala (#15) | 1 | 4 | 5 | – | 4 | 1 | 6 | 2 | 6 | 2 | 1 | **3.22** | reference-only (format); optional executable upstream |
| OpenFisca (#21) | 1 | 4 | 5 | – | 3 | 2 | 5 | 1 | 6 | 5 | 3 | **3.44** | scored; **not adopted** — RaC hybrid (date-versioned parameter YAML + Python logic); best stewardship (K9), AGPL caveat; parameter/temporal-value reference for L2 |
| Blawx (#20) | 1 | 4 | 5 | – | 4 | 1 | 6 | 6 | 6 | 2 | 2 | **3.78** | scored; **not adopted** — Catala-class RaC logic but foreign engine (s(CASP)) + single-person fork (K9); owner-friendly authoring + explainability reference |
| Rulemapping / RUML (#14) | 2 | 6 | 4 | – | 6 | 6 | 4 | 4 | 6 | 5 | 5 | **4.78** | scored; **not adopted** — proprietary, commercialised single-vendor SaaS (ToU §6; Product Update 2026-10-23); process-level handover (ADR-006) stays valid |
| GEMARA (#16) | — | — | — | — | — | — | — | — | — | — | — | **n/a** | assessed, **not scored** (not an L2 rules format — see below); reference-only (format) + interop at the audit/evaluation boundary |
| ComplyTime (#17) | — | — | — | — | — | — | — | — | — | — | — | **n/a** | assessed, **not scored** (not a format — an assessment-**execution** tool); documented in the tooling landscape (ADR-015), not here |
| OECD Law-as-Code (#18) | — | — | — | — | — | — | — | — | — | — | — | **n/a** | assessed, **not scored** (not a format or tool — an international reference/positioning frame); the "why" of O4R → motivation / ADR-005 |
| EASA AMC / AltMoC (#22) | — | — | — | — | — | — | — | — | — | — | — | **n/a** | assessed, **not scored** (a regulatory means-of-compliance construct, not an L2 format); **adopt the semantics** for L2 obligation + L4 presumption/AltMoC → #10/#8/#26 |

#### The analyses

The analysis of each candidate, with the verbatim evidence of its grades, is in
[Rules-format candidates: the nine analyses](../experiments/rules-format-candidate-analyses.md).

### Review outcome (#13 — synthesis over all nine analyses)

**Bottom line: build the L2 rules format, do not adopt one — but reuse named parts of
several candidates for specific layers.** No candidate is adoptable *as the L2 rules
format*: all five scored candidates land between **3.07 and 4.78**, and every Rules-as-Code
tool fails the same O4R-defining axes — **K10 cascade = 6 across the board**, weak OSCAL
attachment (K3), no verbatim model. This is a pattern, not noise: **no existing format
carries the Regulatory Cascade + OSCAL-verbatim combination**, which is precisely the O4R
USP. Therefore O4R **specifies its own OSCAL-native, YAML-canonical, cascade-capable L2
format** and draws **concepts/parts** from the candidates.

**But "not the L2 format" ≠ "not relevant".** The framework is MECE-decomposed into layers,
and the analyses show the right building block per part:

#### Explicit verdict per candidate (adopt / reuse-partial / reference-only / reject)

| Candidate | ⌀ | As L2 format | Concretely for which part/layer | Verdict |
|-----------|:--:|--------------|----------------------------------|---------|
| EuroSCAL / Clouditor (#19) | 3.07 | no | **L4 Assessment**: OSCAL-native metric model, `applicable`/`compliant` split, `security-metrics` governance-repo pattern | **reuse-partial (L4)** → #26/#27 |
| Catala (#15) | 3.22 | no | **L2 concept**: default logic + elicitation pattern (interpretable→deterministic); optional executable **upstream** | **reference-only (concept)** + optional upstream → #8/#12 |
| OpenFisca (#21) | 3.44 | no | **L2 parameter handling**: date-versioned parameter YAML + `metadata.reference` + temporal value history | **reuse-partial (concept)** → #8 |
| Blawx (#20) | 3.78 | no | **Enablement/authoring**: Blockly owner-friendly authoring; s(CASP) justification-tree explainability | **reference-only (concept)** → #8 |
| Rulemapping / RUML (#14) | 4.78 | no | only the legislator→compliance **process handover** (ADR-006); format proprietary/incompatible | **reject (as format)**; process-handover only |
| GEMARA (#16) | n/a | n/a | **interop** at the audit/evaluation boundary (consume O4R/OSCAL downstream) | reference / interop → #26 |
| ComplyTime (#17) | n/a | n/a | **L4 assessment-execution backend** for a consuming assessment agent | backend (other layer) → ADR-015 |
| OECD Law-as-Code (#18) | n/a | n/a | **positioning / the "why"** (Law-as-Code vs. Rules-as-Code vocabulary) | reference (positioning) → motivation.md / ADR-005 |
| EASA AMC / AltMoC (#22) | n/a | n/a | **L4 Assessment semantics (primary) + L2 obligation:** AMC = the regulator-issued solution that makes you **compliant by default** (presumption of compliance); AltMoC = self-chosen path, presumption lost, **demonstrate + prior approval**; plus binding/non-binding obligation typing | **adopt-semantics** → #26/#10/#8 |

#### Consequences fed back into layer stories
- **#8 (Rules Layer spec):** own OSCAL-native L2 format; reuse OpenFisca's date-versioned
  parameter pattern; Catala/Blawx as elicitation + explainability patterns; adopt EASA
  obligation typing (binding/non-binding).
- **#26/#27 (Railway Assessment Profile):** EuroSCAL metric model + `applicable`/`compliant`
  split; **EASA AMC/AltMoC as the core L4 compliance model** — taking the regulator's AMC
  solution yields a **compliant-by-default** result (presumption of compliance), while an
  AltMoC requires an explicit demonstration + competent-authority approval (the MHC decision
  point); GEMARA audit/eval interop; ComplyTime as execution backend.
- **ADR-005 / motivation.md:** OECD Law-as-Code positioning.
- **ADR-006:** amend with the RUML equal-footing re-evaluation result (format not adopted;
  process handover stays valid).

#### K4 un-parked (decision 2026-10-29)
With nine candidates assessed, K4 (schema validatability, CI) is **un-parked**. It was never
decisive for any scored candidate relative to the dominant axes (K10 cascade, K3 OSCAL,
K2 verbatim), so un-parking **does not change the ranking**. The **separate format-selection
ADR** scores K4 for the own-format proposal against the published OSCAL4Rail constraints
schema (CI-validatable by design) — i.e. the own format is expected to score K4 well, which
further supports *build over adopt*. No pre-set knock-outs are introduced retroactively; the
format ADR reads per-criterion grades, not only averages (Goodhart mitigation).

#### Next step (separate ADR, not this one)
The **format-selection + own-L2-format specification** is a separate, later ADR (rules-layer
spec, #8), plus `docs/reference/ecosystem-positioning.md` (the comparison matrix as a
standalone reference). This ADR is their traceable evidence base.

## Consequences

### Consequences as recorded

#### Positive
- Every candidate analysis is scored against one comparable, weighted grid, so the
  final decision is traceable (Definition of Done).
- Format vs. tool are kept on separate axes, preventing a strong format from being
  disqualified by a tool's licensing (and vice versa).
- The four relation axes give an explicit completeness check (MECE).

#### Negative / Risks
- A weighted sum can mask a failed criterion (Goodhart). Mitigation: the final ADR
  reviews per-criterion grades, not only totals; knock-outs can be added later.
- Grades carry subjectivity. Mitigation: each criterion has explicit measurement
  points, and each analysis must cite verbatim evidence for its grade.
- K4 parked means a candidate's CI-validatability is not yet in the total; the final
  ADR must re-score once K4 is un-parked.

### Open points (resolved on completion, 2026-10-29)

- **K4 un-parked** — done (see *Review outcome* → K4 un-parked). Carried into the format ADR.
- **K6/K9 as knock-outs** — decided **no** retroactive knock-outs; the format ADR reads
  per-criterion grades, not only averages (Goodhart mitigation). The individual 6s (e.g.
  RUML K2/K5/K6/K10) already dominate their averages without a hard gate.
- **K10/K11 relation semantics** — no sharpening needed; the analyses applied them
  consistently (K10 = 6 for every RaC candidate confirmed the cascade gap is real, not a
  grid artifact).

### Consequence for ADR-006

[ADR-006](./ADR-006-oscal4rail-vs-rulemapping.md) left the choice of the concrete rules format
open. This ADR answers it. It re-evaluated Rulemapping/RUML on an **equal footing** with all
other candidates (so ADR-006 would not act as a confirmation bias) and scored it ⌀ 4.78.
Outcome: **build the own L2 format, do not adopt** an existing one; **RUML is not adopted as the
L2 format**. What remains valid from ADR-006 is the **positioning** (different problems for
different audiences) and the **process handover** (a Rulemap *could* feed as input into an OSCAL
catalog). The placement/version-coupling mechanism stays as fixed by
[ADR-014](./ADR-014-rules-layer-placement.md).

### Consequence for ADR-005

The original mapping tables of [ADR-005](./ADR-005-law-as-code-relationship.md) listed Rulemapping
as the *adopted* L2 format (citing ADR-006). That is **superseded**: after the equal-footing
re-evaluation of all candidate formats (issues #13–#22), this ADR concludes **build the own L2
format, do not adopt** an existing one. Rulemapping (RUML) scored ⌀ 4.78 and is **not adopted as
the L2 format** (open-standard status, stable/semantic IDs, cascade modelling, and OSCAL-native
verbatim handling are not met).

What of the SPRIND/Rulemapping relationship remains valid:

- The **complementarity positioning** of ADR-005/ADR-006 is unchanged: the two solve different
  problems for different audiences.
- The **process handover** (legislator authoring → compliance management: a Rulemap *could* feed
  as input into an OSCAL catalog) remains a valid ecosystem contact point.
- The cascade still allows an **optional executable upstream** (e.g. a rules-as-code engine such
  as Catala at the top of the cascade) as a *reference-only* concept, without adopting any of
  these as the L2 data model. This is the residual thought migrated from the closed issue #12.

**Review trigger.** Rulemapping is published as an OSI-licensed open standard (re-score the affected criteria), or a new candidate format appears that is OSCAL-native.

## Links

### Sources

- [ADR-012: Canonical Serialization](./ADR-012-canonical-serialization.md) (YAML canonical)
- [ADR-014: Rules-Layer Placement](./ADR-014-rules-layer-placement.md) (separate linked artifact, version coupling)
- [ADR-015: OSCAL AI-Agent Tooling Landscape](./ADR-015-oscal-agent-tooling-landscape.md) (tool vs. reference axis)
- [catalog-format.md](../reference/catalog-format.md) §3 (verbatim), §6 (applicability)
- [cascade-as-profiles.md](../reference/cascade-as-profiles.md) §6 (mapping collection)
- OpenRail open-sourcing practice (OSI-approved license requirement)
- Candidate analysis issues: #14–#22; Rules Layer spec issue #8
