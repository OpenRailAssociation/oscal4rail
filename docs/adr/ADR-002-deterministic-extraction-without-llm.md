# ADR-002: Deterministic extraction without LLM

**Status:** Accepted

**Status note:** Amended 2026-12-03: the catalog written as code is the leading source; extraction from documents produces a draft only; the framework tools stay free of LLMs (see the amendment below).

**Date:** 2026-06-24, at Hack4Rail 2026, before the OpenRail incubation proposal (first recorded as an embedded summary in the arc42 of the hackathon repository [`OpenRail-Playground/A38`](https://github.com/OpenRail-Playground/A38), commit `f3f82d7`; in this repository in `docs/arc42.md` §9, commit c67db98, 2026-10-12)

**Deciders:** Jens Grote, Simon Freihart

> **Provenance note (2026-12-02, [#84](https://github.com/OpenRailAssociation/oscal4rail/issues/84)).**
> Moved from the embedded summary in `docs/arc42.md` §9 into its own file. The text below is
> the summary as it stood there, unchanged.

**Context:** Extraction of rules must be reproducible and auditable.

**Decision:** Use deterministic tools only: markitdown (PDF → text), openpyxl (Excel), regex (chapter detection). No LLM in the core pipeline.

**Consequences:** (+) Reproducible, auditable, no API costs. (-) Chapter structure detection requires manual mapping for edge cases.

## Amendment 2026-12-03: code first, extraction only as a draft

**Deciders:** Jens Grote, Simon Freihart (confirmed by Simon Freihart's approval of the pull request that introduces this amendment)

**Context.** The decision above assumed that catalogs are derived from source documents
by an extraction pipeline, and `docs/arc42.md` (TC-5) stated that the source files remain
canonical. The framework has since moved to code-first authoring: the requirement is
written and maintained in the catalog, and documents are generated from it
([motivation](../motivation.md),
[How-to: author and publish a catalog](../how-to/author-a-catalog.md)). The repository
contains no extraction tool; the framework tools are the validator, the document
generator, the change tool and the evaluator, all deterministic and without an LLM.

**Decision (amended).**

1. The catalog in version control is the leading source of a requirement. Documents for
   readers are generated from it. After the first publication, a source document is no
   longer canonical.
2. Extraction from existing documents (PDF, Word, Excel), by hand, by a script or with an
   assistant, produces a **draft**. A draft is published only after the governance owner
   has checked it against the source and approved it
   ([How-to: start from existing documents](../how-to/migrate-existing-governance.md)).
3. The framework tools are deterministic and use no LLM: the same input gives the same
   result. This keeps the original "No LLM in the core pipeline" in force for everything
   the framework ships.
4. An assistant, including an LLM, may help an editor outside the framework tools, for
   example to copy text into a draft or build the YAML structure. It copies requirement
   text verbatim and never rephrases it; its output is a proposal until the owner
   approves it ([How-to: author a catalog, step 3](../how-to/author-a-catalog.md#step-3-use-an-assistant-within-limits)).

**Consequences.**

- `docs/arc42.md` §2.1: TC-2, TC-4 and TC-5 follow points 1 to 3.
- The how-to guides and the tutorial describe code-first authoring; extraction appears only
  as a starting point for a draft.
- (+) The owner's approval, not the extraction, makes a requirement valid; this is the
  basis for Meaningful Human Control over the content.
- (−) Reproducibility of a draft is no longer guaranteed when an assistant produced it; the
  owner's check against the source and the verbatim check replace that guarantee.
