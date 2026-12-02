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
`bs-ki-2.1` from the example catalog (the split shown here illustrates the method; it is
not an interpretation by the standards body, and for your catalogs the owner decides):

> Bei Haltestellen mit weniger als 800 Ein- und Aussteigern pro Tag kann auf die Angabe der
> Uhrzeit verzichtet werden.
>
> Die aktuelle Uhrzeit ist für die Kundschaft ein zentrales Element zur Orientierung. Sie kann analog
> oder digital dargestellt werden (Informationen zur Darstellung siehe Abschnitt 6.5).

| Element | Kind | Where it goes |
|---------|------|---------------|
| show the current time, with an obligation per context (applicability matrix) | obligation | one rule per obligation level, `modality` |
| "weniger als 800 Ein- und Aussteigern pro Tag" | threshold | a `parameter`, compared in `applies-when` |
| "kann … verzichtet werden" below the threshold | exemption | the condition of the obligation (`applies-when`), not a rule of its own |
| "analog oder digital" | means of compliance | stays in the statement; see step 5 |
| "siehe Abschnitt 6.5" | cross-reference | stays in the statement |

Signals that a statement holds more than one rule: several modal verbs (*muss, soll, darf,
kann; must, shall, should, may*), enumerations, numbers, "unless" or "except" clauses, and
different obligations for different contexts.

## Step 2: Declare your vocabulary

A rule-set declares its own words and binds each to a fixed meaning that machines read
([rules layer §3](../reference/rules-layer.md#3-the-rule-fields-convention-adr-018-8)).
Take the obligation words from your catalog, so the owner recognises them:

```yaml
  vocabularies:
    modality:
      verbindlich:
        binding: true
        rank: 1
        polarity: required
      empfohlen:
        binding: false
        rank: 2
        polarity: required
    status:
      in-kraft:
        active: true
        lifecycle: active
    enforcement:
      automated-check:
        kind: deterministic
      human-review:
        kind: agentic
```

`enforcement` declares how a rule is meant to be checked: `deterministic` (a machine
decides), `decision-model` or `agentic` (an agent or a person judges). It is a
declaration; whether the check was done is recorded in an assessment, not here.

## Step 3: Write one rule per obligation

The complete rule-set for the illustration, stored beside the catalog as
`<name>.rules.yaml`:

```yaml
rule-set:
  metadata:
    title: "Demo: rules for bs-ki-demo-de"
    version: "1.0"
    oscal-version: "1.2.3"
    last-modified: "2026-12-02T00:00:00Z"
  catalog-ref:
    catalog-uuid: CATALOG-UUID   # the uuid of the catalog this rule-set serves
    href: bs-ki-demo-de.yaml
  vocabularies:
    modality:
      verbindlich:
        binding: true
        rank: 1
        polarity: required
      empfohlen:
        binding: false
        rank: 2
        polarity: required
    status:
      in-kraft:
        active: true
        lifecycle: active
    enforcement:
      automated-check:
        kind: deterministic
      human-review:
        kind: agentic
  parameters:
    - id: schwelle-ein-aussteiger
      unit: count
      values:
        - from: "2026-01-01"
          value: 800
  rules:
    - rule-id: bs-ki-2.1-haltestelle-bahn
      control-id: bs-ki-2.1
      modality: verbindlich
      status: in-kraft
      enforcement:
        - automated-check
      applies-when:
        expression: >-
          context('location') = 'haltestelle' and context('transport') = 'bahn'
          and context('ein-aussteiger-pro-tag') >= param('schwelle-ein-aussteiger')
        description: "Rail stops with at least 800 boarding and alighting passengers per day."
      source-ref:
        href: "BS-KI_DE.pdf"
        section: "2.1"
      remarks: "Sentence 1 (exemption below 800) and applicability haltestelle.bahn."
    - rule-id: bs-ki-2.1-haltestelle-bus-tram-metro
      control-id: bs-ki-2.1
      modality: empfohlen
      status: in-kraft
      enforcement:
        - human-review
      applies-when:
        expression: context('location') = 'haltestelle' and context('transport') = 'bus-tram-metro'
        description: "Bus, tram and metro stops."
      source-ref:
        href: "BS-KI_DE.pdf"
        section: "2.1"
```

Notes:

- **Rule IDs** extend the control ID with the context (`bs-ki-2.1-haltestelle-bahn`), so
  they stay stable and readable.
- **Thresholds are parameters**, never numbers inside an expression. A parameter can carry
  dated values (`from`), so a future change of the threshold is a new value, not a new rule.
- **Which part of the statement a rule formalises:** `source-ref` points to the document
  and section. The framework has no anchor below the section; name the sentence in
  `remarks`, as above, and agree on that convention in your organisation.
- **Context dimensions** (`location`, `transport`) come from the catalog's applicability
  classes. A dimension like `ein-aussteiger-pro-tag` is a fact about the system or the stop
  that the consumer supplies at evaluation time. The validator does not check dimension
  names ([rules layer §7](../reference/rules-layer.md#7-validation)); document the
  dimensions your rule-sets use.
- The **expression language** is a small, deterministic subset
  ([rules layer §5](../reference/rules-layer.md#5-decision-logic-metapath-subset-v1-adr-018-2)).

## Step 4: Link and validate

The catalog control links its rule-set (excerpt; `parts` and `props` stay as they are):

```yaml
        - id: bs-ki-2.1
          title: "Aktuelle Uhrzeit"
          # parts: ... unchanged
          links:
            - href: "bs-ki-demo-de.rules.yaml"
              rel: "decision-logic"
          # props: ... unchanged
```

Validate both files:

```bash
python3 vendor/oscal4rail/tools/validate.py --strict --report none \
  catalogs/bs-ki-demo/de/bs-ki-demo-de.yaml catalogs/bs-ki-demo/de/bs-ki-demo-de.rules.yaml
```

```
✅ catalogs/bs-ki-demo/de/bs-ki-demo-de.yaml  (nist=pass, o4r=pass)
✅ catalogs/bs-ki-demo/de/bs-ki-demo-de.rules.yaml  (nist=skipped, o4r=pass)
```

Among other things, the validator rejects an expression outside the subset, a parameter
that is not declared, a label that is not declared and a `catalog-uuid` or
`metadata.version` that does not match the catalog.

## Step 5: Means of compliance

"Sie kann analog oder digital dargestellt werden" names accepted ways to comply. It stays
in the statement. How a recommended means of compliance is linked to a control and used in
an assessment is specified with the Assessment layer; this guide will show it once that
specification is published. Until then, do not encode such hints as rules.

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
$ python3 ci/evaluability.py catalogs/bs-ki-demo/de/bs-ki-demo-de.yaml
bs-ki-2.1: E1  rules=0  normative-words=2  numbers=2 <- more normative words than rules: check for hidden rules
$ python3 ci/evaluability.py catalogs/bs-ki-demo/de/bs-ki-demo-de.yaml catalogs/bs-ki-demo/de/bs-ki-demo-de.rules.yaml
bs-ki-2.1: E2  rules=2  normative-words=2  numbers=2
```

`bs-ki-2.1` reaches E2, not E3: the second rule is declared for human review.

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
