<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# ADR-024: One OSCAL4Rail Namespace on a Domain of the OpenRail Association

| Field | Entry |
|---|---|
| **ADR number** | 024 |
| **Status** | Accepted |
| **Summary of the decision** | All OSCAL4Rail props use one base namespace, `https://oscal4rail.openrailassociation.org/ns`, on a domain of the OpenRail Association. The change report keeps its own sub-namespace `…/ns/change`; the jurisdiction and organisation blocks of ADR-009 are further sub-paths of the same base. The URI carries no version and need not resolve. The tools define it in one place, and the two retired forms (the GitHub path and `oscal4rail.openrail.org`) are not recognised. |
| **Relations** | refines [ADR-009](./ADR-009-adaptive-metadata-model.md) |
| **Affected** | `tools/o4r_common.py` and the tools that use it, `schemas/oscal4rail/`, `docs/reference/catalog-format.md` §5, every artifact with a prop in the OSCAL4Rail namespace |
| **Deciders** | Jens Grote |
| **Date** | 2026-12-14 |
| **Last review and reviewer** | n/a |
| **Issue** | [#80](https://github.com/OpenRailAssociation/oscal4rail/issues/80) |

## Decision and rationale

**D1. The base namespace is `https://oscal4rail.openrailassociation.org/ns`.** Reason: the
OpenRail Association controls the domain (C3), and the URI does not depend on where the
repository is hosted or what it is called (C2).

**D2. The sub-namespaces are paths below the base.** The change report vocabulary is
`https://oscal4rail.openrailassociation.org/ns/change`. The jurisdiction and organisation blocks
of [ADR-009](./ADR-009-adaptive-metadata-model.md) are `…/ns/jurisdiction/<country-code>` and
`…/ns/org/<org-id>`. A sub-path is a different namespace for a processor (the string is compared
as a whole), so a vocabulary can be kept apart from the core without a second domain.

**D3. The URI carries no version.** NIST does the same (`http://csrc.nist.gov/ns/oscal`). The
version of a vocabulary follows the specification and the pinned OSCAL version, not the URI; a
versioned URI would force a rewrite of every artifact at each release.

**D4. The URI need not resolve.** NIST requires an absolute URI that serves as a naming system
identifier (C1), not a reachable page. The website MAY later publish a vocabulary page at `/ns`;
that is not decided here and changes no identifier.

**D5. The tools define the namespace once.** `tools/o4r_common.py` holds `O4R_NS` and
`O4R_CHANGE_NS`; the validator, the evaluator and the change tool import them. The schemas and the
artifacts spell the value out. `tests/test_namespace.py` checks that code, schemas and artifacts
agree, and that no versioned file uses a retired form. Reason: a namespace that is spelled in
several places drifts (C2).

**D6. The retired forms are not recognised.** No release is published (C5), so no alias is kept.
An artifact written with an earlier form is migrated by replacing the string. The retired forms are
`https://github.com/OpenRailAssociation/oscal4rail/ns` and `https://oscal4rail.openrail.org/ns`.

**D7. A later change of the base is a breaking change.** It needs its own ADR and a migration note,
and then a transition in which the tools recognise both forms. Reason: the value is part of every
artifact (C6).

## Context and problem

**C1. What the NIST model asks of a namespace.** A prop outside the NIST names carries an `ns`. The
NIST metaschema describes it as an absolute URI that serves as a naming system identifier; it is
compared as a string. With ADR-023 and #122, every prop of the framework that NIST does not define
carries it.

**C2. Two forms were in use, neither under project control.** The core props (catalog, profile,
assessment, projection) used the GitHub path, 198 occurrences in 36 files; the change report, the
change tool and the change schema used `https://oscal4rail.openrail.org/ns/change`. `github.com` is
a third-party host, and the path follows the organisation and repository name. `openrail.org` and
`oscal4rail.openrail.org` do not resolve (NXDOMAIN, checked 2026-12-14). Two further hosts
(`oscal4rail.org`, `oscal4rail.openrail.org`) occur only in a historical exploration record and do
not resolve either. The value was defined three times in the tools and once in a schema.

**C3. The domain of the Association exists.** `oscal4rail.openrailassociation.org` resolves (an alias
of the host of the Association's Pages) and serves the project website (HTTP 200, checked
2026-12-14). `/ns` there answers 404, which is unproblematic for an identifier (D4).

**C4. Generated UUIDs derive from the namespace.** `tools/evaluate.py` and `tools/change.py` derive
the UUIDs of the artifacts they generate (UUID version 5) from the namespace. A new namespace
changes every generated UUID; the example outputs were regenerated, and the organisational example
profile that records the UUID of the generated one was updated.

**C5. No release is published.** There are no tags and no release (checked 2026-12-14). The
artifacts of the repository are the only known users of the value.

**C6. The value is part of every artifact.** A catalog that uses a prop in the namespace carries the
URI in the file. Changing it later changes every such file, including those of organisations that
adopted the framework.

## Purpose

We make this decision in order to

- give the framework one identifier that the project can keep stable,
- make that identifier independent of the hosting platform and the repository name,
- decide it before the first release, while only the repository itself uses it,
- keep the sub-namespaces of ADR-009 under the same base.

## Constraints and decision criteria

### Constraints

- A namespace is compared as a string; a change breaks every artifact that uses it (C6).
- The identifier lives in the artifacts of the framework and of its users, so it has to stay stable
  after the first release.
- No third-party service is made a dependency of the build, the tests or the release (ADR-023 D5).

### Decision criteria

| ID | Criterion | Weight | Definition |
|---|---|---|---|
| K1 | Under the control of the Association | 3 | the project or the Association decides who holds and changes the value |
| K2 | Independent of the repository | 3 | a move or rename of the repository does not make the URI wrong |
| K3 | No extra third party | 2 | needs no registration or service that does not exist yet |
| K4 | Can resolve to a vocabulary page | 1 | a page at the URI can explain the vocabulary |
| K5 | Low migration cost | 2 | few files and no user artifact have to change |

## Alternatives

| Alternative | Advantages | Disadvantages | Assessment |
|---|---|---|---|
| **A. The GitHub path (status quo, datum)** | no migration; already in 36 files | host and path are not controlled by the project; follows organisation and repository name; cannot serve a vocabulary page | the reference of the Pugh matrix |
| **B. A path on the project domain of the Association** | the Association controls the domain; independent of the repository; the site can serve a page; no new registration | a migration of 41 files and the generated UUIDs; depends on the Association keeping the domain | **chosen** |
| **C. A persistent identifier at `w3id.org`** | independent of any host; common in linked-data practice | a third-party service whose redirects the project does not control; needs a registration request | not chosen (ADR-023 D5) |
| **D. A new own domain, for example `oscal4rail.org`** | fully independent | the name does not resolve today; a registration and a renewal to carry; needs hosting | not chosen |

### Pugh matrix

Datum: **A**, the GitHub path (status quo). `+` better, `S` same, `-` worse than the datum; the
weighted sum is the sum of the weights of the `+` minus the sum of the weights of the `-`.

| Criterion | Weight | A (datum) | B | C | D |
|---|---|---|---|---|---|
| K1 Under the control of the Association | 3 | S | + | S | + |
| K2 Independent of the repository | 3 | S | + | + | + |
| K3 No extra third party | 2 | S | S | - | - |
| K4 Can resolve to a vocabulary page | 1 | S | + | + | S |
| K5 Low migration cost | 2 | S | - | - | - |
| **Weighted sum** | | **0** | **+5** | **0** | **+2** |

Reading and limits:

- The scores were assigned after the decision, to make its reasoning visible; they were not its
  basis. They are the author's judgement and open to challenge.
- **Sensitivity.** With K5 weighted 3 instead of 2, the sums are B +4, C -1, D +1; with K3 weighted 3
  instead of 2, B +5, C -1, D +1. B stays first.
- Devil's advocate: B rests on the Association keeping the domain and on the site host, which is an
  alias of a Pages host. If the Association changes the platform, the identifier stays valid because
  it need not resolve (D4); if it gives up the domain name, D7 applies.
- Not verified: that the Association commits to the domain beyond the project's lifetime.

## Consequences

**Specifications.** `catalog-format.md` §4 to §6 and the other references show the new value; §5
names the base. ADR-009 and ADR-010 use it for their sub-namespaces.

**Tools and tests.** One definition in `tools/o4r_common.py`; `tests/test_namespace.py` checks code,
schemas and artifacts, and that the retired forms are gone. Generated UUIDs change (C4); the example
change report and the two generated example profiles were regenerated, and the example profile B
records the new UUID.

**Migration.** There is no release yet (C5); the release notes of 0.9 carry the note that artifacts
written with an earlier form replace the string.

**Easier.** The namespace belongs to the Association and does not move with the repository.

**Harder or riskier.** Every file with a prop in the namespace had to change once; the value cannot
be changed again without a migration (D7).

**Review trigger.** If the Association changes or gives up the domain name, or the project moves to
another organisation.

## Links

- Issue: [#80](https://github.com/OpenRailAssociation/oscal4rail/issues/80),
  [#122](https://github.com/OpenRailAssociation/oscal4rail/issues/122)
- [ADR-009](./ADR-009-adaptive-metadata-model.md), [ADR-023](./ADR-023-nist-metaschema-name-constraints.md),
  [catalog-format.md](../reference/catalog-format.md)
- Project website: <https://oscal4rail.openrailassociation.org/>
