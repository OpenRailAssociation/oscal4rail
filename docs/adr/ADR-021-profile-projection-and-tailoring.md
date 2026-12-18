<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# ADR-021: Profile Projection and Tailoring

| Field | Entry |
|---|---|
| **ADR number** | 021 |
| **Status** | Accepted |
| **Summary of the decision** | Which controls apply to a system is derived once, from the rule-set and a complete context, into a generated profile A. The organisation tailors it in its own profile B, where every exclusion has a decision record with a basis (risk class or authority) and a sign-off. A profile never changes the owner's verbatim statement, and the authority floor is checked in Layer 4. The framework fixes the mechanism, not any organisation's risk classes, roles or decisions. |
| **Relations** | refines [ADR-018](./ADR-018-rules-format-oscal-native.md); amended-by [ADR-026](./ADR-026-owner-approval-in-the-artifact.md) |
| **Affected** | `docs/reference/profile-projection.md`, `tools/validate.py` (projection profiles), `tools/evaluate.py` (Layer 4), `schemas/oscal4rail/` |
| **Deciders** | Jens Grote |
| **Date** | 2026-12-14 |
| **Last review and reviewer** | n/a |
| **Issue** | [#106](https://github.com/OpenRailAssociation/oscal4rail/issues/106) |

## Decision and rationale

### D1: Two profiles, one source

- **Profile A (generated)** is derived from a rule-set (L2) and a **complete context**. It
  selects the controls whose rules apply and classifies each selected control. It is never
  edited by hand; it is regenerated when the rule-set or the context changes.
- **Profile B (organisational)** belongs to the organisation. It imports profile A and
  carries the tailoring: deviations from A, each with a decision record. The generator
  never writes profile B.
- Both are plain NIST OSCAL profiles. Resolving B (and A through it) with standard NIST
  profile resolution yields the catalog that applies to the system.

The rules stay the single source of the applicability logic (SSOT). Without a rule-set,
profile A is derived from the static L1 `applicability` matrix
([catalog-format.md §6](../reference/catalog-format.md)): a control is selected if one of
its `applicability` classes matches the context. Where both exist, the rule-set decides;
a disagreement between L1 and L2 is an error of the validator (#114,
[rules-layer.md §7.1](../reference/rules-layer.md)), so the two cannot drift apart.

### D2: What a generated profile carries

| Where | What | Meaning |
|---|---|---|
| `metadata.props` (O4R ns) | `profile-kind: generated` | the profile is generated, not authored |
| `metadata.props` (O4R ns) | `rule-set-href`, `rule-set-version` | the rule-set it was derived from: where it is, and its version (a rule-set has no uuid of its own; it is identified by the catalog it serves and its `metadata.version`, ADR-014) |
| `metadata.props` (O4R ns) | `context` (one per dimension; `class` = dimension, `value` = value) | the complete context it was derived from |
| `metadata.props` (O4R ns) | `evaluation-date` | the date dated parameters were evaluated at (#105) |
| `metadata.props` (O4R ns) | `risk-class` | optional: the risk class of the system (a class id of the profile basis, D7) the context was built from |
| `metadata.links` | `rel: profile-basis` | the organisation's profile basis (D5), if a risk class was used |
| `imports[0]` | `href` + `include-controls` | the catalog and the selected controls |
| `modify.alters[].adds[].props` (O4R ns) | `rule-id`, `modality`, `binding`, `rank`, `polarity`, `tailorable` | the classification of each selected control, copied from the rule and its declared axes |

### D3: The verbatim statement is never touched

A projection profile (A or B) **MUST NOT** use `modify.alters[].removes`, and an
`alters[].adds` entry **MUST** carry `props` only: no `parts`, no `title`, no `params`, no
`links`. This closes the path by which resolution could change the owner's text (Fact 4).
`set-parameters` is not used by a projection profile either; parameters are rule-set data
(ADR-018 point 6).

### D4: Two cases, kept apart

- **Case A, selection by class.** Which controls apply follows from the classification of
  the system (its risk class and the other context dimensions). That classification is
  the decision; it is made once per system, in the context of profile A. No per-control
  record is needed.
- **Case B, deviation from the rules.** Profile B excludes a control that profile A
  selected (`imports[].exclude-controls`). Every such exclusion **MUST** have a decision
  record (D6). Including a control that A did not select (a stricter choice) is not a
  deviation and needs no record.

### D5: The profile basis: risk classes and authorities, once per organisation

The organisation that defines profiles (typically the CIO or CISO organisation for IT;
the framework hard-codes no role) keeps **one profile basis**: an OSCAL4Rail artifact
with the root `profile-basis`, beside its profiles. Profiles A and B reference it with
`metadata.links[rel="profile-basis"]`; nothing in it is copied into the profiles
(single source of truth for all profiles that share it).

- **Its `metadata` is the NIST metadata assembly**, unchanged: `roles`, `parties`,
  `responsible-parties`. A role that may decide deviations is an **authority**; its
  attributes ride on the role's `props` in the OSCAL4Rail namespace:
  - `authority-basis`: the cited basis (for example a provision of company law or a
    power of attorney), quoted from the source, never paraphrased;
  - `authority-level`: the cascade level of the authority's scope, a value of the
    `cascade-level` vocabulary ([cascade-as-profiles.md §4](../reference/cascade-as-profiles.md));
  - `authority-scope`: the controls the authority may decide on (control ids, or `*`);
  - `valid-from`, `valid-until`: the validity of the authority;
  - `occasion`: optional, the occasion the authority is limited to.
  `responsible-parties` name who holds each role.
- **`risk-classes`** (D7) and the role that defines them (`defined-by-role`).

The framework checks the form of the basis (fields present, values in the vocabulary,
roles referenced exist). Whether an authority is legally valid is outside the framework.
This is distinct from the authority meta-model of
[ADR-010](./ADR-010-configurable-authority-meta-model.md), which describes how
**regulations** stand in authority to each other; D5 describes which **roles** of an
organisation may decide a deviation.

### D6: The decision record (case B)

> **Note (2026-12-18, [ADR-027](./ADR-027-nist-metaschema-check-and-known-upstream-findings.md) D8).** `oscal-cli` reports a
> warning for a resource without `rlink` or `base64`. It is a recommendation; the file is valid. A
> decision record as a NIST action would remove it but needs roles and parties inside profile B and a
> breaking change; the effort stands in no relation to the benefit. D6 stays as decided.

A decision record is a `back-matter.resources[]` entry of profile B with the O4R prop
`o4r-artifact: tailoring-decision`. A resource is used, not a set of metadata props,
because one record has many fields and a prose rationale: the resource keeps them together
(its own `uuid`, `props`, and the rationale as `description`), and the profile stays valid
NIST OSCAL. Fields (props in the OSCAL4Rail namespace unless noted):

| Field | Required | Meaning |
|---|---|---|
| `control-id` | yes | the excluded control |
| `catalog-version` | yes | the catalog version the decision was made against |
| `basis` | yes | `risk` or `authority` |
| `description` (NIST resource field) | yes | the rationale, as written by the decider |
| `responsible-role` | yes | a role id of the profile basis |
| `responsible-party` | yes | a party uuid of the profile basis |
| `decision-date` | yes | ISO date |
| `profile-version` | yes | the version of profile B that records the decision |
| `signed-off-by` | yes | a party uuid of the profile basis |
| `signed-off-date` | yes | ISO date |
| `risk-class` | when `basis: risk` | the risk class of the system (a class id of the profile basis) |
| `authority-role` | when `basis: authority` | the role whose authority is used (a role id of the profile basis) |

- **Risk basis.** Allowed only for a control whose rule is declared tailorable
  (`tailorable: true`, D8). The record names the system's risk class.
- **Authority basis.** The record names the authority role; the role's basis, scope and
  validity are taken from the profile basis, not repeated in the record.
- **Sign-off.** The record states who signed off and when. The cryptographic evidence is
  the signed commit of the profile version in the version control system
  ([ADR-019](./ADR-019-change-layer-vcs-native.md) D1: the VCS carries authorship and
  sign-off). The framework checks that the fields are present and refer to declared roles
  and parties; it does not judge whether a decision is right.
- **Re-verification of the delta.** Because each record is its own resource with a stable
  `uuid`, a diff of profile B shows exactly which decisions were added, changed or
  removed; the owner re-verifies only that delta.

**Where the sign-off of a deviation lives (decided).** The decision and its sign-off are
recorded in profile B: they are the organisation's act and belong to the artifact that
expresses it. What ADR-018 §9 places in Layer 4 is the **evaluation**: whether a record is
admissible (form, authority floor) and whether the decision was approved as a matter of
assessment. Layer 4 reads the record from profile B; it does not hold a second copy.

### D7: Risk classes bind to an ordinal axis the rules read

A risk class is declared in the profile basis as a named bundle of context values, bound to
one value of an ordinal scale that the rule-set declares in `vocabularies.ordinal-scales`:

```yaml
risk-classes:
  defined-by-role: <role id>
  classes:
  - id: <class id>
    label: <the organisation's wording, kept verbatim>
    binds-to: { scale: <scale name declared by the rule-set>, value: <a value of that scale> }
    dimensions: { <dimension>: <value>, ... }
```

The organisation invents the words; the binding maps them onto the fixed axis; only the
axis is read by the machine (the same pattern as ADR-018 point 8). When a system is
classified with a class, the context for profile A receives the class's `dimensions` and,
as one more dimension named like the scale, the bound value. A class bound to a scale that
the rule-set does not declare, or to a value not in that scale, is an error.

**Open point (recorded).** The scale is declared on the rule-set side. An organisation that
needs a scale the rule-set does not declare cannot bind to it; whether an organisation may
declare its own scales, and how the rules would read them, is not decided here.

### D8: Tailorability is a dimension of its own

Strength of obligation (`modality`: `binding`, `rank`, `polarity`) and tailorability are two
dimensions: a binding rule may be tailorable on a risk basis, a recommended rule may not.
`modality` is therefore **not** reused. A rule declares tailorability with an optional
boolean field `tailorable` (default `false`) in the rule-set. It is the rule author's
declaration (L2), read by the profile layer; the framework defines no default other than
"not tailorable".

### D9: The authority floor (contract, checked in Layer 4)

Stated as a contract (EARS, unwanted behaviour):

> **IF** profile B excludes control *c* for a system with context *x*, **AND** the rule-set
> evaluates the rule of *c* as applicable in *x*, **AND** the cascade level of the norm *c*
> belongs to is above the `authority-level` of the authority role the decision record
> names, **THEN** the exclusion is invalid.

"Above" follows the order of the `cascade-level` vocabulary, most significant first:
`international` > `eu` > `national` > `agency` > `industry` > `company` > `system`.
Example: an authority at `company` level cannot exclude a control of a norm at `national`
level, such as a statutory requirement for a critical-infrastructure system. The check is
Layer 4 work (#105 builds the evaluation it needs). **Dependency:** the cascade level of
the norm is the catalog's `cascade-level` core prop, mandatory since [ADR-025](./ADR-025-one-lifecycle-pattern-and-core-props.md)
([catalog-format.md §5](../reference/catalog-format.md)); for a catalog that does not declare
it, the floor cannot be evaluated, and an evaluator reports that as
a technical error, not as a finding.

### D10: Scoping decisions such as critical infrastructure

Whether a scoping decision (for example "is this a critical-infrastructure system") belongs
in the upstream rules or arises only in the organisation's profile depends on the norm, not
on the framework. Both are expressible: upstream rules read it as a context dimension in
`applies-when`; the organisation supplies the value through the system's context or risk
class. The framework does not decide which one a given norm uses.

### D11: Assessment starts from the requester's profile

An assessment ([ADR-020](./ADR-020-assessment-layer-nist-profile.md)) starts from the
requester's resolved profile B ("what applies to me, where do I stand"). Only if no profile
exists is one proposed from the request. A context extracted from free text is shown to a
human for confirmation before the deterministic evaluation, and a proposed profile is not
binding until a human signs it (Meaningful Human Control).

### D12: Schema placement

The constraints for projection profiles are a **separate** additive schema,
`oscal4rail-profile-projection-constraints.schema.json`, beside the cascade profile
schema. A profile is a projection profile if its metadata carries the prop `profile-kind`;
the validator dispatches on that (subtype `projection-profile`). A projection profile may
also be a cascade level and then carries the cascade props as well; the two schemas do not
overlap.

### Scope note (Framework ≠ Content, ADR-007)

The framework fixes the mechanism: the profile chain, the props, the record, the basis and
the contracts. It defines no risk class, no role, no authority and no tailoring decision of
any organisation, and it never judges whether a deviation is right.

## Context and problem

The rules layer ([ADR-018](./ADR-018-rules-format-oscal-native.md)) decides per control
whether it applies in a given context. A NIST OSCAL **profile** selects controls from a
catalog. Today a profile is authored by hand, so the logic that decides "which controls
apply" exists twice: once in the rules, once in the hand-made selection. An organisation
needs to answer, from one source: *which controls apply to me, how are they classified,
and where did we deviate, on whose authority?*

### Facts (verified 2026-12-02 against the pinned NIST OSCAL 1.2.3 profile schema)

1. A profile `import` carries `href` and either `include-all` or `include-controls`,
   optionally `exclude-controls` (selection by plain ids); it has no `props` and no field
   for a rationale.
2. `modify.alters[]` targets a `control-id` and carries `removes[]` and `adds[]`. An `add`
   may carry `title`, `params`, `props`, `links` and `parts`. A `remove` matches by name,
   class, id, item name or namespace.
3. Profile `metadata` carries `props`, `links`, `roles`, `parties` and
   `responsible-parties`; `back-matter.resources[]` carry `props`, a `description` and
   `rlinks`.
4. On resolution, `adds` of `parts` or `title` and `removes` would change the control text
   the resolved catalog shows. Without a constraint, a profile could change the verbatim
   statement ([catalog-format.md §3](../reference/catalog-format.md)).

### Direction agreed in the design discussion (#106)

Derivation, not a second source; a profile chain A (generated) → B (organisational);
classification per control as props, never touching the statement; risk classes defined by
the organisation that defines the profile; two outcomes per rule with a complete context
(#105); two cases kept apart (A: selection by class, B: deviation with a record); an
authority basis recorded and checked for form only; an authority floor checked in Layer 4;
assessment starts from the requester's profile.

## Purpose

We make this decision in order to

- answer from one source which controls apply to a system, how they are classified, and where
  the organisation deviated, on whose authority,
- keep the logic that decides applicability in one place, the rules, and not a second time in a
  hand-made selection,
- make every deviation visible, with a basis and a sign-off, so that the owner re-verifies only
  the delta,
- leave the owner's verbatim statement untouched by every profile.

## Constraints and decision criteria

### Constraints

- A profile is a NIST OSCAL profile (pinned 1.2.3). Its `import` carries no props and no
  rationale (Fact 1), so a decision record needs another place in the artifact.
- The verbatim statement is never changed (Fact 4, [catalog-format.md §3](../reference/catalog-format.md)).
- Framework ≠ Content ([ADR-007](./ADR-007-tooling-foundation.md)): the framework fixes the
  mechanism, not any organisation's classes, roles or decisions.

### Decision criteria

| ID | Criterion | Weight | Definition |
|---|---|---|---|
| K1 | One source of the applicability logic | 3 | the rules decide; no second, hand-made copy |
| K2 | Decisions survive regeneration | 3 | an organisation's tailoring is not overwritten when the profile is regenerated |
| K3 | Deviations are visible and recorded | 2 | each deviation has a basis and a sign-off, and its delta can be reviewed |
| K4 | Reproducible | 2 | the same rules and context give the same profile |
| K5 | Few artifacts and conventions | 1 | the less new structure, the better |

## Alternatives

The alternatives answer different questions: A and B the overall way a profile is produced, C
the outcome of a rule, D the storage of a record, E the place of the authorities, F the
tailorability. The Pugh matrix below compares the overall structure (A, B and the chosen
chain); C to F are decided by their reasons.

| Alternative | Advantages | Disadvantages | Assessment |
|---|---|---|---|
| **A. Hand-authored profiles (status quo)** | no new conventions | the applicability logic exists twice; deviations are invisible | rejected (K1, K3) |
| **B. One profile that is generated and edited** | one file | regeneration overwrites the organisation's decisions, or the generator must merge them | rejected in favour of the A to B chain (K2) |
| **C. Partial evaluation with a third outcome ("undetermined")** | a profile can be produced from an incomplete context | "undetermined" is neither applicable nor not applicable and travels into the assessment as fake precision | rejected (#105: two outcomes, complete context required) |
| **D. Decision records as flat metadata props** | no back-matter | many fields per record must be grouped by `class`, and the rationale is long prose | rejected in favour of one back-matter resource per record (D6) |
| **E. Roles, parties and authorities inside every profile B** | self-contained profiles | the same authorities would be copied into every profile of the organisation (silent drift) | rejected in favour of one profile basis (D5) |
| **F. Express tailorability through `modality`** | no new field | conflates two dimensions (D8) | rejected |
| **Chosen: generated profile A, organisational profile B (D1)** | one source; decisions live in B and survive regeneration; deviations recorded | two profiles, a profile basis and records to maintain | chosen |

### Pugh matrix

Datum: **A**, the hand-authored profile (status quo). `+` better, `S` same, `-` worse than the
datum; the weighted sum is the sum of the weights of the `+` minus the sum of the weights of the
`-`.

| Criterion | Weight | A (datum) | B (one profile, generated and edited) | Chosen (profile A to B) |
|---|---|---|---|---|
| K1 One source of the applicability logic | 3 | S | + | + |
| K2 Decisions survive regeneration | 3 | S | - | S |
| K3 Deviations visible and recorded | 2 | S | S | + |
| K4 Reproducible | 2 | S | + | + |
| K5 Few artifacts and conventions | 1 | S | S | - |
| **Weighted sum** | | **0** | **+2** | **+6** |

Reading and limits:

- The scores were assigned after the decision, to make its reasoning visible; they were not the
  basis of the decision. They are the author's judgement and open to challenge.
- **Sensitivity.** With K5 weighted 3 instead of 1, the sums are B +2 and the chosen design +4;
  with K2 weighted 1 instead of 3, B +4 and the chosen design +6. The chosen design stays first.
- Devil's advocate: the chosen design costs the most structure (K5), and its authority floor
  depends on a core prop that is not yet in force (see Consequences).

## Consequences

### Positive

- "Which controls apply to me" is answered from the rules, once, and reproducibly.
- Every deviation is visible, has a basis and a sign-off, and its delta is reviewable.
- The verbatim statement cannot be changed by a projection profile.
- All artifacts stay valid NIST OSCAL; resolution uses standard NIST profile resolution.

### Negative and trade-offs

- A new OSCAL4Rail-native artifact, the profile basis (like the rule-set, it has no NIST base
  schema of its own; its `metadata` is the NIST assembly).
- A new optional rule field, `tailorable`.
- The authority floor depends on the catalog's `cascade-level`, mandatory since [ADR-025](./ADR-025-one-lifecycle-pattern-and-core-props.md).
- The generator of profile A and the checks of the floor are Layer 4 work.

### Follow-ups

- #108 constraints schema for projection profiles; #109 risk classes; #110 decision record;
  #111 authority model and floor; #112 worked example; #113 reference document.
- #107 validator enforcement; #114 L1/L2 agreement.
- #105 evaluator (two outcomes, complete context) and the generator of profile A.

### Review trigger

When ADR-009 is decided (the authority floor, D9), and when the open point of D7 (an
organisation's own ordinal scales) is taken up.

## Links

- NIST OSCAL v1.2.3 profile model (`import`, `modify/alters`, `metadata`, `back-matter`):
  https://pages.nist.gov/OSCAL-Reference/models/v1.2.3/profile/json-reference/
- Pinned schema: `schemas/nist/oscal-profile.json` (`schemas/nist/manifest.json`)
- [ADR-018](./ADR-018-rules-format-oscal-native.md) (rules, ordinal scales, L2/L4 boundary),
  [ADR-019](./ADR-019-change-layer-vcs-native.md) (VCS carries sign-off),
  [ADR-020](./ADR-020-assessment-layer-nist-profile.md) (assessment),
  [ADR-022](./ADR-022-lifecycle-nist-status.md) (lifecycle)
- `docs/reference/cascade-as-profiles.md` (cascade levels), `docs/reference/rules-layer.md`
