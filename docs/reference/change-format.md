# Change Impact Layer (Layer 3) — reference

> Normative reference for the OSCAL4Rail Change Impact Layer. Decision:
> [ADR-019](../adr/ADR-019-change-layer-vcs-native.md) (VCS-native interpretation, Git
> core, framework defines the interface and documents the method, it does not build the
> consuming engine). Reuses [ADR-014](../adr/ADR-014-rules-layer-placement.md) (version
> coupling via `metadata.version`) and [ADR-018](../adr/ADR-018-rules-format-oscal-native.md)
> (L2 modality semantics) and the cascade relations of
> [cascade-as-profiles](./cascade-as-profiles.md). Schema:
> `schemas/oscal4rail/oscal4rail-change.schema.json`.

## 1. What Layer 3 answers

Given two versions of a governance artifact, Layer 3 answers, at control level and beyond
a prose changelog:

1. **What** changed (which controls / rules were added, retired, or altered)?
2. **How severe** is each change (activated, experimental, deprecated, superseded, withdrawn, tightened, relaxed, inverted, content-changed)?
3. **Who** is affected (which applicability contexts, which downstream cascade levels)?
4. **What action** does the change require of the affected owner?

L3 is the **semantic interpretation of a version control change**. It is not a file-diff
engine and not a second source of truth (ADR-019 D1).

## 2. The VCS is the change machine (ADR-019 D1, D2)

Governance-as-Code keeps the artifact in a version control system. The VCS already
provides, natively and authoritatively:

| The VCS (Git) provides | L3 does not re-build it |
|---|---|
| `git diff base..head`, `git log` — what changed, commit-exact | the line diff |
| authorship, sign-off, DCO — who, with which approval | the approval record |
| the Merge/Pull Request — the governed change process itself | the review process |
| tags / `metadata.version` — which state is which version | version storage |

L3 **consumes** a VCS change (a ref range `base..head`) and adds only the governance
semantics the VCS cannot express (section 4).

### 2.1 Git core, not a forge platform

The change source is **Git refs**, never a forge-specific API. The same method runs on
GitHub, GitLab, Codeberg, Gitea, Forgejo, Radicle and plain local Git (Pareto: the Git
core covers the ecosystem with one path). A forge platform (its CI, its MR/PR comment API)
is an **optional, exchangeable adapter** on top, not part of the layer. A **file fallback**
(`--from <file> --to <file>`) covers the VCS-less case. Non-Git VCS (e.g. SVN) are out of
scope; the file fallback absorbs them.

## 3. Relationship to `git diff` and the MR process

`git diff` and L3 are complementary, not redundant:

- `git diff` answers *which bytes changed*. It sees `recommended` → `binding` as a text
  change.
- L3 answers *what that change means for the obligation and for downstream owners*. It
  sees the same edit as an obligation **tightening** and routes the impact.

L3 is therefore best run **where the change is already governed**: as a check in the Merge
Request (CI), producing a report the reviewer reads alongside the diff. Git stays the
single source of truth; the L3 report is a derived, non-stored interpretation.

## 4. The change model

The change model states, in one place, **which fields are compared** (4.1), **which
categories a change can have** (4.2) and **how a category is derived** (4.3 to 4.5). The
detection procedure (4.6) applies exactly these definitions; nothing else is compared.

### 4.1 Compared fields

A control is identified across versions by its stable `control-id`; a rule by its
`rule-id`. A rule belongs to the control named by its `control-id`. For a control present
in both states, these fields are compared, and only these:

