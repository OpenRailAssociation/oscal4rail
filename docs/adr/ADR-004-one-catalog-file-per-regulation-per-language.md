# ADR-004: One catalog file per regulation per language

**Status:** Accepted

**Relations:** amended-by [ADR-017](./ADR-017-multilingual-reference-language.md)

**Date:** 2026-06-24, at Hack4Rail 2026, before the OpenRail incubation proposal (first recorded as an embedded summary in the arc42 of the hackathon repository [`OpenRail-Playground/A38`](https://github.com/OpenRail-Playground/A38), commit `f3f82d7`; in this repository in `docs/arc42.md` §9, commit c67db98, 2026-10-12)

**Deciders:** Jens Grote, Simon Freihart

> **Provenance note (2026-12-02, [#84](https://github.com/OpenRailAssociation/oscal4rail/issues/84)).**
> Moved from the embedded summary in `docs/arc42.md` §9 into its own file. The text below is
> the summary as it stood there, unchanged.
>
> **Amended by [ADR-017](./ADR-017-multilingual-reference-language.md) (consolidation note,
> 2026-12-02).** ADR-017 records the multilingual model of `catalog-format.md` §8, which
> keeps the decision of this ADR: one catalog per language, the files referencing each other.
> Carrying more than one language is optional. The cross-language link this ADR calls "future"
> is specified there (§8.5, §8.6) and checked by the validator (§8.7).

**Context:** BS-KI exists in DE/FR/IT. TSI in EN + translations.

**Decision:** Separate YAML files per language. Cross-language linking via OSCAL Control Mapping (future).

**Consequences:** (+) Simple, independent validation per language. (-) No automatic cross-language consistency check yet.
