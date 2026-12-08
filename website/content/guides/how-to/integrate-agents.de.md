---
title: "How-To: OSCAL4Rail in AI Agents und Skills integrieren"
weight: 30
o4rlinkbase: docs/how-to/integrate-agents.md
o4rtranslationof: docs/how-to/integrate-agents.md
o4rsourcesha256: 705064a8459f45d8d4702334d7262e23ff43d94c89ebb43bf93a750eb330a670
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

Diese Anleitung zeigt, wie Sie OSCAL4Rail-Catalogs in AI Agents und eigenen Skills (zum Beispiel
Agent Skills oder MCP-Tools) nutzen, um Fragen zu Requirements zu beantworten und Compliance-Checks
vorzubereiten.

Die Beispiele verwenden die fiktive Example IT Guideline aus dem
[Tutorial](../tutorials/getting-started.md) und aus
[How-to: make requirements machine-evaluable](./make-rules-machine-evaluable.md), in Ihrem
Repository abgelegt als `catalogs/example-it-guideline/en/example-it-guideline.yaml`. Verwenden
Sie stattdessen den Pfad Ihres eigenen Catalogs.

## Konzept {#concept}

Ein OSCAL4Rail-Catalog ist eine strukturierte YAML-Datei. AI Agents können:

1. Requirements **abfragen**: "Welche Requirements gelten für meinen Anwendungsfall?"
2. einen **Check vorbereiten**: "Erfüllt dieses System die relevanten Requirements?"
3. **Änderungen erklären**: "Was hat sich in der letzten Version der Guideline geändert?"

## Option 1: Den Catalog als Kontext laden (einfach) {#option-1-load-the-catalog-as-context-simple}

Für einfache Abfragen laden Sie das YAML direkt in den Kontext des Agents:

```python
import yaml

with open("catalogs/example-it-guideline/en/example-it-guideline.yaml") as f:
    catalog = yaml.safe_load(f)

# Pass to the model as context
context = yaml.dump(catalog, allow_unicode=True)
prompt = f"""
Answer questions using only the following OSCAL4Rail catalog. Quote requirement text verbatim.

CATALOG:
{context}

QUESTION: Which requirements apply to administrative access to a production system?
"""
```

## Option 2: Gezielte Abfrage über die Control-ID {#option-2-targeted-retrieval-by-control-id}

Wenn Sie das relevante Control kennen:

```python
def get_control(catalog, control_id):
    for group in catalog['catalog'].get('groups', []):
        for control in group.get('controls', []):
            if control['id'] == control_id:
                return control
        for subgroup in group.get('groups', []):
            for control in subgroup.get('controls', []):
                if control['id'] == control_id:
                    return control
    return None

control = get_control(catalog, 'itg-1.3')
statement = next(p['prose'] for p in control['parts'] if p['name'] == 'statement')
```

## Option 3: Skill-Integration {#option-3-skill-integration}

Beschreiben Sie die Catalogs und Abfragemuster in einer Skill-Datei, die Ihr Agent als
Domänenwissen lädt:

```markdown
# OSCAL4Rail Skill

## Loaded Catalogs
- Example IT Guideline v1.0: `catalogs/example-it-guideline/en/example-it-guideline.yaml`

## Query Patterns

### Find applicable requirements
"Which requirements apply to [context]?"
→ Filter controls where props[applicability][class] matches the context

### Prepare a check
"Does [system description] meet [control-id]?"
→ Read the control statement verbatim, compare it with the system description,
  and present the result as a proposal for a human reviewer

### Show changes
"What changed between version A and version B?"
→ Run tools/change.py on the two Git refs and present its report
```

## Option 4: Agent-Tool für den Requirement-Lookup {#option-4-agent-tool-for-requirement-lookup}

Setzen Sie es als MCP-Tool oder Funktion um:

```python
@tool
def lookup_requirement(control_id: str, catalog_path: str) -> dict:
    """
    Look up an OSCAL4Rail control by ID.
    Returns verbatim requirement text, applicability, and source reference.
    """
    with open(catalog_path) as f:
        catalog = yaml.safe_load(f)

    control = get_control(catalog, control_id)
    if not control:
        return {"error": f"Control {control_id} not found"}

    statement = next(
        (p['prose'] for p in control['parts'] if p['name'] == 'statement'), None
    )
    applicability = [
        p for p in control.get('props', []) if p['name'] == 'applicability'
    ]
    source_chapter = next(
        (p['value'] for p in control.get('props', []) if p['name'] == 'source-chapter'), None
    )

    return {
        "id": control['id'],
        "title": control['title'],
        "statement": statement,
        "applicability": applicability,
        "source_chapter": source_chapter,
    }
```

## Option 5: Einen Check Ihres IT-Systems gegen einen Catalog vorbereiten {#option-5-prepare-a-check-of-your-it-system-against-a-catalog}

Finden Sie zu einer Systembeschreibung die anwendbaren Requirements und lassen Sie ein Modell
vorschlagen, ob die Beschreibung sie erfüllt:

```python
def walk_groups(catalog):
    """Yield every group of the catalog, nested groups included, in document order."""
    stack = list(catalog['catalog'].get('groups', []))
    while stack:
        group = stack.pop(0)
        yield group
        stack[0:0] = group.get('groups', [])


def check_system(system_description: str, catalog: dict, obligation: str, context: str) -> list:
    """
    Find all controls with the given obligation for a context
    and let a model propose whether the system description meets them.
    """
    applicable_controls = []

    for group in walk_groups(catalog):
        for control in group.get('controls', []):
            props = control.get('props', [])
            match = any(
                p['name'] == 'applicability'
                and p['value'] == obligation
                and p.get('class', '') == context
                for p in props
            )
            if match:
                applicable_controls.append(control)

    results = []
    for control in applicable_controls:
        statement = next(p['prose'] for p in control['parts'] if p['name'] == 'statement')
        # llm_check is yours to provide (model, prompt, evidence); it is not part of OSCAL4Rail.
        compliant = llm_check(system_description, statement)
        results.append({
            "control_id": control['id'],
            "title": control['title'],
            "compliant": compliant,
            "rule": statement,
        })

    return results
```

Die Obligation-Wörter (`mandatory`) und Kontexte (`system.production`) sind das Vokabular Ihres
Catalogs; übergeben Sie die, die Ihr Owner verwendet.

## Beispiel: Check für ein Produktivsystem {#example-check-for-a-production-system}

```python
system = """
The order management system runs in production with 120 administrative users.
- Administrators sign in with a password and an authenticator app.
- Every administrative action is written to a central audit log with user and time.
- Administrative accounts are not reviewed on a fixed schedule.
"""

results = check_system(
    system_description=system,
    catalog=catalog,
    obligation="mandatory",
    context="system.production",
)

for r in results:
    status = "✅" if r['compliant'] else "❌"
    print(f"{status} {r['control_id']}: {r['title']}")
```

Ausgabe. Control-IDs und Titel werden verbatim aus dem Catalog ausgegeben; die ✅/❌-Markierungen
stammen aus Ihrem `llm_check` und sind hier illustrativ:

```
✅ itg-1.1: Logging of administrative access
❌ itg-1.2: Review of administrative accounts
✅ itg-1.3: Multi-factor authentication
```

Ein Modell-Verdikt ist ein Vorschlag, kein Assessment-Ergebnis: Ein menschlicher Reviewer
bestätigt oder verwirft es (Meaningful Human Control).
