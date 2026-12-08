# Experiment: Rulemapping Builder Pilot – BS-KI 2.1

> **Date:** 2026-06-25
> **Status:** Completed 2026-06-25; historical record. The rules layer later chose an OSCAL-native format ([ADR-018](../adr/ADR-018-rules-format-oscal-native.md)).
> **Goal:** Evaluate whether the Rulemapping methodology and Builder tool can complement OSCAL4Rail's applicability model with decision logic.

---

## Context

OSCAL4Rail captures **what** is required (verbatim rule text) and **how binding** it is (verbindlich/empfohlen per channel × transport mode). It does **not** capture the **decision logic** — i.e. under which conditions a rule applies or can be waived.

The Rulemapping Group's Builder ([builder.rulemapping.org](https://builder.rulemapping.org)) provides a visual tool for modeling decision trees from legal text. This experiment tests whether it can model the applicability logic of a BS-KI control.

See [ADR-005](../adr/ADR-005-law-as-code-relationship.md) for the strategic relationship between OSCAL4Rail and Law-as-Code initiatives.

---

## Test Subject: BS-KI 2.1 – Aktuelle Uhrzeit

### Source Text (verbatim excerpt from BS-KI v1.0, Chapter 2.1)

> „Bei Haltestellen mit weniger als 800 Ein- und Aussteigern pro Tag kann auf die Angabe der Uhrzeit verzichtet werden. Die aktuelle Uhrzeit ist für die Kundschaft ein zentrales Element zur Orientierung. …"

The complete statement is in the [BS-KI example catalog](../../catalogs/bs-ki/de/bs-ki-de.yaml) (`bs-ki-2.1`).

### Applicability (from OSCAL4Rail catalog)

| Channel | Transport Mode | Obligation |
|---------|---------------|------------|
| Haltestelle | Bahn | verbindlich |
| Haltestelle | Bus/Tram/Metro | empfohlen |
| Fahrzeug innen | alle | empfohlen |
| Fahrzeug außen | alle | nicht relevant |
| Daten (Einlieferung) | alle | nicht relevant |

As recorded on 2026-06-25. The current catalog differs: `fahrzeug-innen` is `verbindlich` for `bahn`, `bus-tram-metro` and `schiff`, and `haltestelle` also lists `schiff` and `seilbahn` (`empfohlen`). Values are catalog vocabulary and stay in German.

### Decision Logic (not yet captured in OSCAL4Rail)

The rule contains an explicit threshold condition: stations with fewer than 800 daily passengers may waive the requirement. This is decision logic that goes beyond the simple applicability matrix.

---

## Expected Decision Tree

Node labels are in German, as in the exported rulemap ([`BS-KI_2.1_Aktuelle_Uhrzeit_import.xml`](rulemapping/BS-KI_2.1_Aktuelle_Uhrzeit_import.xml)).

```
[Muss die aktuelle Uhrzeit angezeigt werden?]
│
├── Kanal = Haltestelle?
│   ├── JA → Verkehrsträger = Bahn?
│   │   ├── JA → ≥ 800 Ein-/Aussteiger pro Tag?
│   │   │   ├── JA → VERBINDLICH: Uhrzeit anzeigen
│   │   │   └── NEIN → KANN VERZICHTET WERDEN
│   │   └── NEIN (Bus/Tram/Metro)
│   │       └── EMPFOHLEN: Uhrzeit anzeigen
│   └── NEIN →
│       ├── Kanal = Fahrzeug innen?
│       │   └── EMPFOHLEN: Uhrzeit anzeigen
│       └── Kanal = Fahrzeug außen / Daten?
│           └── NICHT RELEVANT
```

---

## Steps to Execute

