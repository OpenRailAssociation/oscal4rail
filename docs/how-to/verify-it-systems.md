<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# How-To: Verify Your IT Systems Against a Catalog

This guide shows how to check a system against a catalog with the Assessment layer (Layer 4):
which requirements apply to the system, how the assessment result is written and checked, and
how to find what to re-assess when the catalog changes. Reference:
[assessment-format.md](../reference/assessment-format.md); decision:
[ADR-020](../adr/ADR-020-assessment-layer-nist-profile.md).

> **Who decides.** The framework gives the structure and the checks of the form. Whether a
> system meets a requirement is the assessor's verdict, and whether the catalog says what its
> owner meant is the owner's verification (Meaningful Human Control). A passing validator
> means a well-formed result, not a correct one.

The commands below run on the synthetic examples of this repository. Replace the paths with
your own catalog, rule-set and context.

## Step 1: Find what applies to the system

The system is described by a context: the values of the applicability dimensions, for example
`location: stop` and `transport: rail`
([assessment-format.md §8.1](../reference/assessment-format.md)). The evaluator reads the
rule-set and the context and reports which rules apply:

```bash
python3 tools/evaluate.py applies \
  --rules examples/profiles/projection/rules.yaml \
  --context examples/profiles/projection/context-standard.yaml
```

Each rule is listed with `applies`, the rule or expression that decided it and, where the rule
has a lifecycle, its state. To write the system's baseline as a profile, use
`tools/evaluate.py profile` ([How-to: select and tailor with profiles](./select-and-tailor-with-profiles.md)).

## Step 2: Write the assessment result

The assessment is a NIST `assessment-results` document with one finding per assessed control,
the four-level verdict, the evidence as observations, and the human release of the result
([walkthrough](../examples/assessment-walkthrough.md)). The requirement text is not repeated in
the result; it stays in the catalog (Framework ≠ Content,
[ADR-007](../adr/ADR-007-tooling-foundation.md)).

## Step 3: Check the result

```bash
python3 tools/validate.py --strict examples/assessment/stop-information/assessment-result.yaml
```

The validator checks the NIST schema and the OSCAL4Rail profile: every verdict agrees with its
NIST state, every finding's control is reviewed and exists in the catalog, and each result
declares its human release.

## Step 4: See which rules are satisfied and which are open

With a rule-set, the evaluator computes from the result which applicable rules are satisfied,
not satisfied or still open:

```bash
python3 tools/evaluate.py status \
  --rules <rule-set.yaml> --context <context.yaml> --result <assessment-result.yaml>
```

## Step 5: Re-assess after a catalog update

When a new version of the catalog is published, the change tool names what changed. Re-assess
only those controls:

```bash
python3 tools/change.py --summary \
  --from examples/rules/example-catalog.yaml --to examples/change/v1.1/example-catalog.yaml \
  --rules-from examples/rules/example-rules.yaml --rules-to examples/change/v1.1/example-rules.yaml
```

The output lists each changed control with its category, for example `added`, `tightened`,
`content-changed` or `withdrawn` ([change-format.md](../reference/change-format.md)). In a Git
repository, `tools/change.py <base-ref> <head-ref> <catalog-path>` compares two refs.

## Check in CI

Run the validator on the result in the pipeline of the system. A failing exit code blocks the
merge of a malformed result:

```bash
python3 tools/validate.py --strict compliance/assessment-result.yaml
```

The pipeline cannot decide whether the verdicts are right. That stays with the assessor and,
for the content of the catalog, with its owner.
