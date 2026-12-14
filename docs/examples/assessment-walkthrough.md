<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# Walkthrough: an assessment against BS-KI

How a Layer 4 assessment result is built and checked, using
[`examples/assessment/bs-ki/assessment-result.yaml`](../../examples/assessment/bs-ki/assessment-result.yaml).
Reference: [assessment-format.md](../reference/assessment-format.md); decision:
[ADR-020](../adr/ADR-020-assessment-layer-nist-profile.md).

> **Illustrative.** The assessed system is a fictional rail stop. Observations, verdicts,
> roles and parties are placeholders. The requirement text is not repeated in the result;
> it is the verbatim BS-KI text in [`catalogs/bs-ki/de/bs-ki-de.yaml`](../../catalogs/bs-ki/de/bs-ki-de.yaml).
> BS-KI serves here only as the assessed catalog; it is a historical proof of concept,
> not a reference catalog ([README](../../catalogs/bs-ki/README.md)).

## 1. What is assessed

The result imports the catalog (`import-ap`) and assesses five controls that the catalog
marks as `verbindlich` for the context `haltestelle.bahn`:

| Control | Title (from the catalog) | Verdict (`compliance-level`) | NIST `state` |
|---|---|---|---|
| `bs-ki-2.1` | Aktuelle Uhrzeit | `satisfied` | `satisfied` |
| `bs-ki-2.2` | Name der Haltestelle | `satisfied` | `satisfied` |
| `bs-ki-2.3` | Beschriftung der Haltekante | `satisfied` | `satisfied` |
| `bs-ki-2.5` | Ereignisinformationen | `partially-satisfied` | `not-satisfied` |
| `bs-ki-2.7` | Infos zum Billettbezug | `not-satisfied` | `not-satisfied` |

## 2. One finding per control

Each finding names its control (`control-id`), carries the four-level verdict
(`compliance-level`) and the binary NIST state that matches it, references the evidence
(`related-observations`), and, where the control is not satisfied, records the recommended
action in its `remarks`.

## 3. Two levels of human release

| Result | `assessor-type` | `human-release-level` | Where the release is |
|---|---|---|---|
| Static information at the stop | `human` | `attestation` | the result's attestation with a responsible party and a `sign-off` part |
| Dynamic and ticketing information | `agent` | `guardrail` | the link `rel: human-release` to the approved agent definition |

An agent assessment counts only inside a demonstrable human release; the result names the
level and makes the release referenceable. Whether that release was meaningful is the
owner's responsibility (Meaningful Human Control).

## 4. Check it

```bash
python3 tools/validate.py --strict examples/assessment/bs-ki/assessment-result.yaml
```

The validator checks both passes: the NIST assessment-results schema and the OSCAL4Rail
profile, including that every verdict agrees with its NIST state, that every finding's
control is reviewed and exists in BS-KI, and that each result declares its release. It does
not judge whether a verdict is right.

## 5. With a rule-set

When the catalog has a rule-set, `tools/evaluate.py status` computes from such a result
which applicable rules are satisfied and which are still open
([assessment-format.md §8.3](../reference/assessment-format.md)). BS-KI has no rule-set in
this repository; the projection example under
[`examples/profiles/projection/`](../../examples/profiles/projection/README.md) shows the
evaluator with one.
