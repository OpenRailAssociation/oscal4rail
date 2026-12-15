---
title: "How-To: Requirements maschinell auswertbar machen"
weight: 7
o4rlinkbase: docs/how-to/make-rules-machine-evaluable.md
o4rtranslationof: docs/how-to/make-rules-machine-evaluable.md
o4rsourcesha256: 39c741abd976512a6e65e9364a9b6c84df1a6aa19837808b4e9aa5aad123e7bf
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

Die meisten Requirements sind Prosa. Ein Absatz enthält oft mehrere Obligations, eine
Bedingung, einen Schwellenwert, eine Ausnahme und einen Hinweis, wie man die Anforderung
erfüllt. Eine Maschine kann diese aus Prosa nicht zuverlässig lesen. Diese Anleitung zeigt, wie
Sie sie mit den Mitteln, die das Framework bereits bietet, explizit machen, und wie Sie prüfen,
wie weit ein Catalog maschinell auswertbar ist.

Dies ist Guidance für Ihre Organisation und kein Teil des Frameworks. Das Framework definiert
Catalogs und Rule-Sets ([rules layer](../reference/rules-layer.md)); wie weit Sie Ihre
Requirements formalisieren und wie Sie das prüfen, entscheiden Sie.

## Das Prinzip {#the-principle}

- Das **Statement bleibt verbatim** im Catalog (Layer 1). Es wird nie umgeschrieben, damit es
  Maschinen leichter fällt.
- Die **Formalisierung liegt in einem separaten Rule-Set** (Layer 2), über `control-id` mit dem
  Control verknüpft. Ein Control kann mehrere Rules haben.
- Der **Owner entscheidet**, wie ein Statement zerlegt wird. Ein Editor oder ein Assistant darf
  eine Zerlegung vorschlagen; sie bleibt ein Vorschlag, bis der Owner sie akzeptiert.

## Schritt 1: Die normativen Elemente im Statement finden {#step-1-find-the-normative-elements-in-the-statement}

Lesen Sie das Statement und listen Sie jedes Element auf, das eine Maschine bräuchte.
Illustration mit `itg-1.3` der fiktiven Example IT Guideline aus dem
[Tutorial](../tutorials/getting-started.md) (für Ihre Catalogs entscheidet der Owner, wie ein
Statement zerlegt wird):

> Administrative access to production systems must use multi-factor authentication.
> For systems with fewer than 50 users, multi-factor authentication may be omitted for access
> from the internal network.
>
> The second factor can be a hardware token or an authenticator app (see section 4.2).

| Element | Art | Wohin es gehört |
|---------|------|---------------|
| Multi-Factor Authentication verwenden, mit einer Obligation je Kontext (Applicability-Matrix) | Obligation | eine Rule je Obligation Level, `modality` |
| "fewer than 50 users" | Schwellenwert | ein `parameter`, verglichen in `applies-when` |
| "may be omitted for access from the internal network" unterhalb des Schwellenwerts | Ausnahme | die Bedingung der Obligation (`applies-when`), keine eigene Rule |
| "a hardware token or an authenticator app" | Means of Compliance | bleibt im Statement; siehe Schritt 5 |
| "see section 4.2" | Querverweis | bleibt im Statement |

Anzeichen, dass ein Statement mehr als eine Rule enthält: mehrere Modalverben (*must, shall,
should, may* und ihre Entsprechungen in der Sprache des Catalogs), Aufzählungen, Zahlen,
"unless"- oder "except"-Klauseln und unterschiedliche Obligations für unterschiedliche Kontexte.

## Schritt 2: Ihr Vokabular deklarieren {#step-2-declare-your-vocabulary}

