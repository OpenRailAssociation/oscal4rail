# ADR-001: Use NIST OSCAL as base standard

**Status:** Accepted

**Date:** 2026-06-24, at Hack4Rail 2026, before the OpenRail incubation proposal (first recorded as an embedded summary in the arc42 of the hackathon repository [`OpenRail-Playground/A38`](https://github.com/OpenRail-Playground/A38), commit `f3f82d7`; in this repository in `docs/arc42.md` §9, commit c67db98, 2026-10-12)

**Deciders:** Jens Grote, Simon Freihart

> **Provenance note (2026-12-02, [#84](https://github.com/OpenRailAssociation/oscal4rail/issues/84)).**
> Moved from the embedded summary in `docs/arc42.md` §9 into its own file. The text below is
> the summary as it stood there, unchanged.

**Context:** We need a machine-readable format for railway regulations that is interoperable, validatable, and extensible.

**Decision:** Use NIST OSCAL Catalog model as the base format.

**Consequences:** (+) Public domain, existing tooling, formal JSON Schema. (-) Originally designed for IT security controls, requires railway-specific extensions via `props`.
