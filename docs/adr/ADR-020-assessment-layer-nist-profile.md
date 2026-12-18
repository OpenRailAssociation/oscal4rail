<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# ADR-020: Assessment Layer (L4): a Railway Profile over the NIST Assessment model, not a fork

| Field | Entry |
|---|---|
| **ADR number** | 020 |
| **Status** | Accepted |
| **Summary of the decision** | Layer 4 is a thin additive railway profile over the NIST `assessment-results` model, not a fork: OSCAL4Rail specifics ride on props in the OSCAL4Rail namespace and an additive constraints schema. The four-level railway verdict is encoded twice, as a `compliance-level` prop and as the binary NIST `state`, and the validator checks that they agree. A result declares the level at which the human release sits (attestation, guardrail or seed) and makes it referenceable, without the framework prescribing the level. AMC and AltMoC use a `recommended-means` link on the control and evidence in the result. |
| **Relations** | refines [ADR-007](./ADR-007-tooling-foundation.md) |
| **Affected** | Layer 4, `schemas/oscal4rail/oscal4rail-assessment.schema.json`, `docs/reference/assessment-format.md`, `tools/validate.py`, `tools/evaluate.py` |
| **Deciders** | Jens Grote |
| **Date** | 2026-11-10; amended 2026-12-02 |
| **Last review and reviewer** | n/a (restructured 2026-12-18, #131; the earlier form is in the Git history; the weights and the Pugh matrix are a reconstruction for the decider to review) |
| **Issue** | [#26](https://github.com/OpenRailAssociation/oscal4rail/issues/26), [#27](https://github.com/OpenRailAssociation/oscal4rail/issues/27), [#10](https://github.com/OpenRailAssociation/oscal4rail/issues/10), [#131](https://github.com/OpenRailAssociation/oscal4rail/issues/131) |

## Decision and rationale

> Status note: Profile-over-NIST via props/ns; dual-encode 4-level scale with binary state; declared human-control level; AMC via recommended-means, 2026-11-10.

The decision is stated in four points below, one per decision axis, as recorded:

**D1 (axis A). Profile over NIST via props and namespace,** with one additive constraints schema.

**D2 (axis B). The four-level scale is encoded twice and cross-checked** against the NIST `state`.

**D3 (axis C). The human release is declared and referenceable at a level the owner chooses.**

**D4 (axis D). AMC and AltMoC use `link rel="recommended-means"` and result evidence.**

The amendment of 2026-12-02 at the end refines the result model (#26).

### Decision as recorded (2026-11-10)

**Realize Layer 4 as a thin additive Railway Profile over the NIST `assessment-results`
model.** No bespoke assessment format; NIST stays the base, OSCAL4Rail specifics ride on
`props` under `ns=https://oscal4rail.openrailassociation.org/ns`, hardened by a new
additive constraints schema `schemas/oscal4rail/oscal4rail-assessment.schema.json` (same
pattern as `oscal4rail-catalog-constraints.schema.json`).

Concretely, across four decision axes:

1. **Approach = profile over NIST (props/ns).** Every valid O4R assessment is a valid NIST
   assessment; the additive schema is the only own surface (K1, K6, K7, K8).

2. **Four-level scale = dual-encode with a validator cross-check.** The binary NIST
   `finding.target.status.state` is kept for NIST tooling; the 4-level verdict rides on a
   `compliance-level` prop under the O4R `ns`. The validator enforces the mapping
   (`fully → satisfied`; `partially`/`not → not-satisfied`; `not-applicable` signalled via
   the prop), so the two encodings cannot drift (K1, K2, K6). Prose justification goes in
   `status.remarks`; `status.reason` stays a NIST token.

3. **Human control = a declared, referenceable release level.** `assessor-type`
   (`human|agent|hybrid`) is descriptive. The **gate** is the human release, which the
   result MUST declare and reference at one of these levels, owner's choice:
   per-step attestation (`result.attestations` + `responsible-party`), an approved
   guardrail/agent/MCP definition, or an approved seed/instance configuration. L4 requires
   the *level to be named and the release to be referenceable*; it does not mandate which
   level (K4).

4. **AMC/AltMoC = control-level `link rel="recommended-means"` + result evidence.** An AMC
   is a recommended-means link on the control; a result that cites it carries the
   presumption of compliance, a result that does not (AltMoC) MUST carry explicit
   demonstration evidence. No standalone AMC schema (K5, reusing #10).

#### Scope note (Framework ≠ Content, ADR-007)

The assessment *criteria* are verbatim, owner-owned text on the control
(`part name="assessment-criteria"`). L4 defines the *shape* of an assessment and the
*additive constraints*; it never authors criteria or verdicts. The worked example under
`examples/assessment/` is illustrative, not a real regulation.

## Context and problem

### Problem statement

The Assessment Layer records *whether a system satisfies a control*. NIST OSCAL already
provides a **Released** assessment model (`assessment-results`) in OSCAL 1.x; the NIST
reference notes the layer "will be expanded in OSCAL 2.0". The task is therefore not to
invent an assessment format but to decide how OSCAL4Rail **profiles** the existing one so
it carries railway needs without forking.

#### Facts (verified 2026-11-10, against the pinned NIST schemas and an independent reader)

Read from `schemas/nist/oscal-assessment-results.json` (OSCAL 1.2.3, draft-07, pinned via
ADR-008), confirmed by building a walking skeleton and parsing it with an independent NIST
reader (`compliance-trestle`), which reads every field below back out of its NIST model:

- `assessment-results` requires `uuid, metadata, import-ap, results`.
- `result` requires `uuid, title, description, start, reviewed-controls`; it has native
  `attestations`, `observations`, `findings`, `risks` slots.
- `finding` requires `uuid, title, description, target`; `finding.target` requires
  `type, target-id, status`.
- **`finding.target.status.state` is binary only: `satisfied | not-satisfied`.**
- `finding.target.status.reason` is a **TokenDatatype** (`anyOf` token | enum
  `pass|fail|other`), **not** free prose — prose belongs in `status.remarks`. (The
  independent reader caught this where the repo JSON-Schema pass alone did not.)
- `property` requires `name, value`; optional `ns` is the sanctioned extension point.
- `responsible-party` requires `role-id, party-uuids`.

**Key constraint (verified, not assumed):** a 4-level railway scale cannot replace the
binary NIST `state`; it must ride on `props` under an OSCAL4Rail `ns`. That *is* the
"profile, not fork" mechanism, identical to how L1/L2/L3 extend NIST.

## Purpose

We make this decision in order to

- keep every OSCAL4Rail assessment a valid NIST assessment,
- express the railway verdict and the assessor type without losing NIST tooling,
- make the human release demonstrable without prescribing where it sits.

## Constraints and decision criteria

### Decision drivers

Derived from the architecture requirements (issues #26/#10/#27), not from the options. Each
driver is the yardstick a considered option is measured against; the yardstick was fixed
before the options were weighed.

1. **K1 — Profiles NIST, no fork (hard).** Every valid OSCAL4Rail assessment MUST be a
   valid NIST assessment (#26 AC "Profiles NIST (not a fork)"; ADR-007; Framework ≠ Content
   ADR-007).
2. **K2 — Four-level railway scale (hard).** `fully | partially | not | not-applicable`
   must be expressible (#26 AC "railway scale").
3. **K3 — assessor-type (high).** `human | agent | hybrid` must be expressible (#26 AC
   "by humans or agents").
4. **K4 — Meaningful Human Control as a frame (hard).** Any autonomous evaluation
   (`agent`/`hybrid`) happens **inside a demonstrable human release**. The release may sit
   at different levels — per step (attestation), at the guardrail (an approved
   agent/MCP/policy definition), or at the seed/instance configuration. L4 MUST let a
   result **name the level** at which the human release sits and make that release
   **referenceable**; it MUST NOT prescribe the level. (Exploration evidence: a mandatory
   human sign-off exists in only one of three real artifacts — it must be enforced
   additively; Goodhart protection.)
5. **K5 — AMC/AltMoC without a bespoke schema (high).** Presumption-of-compliance (AMC
   followed) and AltMoC (alternative chosen → must demonstrate) must be expressible by
   reusing the EASA construct, not a standalone O4R schema (#10, closed).
6. **K6 — Machine-evaluable for human/agent/automation + compliant-by-default in CI
   (hard).** The verdict must be readable by a human, an agent and automation, and the
   artifact must validate through the ADR-013 pass (report + exit code) so a pipeline can
   gate on it ("compliant by default", including in code development).
7. **K7 — Traceability to the catalog (high).** "What applies to me": the result links
   back to the controls via `import-ap` + `reviewed-controls` (NIST-native traceability).
8. **K8 — Owner authority / verbatim (hard).** Assessment criteria live on the control
   (owner-owned, verbatim); L4 invents no requirement text (ADR-007, Invariant 1).

### Decision criteria

The decision drivers K1 to K8 above are the criteria, weighted: hard = 3, high = 2.

| ID | Criterion | Weight |
|---|---|---|
| K1 | Profiles NIST, no fork | 3 |
| K2 | Four-level railway scale | 3 |
| K3 | Assessor type | 2 |
| K4 | Meaningful Human Control as a frame | 3 |
| K5 | AMC/AltMoC without a bespoke schema | 2 |
| K6 | Machine-evaluable and compliant by default in CI | 3 |
| K7 | Traceability to the catalog | 2 |
| K8 | Owner authority and verbatim | 3 |

## Alternatives

| Axis | Options | Chosen |
|---|---|---|
| A: how L4 relates to NIST | A1 own format or fork; A2 profile over NIST; A3 wait for OSCAL 2.0 | **A2** |
| B: four-level scale and NIST `state` | B1 props only; B2 dual-encode with cross-check; B3 both, no cross-check | **B2** |
| C: where the human release sits | C1, C2, C3 one level only; C4 the result declares the level | **C4** |
| D: AMC/AltMoC encoding | D1 an own AMC schema; D2 `recommended-means` link and evidence | **D2** |

The detailed assessment per axis follows below.

### Pugh matrix

For axis A, the structural choice. Datum: **A1**, an own format. `+` better, `S` same, `-` worse than the datum; the weighted sum is the sum of the weights of the `+` minus the sum of the weights of the `-`.

| Criterion | Weight | A1 (datum) | A2 | A3 |
|---|---|---|---|---|
| K1 Profiles NIST, no fork | 3 | S | + | + |
| K2 Four-level railway scale | 3 | S | S | - |
| K3 Assessor type | 2 | S | S | - |
| K4 Meaningful Human Control as a frame | 3 | S | S | - |
| K5 AMC/AltMoC without a bespoke schema | 2 | S | S | - |
| K6 Machine-evaluable, compliant by default in CI | 3 | S | + | - |
| K7 Traceability to the catalog | 2 | S | + | S |
| K8 Owner authority and verbatim | 3 | S | S | S |
| **Weighted sum** | | **0** | **+8** | **-10** |

Reading and limits:

- **Reconstruction.** The alternatives and their assessment are from the original record; the weights and the scores were assembled on 2026-12-18 to make the reasoning visible. They were not the basis of the decision. The decider reviews them.
- **Sensitivity.** A2 stays first under every single change of a weight; A3 delivers nothing now and
  stays last.
- Axes B to D are decided by hard drivers (B1 fails K6, B3 fails K1 through drift, C1 to C3 each fail
  K4's "do not prescribe the level", D1 fails K1 and #10); a Pugh matrix would add nothing there.

### The options in detail

#### Axis A — how L4 relates to NIST

**A1: Own assessment format / fork (rejected).**
- (−) Violates K1 by definition; loses free NIST-tooling interoperability (K6/K7 only with
  own effort). Inconsistent with L1/L2/L3, which all profile NIST.

**A2: Profile NIST via props/ns + additive constraints schema (CHOSEN).**
- (+) Satisfies K1; keeps NIST tooling (an independent NIST reader parses the skeleton).
- (+) Minimal own surface — one additive schema, same pattern as L1 (Occam).
- (+) Carries K2/K3/K4 add-ons on the sanctioned `props/ns` extension point (K5/K7/K8 too).

**A3: Wait for OSCAL 2.0 (rejected).**
- (−) Delivers nothing now; #26/#27 stay open. The 1.x assessment models are Released and
  sufficient to build on.

#### Axis B — four-level scale vs. binary NIST `state`

**B1: props only, ignore `state` (rejected).**
- (−) A NIST reader then sees no status → weakens K6 (NIST-tooling interoperability).

**B2: dual-encode `state` + `compliance-level` prop, with a validator cross-check (CHOSEN).**
- (+) K2 and K6 both met; NIST tooling reads `state`, humans/agents read the 4-level prop.
- (+) The cross-check actively protects K1 against the two encodings drifting (Goodhart).

**B3: both fields, no cross-check (rejected).**
- (−) Prop and `state` can silently diverge — the silent-drift/Goodhart case the invariants
  forbid.

#### Axis C — where the human release sits (K4)

**C1 attestation at the result / C2 approved-guardrail reference / C3 seed-release
reference (each alone: rejected as the *only* option).**
- (+) Each satisfies K4 for one anchoring level.
- (−) Each covers only one of the three legitimate levels; prescribing one breaks K4's
  "do not mandate the level".

**C4: multi-level — the result declares which level the human release sits at, and makes it
referenceable (CHOSEN).**
- (+) Satisfies K4 as framed: level named + release referenceable, level not prescribed.
- (+) C1/C2/C3 become the permitted *expressions* of C4, not competing designs.

#### Axis D — AMC/AltMoC encoding

**D1: a standalone O4R AMC schema (rejected).**
- (−) Excluded by #10 ("no separate oscal4rail-amc schema") and would breach K1.

**D2: control `link rel="recommended-means"` + result evidence (CHOSEN).**
- (+) Expresses presumption-of-compliance and AltMoC with NIST-native means only; reuses
  the EASA construct as prior art (K5), no new schema.

## Consequences

### Consequences as recorded

#### Positive

- L4 is consistent with L1/L2/L3: profile over NIST, `ns`-props, additive constraints
  schema, ADR-013 two-pass validation. One mental model across all four layers.
- A system's compliance is readable by humans, agents and automation from the same artifact,
  and gateable in CI (K6, "compliant by default").
- "Profile, not fork" is empirically demonstrated: an independent NIST reader
  (compliance-trestle) parses the example and reads the O4R `ns`-props, the finding state,
  the sign-off and `import-ap` back out of its NIST model.

#### Negative / trade-offs

- **Dual encoding (B2) is bookkeeping.** Two fields must agree; the burden is moved into the
  validator cross-check rather than removed. Accepted: it is the price of staying
  NIST-tooling-readable while carrying a 4-level scale.
- **C4 shifts responsibility to the owner** to declare the release level honestly. L4 can
  require the declaration to be present and referenceable, but cannot verify that the named
  guardrail/seed release was itself meaningful. Accepted: that is Meaningful Human Control,
  not a tooling guarantee.
- **Deliberate deviation from issue wording.** #27 says "against BS-KI"; the walking skeleton
  uses an illustrative, self-contained catalog to prove integrability first. The BS-KI
  worked example is refined as a follow-up, not newly scoped.

#### Re-evaluation trigger (NIST schema evolution)

This decision is bound to the pinned NIST stand (1.2.3; assessment models Released; `state`
binary). **If** a new NIST OSCAL version extends the assessment model — a new pinned tag in
`schemas/nist/manifest.json` (ADR-008), in particular the announced OSCAL 2.0 assessment
expansion — **then** this decision MUST be re-evaluated against drivers K1–K8 and the ADR
status reviewed (Accepted / Superseded). Specifically, a native multi-level verdict in 2.0
would turn B2's dual encoding from a necessity into a simplification opportunity, not a
breaking change.

Status on 2026-12-18: the assessment schema, `assessment-format.md` and the arc42 entry exist; the
BS-KI example shows the levels `attestation` and `guardrail` (#27, closed).

### Follow-ups (as recorded)

- #26 Schema `schemas/oscal4rail/oscal4rail-assessment.schema.json` — the additive
  constraints (hardens `compliance-level`, `assessor-type`, the required declared
  human-release level) so the ADR-013 pass 2 reports `o4r=pass` instead of `skipped`.
- #26 Spec `docs/reference/assessment-format.md` (this ADR is its decision basis).
- #27 Second worked example demonstrating a C4 level other than per-step attestation
  (e.g. `assessor-type: agent` with an approved-guardrail or seed release reference), so all
  three K4 anchoring levels are shown, and a fuller BS-KI walkthrough.
- Register ADR-020 in arc42 chapter 9 (the master list of architecture decisions).

**Review trigger.** NIST changes the assessment models (see the re-evaluation trigger in the consequences), or an owner needs a release level that the three levels cannot express.

## References

### Sources

- Issues #26 (railway Assessment Profile over NIST), #10 (AMC/AltMoC, closed), #27 (example).
- [ADR-007](./ADR-007-tooling-foundation.md), [ADR-008](./ADR-008-reproducible-schema-acquisition.md),
  [ADR-013](./ADR-013-validator-consolidation.md), [ADR-018](./ADR-018-rules-format-oscal-native.md),
  [ADR-019](./ADR-019-change-layer-vcs-native.md).
- `docs/experiments/l4-assessment-exploration.md` (the proof-before-specification exploration).
- NIST OSCAL Assessment Layer: https://pages.nist.gov/OSCAL/learn/concepts/layer/assessment/
- EASA — Acceptable Means of Compliance (AMC) and Alternative Means of Compliance (AltMoC):
  https://www.easa.europa.eu/en/document-library/acceptable-means-compliance-amcs-and-alternative-means-compliance-altmocs

## Amendments

> **Amendment (2026-12-02, [#26](https://github.com/OpenRailAssociation/oscal4rail/issues/26));
> in force with the merge of the v0.9 pull request
> ([#127](https://github.com/OpenRailAssociation/oscal4rail/pull/127)).** It fixes
> what this ADR left open, as specified in `docs/reference/assessment-format.md`:
> - **One spelling of the scale, NIST words where NIST has them** (#104): `compliance-level`
>   ∈ `satisfied | partially-satisfied | not-satisfied | not-applicable` (the walking
>   skeleton used `fully-satisfied`; Decision point 2 said "fully / partially / not").
> - **The verdict is per finding, one finding per assessed control.** `compliance-level`
>   rides on `finding.props`, with an O4R prop `control-id` naming the control; the
>   walking skeleton carried it on the result, which assesses many controls.
> - **Mapping to the binary NIST state** (Decision point 2): `satisfied` → `satisfied`;
>   `partially-satisfied` and `not-satisfied` → `not-satisfied`; `not-applicable` →
>   `satisfied` with `status.reason: not-applicable` (a requirement that does not apply
>   cannot be violated; the token keeps the difference visible to NIST tooling). The
>   validator cross-checks it.
> - **The human release level** (Decision point 3) is the result prop
>   `human-release-level` ∈ `attestation | guardrail | seed`. `attestation` requires a
>   result attestation with a responsible party and a `sign-off` part; `guardrail` and
>   `seed` require a result link `rel="human-release"` to the approved definition.
> - **AMC citation** (Decision point 4): the finding prop `means-of-compliance` ∈
>   `amc | alternative`; `amc` names the AMC with `recommended-means` (the `href` of the
>   control's `link rel="recommended-means"`); `alternative` requires at least one
>   related observation (the demonstration).
> - **Retired controls and rules** (ADR-022): which rules are assessed follows the rule
>   lifecycle (in force: `active`, `deprecated`); without a rule-set, a control with
>   `status` `experimental`, `superseded` or `withdrawn` is not assessed.

> **Relationship to prior ADRs.** [ADR-007](./ADR-007-tooling-foundation.md) named the
> Assessment Layer as "Layer 4" over the NIST OSCAL Assessment model. This ADR specifies
> that layer. It reuses the mechanisms the sibling layer ADRs already established:
> [ADR-018](./ADR-018-rules-format-oscal-native.md) (L2) and
> [ADR-019](./ADR-019-change-layer-vcs-native.md) (L3) both realize their layer as a thin
> additive profile over stock NIST plus an `oscal4rail` `ns`, validated by an additive
> constraints schema. [ADR-008](./ADR-008-reproducible-schema-acquisition.md) pins the NIST
> schemas by tag + SHA; [ADR-013](./ADR-013-validator-consolidation.md) is the two-pass
> validator this layer plugs into. Requirements come from issues #26 (railway Assessment
> Profile over NIST), #10 (AMC/AltMoC, closed) and #27 (worked example).
