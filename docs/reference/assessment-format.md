<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# Assessment Layer (Layer 4) — reference

**Status:** Draft · **Layer:** 4 (Assessment) · **Base:** NIST OSCAL Assessment Results
model (pinned 1.2.3)

Normative reference for the OSCAL4Rail Assessment Layer. Decision:
[ADR-020](../adr/ADR-020-assessment-layer-nist-profile.md) (a Railway Profile over the
NIST assessment-results model, not a fork), as amended for
[#26](https://github.com/OpenRailAssociation/oscal4rail/issues/26). Schema:
`schemas/oscal4rail/oscal4rail-assessment.schema.json`. Sources: NIST OSCAL Assessment
Layer (<https://pages.nist.gov/OSCAL/learn/concepts/layer/assessment/>), pinned schema
`schemas/nist/oscal-assessment-results.json`; EASA AMC/AltMoC
(<https://www.easa.europa.eu/en/document-library/acceptable-means-compliance-amcs-and-alternative-means-compliance-altmocs>).

> **Framework ≠ Content** ([ADR-007](../adr/ADR-007-tooling-foundation.md)). This document
> specifies the *shape* of an assessment and the checks of its form. The assessment
> criteria are the owner's verbatim text on the control; the verdict is the assessor's.
> The framework never records a verdict of its own.

---

## 1. What Layer 4 answers

| Question | Answered by | With |
|---|---|---|
| Which rules apply to me? | the framework, deterministically | the evaluator (§8): `applies-when` against a complete context |
| What do I satisfy? | the assessor (human, pipeline, agent) | findings with a verdict in the assessment result (§3) |
| Which points are open? | the framework, deterministically | the evaluator: applicable rules without a finding, or with a finding that is not satisfied |
| What do I have to do? | owner and assessor | the recommended means on the control (§5) and the action recorded in the finding |

## 2. Base model

An OSCAL4Rail assessment result **is** a valid NIST `assessment-results` document. It
MUST validate against the pinned NIST schema. Railway specifics ride only on `props` in
the OSCAL4Rail namespace `https://github.com/OpenRailAssociation/oscal4rail/ns`, plus the
NIST-native `attestations` and `links` of a result.

| Need | NIST mechanism |
|---|---|
| traceability to the catalog or profile | `import-ap` (catalog, profile, or assessment plan) + `result.reviewed-controls` |
| one verdict per control | `result.findings[]`, one finding per assessed control |
| the evidence | `result.observations[]`, referenced by `finding.related-observations` |
| the human release | `result.attestations[]` with `responsible-parties`, or `result.links` |

## 3. The verdict (per finding)

| prop (O4R ns) | Required | Values |
|---|---|---|
| `control-id` | yes | the id of the assessed control |
| `compliance-level` | yes | `satisfied` · `partially-satisfied` · `not-satisfied` · `not-applicable` |
| `rule-id` | optional | the rule the verdict refers to, when a rule-set was used |

The scale uses the NIST words where NIST has them ([ADR-022](../adr/ADR-022-lifecycle-nist-status.md)
aligns lifecycle words the same way). The NIST `finding.target.status.state` is binary and
is kept for NIST tooling; the two encodings MUST agree (checked by the validator):

| `compliance-level` | NIST `state` | NIST `status.reason` |
|---|---|---|
| `satisfied` | `satisfied` | any |
| `partially-satisfied` | `not-satisfied` | any |
| `not-satisfied` | `not-satisfied` | any |
| `not-applicable` | `satisfied` | `not-applicable` (a requirement that does not apply cannot be violated; the token keeps the difference visible) |

`finding.target` is NIST: `type: statement-id`, `target-id` the id of the control's
statement part if it has one, else the control id. Prose justification goes in
`status.remarks`; the recommended action for the assessed party goes in the finding's
`remarks`. `status.reason` stays a NIST token.

## 4. Assessor and human release (per result)

| prop (O4R ns) | Required | Values |
|---|---|---|
| `assessor-type` | yes | `human` · `agent` · `hybrid` (descriptive) |
| `human-release-level` | yes | `attestation` · `guardrail` · `seed` |

The human release is the gate (Meaningful Human Control, ADR-020 Decision point 3). The
result names the level at which it sits and makes it referenceable; the framework does not
prescribe the level:

| Level | Required on the result |
|---|---|
| `attestation` (per step) | an `attestations[]` entry with at least one `responsible-parties` entry and a part `name: sign-off`, `ns` = O4R, with non-empty prose |
| `guardrail` (an approved agent, MCP or policy definition) | a `links[]` entry `rel: human-release` with the `href` of the approved definition |
| `seed` (an approved seed or instance configuration) | a `links[]` entry `rel: human-release` with the `href` of the approved configuration |

The framework checks that the release is declared and referenceable. Whether the named
release was itself meaningful is the owner's responsibility, not a tool guarantee.

## 5. Means of compliance (AMC and alternative)

An AMC is a `link rel="recommended-means"` on the control (EASA semantics: following it
carries a presumption of compliance). A finding states how compliance is claimed:

| prop (O4R ns) | Value | Required with it |
|---|---|---|
| `means-of-compliance` | `amc` | `recommended-means` = the `href` of a `recommended-means` link of the control |
| `means-of-compliance` | `alternative` | at least one `related-observations` entry (the demonstration) |

Without `means-of-compliance`, the finding makes no claim about the means.

## 6. What is assessed (lifecycle, ADR-022)

- **With a rule-set**, validity is taken from the rules layer: a rule whose
  `status.lifecycle` is `active` or `deprecated` is in force and is evaluated; a rule that
  is `experimental`, `superseded` or `withdrawn` is not in force and does not apply.
- **Without a rule-set**, a control with the NIST `status` `experimental` (not yet
  required), `superseded` or `withdrawn` is not assessed; a `deprecated` control is.
- The control status and the rule status are not cross-checked (content, ADR-019 D8).

## 7. Validation

`tools/validate.py --strict` validates an assessment result in two passes: the NIST
assessment-results schema, then the OSCAL4Rail assessment constraints (§3 to §5). Checks
across artifacts, as errors: the `compliance-level` agrees with the NIST state and reason;
every finding's control is in the result's `reviewed-controls`; the control exists in the
catalog behind `import-ap` (followed through profiles); a cited AMC is a
`recommended-means` link of that control. An `import-ap` that is an assessment plan is not
followed; the validator reports that check as not evaluated.

**What validation does not mean.** A green result means a well-formed NIST assessment that
conforms to the OSCAL4Rail profile. It does not say that a verdict is right, that the
evidence suffices or that a release was adequate (ADR-019 D8; Goodhart protection).
