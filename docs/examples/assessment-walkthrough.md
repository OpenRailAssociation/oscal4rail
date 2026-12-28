<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# Walkthrough: an assessment against a synthetic catalog

How a Layer 4 assessment result is built and checked, using
[`examples/assessment/stop-information/assessment-result.yaml`](../../examples/assessment/stop-information/assessment-result.yaml).
Reference: [assessment-format.md](../reference/assessment-format.md); decision:
[ADR-020](../adr/ADR-020-assessment-layer-nist-profile.md).

> **Illustrative.** The assessed system is a fictional rail stop. Observations, verdicts,
> roles and parties are placeholders. The requirement text is not repeated in the result;
> it is the text in the synthetic catalog
> [`example-catalog.yaml`](../../examples/assessment/stop-information/example-catalog.yaml), which
> is an illustration and not the text of any real standard.

## 1. What is assessed

The result imports the catalog (`import-ap`) and assesses five controls that the catalog
marks as `binding` for the context `stop.rail`:

| Control | Title (from the catalog) | Verdict (`compliance-level`) | NIST `state` |
|---|---|---|---|
| `ex-2.1` | Current time | `satisfied` | `satisfied` |
| `ex-2.2` | Name of the stop | `satisfied` | `satisfied` |
| `ex-2.3` | Stopping edge label | `satisfied` | `satisfied` |
| `ex-2.5` | Event information | `partially-satisfied` | `not-satisfied` |
| `ex-2.7` | Ticketing information | `not-satisfied` | `not-satisfied` |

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
python3 tools/validate.py --strict examples/assessment/stop-information/assessment-result.yaml
```

The validator checks both passes: the NIST assessment-results schema and the OSCAL4Rail
profile, including that every verdict agrees with its NIST state, that every finding's
control is reviewed and exists in the catalog, and that each result declares its release. It does
not judge whether a verdict is right.

## 5. With a rule-set

When the catalog has a rule-set, `tools/evaluate.py status` computes from such a result
which applicable rules are satisfied and which are still open
([assessment-format.md §8.3](../reference/assessment-format.md)). BS-KI has no rule-set in
this repository; the projection example under
[`examples/profiles/projection/`](../../examples/profiles/projection/README.md) shows the
evaluator with one.