| Layer | `changed-field` | What is compared |
|---|---|---|
| L1 | `catalog.lifecycle-status` | the catalog's OSCAL4Rail prop `lifecycle-status` (no prop = current), once per report (§4.3) |
| L1 | `control.status` | the NIST control prop `status` (no prop = current), with the `superseded-by` link ([catalog-format.md §7.1](./catalog-format.md)) |
| L1 | `control.statement` | every part named `statement`, with its sub-parts at any depth and its `language` props (prose and structure) |
| L1 | `control.title` | the verbatim control title |
| L1 | `control.applicability` | the set of `applicability` props (`class` and `value`) |
| L2 | `rule.status.lifecycle` | the `lifecycle` axis of the rule's status binding |
| L2 | `rule.modality.polarity` | the `polarity` axis of the rule's modality binding |
| L2 | `rule.modality.rank` | the `rank` axis of the rule's modality binding |
| L2 | `rule.applies-when` | the `applies-when.expression` string |
| L2 | `rule.existence` | the set of `rule-id`s that belong to the control |

Not compared: other parts (guidance, examples), params, other props and links, metadata.
The L2 fields are compared only when both rule-sets are supplied. The owner's labels and
remarks are never compared; only the declared semantics axes are (ADR-018 point 8).

The existence of the control itself is a separate step (4.6 step 1): a control in the new
state only is `added`; a control in the old state only is an error (ADR-022).

### 4.2 Change categories (per control)

Every control present in both states falls into exactly one category (MECE). The
categories group into four disjoint change dimensions, plus `unchanged`:

| Dimension | Category | How it is expressed | Meaning |
|---|---|---|---|
| existence | `added` | `target-gap-summary` | the control exists in the new version, not in the old |
| lifecycle | `activated` | `map/@relationship` | the rule or the control entered into force (no status: it is current) |
| lifecycle | `experimental` | `map/@relationship` | the rule or the control moved to `experimental`: not yet in force |
| lifecycle | `deprecated` | `map/@relationship` | the rule or the control moved to `deprecated`: still in force for existing (legacy) systems, not to be used for new ones |
| lifecycle | `superseded` | `map/@relationship` | the rule or the control was replaced (carries `superseded-by`) |
| lifecycle | `withdrawn` | `map/@relationship` | the rule or the control was retired |
| strength | `tightened` | `map/@relationship` | the obligation became stronger: the rank decreased (4.4) |
| strength | `relaxed` | `map/@relationship` | the obligation became weaker: the rank increased (4.4) |
| strength | `inverted` | `map/@relationship` | the obligation polarity flipped, `required` ↔ `forbidden` (4.4) |
| content | `content-changed` | `map/@relationship` | a compared field changed whose strength is not derivable: `control.statement`, `control.title`, `control.applicability`, `rule.applies-when`, `rule.existence` |
| (none) | `unchanged` | `map/@relationship` | no compared field changed (the report is a complete version mapping, §7) |

**No deletion (ADR-022).** A control is never deleted; it is retired with the NIST control
prop `status` ([catalog-format.md §7.1](./catalog-format.md)). A control id that exists in
the old version and is missing from the new one is therefore not a change category but an
error at publication: the reference CLI stops and writes no report. The mapping's
`source-gap-summary` is not used.

**An added control is a NIST gap, not a relationship.** A NIST `map` requires both
`sources` and `targets` (each `minItems: 1`), so a one-sided change cannot be a map.
`added` (target only) is listed in the mapping's `target-gap-summary`. This keeps the
report a valid OSCAL mapping and upgradeable on the NIST schema. The two-sided changes
(lifecycle, strength, content) are `map` entries whose category rides on
`map/@relationship` (O4R namespace).

**Precedence when more than one field changed.** The classification reports the
**governance-primary** category, taking the first that applies in this order:

1. rule lifecycle (`rule.status.lifecycle`): validity is stated in the rules layer (ADR-022);
2. control lifecycle (`control.status`);
3. strength (`rule.modality.polarity`, then `rule.modality.rank`);
4. content (`control.statement`, `control.title`, `control.applicability`,
   `rule.applies-when`, `rule.existence`, in this order).

Every further changed field of the same control is listed in an `also-changed` prop, so
nothing that changed is hidden behind the primary category.

