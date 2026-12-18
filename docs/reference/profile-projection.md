<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# Profile Projection and Tailoring — reference

**Status:** Accepted ([ADR-021](../adr/ADR-021-profile-projection-and-tailoring.md)) · **Layer:** 1 (Catalog, profiles) with Layer 2 (Rules) as source and Layer 4
(Assessment) as consumer · **Base:** NIST OSCAL Profile model

This reference states how an organisation answers, from one source, *which controls apply
to me, how are they classified, and where did we deviate, on whose authority?* It
specifies the mechanism only. Risk classes, roles, authorities and decisions are the
organisation's content (Framework ≠ Content,
[ADR-007](../adr/ADR-007-tooling-foundation.md)).

Sources: NIST OSCAL Profile model v1.2.3
(<https://pages.nist.gov/OSCAL-Reference/models/v1.2.3/profile/json-reference/>, pinned
schema `schemas/nist/oscal-profile.json`); decisions
[ADR-018](../adr/ADR-018-rules-format-oscal-native.md) (rules) and ADR-021 (this layer).
Schemas: `schemas/oscal4rail/oscal4rail-profile-projection-constraints.schema.json`,
`schemas/oscal4rail/oscal4rail-profile-basis.schema.json`. Worked example:
[`examples/profiles/projection/`](../../examples/profiles/projection/README.md).

---

## 1. Purpose

A rule-set (L2) decides per control whether it applies in a context. A NIST profile
selects controls from a catalog. A projection profile is a profile **derived** from the
rules, so the applicability logic is kept once, in the rules (single source of truth). The
cascade of regulations ([cascade-as-profiles.md](./cascade-as-profiles.md)) is a separate
use of profiles: a projection profile may also be one level of the cascade.

## 2. The profile chain

```
catalog (L1) ──selected and classified by──► profile A (generated) ──imported and tailored by──► profile B (organisational)
                      ▲                                                                                 │
rule-set (L2) + complete context ─────────────┘                    profile basis (risk classes, authorities) ◄┘
```

| Artifact | Owner | Edited by hand | Carries |
|---|---|---|---|
| profile A, `profile-kind: generated` | derived | never | the selection and classification that follow from the rules and one complete context |
| profile B, `profile-kind: organisational` | the organisation | yes | the import of A, the exclusions, one decision record per exclusion |
| profile basis (root `profile-basis`) | the organisation that defines profiles | yes | risk classes, authority roles, parties; one per organisation |

Both profiles are plain NIST OSCAL profiles; resolving B with standard NIST profile
resolution yields the catalog that applies to the system. Profile A is written by
`tools/evaluate.py profile` from the rule-set and a context file
([assessment-format.md §8](./assessment-format.md)).

## 3. Profile A (generated)

### 3.1 Source and context (`metadata.props`, OSCAL4Rail namespace)

| prop | Required | Meaning |
|---|---|---|
| `profile-kind` | yes | `generated` |
| `rule-set-href`, `rule-set-version` | yes | the rule-set it was derived from (a rule-set has no uuid; it is identified by its catalog and `metadata.version`) |
| `context` | yes, one per dimension | `class` = the dimension, `value` = its value; the context is **complete**: every dimension the rule-set reads with `context('…')` has a value |
| `evaluation-date` | yes | the date dated parameters are evaluated at |
| `risk-class` | optional | the system's risk class, if the context was built from one (§6) |

`metadata.links[rel="profile-basis"]` names the profile basis when a risk class is used.

The context of profile A **MUST** be complete, and `rule-set-version` **MUST** be the
`metadata.version` of the rule-set that `rule-set-href` resolves to.

### 3.2 Selection

`imports[0]` names the catalog and selects with `include-controls` the controls whose rule
applies in the context: two outcomes per rule, *applies* or *does not apply*, no third
outcome. Without a rule-set, a control is selected if one of its L1 `applicability`
classes matches the context ([catalog-format.md §6](./catalog-format.md)).

### 3.3 Classification (`modify.alters[].adds[].props`, OSCAL4Rail namespace)

Each selected control receives the classification of its rule, copied from the rule and
its declared axes ([rules-layer.md §3](./rules-layer.md)):

