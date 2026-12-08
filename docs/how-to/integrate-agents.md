# How-To: Integrate OSCAL4Rail into AI Agents and Skills

This guide shows how to use OSCAL4Rail catalogs in AI agents and custom skills (for
example agent skills or MCP tools) to answer questions about requirements and to prepare
compliance checks.

The examples use the fictional Example IT Guideline from the
[tutorial](../tutorials/getting-started.md) and
[How-to: make requirements machine-evaluable](./make-rules-machine-evaluable.md), stored
in your repository as `catalogs/example-it-guideline/en/example-it-guideline.yaml`. Use
the path of your own catalog instead.

## Concept

An OSCAL4Rail catalog is a structured YAML file. AI agents can:

1. **Query** requirements: "Which requirements apply to my use case?"
2. **Prepare a check**: "Does this system meet the relevant requirements?"
3. **Explain changes**: "What changed in the latest version of the guideline?"

## Option 1: Load the catalog as context (simple)

For simple queries, load the YAML directly into the agent context:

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

## Option 2: Targeted retrieval by control ID

When you know the relevant control:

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

## Option 3: Skill integration

Describe the catalogs and query patterns in a skill file that your agent loads as domain
knowledge:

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

## Option 4: Agent tool for requirement lookup

Implement it as an MCP tool or function:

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

## Option 5: Prepare a check of your IT system against a catalog

Given a system description, find the requirements that apply and let a model propose
whether the description meets them:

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

The obligation words (`mandatory`) and contexts (`system.production`) are the vocabulary
of your catalog; pass the ones your owner uses.

## Example: Check for a production system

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

Output. Control IDs and titles are printed verbatim from the catalog; the ✅/❌ marks
come from your `llm_check` and are illustrative here:

```
✅ itg-1.1: Logging of administrative access
❌ itg-1.2: Review of administrative accounts
✅ itg-1.3: Multi-factor authentication
```

A model verdict is a proposal, not an assessment result: a human reviewer confirms or
rejects it (Meaningful Human Control).