> **Two lifecycles (ADR-022).** A lifecycle change is read from two places: the **rule
> status** (L2, ADR-018 status axis) and the **control status** (L1, NIST prop `status`).
> The control status is read without a rule-set. The two are separate facts; the
> `changed-field` prop says which one changed. No tool checks whether they fit together
> (ADR-019 D8).

### 4.3 Lifecycle: from the catalog, the control and the rule status

Catalog, control and rule follow one lifecycle pattern ([ADR-025](../adr/ADR-025-one-lifecycle-pattern-and-core-props.md)): the status is
optional, a missing status means current, and the values are the same four words. The
category of a lifecycle change is named by the **new** state, on every level:

| New state (catalog `lifecycle-status` / control `status` / rule `status.lifecycle`) | Category |
|---|---|
| no status (current) | `activated` |
| `experimental` | `experimental` |
| `deprecated` | `deprecated` |
| `superseded` (rule: with `superseded-by: <rule-id>`; control: with a `superseded-by` link) | `superseded` |
| `withdrawn` | `withdrawn` |

`activated` is how a rule or control that is already present **enters into force**, for
example from `experimental` to no status. It is a two-sided change (a map), not `added`,
because the control exists on both sides. The old and new state are recorded in
`old-lifecycle` / `new-lifecycle`; a missing status **MUST** be recorded as `current`, for a
catalog, a control and a rule alike.

**The catalog.** The lifecycle of each compared catalog state is recorded as the prop
`lifecycle` on `source-resource` and `target-resource`, beside `catalog-version`. A change of
it **MUST** be reported as the mapping prop `catalog-change`, with the category of the new
state. It is not derived to the controls (ADR-025 D5): each control's map is classified by
its own fields.

A `deprecated` rule typically also carries an `applies-when` restricting it to legacy
scope; L3 reports that restriction as part of the impact (who is still bound).

### 4.4 Strength: from the L2 modality (ADR-019 D3)

`tightened` / `relaxed` / `inverted` is a **semantic** statement, derived deterministically
from the L2 signal (ADR-018 modality: `binding` / `rank` / `polarity`), never from the
prose. It is derived for a rule present in both states:

| Observation on the rule | Category |
|---|---|
| `modality.polarity` **flips** (`required` ↔ `forbidden`) | `inverted` |
| `modality.rank` **decreases** (lower rank = stronger, e.g. recommended → binding) | `tightened` |
| `modality.rank` **increases** (e.g. binding → recommended) | `relaxed` |

A polarity flip is called `inverted` throughout (ADR-019 D3 is amended accordingly).

### 4.5 Applicability: reported, not graded

A change of the contexts in which a control applies is reported, but its strength is
**not** derived:

- **L1 `applicability`** (the static context × obligation matrix of the catalog) is
  compared with or without a rule-set. A change is `content-changed` with
  `changed-field: control.applicability`; every context whose obligation was added,
  removed or changed is named in an `affected-context` prop (`value` = the context `class`).
  The obligation words (`value`, e.g. `verbindlich` / `empfohlen`) are owner vocabulary
  without a declared order, so whether the matrix became stronger or weaker is not
  derivable from L1 alone.
- **L2 `applies-when`** is compared as an expression. A change is `content-changed` with
  `changed-field: rule.applies-when`. Whether the new expression covers more or fewer
  contexts would need an evaluation over the whole context space, which the change layer
  does not do.

This is a deliberate decision for catalogs like BS-KI, where the applicability matrix is
the core content: the change is always visible, and it is never graded on a guess.

**Honest degradation.** Without L2 (L1 only), the rule lifecycle and strength are not
derivable. A change is then reported as `added`, as a control lifecycle change, or as
`content-changed`, never guessed (First Principles honesty; Goodhart protection: no fake
precision).

### 4.6 Detection procedure (how the reference CLI determines a change)

The method is deterministic and is what `tools/change` implements. For two states
(`source` = old, `target` = new), each identified by a Git ref or a file:

