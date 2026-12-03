<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# ADR Template

Copy this file to `docs/adr/ADR-NNN-<short-slug>.md` (next free number), replace every
`<...>` and delete the guidance in italics. Status values and relations follow the
[ADR conventions](./README.md); `tools/check_arc42_adr_sync.py` checks them. Add a row for
the new ADR to the table in `docs/arc42.md` §9.

```markdown
<!--
SPDX-FileCopyrightText: <year> <copyright holder>
SPDX-License-Identifier: Apache-2.0
-->

# ADR-NNN: <Decision in one line>

**Status:** Proposed

**Status note:** <optional: what is still open, what was amended when>

**Relations:** <optional, ;-separated: amends | supersedes | refines [ADR-MMM](./ADR-MMM-<slug>.md)>

**Date:** <YYYY-MM-DD>

**Deciders:** <full names of the deciding people, as in MAINTAINERS.md; not a role>

**Issue:** <#n>

## Context

_The problem, the forces and the constraints, with sources (NIST OSCAL, regulations,
issues). Facts first, numbered if they are referenced below._

## Decision

_What is decided, as numbered, testable statements (D1, D2, ...). Use MUST / SHOULD /
MAY only where the decision is normative._

## Consequences

### On specifications
_Which reference documents (`docs/reference/*.md`) change, and which clauses. Every new
MUST clause gets an entry in the contract register (`docs/contract-register.yaml`) with its
enforcement status._

### On tools and tests
_Which tools enforce the decision, and which tests prove it. "Not enforced yet" is a valid
answer; say which issue tracks it._

### On arc42 and other documents
_Which arc42 sections, how-tos and the documentation map change._

### On failure modes
_Rows added to, changed in or removed from `docs/failure-modes.md`._

### Positive / negative
_What becomes easier, what becomes harder or riskier._

## Alternatives considered

_Each alternative with the reason it was not chosen._
```
