# ADR-004: One catalog file per regulation per language

**Status:** Accepted

**Relations:** amended-by [ADR-017](./ADR-017-multilingual-reference-language.md)

**Date:** not recorded (first recorded as an embedded summary in `docs/arc42.md` §9, commit c67db98, 2026-10-12)

**Deciders:** not recorded

> **Provenance note (2026-12-02, [#84](https://github.com/OpenRailAssociation/oscal4rail/issues/84)).**
> Moved from the embedded summary in `docs/arc42.md` §9 into its own file. The text below is
> the summary as it stood there, unchanged.
>
> **Amended by [ADR-017](./ADR-017-multilingual-reference-language.md) (consolidation note,
> 2026-12-02).** ADR-017 records the multilingual model of `catalog-format.md` §8, which
> keeps the separate file per language of this ADR as *Pattern A* and allows, equally
> conformant, *Pattern B*: one file with language-tagged statement parts (§8.4). The
> cross-language link this ADR calls "future" is specified there (§8.5, §8.6).

**Context:** BS-KI exists in DE/FR/IT. TSI in EN + translations.

**Decision:** Separate YAML files per language. Cross-language linking via OSCAL Control Mapping (future).

**Consequences:** (+) Simple, independent validation per language. (-) No automatic cross-language consistency check yet.
