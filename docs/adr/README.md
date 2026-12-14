# Architecture Decision Records

One file per decision, `ADR-NNN-<slug>.md`, in the MADR style used by the existing ADRs.
The file is the authoritative text; `docs/arc42.md` §9 lists every ADR with its status.
`tools/check_arc42_adr_sync.py` checks the conventions below.

## Status

The `**Status:**` line carries exactly one word:

| Status | Meaning |
|---|---|
| `Proposed` | under discussion; specs and tools that rely on it mark the dependency as provisional |
| `Accepted` | in force |
| `Superseded` | replaced by a later ADR (named in `**Relations:**`) |
| `Deprecated` | no longer recommended, not replaced |

Explanations of a status (what was amended when, what is still open) go into a separate
`**Status note:**` line or into a dated amendment note, never into the status line.

## Relations

When an ADR changes or builds on another one, both ADRs state it in a `**Relations:**`
line, as a `;`-separated list of `<relation> [ADR-NNN](./ADR-NNN-<slug>.md)`:

| Relation | Inverse | Meaning |
|---|---|---|
| `amends` | `amended-by` | changes part of the other decision; the rest stays in force |
| `supersedes` | `superseded-by` | replaces the other decision as a whole |
| `refines` | `refined-by` | specifies a part the other decision left open, without changing it |

A relation without its inverse in the other ADR is an error of the sync check.

## Structure

New ADRs follow the [template](./TEMPLATE.md): Michael Nygard's decision record (context,
decision, consequences) in the order of the DB enterprise-architecture decision records.

1. **Header table** with the ADR number, the status, the **summary of the decision**, the
   relations, what is affected, the deciders, the date and the last review.
2. **Decision and rationale**: the decision first, as numbered statements with their reasons.
3. **Context and problem**, **purpose**, **constraints and decision criteria** (weighted).
4. **Alternatives** as a table (advantages, disadvantages, assessment) and a **Pugh matrix**
   against a datum, with the sensitivity of the ranking.
5. **Consequences**, ending with the review trigger, and **links**.

The sync check reads `Status` and `Relations` from the header table as well as from the
earlier form (`**Status:** Accepted` lines). ADR-001 to ADR-022 still use the earlier form;
bringing them to the structure above is part of the documentation review
([#88](https://github.com/OpenRailAssociation/oscal4rail/issues/88)).
