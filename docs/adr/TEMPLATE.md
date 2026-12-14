<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# ADR Template

Copy this file to `docs/adr/ADR-NNN-<short-slug>.md` (next free number), replace every
`<...>` and delete the guidance in italics. The structure follows Michael Nygard's decision
record (context, decision, consequences) in the order of the DB enterprise-architecture
decision records: **the decision first**, summarised in the header table, then the reasons.
Status values and relations follow the [ADR conventions](./README.md);
`tools/check_arc42_adr_sync.py` checks the `Status` and `Relations` rows. Add a row for the
new ADR to the table in `docs/arc42.md` §9.

```markdown
<!--
SPDX-FileCopyrightText: <year> <copyright holder>
SPDX-License-Identifier: Apache-2.0
-->

# ADR-NNN: <Decision in one line>

| Field | Entry |
|---|---|
| **ADR number** | NNN |
| **Status** | Proposed |
| **Status note** | <optional: what is still open, what was amended when> |
| **Summary of the decision** | <two to four sentences: what is decided, for what, and what it does not decide. Someone who reads only this row knows the decision.> |
| **Relations** | <optional, ;-separated: amends \| supersedes \| refines [ADR-MMM](./ADR-MMM-<slug>.md)> |
| **Affected** | <layers, tools, specifications or processes> |
| **Deciders** | <full names of the deciding people, as in MAINTAINERS.md; not a role> |
| **Date** | <YYYY-MM-DD> |
| **Last review and reviewer** | <date and full name, or "n/a"> |
| **Issue** | <#n> |

## Decision and rationale

_The decision as numbered, testable statements (D1, D2, ...), each with its reason in one or
two sentences. Use MUST / SHOULD / MAY only where the decision is normative. State what the
decision does not decide._

## Context and problem

_The problem, the forces and the facts, with sources (NIST OSCAL, regulations, issues).
Numbered, so the decision can refer to them (C1, C2, ...). Mark what is not verified._

## Purpose

_"We do this in order to ..." in three or four bullet points. The goals the decision serves._

## Constraints and decision criteria

### Constraints
_Facts the decision has to respect and cannot change._

### Decision criteria
_The criteria used to compare the alternatives, each with a weight (3 = decisive, 2 =
important, 1 = useful) and a one-line definition. Fix them before scoring._

## Alternatives

_Each alternative with its advantages, disadvantages and the reason it was not chosen. The
chosen option is listed too._

| Alternative | Advantages | Disadvantages | Assessment |
|---|---|---|---|
| <option> | <advantages> | <disadvantages> | <per criterion, in words> |

### Pugh matrix

_Compare every alternative with a datum (reference design): `+` better, `S` same, `-` worse
than the datum per criterion; the weighted sum is the sum of weights for `+` minus the sum of
weights for `-`. Pick as datum the simplest solution that would work, not the favourite. The
scores are the author's judgement; name the sensitivity (does the ranking hold if the heaviest
weights change?) and what was not verified._

| Criterion | Weight | Datum: <option> | <option A> | <option B> |
|---|---|---|---|---|
| <criterion> | 3 | S | + | - |
| **Weighted sum** | | 0 | <n> | <n> |

## Consequences

_What follows from the decision, split into: specifications, tools and tests ("not enforced
yet" is a valid answer; say which issue tracks it), arc42 and other documents, failure modes
(`docs/failure-modes.md`), and what becomes easier and what becomes harder or riskier. Every
new MUST clause gets an entry in the contract register (`docs/contract-register.yaml`). End
with the review trigger: when is this decision looked at again?_

## Links

_Issues, specifications, sources._
```