| prop | Value |
|---|---|
| `rule-id` | the rule that decided |
| `modality` | the owner's modality label |
| `binding`, `rank`, `polarity` | the modality's semantics axes |
| `tailorable` | the rule's `tailorable` field (`false` if absent) |
| `lifecycle` | `deprecated`, only when the rule that decided is deprecated: it is in force and will be withdrawn ([rules-layer.md §4](./rules-layer.md)) |

Every classification prop **MUST** equal the value of the rule that decided, and `rule-id`
**MUST** name a rule of the control.

A control whose rule is deprecated **MUST** carry `lifecycle: deprecated`; any other control
**MUST NOT** carry `lifecycle`. A rule without status is current and states nothing; a rule that is
`experimental`, `superseded` or `withdrawn` is not in force and selects no control.

### 3.4 The verbatim boundary

A projection profile **MUST NOT** change the owner's text on resolution:

- no `modify.alters[].removes`;
- an `alters[].adds` entry carries `props` only, never `parts`, `title`, `params` or
  `links`;
- no `modify.set-parameters`.

## 4. Two cases

| | Case A: selection by class | Case B: deviation from the rules |
|---|---|---|
| What | the system's classification (risk class, context) decides which controls apply | profile B excludes a control that profile A selected |
| Where | profile A | profile B, `imports[].exclude-controls` |
| Record | none per control; the classification of the system is the decision | **one decision record per excluded control** |

Including a control A did not select is a stricter choice, not a deviation, and needs no
record.

## 5. Profile B and the decision record

`metadata.props`: `profile-kind: organisational`, `generated-profile-uuid` (the uuid of
the A it imports); `metadata.links[rel="profile-basis"]`. `imports[0].href` points at A.
The imported profile **MUST** be a generated profile, and `generated-profile-uuid` **MUST**
be its uuid.

A decision record is a `back-matter.resources[]` entry with the prop
`o4r-artifact: tailoring-decision`:

| Field | Required | Meaning |
|---|---|---|
| `control-id`, `catalog-version` | yes | the excluded control and the catalog version decided against |
| `basis` | yes | `risk` or `authority` |
| `description` (NIST resource field) | yes | the rationale, as written by the decider |
| `responsible-role`, `responsible-party` | yes | a role id and a party uuid of the profile basis |
| `decision-date` | yes | ISO date |
| `profile-version` | yes | the version of profile B that records the decision |
| `signed-off-by`, `signed-off-date` | yes | a party uuid of the profile basis, ISO date |
| `risk-class` | for `basis: risk` | a class id of the profile basis |
| `authority-role` | for `basis: authority` | a role id of the profile basis |

Every excluded control **MUST** have a decision record, and every decision record **MUST**
name an excluded control. A record **MUST** carry the fields marked as required. Its
`catalog-version` **MUST** be the version of the catalog the imported profile selects from,
and its `profile-version` the version of profile B. The roles and parties a record names
**MUST** be declared in the profile basis.

- **Risk basis**: a rule of the control **MUST** declare `tailorable: true`, and the
  `risk-class` **MUST** be a class of the profile basis.
- **Authority basis**: the role's basis, scope and validity are taken from the profile
  basis, not repeated in the record.
- **Sign-off**: the record says who signed off and when, in the artifact. It depends on no
  feature of a version control system ([ADR-026](../adr/ADR-026-owner-approval-in-the-artifact.md)); version control provides the
  history.
- **Re-verification of the delta**: one resource per decision, with a stable uuid, so a
  diff of profile B shows exactly which decisions were added, changed or removed.

## 6. The profile basis: risk classes

```yaml
profile-basis:
  rule-set-ref: { href: <rule-set>, version: <its metadata.version> }
  risk-classes:
    defined-by-role: <role id of this basis>
    classes:
    - id: <class id>
      label: <the organisation's wording, verbatim>
      binds-to: { scale: <a scale of the rule-set's vocabularies.ordinal-scales>, value: <a value of it> }
      dimensions: { <dimension>: <value> }   # optional
```

