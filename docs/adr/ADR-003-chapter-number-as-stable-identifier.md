# ADR-003: Chapter number as stable identifier

**Status:** Accepted

**Date:** not recorded (first recorded as an embedded summary in `docs/arc42.md` §9, commit c67db98, 2026-10-12)

**Deciders:** not recorded

> **Provenance note (2026-12-02, [#84](https://github.com/OpenRailAssociation/oscal4rail/issues/84)).**
> Moved from the embedded summary in `docs/arc42.md` §9 into its own file. The text below is
> the summary as it stood there, unchanged.

**Context:** Rule IDs must remain stable across document versions to enable semantic diff.

**Decision:** Derive control IDs from chapter numbers, not page numbers or document-internal IDs.

**Consequences:** (+) Stable across reformatting and minor updates. (-) Breaks if regulation authors renumber chapters (rare, but possible).
