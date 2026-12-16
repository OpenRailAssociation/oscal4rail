<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# How-To: Select and Tailor Requirements for a System with Profiles

This guide shows how an organisation states which requirements apply to one of its
systems, and how it records where it deviates. The result is an
[OSCAL profile](https://pages.nist.gov/OSCAL/learn/concepts/layer/control/profile/): a
baseline of selected controls from a catalog. Resolving it gives the catalog that applies
to the system; an assessment starts from there.

The mechanism is specified in
[profile projection and tailoring](../reference/profile-projection.md). Its decision,
[ADR-021](../adr/ADR-021-profile-projection-and-tailoring.md), is still *Proposed*, so the
specification is provisional. Profiles are also used for the levels of the regulatory
cascade; that use is described in [cascade as profiles](../reference/cascade-as-profiles.md)
and in [How-to: adopt OSCAL4Rail](./adopt-in-your-organisation.md), step 4.

## The principle

- **The rules decide what applies.** The applicability logic is kept once, in the
  rule-set ([rules layer](../reference/rules-layer.md)). A profile is derived from it, not
  written a second time.
- **Profile A is generated, never edited.** It follows from the rule-set and one complete
  description of the system (the context).
- **Profile B is the organisation's.** It imports profile A and may exclude controls.
  Every exclusion needs a decision record: who decided, on which basis, when, and who
  signed off. Including a control that profile A did not select is a stricter choice and
  needs no record.
- **Profiles select and classify; they never change the requirement text.** NIST allows a
  profile to modify control text; OSCAL4Rail does not use that
  ([profile projection §3.4](../reference/profile-projection.md#34-the-verbatim-boundary)).

## The example

All commands use the illustrative example in
[`examples/profiles/projection/`](../../examples/profiles/projection/README.md) over the
catalog `examples/rules/example-catalog.yaml`. Its contexts, risk classes, roles and
decisions are placeholders. Run the commands from the repository root after
`pip install -e .`.

| File | Role |
|------|------|
| `rules.yaml` | the rule-set: when each control applies |
| `profile-basis.yaml` | the organisation's risk classes, roles and parties |
| `context-elevated.yaml` | the description of one system |
| `profile-a-elevated.yaml` | profile A, generated for that system |
| `profile-b.yaml` | profile B, the organisation's tailoring with two decision records |

## Step 1: Define the profile basis (once per organisation)

The profile basis declares the risk classes and the roles and parties that may decide. It
is the organisation's content; the framework defines none of it. Excerpt from
`profile-basis.yaml`:

```yaml
  risk-classes:
    defined-by-role: risk-owner
    classes:
    - id: standard
      label: Standard (illustrative wording)
      binds-to:
        scale: protection
        value: normal
    - id: elevated
      label: Erhöht (illustrative wording)
      binds-to:
        scale: protection
        value: high
```

A risk class binds to a value of an ordinal scale that the rule-set declares
(`ordinal-scales` in `rules.yaml`).

## Step 2: Describe the system

The context names every dimension the rules read, and the system's risk class.
`context-elevated.yaml`:

```yaml
context:
  evaluation-date: '2026-12-02'
  dimensions:
    location: stop
    transport: rail
  risk-class: elevated
  profile-basis: profile-basis.yaml
```

The context must be complete: a dimension that a rule reads and the context does not name
is an error, never a guess.

## Step 3: See which rules apply

```bash
python3 tools/evaluate.py applies --rules examples/profiles/projection/rules.yaml \
  --context examples/profiles/projection/context-elevated.yaml
```

Output (excerpt):

```yaml
  context:
    location: stop
    protection: high
    transport: rail
  rules:
  - rule-id: ex-1.1
    control-id: ex-1.1
    lifecycle: current
    applies: true
    decided-by: applies-when
    expression: context('location') = 'stop' and context('transport') = 'rail'
```

The risk class `elevated` has become `protection: high`. All three rules apply. With
`context-standard.yaml` (protection `normal`) only `ex-1.1` applies.

## Step 4: Generate profile A

```bash
python3 tools/evaluate.py profile --rules examples/profiles/projection/rules.yaml \
  --context examples/profiles/projection/context-elevated.yaml \
  -o examples/profiles/projection/profile-a-elevated.yaml
```

Write profile A next to the rule-set: its links are relative to where it is written.
Profile A selects the applicable controls and adds their classification (rule, modality)
as props. It is never edited by hand; when the rule-set or the context changes, generate
it again. Generated in the example directory, the file is byte-identical to the one in the
repository.

## Step 5: Tailor in profile B, with a decision record per exclusion

Profile B imports profile A and lists what the organisation does not apply. Excerpt from
`profile-b.yaml`:

```yaml
  imports:
  - href: profile-a-elevated.yaml
    include-all: {}
    exclude-controls:
    - with-ids:
      - ex-1.2
      - ex-1.3
```

Every excluded control has one decision record in `back-matter`, a resource with the prop
`o4r-artifact: tailoring-decision`. It names the control and catalog version, the basis,
the responsible role and party, the decision date, the profile version and who signed off
when; the rationale is the resource `description`, as written by the decider. The full
field list is in [profile projection §5](../reference/profile-projection.md#5-profile-b-and-the-decision-record).

There are two bases:

- **risk**: admissible only if the rule of the control declares `tailorable: true`, and
  only with a risk class of the profile basis (in the example: `ex-1.2`);
- **authority**: a role of the profile basis with a cited basis, a scope and a validity
  period decides (in the example: `ex-1.3`, role `board`).

## Step 6: Validate

```bash
python3 tools/validate.py --strict --report none examples/profiles/projection/*.yaml
```

```
✅ examples/profiles/projection/context-elevated.yaml  (nist=skipped, o4r=pass)
✅ examples/profiles/projection/context-standard.yaml  (nist=skipped, o4r=pass)
✅ examples/profiles/projection/profile-a-elevated.yaml  (nist=pass, o4r=pass)
✅ examples/profiles/projection/profile-a-standard.yaml  (nist=pass, o4r=pass)
✅ examples/profiles/projection/profile-b.yaml  (nist=pass, o4r=pass)
✅ examples/profiles/projection/profile-basis.yaml  (nist=pass, o4r=pass)
✅ examples/profiles/projection/rules.yaml  (nist=skipped, o4r=pass)
```

The validator checks across the files, among other things: profile A matches the rules
and the context; every exclusion in profile B has a record and every record an exclusion;
roles, parties and risk classes exist in the profile basis; a risk basis is only used for
a tailorable rule. If the record for `ex-1.3` is missing, profile B fails and the report
says:

```
control ex-1.3: excluded without a decision record (ADR-021 D4)
```

## Step 7: Resolve the profile (optional)

Standard NIST profile resolution turns profile B into the catalog that applies to the
system. With [compliance-trestle](https://github.com/oscal-compass/compliance-trestle)
(`pip install -e ".[trestle]"`), run from the example directory, because trestle resolves
relative links against the working directory. Trestle needs a workspace directory for its
cache; use a temporary one:

```bash
cd examples/profiles/projection
TRESTLE_ROOT=$(mktemp -d) && mkdir -p "$TRESTLE_ROOT/.trestle/cache"
python3 -c "import sys; from pathlib import Path; from trestle.core.profile_resolver import ProfileResolver as R; \
c = R.get_resolved_profile_catalog(Path(sys.argv[1]), Path('profile-b.yaml').resolve()); \
print([x.id for g in c.groups for x in g.controls])" "$TRESTLE_ROOT"
```

```
['ex-1.1']
```

`ex-1.2` and `ex-1.3` are excluded with their records; the statement of `ex-1.1` is the
catalog text, unchanged.

## Step 8: Review and sign off

Profile B and its records change through a merge or pull request like a catalog. The
record states who signed off and when, in profile B itself; it depends on no feature of the
version control system ([ADR-026](../adr/ADR-026-owner-approval-in-the-artifact.md)). Because each decision is one resource with a stable uuid, the diff of profile B
shows exactly which decisions were added, changed or removed, and reviewers check only
that delta.

## What comes next

The [Assessment layer](../reference/assessment-format.md) starts from the resolved
profile B of a system, evaluates the rules and checks that every decision record is
admissible. The [assessment walkthrough](../examples/assessment-walkthrough.md) shows an
assessment end to end.