1. **Match by stable identity, and detect existence by set difference.** Build the set of
   `control-id`s present in source and in target. The `control-id` is the identity across
   versions (never the position or the prose). Compare the two sets first:
   - a `control-id` **present in target but not in source** is a **new control** → `added`,
     written to the mapping's `target-gap-summary` (NIST-native; a map cannot be
     one-sided);
   - a `control-id` **present in source but not in target** is an **error** (ADR-022): the
     CLI stops and writes no report.
2. **Per control present in both states, in sorted order**, compare the fields of 4.1 and
   classify the first changed field in the precedence of 4.2, using 4.3 to 4.5. If no
   compared field changed, the control is emitted as `unchanged`.
3. **Record what changed, not the content.** Each emitted `map` carries a `changed-field`
   prop naming the decisive field (4.1), the old/new values of the decisive axis
   (`old-lifecycle` / `new-lifecycle`, `old-polarity` / `new-polarity`, `old-rank` /
   `new-rank`), a `rule-id` prop when the decisive field is a rule field, `superseded-by`
   where it applies, `affected-context` props for `control.applicability`, and one
   `also-changed` prop per further changed field. The report says **which control and
   which field** changed and **how** it is classified; it does **not** reproduce the
   content text (that lives verbatim in the catalog, the single source of truth).
4. **Degrade honestly without L2.** If no rule-set is supplied, the L2 fields of 4.1 are not
   compared; existence and the L1 fields are.

The procedure reads only the declared semantics axes (`rank` / `polarity` / `lifecycle`)
and the compared fields of 4.1, never the owner's wording, so the same inputs always yield
the same classification (deterministic, auditable).

## 5. The impact model (as a description, not a built engine)

For each classified change, L3 describes an impact chain:

```
change  ──►  affected contexts        ──►  affected cascade levels      ──►  required action
(4.2)        (applicability class)         (specializes / concretizes /      (owner-facing,
                                            adapts / implements /             described, not decided)
                                            operationalizes / references)
```

- **Affected contexts**: the applicability classes the changed control applies to (which
  deployments / scopes are touched).
- **Affected cascade levels**: the downstream levels that stand in a conformance relation
  to the changed catalog. The relations are the verbatim cascade verbs
  (`specializes`, `concretizes`, `adapts`, `implements`, `operationalizes`, `references`);
  a change upstream propagates to the levels that specialize it.
