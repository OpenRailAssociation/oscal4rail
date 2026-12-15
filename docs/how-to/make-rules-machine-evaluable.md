<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# How-To: Make Requirements Machine-Evaluable

Most requirements are prose. One paragraph often holds several obligations, a condition,
a threshold, an exemption and a hint on how to comply. A machine cannot reliably read
these from prose. This guide shows how to make them explicit with the means the framework
already provides, and how to check how far a catalog is machine-evaluable.

This is guidance for your organisation, not part of the framework. The framework defines
catalogs and rule-sets ([rules layer](../reference/rules-layer.md)); how far you formalise
your requirements, and how you check that, is your decision.

## The principle

- The **statement stays verbatim** in the catalog (Layer 1). It is never rewritten to make
  it easier for machines.
- The **formalisation lives in a separate rule-set** (Layer 2), linked to the control by
  `control-id`. One control can have several rules.
- The **owner decides** how a statement is split. An editor or an assistant may propose a
  split; it is a proposal until the owner accepts it.

## Step 1: Find the normative elements in the statement

Read the statement and list every element a machine would need. Illustration with
`itg-1.3` of the fictional Example IT Guideline from the
[tutorial](../tutorials/getting-started.md) (for your catalogs the owner decides how a
statement is split):

> Administrative access to production systems must use multi-factor authentication.
> For systems with fewer than 50 users, multi-factor authentication may be omitted for access
> from the internal network.
>
> The second factor can be a hardware token or an authenticator app (see section 4.2).

| Element | Kind | Where it goes |
|---------|------|---------------|
| use multi-factor authentication, with an obligation per context (applicability matrix) | obligation | one rule per obligation level, `modality` |
| "fewer than 50 users" | threshold | a `parameter`, compared in `applies-when` |
| "may be omitted for access from the internal network" below the threshold | exemption | the condition of the obligation (`applies-when`), not a rule of its own |
| "a hardware token or an authenticator app" | means of compliance | stays in the statement; see step 5 |
| "see section 4.2" | cross-reference | stays in the statement |

Signals that a statement holds more than one rule: several modal verbs (*must, shall,
should, may*, and their equivalents in the catalog language), enumerations, numbers,
"unless" or "except" clauses, and different obligations for different contexts.

## Step 2: Declare your vocabulary

