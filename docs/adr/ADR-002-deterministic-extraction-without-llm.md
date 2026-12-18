# ADR-002: Deterministic extraction without LLM

| Field | Entry |
|---|---|
| **ADR number** | 002 |
| **Status** | Accepted |
| **Summary of the decision** | The catalog in version control is the leading source of a requirement; documents for readers are generated from it. Extraction from existing documents, by hand, by a script or with an assistant, produces a draft that the governance owner checks and approves before it is published. The framework tools are deterministic and use no LLM. An assistant may help an editor outside the framework tools; it copies requirement text verbatim and its output is a proposal until the owner approves it. |
| **Affected** | Authoring and migration of catalogs; every framework tool (`tools/validate.py`, `tools/generate_doc.py`, `tools/change.py`, `tools/evaluate.py`); `docs/arc42.md` §2.1 (TC-2, TC-4, TC-5) |
| **Deciders** | Jens Grote, Simon Freihart |
| **Date** | 2026-06-24, at Hack4Rail 2026; amended 2026-12-03 |
| **Last review and reviewer** | n/a (restructured 2026-12-18, #131; the criteria and the Pugh matrix are a reconstruction for the deciders to review) |
| **Issue** | [#84](https://github.com/OpenRailAssociation/oscal4rail/issues/84), [#131](https://github.com/OpenRailAssociation/oscal4rail/issues/131) |

## Decision and rationale

The decision of 2026-06-24 covered an extraction pipeline. The amendment of 2026-12-03 moved the
framework to code-first authoring and kept the rule that the framework is free of LLMs. D1 to D4
state the decision as it stands; both records are kept unchanged at the end.

**D1. The framework tools are deterministic and use no LLM.** The same input gives the same
result. Reason: extraction and every check must be reproducible and auditable (C1). This keeps the
original "No LLM in the core pipeline" in force for everything the framework ships.

**D2. The catalog in version control is the leading source of a requirement.** Documents for
readers are generated from it. After the first publication, a source document is no longer
canonical. Reason: the framework moved to code-first authoring (C3); a second canonical source
would drift.

**D3. Extraction from existing documents produces a draft.** By hand, by a script or with an
assistant: the result is published only after the governance owner has checked it against the
source and approved it. Reason: the owner's approval, not the extraction, makes a requirement
valid (Meaningful Human Control); a draft made with an assistant is not reproducible (C4).

**D4. An assistant may help an editor outside the framework tools.** It may copy text into a draft
or build the YAML structure. It copies requirement text verbatim and never rephrases it; its output
is a proposal until the owner approves it. Reason: an assistant saves effort, but it must not
change the owner's text (TC-2).

**Not decided here:** how the owner approves a version
([ADR-026](./ADR-026-owner-approval-in-the-artifact.md)); which assistant an organisation uses.

## Context and problem

- **C1.** Extraction of rules must be reproducible and auditable (original record).
- **C2.** The fact sheet of the hackathon names as out of the question: "pure LLM extraction without
  validation (non-deterministic, not auditable)"
  ([`whomakestherules/FACTSHEET.md`](https://github.com/OpenRail-Playground/A38/blob/f3f82d7/whomakestherules/FACTSHEET.md), commit `f3f82d7`).
  It names "Manual PDF reading" as an existing alternative.
- **C3.** The framework has moved to code-first authoring: the requirement is written and maintained
  in the catalog, and documents are generated from it. The repository contains no extraction tool;
  the framework tools are the validator, the document generator, the change tool and the evaluator
  (amendment record).
- **C4.** Chapter structure detection requires manual mapping for edge cases (original record);
  extraction cannot be fully automatic.

## Purpose

We make this decision in order to

- give every requirement one leading source that the owner maintains,
- keep every framework tool reproducible,
- let assistants help without letting them change the owner's text,
- make the owner's approval, not a tool, the act that makes a requirement valid.

## Constraints and decision criteria

### Constraints

- Requirement text taken over from a source is verbatim; it is never paraphrased (TC-2).
- The framework tools run without an external service.

### Decision criteria

| ID | Criterion | Weight | Definition |
|---|---|---|---|
| K1 | Reproducible | 3 | the same input gives the same catalog or report |
| K2 | Auditable and verbatim | 3 | it can be shown where each requirement text comes from, and that it is unchanged |
| K3 | The owner keeps control | 3 | the owner, not a tool, decides what is published |
| K4 | Effort | 1 | work for an editor to produce or maintain a catalog |
| K5 | No external service | 2 | no API, account or running cost |

## Alternatives

| Alternative | Advantages | Disadvantages | Assessment |
|---|---|---|---|
| A. Deterministic extraction pipeline, source documents stay canonical (decision of 2026-06-24) | reproducible; no LLM | two sources: document and catalog; edge cases need manual mapping | superseded by the amendment |
| B. LLM extraction in the framework | little manual work | not deterministic, not auditable; text may be rephrased; API costs | excluded at the hackathon (C2) |
| C. Manual transcription (datum) | no tool needed | slow, error-prone, not reproducible | the reference of the Pugh matrix |
| **D. Code first; extraction as a draft; framework tools without LLM (amendment of 2026-12-03)** | one leading source; tools reproducible; assistants allowed as proposals | a draft made with an assistant is not reproducible; the owner's check replaces that guarantee | **chosen** |

### Pugh matrix

Datum: **C**, manual transcription. `+` better, `S` same, `-` worse than the datum; the weighted sum
is the sum of the weights of the `+` minus the sum of the weights of the `-`.

| Criterion | Weight | C (datum) | A | B | D |
|---|---|---|---|---|---|
| K1 Reproducible | 3 | S | + | - | + |
| K2 Auditable and verbatim | 3 | S | + | - | + |
| K3 The owner keeps control | 3 | S | S | - | + |
| K4 Effort | 1 | S | + | + | + |
| K5 No external service | 2 | S | S | - | S |
| **Weighted sum** | | **0** | **+7** | **-10** | **+10** |

Reading and limits:

- **Reconstruction.** The original record, written during the 24-hour hackathon, names its reasons
  but no comparison; the fact sheet names B and C (C2). The criteria and the scores were assembled
  on 2026-12-18 to make the reasoning visible; they were not the basis of either decision. The
  deciders review them.
- **Sensitivity.** Without K3, D and A tie at +7; then D2 decides: one leading source instead of
  two. B stays last under every weighting tested.
- K1 for D holds for the framework tools; a draft made with an assistant is not reproducible, and
  the owner's check against the source replaces that guarantee (D3).

## Consequences

**Specifications.** `catalog-format.md` §3: requirement text is taken over verbatim.

**Tools and tests.** No framework tool calls an LLM. `tools/generate_doc.py --verify` checks that
the generated document holds every element of the catalog.

**arc42 and other documents.** `docs/arc42.md` §2.1: TC-2, TC-4 and TC-5 follow D1 to D3. The how-to
guides and the tutorial describe code-first authoring; extraction appears only as a starting point
for a draft ([How-to: start from existing documents](../how-to/migrate-existing-governance.md)).

**Easier.** The owner's approval makes a requirement valid; this is the basis for Meaningful Human
Control over the content.

**Harder or riskier.** A draft made with an assistant is not reproducible; the owner's check against
the source and the verbatim check replace that guarantee.

**Review trigger.** A regulator publishes machine-readable requirements that the framework can take
over directly, or an assistant becomes part of a framework tool.

## Links

- [motivation](../motivation.md), [How-to: author and publish a catalog](../how-to/author-a-catalog.md),
  [How-to: start from existing documents](../how-to/migrate-existing-governance.md)
- [ADR-026](./ADR-026-owner-approval-in-the-artifact.md)

## Original record

First recorded as an embedded summary in the arc42 of the hackathon repository
[`OpenRail-Playground/A38`](https://github.com/OpenRail-Playground/A38) (commit `f3f82d7`), moved
into `docs/arc42.md` §9 of this repository (commit c67db98, 2026-10-12) and into this file on
2026-12-02 ([#84](https://github.com/OpenRailAssociation/oscal4rail/issues/84)). The summary as it
stood there, and the amendment of 2026-12-03, unchanged:

> **Context:** Extraction of rules must be reproducible and auditable.
>
> **Decision:** Use deterministic tools only: markitdown (PDF → text), openpyxl (Excel), regex (chapter detection). No LLM in the core pipeline.
>
> **Consequences:** (+) Reproducible, auditable, no API costs. (-) Chapter structure detection requires manual mapping for edge cases.

### Amendment 2026-12-03: code first, extraction only as a draft

**Deciders:** Jens Grote, Simon Freihart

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
