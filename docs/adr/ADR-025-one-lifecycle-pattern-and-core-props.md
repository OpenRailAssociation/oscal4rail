<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# ADR-025: One Lifecycle Pattern for Catalog, Control and Rule; the Core Props of a Catalog

| Field | Entry |
|---|---|
| **ADR number** | 025 |
| **Status** | Accepted |
| **Summary of the decision** | Catalog, control and rule follow the pattern NIST OSCAL uses for the control: the lifecycle status is optional, its absence means current, and the values are the same four NIST words (`experimental`, `deprecated`, `superseded`, `withdrawn`). The rule status therefore becomes optional and loses the value `active` and the axis `active: bool`. The core props of a catalog are `cascade-level` (mandatory) and `lifecycle-status` (optional); `provenance-ref` and `rule-format` are dropped. No status is derived from another level; the change layer and the assessment layer treat the three levels alike. |
| **Relations** | amends [ADR-009](./ADR-009-adaptive-metadata-model.md); amends [ADR-018](./ADR-018-rules-format-oscal-native.md); amends [ADR-019](./ADR-019-change-layer-vcs-native.md); amends [ADR-022](./ADR-022-lifecycle-nist-status.md) |
| **Affected** | Layers 1 to 4: `docs/reference/catalog-format.md` §5, `docs/reference/rules-layer.md` §3, `docs/reference/change-format.md` §4, `docs/reference/assessment-format.md` §6, `schemas/oscal4rail/oscal4rail-catalog-constraints.schema.json`, `schemas/oscal4rail/oscal4rail-rules.schema.json`, `tools/validate.py`, `tools/evaluate.py`, `tools/change.py`, every rule-set and every OSCAL4Rail catalog |
| **Deciders** | Jens Grote |
| **Date** | 2026-12-15 |
| **Last review and reviewer** | n/a |
| **Issue** | [#125](https://github.com/OpenRailAssociation/oscal4rail/issues/125) |

## Decision and rationale

**D1. One lifecycle pattern on three levels.** The catalog, the control and the rule each
have a lifecycle status of their own. On every level the status is optional, a missing status
means current, and the value is one of `experimental`, `deprecated`, `superseded`,
`withdrawn`. Reason: this is how NIST OSCAL treats the control (C1), ADR-022 already applies it
to the control (C2), and the same arguments hold for the catalog and the rule. One pattern is
one thing to learn and one thing to check.

**D2. The catalog status is the OSCAL4Rail prop `lifecycle-status`.** It is a prop of
`metadata` in the OSCAL4Rail namespace, optional, with the values of D1. It states what
happened to the catalog as an entry, as the control status does for a control (ADR-022 D3).
Reason: NIST defines the prop `status` for the control only; in catalog metadata a prop without
`ns` is limited to a closed list that has no status (C3).

**D3. The rule status is optional and has no value `active`.** A rule-set MAY give a rule a
`status`; a rule without `status` is in force. The fixed `lifecycle` axis of a declared status
label takes one of the four values of D1. The value `active` and the axis `active: bool` are
removed. Reason: `active` was the only lifecycle word without a NIST counterpart (C2), and
`active: bool` encoded the same information a second time, consistent with `lifecycle` "by
convention" only and read by no tool (C4).

**D4. Validity still comes from the rules layer only.** A rule is in force when it has no
status or its lifecycle is `deprecated` (still binding for existing systems), as before for
`active` and `deprecated`. Neither the catalog status nor the control status states validity
(ADR-022 D3 unchanged).

**D5. No status is derived from another level.** A `withdrawn` catalog does not make its
controls `withdrawn`, and a control status does not change a rule status. Whether the levels
fit together is content; the validator does not check it (ADR-022 D4 unchanged).

**D6. The core props of a catalog are `cascade-level` and `lifecycle-status`.** `cascade-level`
is mandatory on every OSCAL4Rail catalog, with the values of the `cascade-level` vocabulary
([cascade-as-profiles.md](../reference/cascade-as-profiles.md) §4); its value is the owner's
declaration (ADR-007). `lifecycle-status` is optional (D2). `provenance-ref` and `rule-format`
are dropped. Reason: ADR-009 names the two props without a meaning or values (C5); provenance
is carried by the mandatory provenance props of catalog-format.md §4 and is the subject of #77,
and a rule-set already names its catalog with `catalog-ref`.

**D7. The change layer treats the three levels alike.** A change of the lifecycle status of a
catalog, a control or a rule is a `lifecycle` change with the same categories
(change-format.md §4.2); a missing status is recorded as `current` in `old-lifecycle` /
`new-lifecycle` on all three levels, as it already is for a control. Reason: one pattern in
the artifacts (D1) needs one pattern in the change report; until now a rule reported `active`
and a change of the catalog status was not detected.

**D8. The assessment layer treats catalog and control status alike.** With a rule-set, validity
comes from the rules layer only (D4). Without a rule-set, a control is not assessed when its
own status or the status of its catalog is `experimental`, `superseded` or `withdrawn`; it is
assessed when both are absent or `deprecated`. Reason: without a rule-set the assessment
already reads the control status (assessment-format.md §6); the catalog status is the same
statement one level up. This is no derivation in the sense of D5: no status is written or
changed, the assessment reads both.

**Not decided here:** the values of `cascade-level` for a real catalog (the owner's), the
provenance and sign-off model (#77), and a check that the levels of D5 fit together.

## Context and problem

- **C1.** NIST OSCAL defines the prop `status` for a control, with the allowed values
  `withdrawn`, `deprecated`, `superseded`, `reserved`, `experimental`, `conditional`,
  `modified` (pinned resolved catalog metaschema, `oscal-control-prop-status-value`). The prop
  is optional; NIST has no value for a current control.
- **C2.** ADR-022 uses four of these values on the control and states: "on a control, no
  `status` prop means current". For the rule it kept a fifth value: "`active` | `active` (rule
  status only) | NIST has no word".
- **C3.** In catalog metadata NIST allows only `resolution-tool` and `source-profile-uuid`
  (catalog) and `keywords` (metadata) as props without `ns` (`schemas/nist/name-lists.json`).
- **C4.** rules-layer.md §3.2: "`active: bool` and `lifecycle` are consistent by convention".
  `tools/evaluate.py` and `tools/change.py` decide on `lifecycle` only
  (`IN_FORCE = ("active", "deprecated")`); only the rules schema requires `active`.
- **C5.** ADR-009 lists the core props as "cascade-level (enum), rule-format, lifecycle-status,
  provenance-ref" and calls them "ALWAYS mandatory"; only `cascade-level` has a vocabulary.
  catalog-format.md §5 called the catalog `lifecycle-status` an overlap with the control
  status. Catalog and control are different subjects with a status each; the only conflict
  would be a catalog status that states validity, which D2 and D4 exclude.

## Purpose

- one lifecycle vocabulary and one pattern for catalog, control and rule, read the same way in
  every layer;
- no OSCAL4Rail word where NIST has a pattern;
- one encoding per fact (no second, convention-bound axis);
- core props with a defined meaning, so the clause of catalog-format.md §5 can take effect.

## Constraints and decision criteria

### Constraints

- Every OSCAL4Rail artifact stays valid NIST OSCAL (ADR-008).
- Framework ≠ Content (ADR-007): the framework fixes the props and values, not an owner's
  `cascade-level`.
- Validity is stated in the rules layer only (ADR-022 D3).

### Decision criteria

| ID | Criterion | Weight | Definition |
|---|---|---|---|
| K1 | NIST conformity | 3 | follows the pattern NIST OSCAL uses, adds no word of its own |
| K2 | One source per fact | 3 | each lifecycle fact is encoded once |
| K3 | Effort for adopters | 2 | how much existing artifacts have to change |
| K4 | Simplicity | 2 | number of rules and words a reader has to learn |

## Alternatives

| Alternative | Advantages | Disadvantages | Assessment |
|---|---|---|---|
| **A. As before** (rule status required, with `active` and `active: bool`; all four core props mandatory) | no change for existing rule-sets | three patterns (control, rule, catalog); a word NIST does not have; a second axis by convention; two core props without meaning | datum |
| **B. One NIST pattern on three levels** (chosen) | one pattern and one vocabulary; no own word; one encoding | every rule-set that declares `active` changes (breaking before 1.0) | best on K1, K2, K4 |
| **C. A mandatory status with an explicit word for current on all three levels** | the status is always visible | adds a word to the control that NIST does not have; changes every catalog and every rule-set | worst on K1 and K3 |

### Pugh matrix

| Criterion | Weight | Datum: A | B | C |
|---|---|---|---|---|
| K1 NIST conformity | 3 | S | + | - |
| K2 One source per fact | 3 | S | + | S |
| K3 Effort for adopters | 2 | S | - | - |
| K4 Simplicity | 2 | S | + | S |
| **Weighted sum** | | 0 | 6 | -5 |

The scores are the author's judgement. B stays ahead if K3 is weighted 3 (B: 5). Not verified:
how many rule-sets of adopting organisations exist outside this repository.

## Consequences

- **Specifications.** catalog-format.md §5: core props `cascade-level` and `lifecycle-status`,
  the overlap note replaced; rules-layer.md §3: `status` MAY, lifecycle axis with four values,
  no `active: bool`; change-format.md §4: `current` on all three levels, the catalog as a
  target; assessment-format.md §6: the catalog status read with the control status.
- **Tools and tests.** Constraints schema: `cascade-level` mandatory, `lifecycle-status` with
  four values. Rules schema: `status` optional, no `active`, no `active: bool`.
  `tools/evaluate.py` and `tools/validate.py`: a rule without status is in force.
  `tools/change.py`: a rule gaining or losing a status is a lifecycle change, as for a control.
  `tools/change.py` also detects a change of the catalog `lifecycle-status` (D7). No
  reference tool assesses without a rule-set yet, so D8 is stated in assessment-format.md §6
  and not checked by a tool. With `cascade-level` mandatory, `tools/validate.py` checks the
  authority floor (profile-projection.md §7.2) for a decision record on an authority basis.
- **Artifacts.** Every rule-set drops `active` from its status vocabulary; every OSCAL4Rail
  catalog declares `cascade-level`. The synthetic examples are changed in this repository;
  `catalogs/bs-ki` stays unchanged (historical proof of concept, `catalogs/bs-ki/README.md`).
- **Breaking change** for adopters: rule-sets with `active` and catalogs without
  `cascade-level` fail the validator. Permitted before 1.0 (Semantic Versioning), stated in the
  release notes.
- **Easier:** one lifecycle to explain and to check. **Harder:** a current rule or catalog is
  recognised by an absent prop, not by a word.
- **Review trigger:** when NIST OSCAL adds a status to catalog metadata, or an owner needs one
  of the three NIST values ADR-022 does not use.

## Links

- NIST OSCAL v1.2.3 catalog model, control `status`:
  <https://pages.nist.gov/OSCAL-Reference/models/v1.2.3/catalog/json-reference/>
- [ADR-009](./ADR-009-adaptive-metadata-model.md), [ADR-018](./ADR-018-rules-format-oscal-native.md),
  [ADR-022](./ADR-022-lifecycle-nist-status.md)
- [#125](https://github.com/OpenRailAssociation/oscal4rail/issues/125), #77
