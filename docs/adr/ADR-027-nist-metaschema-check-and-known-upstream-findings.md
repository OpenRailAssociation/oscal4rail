<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# ADR-027: The NIST models are checked with `oscal-cli`; known upstream findings are registered

| Field | Entry |
|---|---|
| **ADR number** | 027 |
| **Status** | Accepted |
| **Summary of the decision** | CI checks every artifact that is a NIST OSCAL model with the NIST `oscal-cli` against the metaschema constraints and runs a YAML, JSON, XML roundtrip. A finding that is a defect of the NIST metaschema is registered in `docs/upstream-findings.yaml`; a registered finding does not fail the check, an unregistered one does, and a registration that matches nothing fails as unused. A warning is shown and does not fail. The roundtrip accepts three documented normalizations and nothing else. The decision does not cover formats that are not NIST models, and it does not change the modelling of decision records (ADR-021 D6). |
| **Relations** | refines [ADR-012](./ADR-012-canonical-serialization.md) |
| **Affected** | `tools/oscal_cli_check.py`, `docs/upstream-findings.yaml`, `.github/workflows/ci.yml`, `docs/arc42.md` (TD-3) |
| **Deciders** | Jens Grote |
| **Date** | 2026-12-18 |
| **Last review and reviewer** | n/a |
| **Issue** | [#123](https://github.com/OpenRailAssociation/oscal4rail/issues/123), [#122](https://github.com/OpenRailAssociation/oscal4rail/issues/122) |

## Decision and rationale

**D1. `oscal-cli` is a CI gate for the NIST models.** `tools/oscal_cli_check.py validate` runs
`oscal-cli validate` on every versioned artifact whose root element is a NIST model (catalog,
profile, assessment-results and the other NIST models). The version of `oscal-cli` is pinned
with its SHA-256. Reason: the NIST JSON schemas do not encode the metaschema constraints (allowed
values, cardinality, index checks), so until now nothing checked them (C1).

**D2. A known upstream finding is registered, never filtered in code.** A finding that is a
defect of the NIST metaschema, not of an OSCAL4Rail artifact, is an entry in
`docs/upstream-findings.yaml`: the constraint id, the models, the upstream issue, the date, the
`oscal-cli` version and the reason. A registered finding is reported as `known` and does not fail
the check. An entry covers exactly one constraint id and the models named; a schema error and a
constraint of OSCAL4Rail cannot be registered. Adding an entry is a maintainer decision in a pull
request. Reason: such defects come up again and again (C3); a visible, reviewed register is
better than an exclusion buried in a script, and it records why.

**D3. A registration that matches no finding fails as unused.** Reason: an exception must end when
upstream is fixed or the pinned version changes; otherwise it would hide a later, real finding.

**D4. A warning is shown and counted, and does not fail.** `ERROR` and `FATAL` fail. Reason: NIST
marks a warning as a recommendation, and `oscal-cli` itself reports such a file as valid (C4).

**D5. The roundtrip accepts three normalizations and nothing else.** YAML -> JSON -> XML -> YAML
must equal the source, except for: typographic quotes in markup, the escape `\>` for `>` in
markup, and the omitted default `position: ending` (C2). Every other difference fails. The
converted JSON and XML are therefore not a verbatim source; the YAML is (ADR-012). Reason: the
conversion changes text and the framework states that, instead of hiding it.

**D6. Artifacts that are not NIST models are listed as `not checked`.** The rule-set, the context,
the profile basis, the change report and the mapping collection are not known to `oscal-cli` (C5).
They stay covered by the OSCAL4Rail schemas and `tools/validate.py`. Reason: the gap is stated, not
silent.

**D7. The version gap is stated.** `oscal-cli` 3.2.0 binds OSCAL 1.2.1; the repository pins 1.2.3
(ADR-008). The artifacts pass; the metaschema check rests on the constraints of 1.2.1 (C6).

**D8. The decision records of ADR-021 D6 stay as they are.** The check reports a warning for a
resource without `rlink` or `base64` (`oscal-back-matter-resource-base64-rlink-cardinality`). It
is a recommendation, not a failure. Replacing the resource by a NIST action would remove the
warning but needs roles and parties inside profile B, a breaking change of the profile model and
several documents; the effort stands in no relation to the benefit, and for the use of the
framework the warning is hypothetical. The decision is not taken up again unless a reason beyond
the warning appears.

## Context and problem

- **C1.** The NIST JSON schemas do not encode the metaschema constraints; `oscal-cli` does
  (verified 2026-12-18 with `oscal-cli` 3.2.0 on the versioned artifacts).
- **C2.** The conversion of `oscal-cli` is lossless for YAML <-> JSON except for default values
  (`position: ending` is omitted). The XML export changes markup text: straight quotes become
  typographic, `>` is escaped as `\>` (verified on `profile-b.yaml` and the assessment example).
- **C3.** The assessment-results examples fail on `oscal-assesment-part-objective-cardinality`,
  which reports every part not named `objective`; open upstream as
  [usnistgov/OSCAL#2291](https://github.com/usnistgov/OSCAL/issues/2291). Our part is named
  `sign-off`.
- **C4.** `profile-b.yaml` is reported valid with two warnings (D8).
- **C5.** `oscal-cli` has no model for `mapping-collection` and does not know the O4R formats.
- **C6.** Not verified: whether a later `oscal-cli` that binds 1.2.3 reports other findings
  ([usnistgov/oscal-cli#316](https://github.com/usnistgov/oscal-cli/issues/316)).

## Purpose

We make this decision in order to

- check the constraints of NIST that the JSON schemas leave out,
- deal with upstream defects in one visible, reviewed place and not repeatedly in code,
- state what the conversion changes, so that nobody takes XML for a verbatim source.

## Constraints and decision criteria

### Constraints
- Tool stack minimal and portable ([ADR-007](./ADR-007-tooling-foundation.md)): the check is
  Python without new dependencies; `oscal-cli` is used as an external program, only in CI.
- The verbatim text is never changed ([catalog-format.md §3](../reference/catalog-format.md)).
- Regulate what is necessary, not what is possible.

### Decision criteria
- Visible exceptions with a reason (3), the exception ends by itself (3), no new dependency (2),
  effort (2).

## Alternatives

| Alternative | Advantages | Disadvantages | Assessment |
|---|---|---|---|
| **A. Registry with unused check (chosen)** | exception is visible, reasoned, reviewed; ends by itself | one more file | chosen |
| B. Filter the constraint id in the script | no extra file | hidden, no reason, never removed | rejected |
| C. Exclude the model from the check | simple | loses every other check of the model (here: the assessment layer) | rejected |
| D. No `oscal-cli` gate | no effort | the constraints stay unchecked | rejected |
| E. Fix upstream first | clean | not in our hands, not in time | not an alternative, but D2 is the way to follow it |

## Consequences

- TD-3 (roundtrip not verified) is resolved by the CI job; the roundtrip result is the finding of D5.
- The CI job needs Java and downloads `oscal-cli` with a SHA-256 check. The job runs on GitHub only.
- A registered entry is removed as soon as upstream fixes the constraint, because the check fails
  as unused.
- XML produced by `oscal-cli` is documented as not verbatim.
- **Review trigger:** a new `oscal-cli` that binds OSCAL 1.2.3, or an upstream fix of #2291.

## Links

- [`oscal-cli`](https://github.com/metaschema-framework/oscal-cli), NIST OSCAL metaschema (pinned v1.2.3)
- [ADR-012](./ADR-012-canonical-serialization.md), [ADR-021](./ADR-021-profile-projection-and-tailoring.md) D6, [ADR-008](./ADR-008-reproducible-schema-acquisition.md)
