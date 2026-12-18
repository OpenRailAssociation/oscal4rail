# ADR-003: Chapter number as stable identifier

| Field | Entry |
|---|---|
| **ADR number** | 003 |
| **Status** | Accepted |
| **Summary of the decision** | The ID of a group or control is derived from the chapter number of the regulation, never from a page number or a document-internal ID. The chapter number is also carried as the prop `source-chapter`, and the validator checks that both agree. A renumbering of chapters by the regulation's author changes the IDs; the decision accepts that rare case. |
| **Affected** | Layer 1 (catalog IDs), `docs/reference/catalog-format.md` §2, `tools/validate.py`; every layer that refers to a control ID |
| **Deciders** | Jens Grote, Simon Freihart |
| **Date** | 2026-06-24, at Hack4Rail 2026 |
| **Last review and reviewer** | n/a (restructured 2026-12-18, #131; the alternatives, criteria and the Pugh matrix are a reconstruction for the deciders to review) |
| **Issue** | [#84](https://github.com/OpenRailAssociation/oscal4rail/issues/84), [#131](https://github.com/OpenRailAssociation/oscal4rail/issues/131) |

## Decision and rationale

**D1. A control ID is derived from the chapter number.** The format is
`<regulation>-<chapter>[.<section>][-<context>]` ([catalog-format.md §2](../reference/catalog-format.md)).
Reason: the chapter number stays the same across reformatting and minor updates, so the ID can be
compared across versions (C1).

**D2. Page numbers and document-internal IDs never appear in an ID.** Reason: page numbers change
between layouts and reprints (C2); a document-internal ID does not exist in every regulation.

**D3. The chapter number is encoded twice and checked.** The prop `source-chapter` carries the
chapter number, and the validator checks that it equals the chapter part of the ID. Reason: a tool
can then tell that an ID was derived from the chapter and not reassigned by hand.

**Not decided here:** how a control is retired; a retired control keeps its ID and gets a NIST
`status` ([ADR-022](./ADR-022-lifecycle-nist-status.md)).

## Context and problem

- **C1.** Rule IDs must remain stable across document versions to enable a semantic diff (original
  record); the change layer identifies a control across versions by its ID
  ([ADR-019](./ADR-019-change-layer-vcs-native.md)).
- **C2.** Page numbers change between layouts and reprints (catalog-format.md §2).
- **C3.** A regulation's author may renumber chapters; the original record calls this "rare, but
  possible".
- **C4.** The owner recognises a requirement by its chapter; the chapter number is part of how a
  regulation is cited.

## Purpose

We make this decision in order to

- keep the identity of a requirement across versions,
- let the owner and the reader recognise the ID,
- let a tool check that an ID was derived and not invented.

## Constraints and decision criteria

### Constraints

- The ID is a NIST OSCAL token ([ADR-001](./ADR-001-nist-oscal-base-standard.md)).
- An ID, once published, is never reused for another requirement (ADR-022).

### Decision criteria

| ID | Criterion | Weight | Definition |
|---|---|---|---|
| K1 | Stable across reformatting | 3 | layout, reprint or a minor update does not change the ID |
| K2 | Recognisable to the owner | 3 | the owner can tell which requirement an ID names |
| K3 | Available for every regulation | 3 | can be derived from any structured regulation |
| K4 | Survives a renumbering | 1 | the ID stays when the author renumbers chapters |
| K5 | Needs no registry | 2 | no list of assigned IDs has to be kept |

## Alternatives

| Alternative | Advantages | Disadvantages | Assessment |
|---|---|---|---|
| **A. Chapter number** | stable across reformatting; recognisable; derivable from the source | changes when chapters are renumbered | **chosen** |
| B. Document-internal ID of the regulation | survives a renumbering where the author keeps it | not every regulation has one | not available everywhere |
| C. Generated identifier (UUID or sequence) | always available; survives a renumbering | not recognisable; a sequence needs a registry | the owner cannot read it |
| D. Page number (datum) | in every printed document | changes with every layout | the reference of the Pugh matrix |

### Pugh matrix

Datum: **D**, the page number, the simplest solution that would work. `+` better, `S` same, `-` worse
than the datum; the weighted sum is the sum of the weights of the `+` minus the sum of the weights of
the `-`.

| Criterion | Weight | D (datum) | A | B | C |
|---|---|---|---|---|---|
| K1 Stable across reformatting | 3 | S | + | + | + |
| K2 Recognisable to the owner | 3 | S | + | + | - |
| K3 Available for every regulation | 3 | S | S | - | + |
| K4 Survives a renumbering | 1 | S | S | + | + |
| K5 Needs no registry | 2 | S | S | S | S |
| **Weighted sum** | | **0** | **+6** | **+4** | **+4** |

Reading and limits:

- **Reconstruction.** The original record, written during the 24-hour hackathon, names page numbers
  and document-internal IDs as what the ID is not derived from, without comparing them. The criteria,
  alternative C and the scores were assembled on 2026-12-18 to make the reasoning visible; they were
  not the basis of the decision. The deciders review them.
- **Sensitivity.** If renumbering were frequent and K4 weighted 3, A, B and C would tie at +6; the
  decision rests on the record that it is rare (C3). For C, a UUID needs no registry; a sequence
  would score `-` on K5.

## Consequences

**Specifications.** `catalog-format.md` §2 states the ID scheme; contract register entries CAT-02
(no page number in an ID) and CAT-03 (the chapter in the ID equals `source-chapter`).

**Tools and tests.** `tools/validate.py` checks both entries.

**Easier.** The change layer compares controls by ID across versions; a reader can cite a
requirement by its ID.

**Harder or riskier.** A renumbering by the author changes IDs. The old control is not deleted: the
owner retires it with the status `superseded` and names its successor, and adds the new control
(ADR-022); the change report shows both. `tools/change.py` stops when a control ID of the old state
is missing.

**Review trigger.** A regulation without chapter numbers is to be modelled, or renumbering becomes
common.

## Links

- [catalog-format.md §2](../reference/catalog-format.md), [ADR-019](./ADR-019-change-layer-vcs-native.md),
  [ADR-022](./ADR-022-lifecycle-nist-status.md)

## Original record

First recorded as an embedded summary in the arc42 of the hackathon repository
[`OpenRail-Playground/A38`](https://github.com/OpenRail-Playground/A38) (commit `f3f82d7`), moved
into `docs/arc42.md` §9 of this repository (commit c67db98, 2026-10-12) and into this file on
2026-12-02 ([#84](https://github.com/OpenRailAssociation/oscal4rail/issues/84)). The summary as it
stood there, unchanged:

> **Context:** Rule IDs must remain stable across document versions to enable semantic diff.
>
> **Decision:** Derive control IDs from chapter numbers, not page numbers or document-internal IDs.
>
> **Consequences:** (+) Stable across reformatting and minor updates. (-) Breaks if regulation authors renumber chapters (rare, but possible).
