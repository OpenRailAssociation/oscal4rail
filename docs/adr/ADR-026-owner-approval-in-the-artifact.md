<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# ADR-026: The Owner's Approval Is Recorded in the Artifact, as a NIST Approval Action

| Field | Entry |
|---|---|
| **ADR number** | 026 |
| **Status** | Accepted |
| **Summary of the decision** | The governance owner approves a version of a catalog or a rule-set with a NIST OSCAL `metadata.actions[]` entry of type `approval`, inside the artifact: who (a responsible party in a declared role), when (date) and which version (`catalog-version` / `rule-set-version`). The approval depends on no feature of a version control system or forge (DCO trailer, signed commit or tag, pull-request approval); version control provides the history only. The owner reviews a regenerated document that marks the changes against the previous version. Source provenance for migrated catalogs is left as it is and recorded as technical debt. Who approves and by which process is the organisation's decision. |
| **Relations** | amends [ADR-021](./ADR-021-profile-projection-and-tailoring.md) |
| **Affected** | `docs/reference/catalog-format.md`, `docs/reference/rules-layer.md`, `docs/reference/profile-projection.md` §5, `docs/how-to/author-a-catalog.md`, `schemas/oscal4rail/oscal4rail-catalog-constraints.schema.json`, `schemas/oscal4rail/oscal4rail-rules.schema.json`, `tools/validate.py`, `tools/generate_doc.py`, `docs/arc42.md` §11 |
| **Deciders** | Jens Grote |
| **Date** | 2026-12-15 |
| **Last review and reviewer** | n/a |
| **Issue** | [#77](https://github.com/OpenRailAssociation/oscal4rail/issues/77) |

## Decision and rationale

**D1. Two cases.** A catalog is either **migrated** (its first version is taken over from an
existing document) or **authored as code** (every later version, and every catalog written
directly). Reason: since the amendment of ADR-002 (2026-12-03) the catalog is the leading
source after its first publication (C1). A comparison with a source document is a question of
the migration draft only; the approval of a version is a question of every version.

**D2. The approval is a NIST approval action in the artifact.** A version of a catalog or a
rule-set is approved by an entry in `metadata.actions[]` with `type: approval`, `system:
http://csrc.nist.gov/ns/oscal`, a `date` and at least one `responsible-parties` entry, whose
`role-id` is declared in `metadata.roles` and whose `party-uuids` are declared in
`metadata.parties`. The action carries the OSCAL4Rail prop `catalog-version` (catalog) or
`rule-set-version` (rule-set), equal to `metadata.version`. Reason: NIST OSCAL defines exactly
this element, "An approval of a document instance's content" (C2); the version prop binds it
to one version, as `profile-version` binds a decision record of profile B (ADR-021 D6).

**D3. The approval depends on no feature of a version control system.** A DCO trailer, a
signed commit or tag, or the approval of a pull request is not the record of the approval.
Version control provides the history: who changed what, and when. Reason: the framework is
used in local and company repositories where none of these features is guaranteed or
enforced (C3), and a DCO sign-off attests the origin of a contribution, not the owner's intent
(C4). The record therefore travels with the artifact.

**D4. Profile B follows the same pattern.** A decision record already names `signed-off-by`
and `signed-off-date` in the artifact; the sentence that the evidence is "the signed commit of
the profile version in the version control system" (profile-projection.md §5) is removed.

**D5. A published version carries its approval; a draft is checked without it.** With
`--strict`, the validator fails a catalog or a rule-set that has no approval action for its
`metadata.version`. With `--strict --draft`, every other check runs as before and a missing
approval is reported as a note, not as an error, and so is an approval of another version
(the previous one, before the owner approves the new version); the form of every approval is
checked in full. Reason: a version published without the owner's approval would otherwise pass every
check unnoticed, while a draft before the owner's review is not an error but an
intermediate state. A pull request validates with `--draft`; the published state (the
default branch, a release) validates without it.

**D6. The owner reviews the delta.** `tools/generate_doc.py --previous <file>` marks in the
review document which controls changed against the previous version, with the categories of
the change layer (change-format.md §4.2), and shows the approval of the version (who, when,
which version). Reason: the owner verifies the regenerated document, not the YAML, and only
the delta has to be re-verified.

**D7. Source provenance stays as it is.** The provenance props of catalog-format.md §4.1 are
kept. No source hash and no anchor per statement are introduced now. This is technical debt
(arc42 §11): the props overlap with the NIST `back-matter` resource (`citation`,
`rlinks[].hashes`) and `links[].resource-fragment` (C5), and a migration draft cannot be
checked against a hash of its source.

**D8. The organisation decides its approval process.** The framework fixes the mechanism: the
form of the approval action and its checks. Which roles approve, how many approvals a version
needs, who may write an approval into the repository, and which review precedes it are the
organisation's governance process; the framework prescribes none of them (Framework ≠ Content,
ADR-007). Reason: governance processes differ between organisations, and the owner's authority
comes from the organisation, not from the framework. The mechanism itself is the decision of
this open-source framework; an organisation that needs a different mechanism adapts the
framework in its own fork (Apache-2.0). This replaces the precondition of #77
that the specification be aligned with a governance owner first: the specification fixes only
what every organisation needs, and each organisation fills in its process.

**Not decided here:** whether an approval is legally sufficient for a given purpose (for
example the exception of Art. 50(4) of Regulation (EU) 2024/1689); that is the organisation's
judgement (D8). The framework checks the form: the action is present, its parties and roles
are declared, its version matches. It does not check that the right person approved.

