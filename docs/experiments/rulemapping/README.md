# Rulemapping Builder – Export Analysis

> **Date:** 2026-06-25
> **Tool:** [builder.rulemapping.org](https://builder.rulemapping.org)
> **Test case:** BS-KI 2.1 – Aktuelle Uhrzeit

---

## Files in this directory

| File | Description |
|------|-------------|
| `export_01_basic_virtual.xml` | Basic structure, all nodes `logic="virtual"` |
| `export_02_logic_or_and.xml` | Logic operators set: `or` and `and` |
| `export_03_invertlogic.xml` | Node set to "red/inactive" → `invertlogic="yes"` |
| `BS-KI_2.1_Aktuelle_Uhrzeit_import.xml` | Complete rulemap for re-import |

---

## Findings from the exports

### 1. Basic XML structure

```xml
<?xml version="1.0" encoding="UTF-8"?>
<rulemap title="..." application="query-action-ai">
  <node id="..." title="..." alttext="..." logic="...">
    <!-- child nodes = branches -->
  </node>
</rulemap>
```

- **Root element:** `<rulemap>` with `title` and `application`
- **Nodes:** nested `<node>` elements (tree structure)
- **No separate edge element** – the relation is implicit in the nesting

### 2. Attributes per node

| Attribute | Required | Values | Meaning |
|-----------|----------|--------|---------|
| `id` | yes | numeric (auto-increment) | Unique identifier |
| `title` | yes | free text | Node label (condition or result) |
| `alttext` | yes | free text (may be empty) | Additional information / tooltip |
| `logic` | yes | `virtual`, `or`, `and`, `xor`, `nand`, `nor`, `n-xor` | How the child nodes are combined |
| `invertlogic` | no | `yes` (or attribute absent) | Negation of the logic |

### 3. Logic operators (learned from export 1 → 2)

The `logic` value determines how the **child nodes** of a node are combined:

| Operator | Semantics | Example |
|----------|-----------|---------|
| `virtual` | Undetermined / structural | No logic assigned yet |
| `or` | At least one child is true | "Applies IF condition A OR B" |
| `and` | All children are true | "Applies IF condition A AND B" |
| `xor` | Exactly one child is true | "Either A or B, not both" |
| `nand` | Not all are true at the same time | "Does NOT apply if A and B are both true" |
| `nor` | No child is true | "Applies if neither A nor B" |
| `n-xor` | Exactly N children are true | Extended XOR variant |

### 4. Colour logic / invertlogic (learned from export 2 → 3)

| Colour in the builder | XML representation | Semantics |
|-----------------------|--------------------|-----------|
| **Red** (inactive) | `invertlogic="yes"` | Explicitly negated – "does NOT apply" |
| **Green** (active) | no extra attribute | Derived in the UI: the parent nodes of a red node turn green automatically |
| **Neutral/colourless** | no extra attribute | Not evaluated yet |

**Important:** green is **not an attribute of its own** in the export – it is derived by the UI. The XML only distinguishes "negated" from "not negated".

### 5. What the format does NOT contain

- **No edge labels** (yes/no labels on arrows)
- **No data types** (thresholds are only text in `title`)
- **No result types** (verbindlich/empfohlen only as text)
- **No source references** (no link to a paragraph or document)
- **No semantic IDs** (only auto-increment numbers)
- **No versioning** in the format itself

### 6. Assessment for OSCAL4Rail integration

| Aspect | Suitability | Comment |
|--------|-------------|---------|
| Machine-readable | ✅ | XML + Boolean logic = traversable |
| Decision logic expressible | ✅ | OR/AND/XOR are sufficient for railway regulation |
| Thresholds | ⚠️ | Only as free text in `title`, not as a value |
| Reference to the source paragraph | ⚠️ | Only possible via `alttext` (free text) |
| Stable IDs for linking | ❌ | Numeric, not semantic |
| Integration into OSCAL4Rail | ✅ | Can be referenced as a `back-matter` resource or `link` |

---

## Conclusion

The rulemap XML format is a **lightweight decision tree with Boolean logic**. It complements OSCAL4Rail's applicability model with the question "WHEN does a rule apply?", while OSCAL4Rail answers the question "WHAT applies?".

**Possible integration pattern:**

```yaml
# In an OSCAL4Rail catalog
controls:
  - id: bs-ki-2.1
    title: "Aktuelle Uhrzeit"
    links:
      - href: "rulemaps/bs-ki-2.1.xml"
        rel: "decision-logic"
        text: "Decision tree for applicability"
```

> Later decision: the rules layer uses an OSCAL-native format instead of the Rulemapping
> XML ([ADR-018](../../adr/ADR-018-rules-format-oscal-native.md)). This page is kept as
> the record of the 2026-06-25 experiment.
