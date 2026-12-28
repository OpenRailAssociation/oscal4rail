<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# OSCAL4Rail Use Case Scenarios

> **Illustrative.** The scenarios name roles and situations; they describe no real
> organisation, standard or audit. Every command runs on the synthetic examples of this
> repository, and each scenario says what the tool does and what it leaves to the people
> involved. How-to guides: [docs/how-to](../how-to/).

## Scenario 1: Specifying requirements for a procurement

**Who:** IT architect at a railway company.
**Situation:** A new system is procured. The call for tenders must state which requirements of
a catalog the system has to meet.

```bash
# which rules apply to the context of the system
python3 tools/evaluate.py applies \
  --rules examples/profiles/projection/rules.yaml \
  --context examples/profiles/projection/context-standard.yaml

# the readable document of the catalog, with round-trip check
python3 tools/generate_doc.py --verify -o requirements.md examples/rules/example-catalog.yaml
```

The requirement text in the document is the verbatim text of the catalog, with the stable ids
a vendor can cite in an offer. Which requirements go into the call for tenders is the
architect's decision.

---

## Scenario 2: Requirements of two catalogs side by side

**Who:** A cross-border project team.
**Situation:** A system has to meet the catalogs of two countries. Which requirements
correspond?

A mapping file in the NIST mapping model records which control of one catalog corresponds to
which control of another, with the relationship and the author's remark. The
[example mapping](../../examples/mappings/company-subset-to-iso27001.mapping.yaml) shows the
form, and the [multilingual example](../../examples/multilingual/README.md) shows the same for
language versions. The framework checks the form of the mapping, not whether the
correspondence is right: that is the judgement of the people who write it.

---

## Scenario 3: Impact of a new version of a catalog

**Who:** Compliance manager of an operator.
**Situation:** The owner of a catalog publishes a new version. Which controls changed?

```bash
python3 tools/change.py --summary \
  --from examples/rules/example-catalog.yaml --to examples/change/v1.1/example-catalog.yaml \
  --rules-from examples/rules/example-rules.yaml --rules-to examples/change/v1.1/example-rules.yaml
```

```text
4 change(s):
  ex-1.4: added (changed: control-existence)
  ex-1.1: content-changed (changed: control.applicability; also: rule.applies-when)
  ex-1.2: tightened (changed: rule.modality.rank)
  ex-1.3: withdrawn (changed: control.status)
```

The report names the changed controls and their category. Which of the operator's systems a
change affects is for the consumer to decide: the framework defines the interface, not the
engine that reads it ([ADR-019](../adr/ADR-019-change-layer-vcs-native.md) D4).

---

## Scenario 4: An AI agent answers questions about requirements

**Who:** An engineer who asks which requirements apply to a part of a system.
**Situation:** An agent reads the catalog and the rule-set instead of a document.

The agent filters the controls by applicability and quotes the verbatim statement with its id,
so the engineer can check the answer against the catalog. How an agent or a skill reads the
catalog is shown in [How-to: integrate agents](../how-to/integrate-agents.md). The agent
answers from the catalog; it does not decide what a requirement means.

---

## Scenario 5: An owner publishes a new version of a catalog

**Who:** The owner of a catalog, for example a standards body or a company department.
**Situation:** The owner publishes a new version as code, and the document is generated from it.

1. The owner changes the catalog in Git.
2. `tools/validate.py --strict` checks the form in CI.
3. `tools/generate_doc.py --previous <old-file>` produces the review document that marks the
   changed controls.
4. The owner reads the document and records the approval of the version in the catalog
   ([ADR-026](../adr/ADR-026-owner-approval-in-the-artifact.md)).
5. The version is merged and tagged.

The machine-readable catalog is the primary artifact and the readable document is generated
from it. Only the owner can confirm that the catalog says what was meant.
See [How-to: author and publish a catalog](../how-to/author-a-catalog.md).

---

## Scenario 6: A vendor shows that a system meets requirements

**Who:** A vendor of a system.
**Situation:** The vendor has to show several operators that the system meets the
requirements of a catalog.

The vendor writes an assessment result: one finding per control with the verdict, the
evidence and the human release ([walkthrough](assessment-walkthrough.md)). The result names
the controls by their ids, so results can be compared control by control, and the validator
checks its form. The verdicts are the assessor's, and an operator decides whether to accept
them.
