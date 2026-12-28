<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# ADR-029: The Assessment Result Model: Scale, Verdict per Finding, Release Level and AMC Citation

| Field | Entry |
|---|---|
| **ADR number** | 029 |
| **Status** | Accepted |
| **Summary of the decision** | The Assessment Layer fixes what ADR-020 left open, as specified in `docs/reference/assessment-format.md` (#26): one spelling of the compliance scale with NIST words, one verdict per finding naming its control, the mapping to the binary NIST state, the human release level as a result prop, and the citation of an AMC or an alternative. It does not decide whether a system meets a requirement. |
| **Relations** | amends [ADR-020](./ADR-020-assessment-layer-nist-profile.md) |
| **Affected** | Layer 4, `docs/reference/assessment-format.md`, the assessment constraints schema, `tools/validate.py` |
| **Deciders** | Jens Grote |
| **Date** | 2026-12-02 |
| **Last review and reviewer** | n/a |
| **Issue** | [#26](https://github.com/OpenRailAssociation/oscal4rail/issues/26) |

## Decision and rationale

**D1. One spelling of the scale, NIST words where NIST has them** (#104; ADR-020 D2).
`compliance-level` ∈ `satisfied | partially-satisfied | not-satisfied | not-applicable`.

**D2. The verdict is per finding, one finding per assessed control.** `compliance-level` rides on
`finding.props`, with an O4R prop `control-id` naming the control. Reason: a result assesses many
controls, so a verdict on the result cannot name one.

**D3. Mapping to the binary NIST state** (ADR-020 D2). `satisfied` → `satisfied`;
`partially-satisfied` and `not-satisfied` → `not-satisfied`; `not-applicable` → `satisfied` with
`status.reason: not-applicable` (a requirement that does not apply cannot be violated; the token
keeps the difference visible to NIST tooling). The validator cross-checks it.

**D4. The human release level** (ADR-020 D3) is the result prop `human-release-level` ∈
`attestation | guardrail | seed`. `attestation` requires a result attestation with a responsible
party and a `sign-off` part; `guardrail` and `seed` require a result link `rel="human-release"` to
the approved definition.

**D5. AMC citation** (ADR-020 D4). The finding prop `means-of-compliance` ∈ `amc | alternative`;
`amc` names the AMC with `recommended-means` (the `href` of the control's
`link rel="recommended-means"`); `alternative` requires at least one related observation (the
demonstration).

**Not decided here:** whether a system meets a requirement; that is the assessment's result and
the owner's verification (Meaningful Human Control).

## Context and problem

- **C1.** The walking skeleton used `fully-satisfied`; [ADR-020](./ADR-020-assessment-layer-nist-profile.md)
  decision point 2 said "fully / partially / not".
- **C2.** The walking skeleton carried the verdict on the result, which assesses many controls.
- **C3.** ADR-020 left these points open; the specification `assessment-format.md` fixes them (#26).

## Purpose

- the scale uses the NIST words where NIST has them;
- a verdict names the control it is about;
- a NIST processor reads the result without knowing OSCAL4Rail.

## Constraints and decision criteria

### Constraints

- The result stays a valid NIST `assessment-results` document (ADR-020 D1).
- The tools check form and consistency of the encoding, never content (ADR-019 D8).

### Decision criteria

No criteria were recorded with the decision (#26).

## Alternatives

No alternatives were weighed with the decision (#26). The earlier forms named in C1 and C2 are the
reference; a Pugh matrix is not given because no scoring was recorded and none is invented here.

## Consequences

- **Specifications.** `assessment-format.md`: the scale, the finding model, the mapping, the
  release level and the AMC citation (D1 to D5).
- **Tools and tests.** The validator cross-checks the mapping of D3 and the required parts of
  D4 and D5.
- **Review trigger:** NIST changes the assessment-results state values, or an owner needs a
  verdict that the four values cannot express.

## Links

- [ADR-020](./ADR-020-assessment-layer-nist-profile.md), [ADR-022](./ADR-022-lifecycle-nist-status.md)
- `docs/reference/assessment-format.md`
- [#26](https://github.com/OpenRailAssociation/oscal4rail/issues/26),
  [#127](https://github.com/OpenRailAssociation/oscal4rail/pull/127)