A system classified with a class receives the class's `dimensions` and, as a dimension
named like the scale, the bound value. A class **MUST** be bound to a scale the rule-set
declares and to a value of that scale. The framework defines no class name and hard-codes no role.

## 7. Authority and the authority floor

### 7.1 The authority model

An authority is a NIST `metadata.roles[]` entry of the profile basis with props in the
OSCAL4Rail namespace; who holds it is a NIST `responsible-party`:

| prop | Required | Meaning |
|---|---|---|
| `authority-basis` | yes | the basis, cited from its source, never paraphrased |
| `authority-level` | yes | a value of the `cascade-level` vocabulary ([cascade-as-profiles.md §4](./cascade-as-profiles.md)) |
| `authority-scope` | yes, one or more | a control id, or `*` for every control (not combined with ids) |
| `valid-from` | yes | ISO date |
| `valid-until` | optional | ISO date, not before `valid-from` |
| `occasion` | optional | the occasion the authority is limited to |

The framework checks form only. An authority role **MUST** carry the required props, its
`authority-level` **MUST** be a value of the `cascade-level` vocabulary, and `valid-until`
**MUST NOT** be before `valid-from`. For a record on an authority basis, the
`authority-scope` of the role **MUST** cover the control, and the decision date **MUST**
lie in the role's validity. Whether an authority is legally valid is outside the framework.

### 7.2 The authority floor (contract)

> **IF** profile B excludes control *c* for a system with context *x*, **AND** the rule-set
> evaluates the rule of *c* as applicable in *x*, **AND** the cascade level of the norm *c*
> belongs to is above the `authority-level` of the authority role the record names,
> **THEN** the exclusion is invalid.

"Above" follows `international` > `eu` > `national` > `agency` > `industry` > `company` >
`system`. The cascade level of the norm is the catalog's core prop `cascade-level`
([catalog-format.md §5](./catalog-format.md)). A validator or evaluator **MUST** report such an
exclusion as invalid. That the rule of *c* applies in *x* follows from profile A, which
selected *c* for the context.

### 7.3 Two neutral cases

| Case | Norm of the control | Authority | Result |
|---|---|---|---|
| A requirement of a higher norm | a statutory requirement at `national` level (for example for a critical-infrastructure system) | a role at `company` level | the exclusion is **invalid**: the norm is above the authority's level |
| An internal guideline | a guideline of the organisation at `company` level | a role at `company` level whose scope covers the control | the exclusion is **admissible** on the authority basis; the record is required |

Both cases are illustrative; the levels of real norms and authorities are the
organisation's declaration.

## 8. Relation to the other layers

- **Layer 2 (Rules)** is the source: profile A is derived from `applies-when`, the modality
  axes and `tailorable`; the rule-set declares the ordinal scales risk classes bind to.
- **Layer 3 (Change)**: a change of the rule-set or the context regenerates profile A; a
  change of profile B is a Git diff of its records.
- **Layer 4 (Assessment)** starts from the requester's resolved profile B, evaluates the
  rules, and checks the admissibility of decision records, including the authority floor
  ([ADR-020](../adr/ADR-020-assessment-layer-nist-profile.md)).

## 9. Validation

`tools/validate.py --strict` dispatches a profile with `profile-kind` to the projection
constraints and checks across artifacts: for A, the rule-set resolves and its version
matches, the context is complete, the classification equals the rule; for B, the imported
A is generated and named by uuid, every exclusion has a record and every record an
exclusion, the record's roles and parties are declared, the risk class exists and the rule
is tailorable for a risk basis, and the authority role cites a basis and covers the control
and the decision date for an authority basis, and the authority floor holds (§7.2). A profile basis is validated with its
metadata against the NIST metadata definition.

## 10. Known inconsistencies (open points of ADR-021)

1. **Scales are declared by the rule-set only.** An organisation that needs a scale the
   rule-set does not declare cannot bind a risk class to it.
2. **Profile A without a rule-set.** Deriving profile A from the L1 applicability matrix
   alone (§3.2) needs the context dimensions of the catalog to be declared; the generator
   (`tools/evaluate.py profile`, [assessment-format.md §8.4](./assessment-format.md))
   requires a rule-set for now.