1. **Open** [builder.rulemapping.org](https://builder.rulemapping.org) and create a free account
2. **Create new Rulemap** with title: `BS-KI 2.1 – Aktuelle Uhrzeit`
3. **Model the decision tree** as described above
4. **Export** the result (RUML/JSON — whatever the Builder offers)
5. **Document** the export format and contents below
6. **Evaluate** against the questions in the evaluation matrix

---

## Evaluation Matrix

| # | Question | Answer | Notes |
|---|----------|--------|-------|
| 1 | Does the Builder support threshold/quantitative conditions (≥ 800)? | | |
| 2 | Does the Builder support multi-dimensional branching (channel × transport)? | | |
| 3 | Can the source regulation text be attached/referenced? | | |
| 4 | What export format does the Builder produce? | | |
| 5 | Can the export be referenced from an OSCAL4Rail control (e.g. as `link` or `back-matter` resource)? | | |
| 6 | Does the exported format contain stable identifiers for nodes? | | |
| 7 | Is the export machine-readable and schema-validated? | | |
| 8 | Could an AI agent traverse the decision tree programmatically? | | |
| 9 | How does the Builder handle the "kann verzichtet werden" case (permission, not prohibition)? | | |
| 10 | Is the RUML format documented enough to write a parser/converter? | | |

---

## Results (2026-06-25)

### Export Format

XML. No RUML/JSON export available (RUML specification not yet published).

```xml
<?xml version="1.0" encoding="UTF-8"?>
<rulemap title="..." application="query-action-ai">
  <node id="1" title="..." alttext="..." logic="or|and|xor|virtual" invertlogic="yes">
    <node id="2" .../>
  </node>
</rulemap>
```

Full format analysis: see [`docs/experiments/rulemapping/README.md`](rulemapping/README.md)

### Findings

| # | Question | Answer |
|---|----------|--------|
| 1 | Threshold/quantitative conditions? | ⚠️ Only as free text in `title`, no data type |
| 2 | Multi-dimensional branching? | ✅ Yes, via nested AND/OR nodes |
| 3 | Source text attachable? | ⚠️ Only via the `alttext` field (free text) |
| 4 | Export format? | XML (proprietary, no published schema) |
| 5 | Referenceable from OSCAL4Rail? | ✅ Yes, as a `link` or `back-matter` resource |
| 6 | Stable identifiers? | ❌ Numeric (auto-increment), not semantic |
| 7 | Schema-validated? | ❌ No published XML Schema / XSD |
| 8 | Agent-traversable? | ✅ Yes, Boolean logic can be evaluated by machine |
| 9 | "Kann verzichtet werden" (may be waived) expressible? | ✅ Via `invertlogic="yes"` (red = does not apply) |
| 10 | RUML format documented? | ❌ Not yet published (only announced) |

### Import test

- Import of the self-made XML file: **successful** ✅
- Tree structure displayed correctly ✅
- `invertlogic="yes"` displayed correctly as red ✅
- Green colouring is **not** controlled by the XML (derived by the UI only, not persisted)
- Logic operators (or, and) taken over correctly ✅

---

## Conclusion

**Result: positive.** The Rulemapping Builder can express the decision logic of railway regulation. The XML export format is lightweight and machine-readable enough for an integration with OSCAL4Rail.

### Integration pattern

```yaml
# OSCAL4Rail catalog – control with a Rulemapping reference
controls:
  - id: bs-ki-2.1
    title: "Aktuelle Uhrzeit"
    links:
      - href: "rulemaps/bs-ki-2.1.xml"
        rel: "decision-logic"
        text: "Decision tree: when does this rule apply?"
```

### Limitations

- Thresholds cannot be modelled as values (text only)
- IDs are not stable or semantic
- No published schema → no CI-validated import
- RUML format (JSON, announced as an open standard) not yet available

### Next Steps

1. ~~Test in the Builder~~ ✅ done
2. Contact SPRIND/Rulemapping with this concrete result
3. Check whether the RUML specification is published (monitoring)
4. If needed, define a minimal schema of our own for the rulemap XML (XSD)
5. Test a second, more complex control (e.g. BS-KI 3.6 with context dependencies)