## Context and problem

- **C1.** ADR-002 as amended: "The catalog in version control is the leading source of a
  requirement. … After the first publication, a source document is no longer canonical."
  Issue #77 was written before that amendment and mixes both cases.
- **C2.** NIST OSCAL 1.2.3 metadata has `actions` (`uuid`, `date`, `type`, `system`, `props`,
  `links`, `responsible-parties`, `remarks`); the NIST action types are `approval` ("An
  approval of a document instance's content.") and `request-changes` (pinned resolved metadata
  metaschema, `oscal-metadata-action-type-values`).
- **C3.** The interim rule of author-a-catalog.md: "the request approval plus the signed-off
  commit is the record". A pull-request approval exists on a forge, not in Git (ADR-019 §2.1);
  the DCO check is enforced by a forge app.
- **C4.** The Developer Certificate of Origin 1.1 (<https://developercertificate.org/>), point
  (a): "The contribution was created in whole or in part by me and I have the right to submit it
  under the open source license indicated in the file". It certifies origin and the right to
  submit; it states nothing about the content's meaning.
- **C5.** NIST OSCAL back-matter resources carry `citation`, `rlinks` with `hashes` (`SHA-256`
  and others, NIST FIPS 180-4) and `document-ids`; a `link` carries `resource-fragment`.

## Purpose

- the owner's confirmation is traceable per version, wherever the repository is hosted;
- one approval pattern for catalog, rule-set and profile B;
- each organisation keeps its own governance process;
- no OSCAL4Rail element where NIST has one;
- the owner re-verifies the delta, not the whole catalog.

## Constraints and decision criteria

### Constraints

- Every artifact stays valid NIST OSCAL (ADR-008); the rule-set keeps its NIST-style metadata.
- Meaningful Human Control: only the owner can confirm that the code says what was meant; the
  tool checks form.
- Framework ≠ Content (ADR-007): the framework fixes the mechanism, not the owner's roles or
  the organisation's approval process (D8).

### Decision criteria

| ID | Criterion | Weight | Definition |
|---|---|---|---|
| K1 | NIST conformity | 3 | uses the NIST element for an approval |
| K2 | Independent of the platform | 3 | holds in any Git repository, without forge or signing features |
| K3 | States intent, not only origin | 3 | the record says that the owner approved the content of this version |
| K4 | Bearable for an owner without IT background | 2 | no keys, no tooling beyond the review |

## Alternatives

| Alternative | Advantages | Disadvantages | Assessment |
|---|---|---|---|
| **A. Interim rule** (pull-request approval + DCO sign-off) | already in use | forge-dependent; DCO attests origin; not in the artifact | datum |
| **B. NIST approval action in the artifact** (chosen) | NIST element; travels with the artifact; names version, party, date | self-declared: nothing cryptographic proves the party acted | best on K1 to K3 |
| **C. Owner signs a Git tag** | cryptographic | a signing key per owner; not enforced in every repository; outside the artifact | weak on K2 and K4 |

### Pugh matrix

| Criterion | Weight | Datum: A | B | C |
|---|---|---|---|---|
| K1 NIST conformity | 3 | S | + | S |
| K2 Independent of the platform | 3 | S | + | - |
| K3 States intent | 3 | S | + | + |
| K4 Bearable for the owner | 2 | S | S | - |
| **Weighted sum** | | 0 | 9 | -2 |

The scores are the author's judgement. B stays first if K4 is weighted 3. Not verified: whether
an approval action satisfies the documentation an organisation needs for a legal purpose.

## Consequences

- **Specifications.** catalog-format.md and rules-layer.md: the approval action (D2, D5);
  profile-projection.md §5: the sentence on the signed commit removed (D4); author-a-catalog.md:
  the interim rule replaced by the approval action; generate-documents.md: `--previous` (D6).
- **Tools and tests.** `tools/validate.py`: the form of an approval action (roles and parties
  declared, version matches), and with `--strict` an approval for the version unless `--draft`
  is given (D5); the metadata of a rule-set is checked against the NIST metadata definition, as
  for a profile basis; `tools/generate_doc.py --previous`. Each normative clause gets a contract
  register entry.
- **Artifacts.** The synthetic example catalogs and rule-sets carry an illustrative approval
  by an illustrative party. `catalogs/bs-ki` carries none (not a conformance subject).
- **Breaking change** (D5): a catalog or rule-set without an approval for its version
  fails `--strict`. Permitted before 1.0, stated in the release notes.
- **arc42 §11:** TD-8, source provenance (D7).
- **Easier:** the approval is visible in the artifact and in the review document, on any
  platform. **Harder or riskier:** the record is self-declared; who may write it is a matter of
  the organisation's process and repository permissions, not of the framework (D8).
- **Review trigger:** when an owner needs a cryptographic proof of the approval, or when a
  migration needs a check against a hash of its source (D7).

## Links

- NIST OSCAL v1.2.3 metadata, `action`:
  <https://pages.nist.gov/OSCAL-Reference/models/v1.2.3/catalog/json-reference/>
- [ADR-002](./ADR-002-deterministic-extraction-without-llm.md),
  [ADR-019](./ADR-019-change-layer-vcs-native.md), [ADR-021](./ADR-021-profile-projection-and-tailoring.md)
- [#77](https://github.com/OpenRailAssociation/oscal4rail/issues/77), #57