- **Required action**: what the affected owner must consider (e.g. "re-verify downstream
  controls that specialize this one"). L3 **describes** the required action in the report;
  it does **not** decide or perform it.

The framework specifies the **shape** of this chain (the schema, section 7) and the
**method** to populate it. Computing it against real systems, and acting on it, is
consumption (section 6).

## 6. Interface and boundary (ADR-019 D4, D6)

L3 is a framework **interface + method**, not a consuming engine:

- The framework provides: the change model (this document), the **schema** (the machine
  contract for a change report, section 7), the **method** to classify and to describe
  impact, and a **reference CLI** that applies the method and self-validates the schema
  (section 7).
- The framework does **not** provide: an engine that checks impact against real systems,
  interprets the change agentically, takes the governance decision, or triggers follow-up
  activities. That is consumption, built by the consumer (a consuming agent or an owner automaton)
  under its own policy.

**Autonomy boundary.** Where the line between autonomous action and human decision sits is
set by the **using organisation**, which specifies the guardrails and capabilities its
agents operate within. Autonomous agents are legitimate: a human having specified the
guardrails and capabilities **is** the Meaningful Human Control, not a human executing
every action. The L3 report (deterministic, auditable: classification + impact + required
action) is the information on which such a policy is built. The framework defines this
boundary as an interface; it neither sets nor enforces it.

## 7. The report is an OSCAL artifact; validation and the reference CLI

The change report **is** an OSCAL artifact under the OSCAL4Rail schema (ADR-019 D7): a NIST
OSCAL `mapping-collection` that maps a source catalog version to a target catalog version.
It is not a free format. The same artifact is both the human-readable report and the
agent-readable diff, and it is what L4 re-assessment consumes.

- **Form**: a `mapping-collection` with `source-resource` (old) and `target-resource`
  (new), each carrying its catalog version (ADR-014 coupling) and its lifecycle (§4.3). The report is a **complete
  version mapping** (ADR-019 D7 as amended for #72): **every control present in both
  states is one `map`**, `unchanged` where no compared field changed. This keeps every
  report valid NIST OSCAL, which requires at least one map per mapping, also for a release
  without changes or with additions only. On each `map` the change **category** rides on
  the native `map/@relationship`, qualified by the OSCAL4Rail change namespace, with values from
  section 4.2. The old/new signal snapshot, `superseded-by`, and the impact chain
  (section 5) ride on O4R `props`, in the change namespace `…/ns/change`; the props `o4r-artifact` and
  `catalog-version` in the base namespace ([ADR-024](../adr/ADR-024-oscal4rail-namespace.md) D2). **An added control** is not a map: it goes in the
  mapping's `target-gap-summary` (NIST-native, since a map requires both sides). The
  `source-gap-summary` is not used (ADR-022).
- **Schema**: `schemas/oscal4rail/oscal4rail-change.schema.json` (Draft 7), **additive
  over the NIST Mapping Model** (no fork). Validation is two-pass: NIST pass against
  `oscal-mapping.json` plus the O4R pass against this schema. A report is therefore valid
  OSCAL **and** a valid OSCAL4Rail change report.
- **Reference CLI** `tools/change`: takes two states (Git refs or `--from` / `--to`
  files), applies the classification method (section 4), and emits the OSCAL mapping that
  validates in both passes. It **interprets** (classifies and describes impact) and
  **self-validates** the format: it checks its own output against both schemas before
  writing it, and an invalid report is never written and never exits `0`. An input that
  cannot be represented (an old state without any control, a deleted control, a duplicate
  id) is an error: no report, non-zero exit. The output is **reproducible**: the same
  inputs give a byte-identical report (UUIDs are derived from the inputs, UUID v5;
  `metadata.last-modified` is taken from the new catalog state). It does **not act**: no notification, no downstream write,
  no agent trigger. It is the executable reference (MVP) of this specification, the L3
  counterpart to `tools/validate.py`, not a productive service.

**What validation does and does not mean.** Validation is layered and none of its layers
judges whether the rules are consistent or correct. NIST OSCAL tools check only that the
serialization is well-formed, schema-valid OSCAL. The OSCAL4Rail pass adds framework
conformance (declared vocabularies, control-id integrity, version coupling, the change
namespace). Neither says whether the catalog, controls and rules are consistent,
non-contradictory or correct. A statement about consistency and satisfaction is produced
by the **Assessment layer (L4)**, and intent remains the owner's to verify (Meaningful
Human Control). A green result means **well-formed OSCAL that conforms to the OSCAL4Rail
schema**, not that the content is correct (Goodhart protection); that is why the framework
relies on verbatim capture, round-trip verification and owner sign-off.

```
tools/change <base-ref> <head-ref>                  # OSCAL mapping to stdout
tools/change --from catalog@v1 --to catalog@v2 -o change.yaml
tools/change <base-ref> <head-ref> --summary        # human-readable summary
```

The worked example `examples/change/example-change.yaml` is the CLI output for
`examples/rules/` (version 1.0) and `examples/change/v1.1/` (version 1.1); a test
regenerates it and compares it byte for byte.

## 8. Summary

L3 reuses the VCS for *what changed* and L2 for *how binding*, and adds only the
governance-semantic delta: classification, impact, required action. Git is the source of
truth; the forge is an exchangeable adapter; the consumer and its organisation own the
decision and the action. The framework ships the model, the schema, the method and a
self-validating reference CLI, nothing that decides or acts.
