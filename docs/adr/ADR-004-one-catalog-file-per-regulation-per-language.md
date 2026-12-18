# ADR-004: One catalog file per regulation per language

| Field | Entry |
|---|---|
| **ADR number** | 004 |
| **Status** | Accepted |
| **Summary of the decision** | A catalog carries one language. A regulation that exists in several languages is carried as one catalog file per language, with the same chapter-based control IDs in every file. The files reference each other; how, and which language governs when versions diverge, is decided in ADR-017. Carrying more than one language is the owner's choice. |
| **Relations** | amended-by [ADR-017](./ADR-017-multilingual-reference-language.md) |
| **Affected** | Layer 1 (catalog files and metadata), `docs/reference/catalog-format.md` §8, `tools/validate.py` |
| **Deciders** | Jens Grote, Simon Freihart |
| **Date** | 2026-06-24, at Hack4Rail 2026 |
| **Last review and reviewer** | n/a (restructured 2026-12-18, #131; the alternatives, criteria and the Pugh matrix are a reconstruction for the deciders to review) |
| **Issue** | [#84](https://github.com/OpenRailAssociation/oscal4rail/issues/84), [#131](https://github.com/OpenRailAssociation/oscal4rail/issues/131) |

## Decision and rationale

**D1. A catalog carries one language.** It declares the language in its metadata (prop `language`).
A catalog does not carry several language versions of a statement as parallel parts of one control.
Reason: each file can be validated on its own, and the owner of a language version reads only that
version (C2).

**D2. One catalog file per language, with the same control IDs.** The same chapter-based ID
([ADR-003](./ADR-003-chapter-number-as-stable-identifier.md)) denotes the same requirement in every
language file. Reason: the ID is then the equivalence between the language versions, and no mapping
is needed in the normal case.

**D3. The language files reference each other.** The original record called the cross-language
linking "future"; [ADR-017](./ADR-017-multilingual-reference-language.md) and
`catalog-format.md` §8.5 to §8.7 specify it (links with `rel: alternate`, a Control Mapping only when
chapter numbering diverges, and the checks).

**Not decided here:** which language version governs when versions diverge (ADR-017); whether a
regulation is carried in more than one language at all (the owner's choice).

## Context and problem

- **C1.** BS-KI exists in German, French and Italian; a TSI in English with translations (original
  record).
- **C2.** Separate files can be validated independently per language (original record).
- **C3.** Without links, nothing checks that the language versions agree (original record:
  "No automatic cross-language consistency check yet"). The `alternate` links are now checked
  (contract register entry CAT-19); that every control ID exists in every sibling file is not checked
  yet (catalog-format.md §8.7).

## Purpose

We make this decision in order to

- keep each language version a complete, valid catalog on its own,
- let the same ID name the same requirement in every language,
- never translate: each language version is the verbatim text of that version.

## Constraints and decision criteria

### Constraints

- Requirement text is verbatim; the framework never translates.
- Each file is a valid NIST catalog ([ADR-001](./ADR-001-nist-oscal-base-standard.md)).

### Decision criteria

| ID | Criterion | Weight | Definition |
|---|---|---|---|
| K1 | Valid and checkable per language | 3 | a language version can be validated and reviewed on its own |
| K2 | Same requirement, same ID | 3 | the equivalence between language versions needs no extra artifact in the normal case |
| K3 | One owner per file | 2 | the owner of a language version changes only their file |
| K4 | Cross-language consistency checkable | 2 | a tool can find a requirement missing in one language |
| K5 | Simple to author | 1 | an editor works with one language at a time |

## Alternatives

| Alternative | Advantages | Disadvantages | Assessment |
|---|---|---|---|
| **A. One file per language, same IDs** | simple; valid per language; the ID is the equivalence | consistency across files needs links and a check | **chosen** |
| B. One file with language-tagged statement parts | all languages in one place; consistency within one file | larger files; a change in one language touches the shared file; several owners per file | not adopted (ADR-017) |
| C. One file per language, own IDs, linked by a mapping (datum) | each file fully independent | a mapping is needed for every control | the reference of the Pugh matrix |

### Pugh matrix

Datum: **C**, one file per language with its own IDs and a mapping. `+` better, `S` same, `-` worse
than the datum; the weighted sum is the sum of the weights of the `+` minus the sum of the weights of
the `-`.

| Criterion | Weight | C (datum) | A | B |
|---|---|---|---|---|
| K1 Valid and checkable per language | 3 | S | S | - |
| K2 Same requirement, same ID | 3 | S | + | + |
| K3 One owner per file | 2 | S | S | - |
| K4 Cross-language consistency checkable | 2 | S | + | + |
| K5 Simple to author | 1 | S | + | - |
| **Weighted sum** | | **0** | **+6** | **-1** |

Reading and limits:

- **Reconstruction.** The original record, written during the 24-hour hackathon, names no
  alternatives. B is the pattern that ADR-017 did not adopt; C is the edge case of `catalog-format.md`
  §8.6 used as datum. The criteria and the scores were assembled on 2026-12-18 to make the reasoning
  visible; they were not the basis of the decision. The deciders review them.
- **Sensitivity.** With K3 weighted 1, B reaches 0 and A stays at +6. A stays first.

## Consequences

**Specifications.** `catalog-format.md` §8.4: one catalog per language; §8.5: `alternate` links;
§8.6: a Control Mapping when chapter numbering diverges.

**Tools and tests.** `tools/validate.py --strict` checks the `alternate` links (CAT-19). Not checked
yet: that a control ID exists in every sibling file (§8.7).

**Easier.** Each language version is reviewed and validated on its own.

**Harder or riskier.** A requirement missing in one language file is not found by a tool yet.

**Review trigger.** A regulation whose language versions number their chapters differently in many
places, or a request to keep all languages in one file.

## Links

- [catalog-format.md §8](../reference/catalog-format.md), [ADR-017](./ADR-017-multilingual-reference-language.md),
  [`examples/multilingual/`](../../examples/multilingual/README.md)

## Original record

First recorded as an embedded summary in the arc42 of the hackathon repository
[`OpenRail-Playground/A38`](https://github.com/OpenRail-Playground/A38) (commit `f3f82d7`), moved
into `docs/arc42.md` §9 of this repository (commit c67db98, 2026-10-12) and into this file on
2026-12-02 ([#84](https://github.com/OpenRailAssociation/oscal4rail/issues/84)). The summary as it
stood there, unchanged:

> **Context:** BS-KI exists in DE/FR/IT. TSI in EN + translations.
>
> **Decision:** Separate YAML files per language. Cross-language linking via OSCAL Control Mapping (future).
>
> **Consequences:** (+) Simple, independent validation per language. (-) No automatic cross-language consistency check yet.

The consolidation note of 2026-12-02, unchanged:

> **Amended by [ADR-017](./ADR-017-multilingual-reference-language.md) (consolidation note,
> 2026-12-02).** ADR-017 records the multilingual model of `catalog-format.md` §8, which
> keeps the decision of this ADR: one catalog per language, the files referencing each other.
> Carrying more than one language is optional. The cross-language link this ADR calls "future"
> is specified there (§8.5, §8.6) and checked by the validator (§8.7).
