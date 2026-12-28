<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# ADR-028: The Change Report Is a Complete Version Mapping with One Set of Categories

| Field | Entry |
|---|---|
| **ADR number** | 028 |
| **Status** | Accepted |
| **Summary of the decision** | Every control present in both versions is one `map` of the change report; a control without a change carries the relationship `unchanged`, so the report is a complete, valid NIST mapping also when nothing changed or controls were only added (#72). The change format states one set of compared fields and categories that the detection procedure applies unchanged: `inverted` instead of "replaced", the lifecycle categories `activated` and `experimental`, applicability changes as `content-changed`, and a fixed precedence (#73). It does not decide the content of any change. |
| **Relations** | amends [ADR-019](./ADR-019-change-layer-vcs-native.md) |
| **Affected** | Layer 3, `tools/change.py`, `schemas/oscal4rail/oscal4rail-change.schema.json`, `docs/reference/change-format.md` §4 |
| **Deciders** | Jens Grote |
| **Date** | 2026-12-02 |
| **Last review and reviewer** | n/a |
| **Issue** | [#72](https://github.com/OpenRailAssociation/oscal4rail/issues/72); [#73](https://github.com/OpenRailAssociation/oscal4rail/issues/73) |

## Decision and rationale

**D1. Every control present in both states is one `map`** (#72; ADR-019 D7). A control without a
change carries the relationship **`unchanged`** (O4R change namespace). The report is then a
complete mapping of the old version onto the new one, which also makes the provenance
`status: complete` literally true. Added controls stay in the `target-gap-summary`. Reason: the
pinned NIST schema requires `maps` with `minItems: 1` on every mapping (C1); a report that lists
only changes cannot be valid when nothing changed on both sides.

**D2. The reference CLI validates its own output.** It validates in both passes (NIST mapping
schema and OSCAL4Rail change schema) before writing the report. It never exits `0` after emitting
an invalid report: an invalid report is not written, and the exit code is non-zero. The only input
that still cannot be represented is an old state without any control; the CLI rejects it as an
input error and writes no report.

**D3. Consumers filter `unchanged`** maps (one comparison on `@relationship`).

**D4. One set of compared fields and categories** (#73). `change-format.md` §4 states it (§4.1,
§4.2) and the detection procedure (§4.6) applies it unchanged.

**D5. The category is `inverted`, not "replaced"** (polarity flip; ADR-019 D3), in the ADR, the
specification and the schema.

**D6. Lifecycle categories** (ADR-019 D1). `activated` (a present rule or control enters into
force, e.g. `experimental` → `active`) and `experimental` join `deprecated`, `superseded`,
`withdrawn`. The category is named by the new state. `activated` is a map, not `added`: the
control exists on both sides.

**D7. Applicability** (ADR-019 D3). A change of the L1 `applicability` props is reported with or
without L2, as `content-changed` (`changed-field: control.applicability`) with the affected
contexts; a change of `applies-when` as `content-changed` (`rule.applies-when`). Neither is
graded as tightened or relaxed: the obligation words of L1 have no declared order, and widening
an expression would need an evaluation over the context space. The rows "applicability covers
more / fewer contexts" of ADR-019 D3 are withdrawn.

**D8. Precedence:** rule lifecycle > control lifecycle > strength > content; further changed
fields of the same control are listed in `also-changed` props.

**Not decided here:** whether a change was classified as the owner would judge it; that is the
owner's verification (ADR-019 D8).

## Context and problem

- **C1.** The pinned NIST schema requires `maps` with `minItems: 1` on every mapping (#72).
- **C2.** After [ADR-022](./ADR-022-lifecycle-nist-status.md) there are no removed controls;
  one-sided changes reduce to newly added controls.
- **C3.** Before this decision, `change-format.md` §4 did not state one set of compared fields
  and categories for the detection procedure (#73).

## Purpose

- every report the reference CLI writes is a valid NIST mapping, also for an additions-only
  release and for a release without any change;
- one set of categories that the specification, the schema and the detection use alike;
- no fake precision in the grading of applicability.

## Constraints and decision criteria

### Constraints

- The report stays a valid NIST `mapping-collection` on the unchanged NIST schema (ADR-019 D7,
  ADR-016, ADR-018).
- The tools never validate content (ADR-019 D8).

### Decision criteria

The criteria are those of the comparison recorded with #72. Their weights were not recorded.

| ID | Criterion |
|---|---|
| K1 | every emitted report is valid NIST OSCAL |
| K2 | an additions-only release is still reported |
| K3 | no artificial content in the report |
| K4 | stays on the NIST Mapping Model (no fork) |
| K5 | consumer effort |
| K6 | report size |

## Alternatives

| Alternative | Advantages | Disadvantages | Assessment |
|---|---|---|---|
| **(a)** no report, exit code only | every emitted report is valid | loses additions-only releases; two outputs | datum |
| **(b)** another carrier | | needs a carrier outside the Mapping Model; two carriers | |
| **(c)** a placeholder map | additions-only release reported | puts a map into the report that describes nothing | |
| **(d) complete mapping** (chosen) | valid; additions-only reported; no artificial content; stays on the Mapping Model | larger report | chosen |

### Pugh matrix

Recorded with #72 against the status quo "changes only", which is alternative (a).

| Criterion | (a) no report + exit code | (b) other carrier | (c) placeholder map | **(d) complete mapping** |
|---|---|---|---|---|
| every emitted report is valid NIST OSCAL | + | + | + | + |
| additions-only release still reported | − | S | + | + |
| no artificial content in the report | + | S | − | + |
| stays on the NIST Mapping Model (no fork, ADR-016/018) | + | − | + | + |
| consumer effort | − (two outputs) | − (two carriers) | − (ignore placeholder) | S (filter `unchanged`) |
| report size | + | S | S | − |

(a) loses additions-only releases; (b) needs a carrier outside the Mapping Model; (c) puts a map
into the report that describes nothing. (d) is chosen. The matrix is unweighted as recorded; the
scores are the author's judgement. Not verified: the sensitivity of the ranking.

## Consequences

- **Specifications.** `change-format.md` §4 (§4.1, §4.2, §4.6): one set of compared fields and
  categories (D4 to D8); the report as a complete version mapping (D1).
- **Tools and tests.** `tools/change.py` writes one `map` per control present in both states,
  validates its output in both passes and exits non-zero on an invalid report (D2); the schema
  names `inverted`, `activated`, `experimental` and `unchanged`.
- **Easier:** an additions-only release and a release without a change are valid reports.
  **Harder:** the report is larger; consumers filter `unchanged` (D3).
- **Review trigger:** the NIST Mapping Model allows a mapping without `maps`, or an owner needs
  a grading of applicability changes.

## Links

- [ADR-019](./ADR-019-change-layer-vcs-native.md), [ADR-022](./ADR-022-lifecycle-nist-status.md)
- `docs/reference/change-format.md` §4
- [#72](https://github.com/OpenRailAssociation/oscal4rail/issues/72),
  [#73](https://github.com/OpenRailAssociation/oscal4rail/issues/73),
  [#127](https://github.com/OpenRailAssociation/oscal4rail/pull/127)