A rule-set declares its own words and binds each to a fixed meaning that machines read
([rules layer §3](../reference/rules-layer.md#3-the-rule-fields-convention-adr-018-8)).
Take the obligation words from your catalog, so the owner recognises them:

```yaml
  vocabularies:
    modality:
      mandatory:
        binding: true
        rank: 1
        polarity: required
      recommended:
        binding: false
        rank: 2
        polarity: required
    enforcement:
      automated-check:
        kind: deterministic
      human-review:
        kind: agentic
```

A rule without `status` is in force. Declare a status vocabulary only when a rule is retired or
not yet in force; its labels are bound to the lifecycle words `experimental`, `deprecated`,
`superseded` and `withdrawn` ([rules layer §3.2](../reference/rules-layer.md)).

`enforcement` declares how a rule is meant to be checked: `deterministic` (a machine
decides), `decision-model` or `agentic` (an agent or a person judges). It is a
declaration; whether the check was done is recorded in an assessment, not here.

## Step 3: Write one rule per obligation

The complete rule-set for the illustration, stored beside the catalog as
`<name>.rules.yaml`:

```yaml
rule-set:
  metadata:
    title: "Rules for the Example IT Guideline"
    version: "1.0"
    oscal-version: "1.2.3"
    last-modified: "2026-12-02T00:00:00Z"
  catalog-ref:
    catalog-uuid: CATALOG-UUID   # the uuid of the catalog this rule-set serves
    href: example-it-guideline.yaml
  vocabularies:
    modality:
      mandatory:
        binding: true
        rank: 1
        polarity: required
      recommended:
        binding: false
        rank: 2
        polarity: required
    enforcement:
      automated-check:
        kind: deterministic
      human-review:
        kind: agentic
  parameters:
    - id: mfa-user-threshold
      unit: count
      values:
        - from: "2026-01-01"
          value: 50
  rules:
    - rule-id: itg-1.3-production
      control-id: itg-1.3
      modality: mandatory
      enforcement:
        - automated-check
      applies-when:
        expression: >-
          context('system-class') = 'production'
          and (context('users') >= param('mfa-user-threshold') or context('access-network') != 'internal')
        description: "Production systems, unless they have fewer than 50 users and are accessed from the internal network."
      source-ref:
        href: "example-it-guideline"
        section: "1.3"
      remarks: "Sentence 1 and the exemption in sentence 2; applicability system.production."
    - rule-id: itg-1.3-test
      control-id: itg-1.3
      modality: recommended
      enforcement:
        - human-review
      applies-when:
        expression: context('system-class') = 'test'
        description: "Test systems."
      source-ref:
        href: "example-it-guideline"
        section: "1.3"
```

Notes:

- **Rule IDs** extend the control ID with the context (`itg-1.3-production`), so
  they stay stable and readable.
- **Thresholds are parameters**, never numbers inside an expression. A parameter can carry
  dated values (`from`), so a future change of the threshold is a new value, not a new rule.
- **Which part of the statement a rule formalises:** `source-ref` points to the document
  and section. The framework has no anchor below the section; name the sentence in
  `remarks`, as above, and agree on that convention in your organisation.
- **Context dimensions** (`system-class`) correspond to the catalog's applicability
  classes (`system.production`, `system.test`). Dimensions like `users` and
  `access-network` are facts about the system that the consumer supplies at evaluation
  time. The validator does not check dimension
  names ([rules layer §7](../reference/rules-layer.md#7-validation)); document the
  dimensions your rule-sets use.
- The **expression language** is a small, deterministic subset
  ([rules layer §5](../reference/rules-layer.md#5-decision-logic-metapath-subset-v1-adr-018-2)).

## Step 4: Link and validate

The catalog control links its rule-set (excerpt; `parts` and `props` stay as they are):

```yaml
        - id: itg-1.3
          title: "Multi-factor authentication"
          # parts: ... unchanged
          links:
            - href: "example-it-guideline.rules.yaml"
              rel: "decision-logic"
          # props: ... unchanged
```

Validate both files:

```bash
python3 vendor/oscal4rail/tools/validate.py --strict --report none \
  catalogs/example-it-guideline/en/example-it-guideline.yaml \
  catalogs/example-it-guideline/en/example-it-guideline.rules.yaml
```

```
✅ catalogs/example-it-guideline/en/example-it-guideline.yaml  (nist=pass, o4r=pass)
✅ catalogs/example-it-guideline/en/example-it-guideline.rules.yaml  (nist=skipped, o4r=pass)
```

Among other things, the validator rejects an expression outside the subset, a parameter
that is not declared, a label that is not declared and a `catalog-uuid` or
`metadata.version` that does not match the catalog.

## Step 5: Means of compliance

"The second factor can be a hardware token or an authenticator app" names accepted ways
to comply. It stays in the statement and is not a rule: it does not decide whether the
control applies.

If the owner wants a means of compliance to carry a presumption of compliance (an AMC,
EASA semantics), declare it on the control as a link with `rel: recommended-means`
([assessment format §5](../reference/assessment-format.md#5-means-of-compliance-amc-and-alternative),
[ADR-020](../adr/ADR-020-assessment-layer-nist-profile.md)):

```yaml
        - id: itg-1.3
          title: "Multi-factor authentication"
          # parts: ... unchanged
          links:
            - href: "example-it-guideline.rules.yaml"
              rel: "decision-logic"
            - href: "#amc-authenticator-app"
              rel: "recommended-means"
              text: "Authenticator app as second factor"
          # props: ... unchanged
```

An assessment finding then states how compliance is claimed: `means-of-compliance: amc`
names this link; `means-of-compliance: alternative` requires a demonstration. Which
means the organisation recognises is the owner's decision.

## Step 6: Check how far the catalog is machine-evaluable

A simple self-check classifies every control into one level:

| Level | Condition | What a machine can do |
|-------|-----------|-----------------------|
| **E0** prose only | no applicability, no rule | nothing; a person or an agent reads the statement |
| **E1** applicability | applicability props, no rule | decide for which contexts the control applies; not conditions, not fulfilment |
| **E2** rules | at least one rule | decide whether the control applies, including conditions and thresholds |
| **E3** checkable | every rule of the control declares a `deterministic` enforcement | additionally, fulfilment is meant to be checked by a machine |

A script for this check (keep it in your repository, for example as `ci/evaluability.py`):

```python
"""Self-check: how far is each control machine-evaluable? (organisation-side, not part of OSCAL4Rail)

Usage: python3 ci/evaluability.py <catalog.yaml> [<rules.yaml>]
"""
import re
import sys

import yaml

# Words that signal an obligation in the catalog language. Declared by the
# organisation, not by the framework; extend the list for your catalogs.
NORMATIVE_WORDS = {"de": r"\b(muss|müssen|soll|sollen|darf|dürfen|kann|können|ist zu|sind zu)\b",
                   "en": r"\b(must|shall|should|may|is to|are to)\b"}


def controls(groups):
    for group in groups:
        yield from group.get("controls", [])
        yield from controls(group.get("groups", []))


def level(control, rules, kinds):
    """E0 prose only, E1 applicability matrix, E2 rule(s), E3 rule(s) all checked deterministically."""
    own = [r for r in rules if r["control-id"] == control["id"]]
    if own:
        deterministic = all(any(kinds.get(e) == "deterministic" for e in r.get("enforcement", [])) for r in own)
        return ("E3" if deterministic else "E2"), own
    if any(p["name"] == "applicability" for p in control.get("props", [])):
        return "E1", own
    return "E0", own


def main(catalog_path, rules_path=None):
    catalog = yaml.safe_load(open(catalog_path, encoding="utf-8"))["catalog"]
    lang = next((p["value"] for p in catalog["metadata"].get("props", []) if p["name"] == "language"), "en")
    rule_set = yaml.safe_load(open(rules_path, encoding="utf-8"))["rule-set"] if rules_path else {}
    rules = rule_set.get("rules", [])
    kinds = {k: v["kind"] for k, v in rule_set.get("vocabularies", {}).get("enforcement", {}).items()}
    pattern = re.compile(NORMATIVE_WORDS.get(lang, NORMATIVE_WORDS["en"]), re.IGNORECASE)
    for control in controls(catalog["groups"]):
        statement = next(p["prose"] for p in control["parts"] if p["name"] == "statement")
        lvl, own = level(control, rules, kinds)
        words = len(pattern.findall(statement))
        numbers = len(re.findall(r"\b\d+(?:[.,]\d+)*\b", statement))
        hint = " <- more normative words than rules: check for hidden rules" if words > len(own) else ""
        print(f"{control['id']}: {lvl}  rules={len(own)}  normative-words={words}  numbers={numbers}{hint}")


if __name__ == "__main__":
    main(*sys.argv[1:])
```

Output for the illustration, without and with the rule-set:

```
$ python3 ci/evaluability.py catalogs/example-it-guideline/en/example-it-guideline.yaml
itg-1.3: E1  rules=0  normative-words=2  numbers=2 <- more normative words than rules: check for hidden rules
$ python3 ci/evaluability.py catalogs/example-it-guideline/en/example-it-guideline.yaml catalogs/example-it-guideline/en/example-it-guideline.rules.yaml
itg-1.3: E2  rules=2  normative-words=2  numbers=2
```

`itg-1.3` reaches E2, not E3: the second rule is declared for human review.

How to read the result:

- **The level is a profile, not a score.** Do not turn it into a target such as "80 %
  E3". A requirement that can only be judged by a person (for example "clearly legible")
  is correctly E0 or E2 with human review; forcing it into a formula creates false
  precision.
- **The hints are heuristics.** Counting words and numbers can be wrong in both
  directions. A hint asks the owner to look again; it is never a finding.
- **Use it to plan, not to block.** Run it in CI as information. Whether a level is
  required for publication is your organisation's decision, per catalog.

## When the statement itself is the problem

Sometimes the split shows that a requirement is ambiguous or contradicts itself. Do not
resolve this in the rule-set. Raise it with the owner: changing the requirement text is
an owner decision and goes through the normal authoring process
([How-to: author a catalog](./author-a-catalog.md)).
