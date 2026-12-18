# ADR-011: Generated Catalog Index (`index.json`)

| Field | Entry |
|---|---|
| **ADR number** | 011 |
| **Status** | Accepted |
| **Summary of the decision** | A single `index.json` is generated from the metadata heads of all catalogs and lists, per catalog, the metadata an assessment needs to find which regulations exist and which apply. One catalog is one regulatory document. The index holds no controls and is never edited by hand; the catalogs stay the single source of truth. The exact field set and a richer registry are deferred. |
| **Affected** | Layer 4 (assessment, corpus selection); a generator in `tools/` (not built in this branch); `index.json` |
| **Deciders** | Jens Grote |
| **Date** | 2026-10-01 |
| **Last review and reviewer** | n/a (restructured 2026-12-18, #131; the earlier form is in the Git history; the alternatives other than the chosen one, the weights and the Pugh matrix are a reconstruction for the decider to review) |
| **Issue** | [#58](https://github.com/OpenRailAssociation/oscal4rail/issues/58), [#131](https://github.com/OpenRailAssociation/oscal4rail/issues/131) |

## Decision and rationale

**D1. One generated index for the corpus.** `index.json` has one entry per catalog, and one catalog is
one regulatory document. Reason: an assessment needs one place to answer which regulations exist
without opening every catalog (decision drivers 1, 2).

**D2. The index is a projection, never authored.** It is generated from the metadata heads; the
catalogs stay the single source of truth (driver 4).

**D3. Heads only, no controls.** Each entry carries identity, version, lifecycle status, authority
placement, theme and applicability; no `controls`, no `groups` (driver 3).

**D4. The field set follows the assessment layer.** It is fixed in the generator together with the
assessment specification, not frozen here (driver 5).

**Not decided here:** a richer registry with the relation graph of ADR-010, change-impact queries,
the format and the generation strategy at large corpus sizes (future work below).

### Decision as recorded (2026-10-01)

**Maintain a single generated `index.json`** that lists, for every catalog in the corpus, the
**relevant metadata needed to perform an assessment** — and nothing more.

1. **One catalog per regulatory document.** The index has one entry per catalog.
2. **Projection, not authorship.** The index is **generated** from the catalogs' `metadata`
   heads. The catalogs remain the single source of truth; `index.json` is derived and is never
   edited by hand.
3. **Heads only, no controls.** Each entry carries the relevant metadata (identity, version,
   lifecycle status, authority placement, theme, applicability) — **no `controls`, no `groups`**.
4. **Purpose: enable the Assessment Layer (L4).** The index exists so an assessment can determine
   which regulations exist and which apply, without loading control bodies. Scope is limited to
   this purpose for now.

Illustrative shape (non-normative; exact fields to be pinned in tooling):

```json
{
  "generated": "2026-10-01T00:00:00Z",
  "entries": [
    {
      "catalog": "catalogs/<id>/catalog.yaml",
      "title": "...",
      "version": "...",
      "status": "in-force",
      "authority-stream": "corporate",
      "authority-level": "company",
      "theme": "...",
      "applicability": { "scope": ["..."], "legal-space": ["..."] }
    }
  ]
}
```

**"Relevant metadata" = whatever the Assessment Layer needs to select and scope regulations.**
The precise field set is fixed in the generator (and will track the Assessment Layer spec),
not frozen here.

---

## Context and problem

**Technical Story:** With potentially thousands of catalogs (one per regulatory document), an
assessment needs a single place to answer "which regulations exist and where do they belong"
without opening every catalog. This ADR deliberately fixes a **minimal first step** and defers
elaboration to future work.

### Problem statement

Once regulations are maintained code-first, a corpus grows to many catalogs (an organization may
reach the order of ten thousand). An assessment (Assessment Layer, L4) must know **which
regulations exist and how they are placed** (authority stream/level, theme, applicability,
lifecycle) — but it does not need the control bodies to answer that. Opening every catalog to
reconstruct this overview does not scale.

**The question:** What is the minimal, sufficient index that lets the Assessment Layer operate
over the whole corpus — without becoming a second, hand-maintained source of truth?

#### Scope boundary

This ADR fixes the **minimum viable index** needed for assessment. It does **not** attempt to
design the eventual richer registry (dependency/conflict graph, change-impact queries, formats).
That elaboration is explicitly **future work** (see "Future Work").

---

## Purpose

We make this decision in order to

- let an assessment select and scope regulations without loading every catalog,
- keep the catalogs the single source of truth,
- start minimal and extend when the need is concrete.

## Constraints and decision criteria

### Decision drivers

1. **Granularity is fixed:** **one catalog = one regulatory document.** This is the unit the
   index lists.
2. **Enable assessment now** — the index must carry exactly the metadata an assessment needs.
3. **No controls in the index** — control bodies stay in the catalogs; the index is heads only.
4. **Generated, never hand-maintained** — the catalogs are the single source of truth; the index
   is a derived projection (SSOT principle, ADR-008 mindset).
5. **Minimal** — do not over-engineer; defer richness to future work (Occam).

---

### Decision criteria

Weighted from the decision drivers above:

| ID | Criterion | Weight | From driver | Definition |
|---|---|---|---|---|
| K1 | Enables assessment | 3 | 2 | an assessment finds the regulations that exist and apply |
| K2 | Single source of truth | 3 | 4 | nothing in the index is maintained apart from the catalogs |
| K3 | Little to keep consistent | 2 | 3, 5 | the index holds no copies of control bodies |
| K4 | Scales to thousands of catalogs | 2 | — | selection does not need to open every catalog |

## Alternatives

| Alternative | Advantages | Disadvantages | Assessment |
|---|---|---|---|
| **A. Generated index of metadata heads** | one place for selection; derived; small | the field set has to follow the assessment | **chosen** |
| B. No index; an assessment opens every catalog (datum) | nothing to build | slow and heavy at corpus scale | the reference of the Pugh matrix |
| C. A hand-maintained registry | no generator | a second source that drifts | rejected (driver 4) |
| D. A generated index with the controls | everything in one file | large; copies the control bodies | rejected (driver 3) |

The original record states the chosen alternative and its drivers; B to D are a reconstruction from
those drivers.

### Pugh matrix

Datum: **B**, no index. `+` better, `S` same, `-` worse than the datum; the weighted sum is the sum of the weights of the `+` minus the sum of the weights of the `-`.

| Criterion | Weight | B (datum) | A | C | D |
|---|---|---|---|---|---|
| K1 Enables assessment | 3 | S | + | + | + |
| K2 Single source of truth | 3 | S | S | - | S |
| K3 Little to keep consistent | 2 | S | S | - | - |
| K4 Scales to thousands of catalogs | 2 | S | + | + | + |
| **Weighted sum** | | **0** | **+5** | **0** | **+3** |

Reading and limits:

- **Reconstruction.** The original record names only the chosen alternative. The alternatives B to D,
  the weights and the scores were assembled on 2026-12-18 from the decision drivers to make the
  reasoning visible; they were not the basis of the decision. The decider reviews them.
- **Sensitivity.** With K3 weighted 1, D reaches +4 and A stays at +5. A stays first.

## Consequences

### Consequences as recorded

#### Positive
- The Assessment Layer can operate over the whole corpus from one artifact.
- No drift: the index is derived; catalogs stay the single source of truth.
- Cheap and simple; nothing over-designed.
- Fits code-first: the index can be regenerated on change in CI.

#### Negative / Risks
- An index out of sync with the catalogs is misleading → generation must be automated and the
  index treated as a build artifact, not a source.
- The minimal field set may prove insufficient as the Assessment Layer matures (accepted;
  revisited in future work).

---

### Future work (deferred)

Explicitly out of scope here, to be addressed when the need is concrete:

- Richer registry: the typed many-to-many dependency/conflict graph from ADR-010
  (`derived-from`, `conflicts-with`, …) across catalogs.
- Change-Impact (L3) queries over the corpus.
- Index format and generation strategy (full vs. incremental at large corpus sizes), consistency
  contract (behavior on dangling links or cycles), OSCAL-native vs. custom representation.

These are elaborations of this minimal index, not replacements for it.

---

**Status on 2026-12-18.** No generator exists in this branch; an implementation is on the branch
`feat/catalog-index-profile` (#58), not merged. The illustrative shape in the decision above uses `"status": "in-force"`;
since [ADR-025](./ADR-025-one-lifecycle-pattern-and-core-props.md) a catalog states its lifecycle with the
optional `lifecycle-status` and the four NIST values, and a missing status means current. The shape is
non-normative and kept as recorded.

### Actions (as recorded)

1. Implement a generator (`tools/`) that projects each catalog's `metadata` head into
   `index.json`; no controls; regenerated on change.
2. Pin the "relevant metadata" field set together with the Assessment Layer specification.

---

**Review trigger.** The assessment specification fixes the fields an assessment needs, or the corpus grows to a size where full regeneration is too slow.

## References

### Sources

- Related: [ADR-008](./ADR-008-reproducible-schema-acquisition.md) (SSOT / generated-not-copied
  mindset), [ADR-009](./ADR-009-adaptive-metadata-model.md) (metadata head: authority placement,
  theme, applicability — the projected fields), [ADR-010](./ADR-010-configurable-authority-meta-model.md)
  (typed relations — the basis for the deferred richer registry)
- [NIST OSCAL Assessment Layer](https://pages.nist.gov/OSCAL/learn/concepts/layer/assessment/)

---