Ein Rule-Set deklariert seine eigenen Wörter und bindet jedes an eine feste Bedeutung, die
Maschinen lesen
([rules layer §3](../reference/rules-layer.md#3-the-rule-fields-convention-adr-018-8)).
Übernehmen Sie die Obligation-Wörter aus Ihrem Catalog, damit der Owner sie wiedererkennt:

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

Eine Rule ohne `status` ist in Kraft. Ein Status-Vokabular deklarieren Sie nur, wenn eine Rule
zurückgezogen wird oder noch nicht in Kraft ist; seine Labels werden an die Lifecycle-Wörter
`experimental`, `deprecated`, `superseded` und `withdrawn` gebunden
([rules layer §3.2](../reference/rules-layer.md)).

`enforcement` deklariert, wie eine Rule geprüft werden soll: `deterministic` (eine Maschine
entscheidet), `decision-model` oder `agentic` (ein Agent oder eine Person urteilt). Es ist eine
Deklaration; ob die Prüfung durchgeführt wurde, wird in einem Assessment festgehalten, nicht hier.

## Schritt 3: Eine Rule je Obligation schreiben {#step-3-write-one-rule-per-obligation}

Das vollständige Rule-Set für die Illustration, neben dem Catalog als
`<name>.rules.yaml` gespeichert:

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

Hinweise:

- **Rule-IDs** erweitern die Control-ID um den Kontext (`itg-1.3-production`), damit sie stabil
  und lesbar bleiben.
- **Schwellenwerte sind Parameter**, nie Zahlen in einer Expression. Ein Parameter kann
  datierte Werte tragen (`from`); eine künftige Änderung des Schwellenwerts ist dann ein neuer
  Wert, keine neue Rule.
- **Welchen Teil des Statements eine Rule formalisiert:** `source-ref` verweist auf Dokument und
  Abschnitt. Das Framework hat keinen Anker unterhalb des Abschnitts; benennen Sie den Satz in
  `remarks`, wie oben, und vereinbaren Sie diese Konvention in Ihrer Organisation.
- **Context-Dimensionen** (`system-class`) entsprechen den Applicability-Klassen des Catalogs
  (`system.production`, `system.test`). Dimensionen wie `users` und `access-network` sind
  Fakten über das System, die der Consumer zur Auswertungszeit liefert. Der Validator prüft die
  Dimensionsnamen nicht ([rules layer §7](../reference/rules-layer.md#7-validation));
  dokumentieren Sie die Dimensionen, die Ihre Rule-Sets verwenden.
- Die **Expression Language** ist eine kleine, deterministische Teilmenge
  ([rules layer §5](../reference/rules-layer.md#5-decision-logic-metapath-subset-v1-adr-018-2)).

## Schritt 4: Verknüpfen und validieren {#step-4-link-and-validate}

Das Catalog-Control verknüpft sein Rule-Set (Auszug; `parts` und `props` bleiben wie sie sind):

```yaml
        - id: itg-1.3
          title: "Multi-factor authentication"
          # parts: ... unchanged
          links:
            - href: "example-it-guideline.rules.yaml"
              rel: "decision-logic"
          # props: ... unchanged
```

Validieren Sie beide Dateien:

```bash
python3 vendor/oscal4rail/tools/validate.py --strict --report none \
  catalogs/example-it-guideline/en/example-it-guideline.yaml \
  catalogs/example-it-guideline/en/example-it-guideline.rules.yaml
```

```
✅ catalogs/example-it-guideline/en/example-it-guideline.yaml  (nist=pass, o4r=pass)
✅ catalogs/example-it-guideline/en/example-it-guideline.rules.yaml  (nist=skipped, o4r=pass)
```

Unter anderem weist der Validator eine Expression außerhalb der Teilmenge zurück, einen
Parameter, der nicht deklariert ist, ein Label, das nicht deklariert ist, und eine
`catalog-uuid` oder `metadata.version`, die nicht zum Catalog passt.

## Schritt 5: Means of Compliance {#step-5-means-of-compliance}

"The second factor can be a hardware token or an authenticator app" nennt akzeptierte Wege zur
Erfüllung. Es bleibt im Statement und ist keine Rule: Es entscheidet nicht, ob das Control
gilt.

Wenn der Owner möchte, dass ein Means of Compliance eine Konformitätsvermutung trägt (ein AMC,
EASA-Semantik), deklarieren Sie es am Control als Link mit `rel: recommended-means`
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

Ein Assessment-Finding gibt dann an, wie Compliance beansprucht wird: `means-of-compliance: amc`
benennt diesen Link; `means-of-compliance: alternative` verlangt eine Demonstration. Welche
Means die Organisation anerkennt, entscheidet der Owner.

## Schritt 6: Prüfen, wie weit der Catalog maschinell auswertbar ist {#step-6-check-how-far-the-catalog-is-machine-evaluable}

Ein einfacher Selbsttest ordnet jedes Control einem Level zu:

| Level | Bedingung | Was eine Maschine kann |
|-------|-----------|-----------------------|
| **E0** nur Prosa | keine Applicability, keine Rule | nichts; eine Person oder ein Agent liest das Statement |
| **E1** Applicability | Applicability-Props, keine Rule | entscheiden, für welche Kontexte das Control gilt; nicht Bedingungen, nicht Erfüllung |
| **E2** Rules | mindestens eine Rule | entscheiden, ob das Control gilt, einschließlich Bedingungen und Schwellenwerten |
| **E3** prüfbar | jede Rule des Controls deklariert ein `deterministic` Enforcement | zusätzlich ist vorgesehen, dass die Erfüllung maschinell geprüft wird |

Ein Skript für diese Prüfung (halten Sie es in Ihrem Repository, zum Beispiel als `ci/evaluability.py`):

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

Ausgabe für die Illustration, ohne und mit Rule-Set:

```
$ python3 ci/evaluability.py catalogs/example-it-guideline/en/example-it-guideline.yaml
itg-1.3: E1  rules=0  normative-words=2  numbers=2 <- more normative words than rules: check for hidden rules
$ python3 ci/evaluability.py catalogs/example-it-guideline/en/example-it-guideline.yaml catalogs/example-it-guideline/en/example-it-guideline.rules.yaml
itg-1.3: E2  rules=2  normative-words=2  numbers=2
```

`itg-1.3` erreicht E2, nicht E3: Die zweite Rule ist für menschliche Prüfung deklariert.

So lesen Sie das Ergebnis:

- **Das Level ist ein Profil, kein Score.** Machen Sie daraus kein Ziel wie "80 % E3". Ein
  Requirement, das nur eine Person beurteilen kann (zum Beispiel "deutlich lesbar"), ist
  korrekt E0 oder E2 mit menschlicher Prüfung; es in eine Formel zu zwingen erzeugt falsche
  Präzision.
- **Die Hinweise sind Heuristiken.** Das Zählen von Wörtern und Zahlen kann in beide Richtungen
  falsch liegen. Ein Hinweis bittet den Owner, noch einmal hinzusehen; er ist nie ein Finding.
- **Nutzen Sie es zum Planen, nicht zum Blockieren.** Führen Sie es in der CI als Information
  aus. Ob ein Level für die Veröffentlichung erforderlich ist, entscheidet Ihre Organisation je
  Catalog.

## Wenn das Statement selbst das Problem ist {#when-the-statement-itself-is-the-problem}

Manchmal zeigt die Zerlegung, dass ein Requirement mehrdeutig ist oder sich selbst
widerspricht. Lösen Sie das nicht im Rule-Set. Sprechen Sie es mit dem Owner an: Den
Requirement-Text zu ändern ist eine Entscheidung des Owners und läuft über den normalen
Authoring-Prozess ([How-to: author a catalog](./author-a-catalog.md)).
