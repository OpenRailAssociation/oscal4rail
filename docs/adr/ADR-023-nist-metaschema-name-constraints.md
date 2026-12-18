<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# ADR-023: NIST Metaschema Name Constraints, Derived from the Pinned Release

| Field | Entry |
|---|---|
| **ADR number** | 023 |
| **Status** | Accepted |
| **Summary of the decision** | The closed lists of names that the NIST metaschema allows for props and parts without an `ns` are derived from the metaschema modules of the pinned OSCAL release (release assets, SHA-256, ADR-008), never typed in. A deterministic extractor writes them to a checked-in table, and the NIST pass of the validator enforces it; the report says that only this constraint class is checked. The framework does not depend on third-party tooling, and it uses and re-evaluates an official NIST way to evaluate the constraints as soon as NIST provides one. The check is part of the CI gate for the framework's own artifacts, whose props and part names therefore live under the OSCAL4Rail `ns` ([#122](https://github.com/OpenRailAssociation/oscal4rail/issues/122)). |
| **Relations** | refines [ADR-008](./ADR-008-reproducible-schema-acquisition.md); refines [ADR-013](./ADR-013-validator-consolidation.md) |
| **Affected** | `tools/validate.py` (NIST pass), `tools/fetch_oscal_schemas.py`, `schemas/nist/`, `docs/reference/catalog-format.md` §5 |
| **Deciders** | Jens Grote |
| **Date** | 2026-12-14 |
| **Last review and reviewer** | n/a |
| **Issue** | [#122](https://github.com/OpenRailAssociation/oscal4rail/issues/122), [#123](https://github.com/OpenRailAssociation/oscal4rail/issues/123) |

## Decision and rationale

**D1. The closed name lists are derived from the pinned NIST metaschema, never typed in.**
The link to the NIST upstream is deliberate: it is what lets the framework, and every
organisation that adopts it, move to a newer OSCAL version by changing the pin (ADR-008).
The validator therefore reads no hand-kept list of NIST names. A change of the pinned OSCAL
version changes the lists by regeneration, not by editing code; the same holds for an adopting
organisation that pins another version. Reason: the lists differ between OSCAL versions (C3),
so a copy drifts.

**D2. The resolved metaschema modules are pinned like the JSON schemas.** The
`*_metaschema_RESOLVED.xml` release assets needed for the models the framework validates are
fetched by `tools/fetch_oscal_schemas.py` from the release of the pinned version and verified
by SHA-256 from `schemas/nist/manifest.json` (ADR-008; offline `--verify-only` in CI). The
exact set of modules is fixed in the implementation and recorded in the manifest. Reason: the
channel, the hash check and the update procedure already exist (C4).

**D3. A deterministic extractor generates a checked-in table.** A small standard-library script
reads the pinned modules and writes the allowed names per context, with the version and the
SHA-256 of each source. The table is versioned, so a version bump shows the change as a diff;
a test regenerates it and fails if it differs from the checked-in table. Reason: reviewers see
what a new OSCAL version changes, and nothing changes silently.

**D4. The validator enforces the table in the NIST pass.** A prop or part whose `ns` is absent
or is the NIST namespace, and whose name is not in the list for its context, is an error. The
check covers only these closed name lists. The validation report says so ("checked: closed name
lists of the NIST metaschema, version X; not checked: the other metaschema constraints"); the
framework does not claim full metaschema validation. Reason: a narrow check that says what it
covers is more honest than a broad claim (Goodhart).

**D5. The framework relies on NIST and revisits this decision when NIST provides more.** The
reference for the constraints is the NIST metaschema. If NIST provides an official, current and
verifiable way to evaluate the constraints for the pinned version (a maintained NIST processor
release for OSCAL 1.2.x, or the constraints as machine-readable data), the project uses it
instead of, or as a cross-check of, the extractor, and revisits this ADR. This is reviewed at
every change of the pinned OSCAL version. No third-party repository, build or container image
is a dependency of the build, the tests or the release. Reason: dependence stays on the one
authoritative public source the project already accepts (C6).

**D6. A processor run is an optional cross-check.** Running a NIST processor against the
artifacts is allowed as an additional CI job and as a one-time check of the extractor
([#123](https://github.com/OpenRailAssociation/oscal4rail/issues/123)). It is not required for
a pull request to pass, and its absence is no gap in the gate. Reason: the extractor's agreement
with a conforming processor is not verified (C2); the run closes that gap without making the
project depend on a runtime.

> **Result of the one-time check (2026-12-18, [#122](https://github.com/OpenRailAssociation/oscal4rail/issues/122)).**
> Run with `oscal-cli` 3.2.0, which binds OSCAL 1.2.1 while the repository pins 1.2.3
> ([ADR-027](./ADR-027-nist-metaschema-check-and-known-upstream-findings.md)).
> - `catalogs/bs-ki`: 308 name findings in both, at the same locations, with the same names and the
>   same allowed lists (contexts `metadata` and `control` only).
> - A synthetic catalog with one unknown name in each of ten contexts: the extractor finds 9 of the
>   11 name findings of the processor, at the same location and with the same name. Not found: the
>   name of a sub-part below a part (one of the 13 constraints stated as not covered) and a prop of a
>   `role`. The second was a gap of the check: a prop without a list of its own was not checked at
>   all, while the processor holds it to the generic list of the property assembly (`marking`). Fixed
>   the same day: such a prop is held to the generic list. This also applies to the props of a change
>   report (`mapping-collection`), which now carry the OSCAL4Rail namespaces (ADR-024 D2).
> - For the parts of a control the processor lists `assessment-objective` and `objective` in addition.
>   Not a version difference (the list is the same in 1.2.1 and 1.2.3): they come from
>   `oscal-control-statement-part-name`, whose target `.//part` covers every descendant and was not
>   covered. Its names also hold for the direct parts, so the extractor now adds them to the direct
>   list (29 lists instead of 28); the deeper levels stay not covered. Without the fix, a control part
>   named `assessment-objective` was a false finding, which contradicted the combination rule
>   ("never invent one").
> - After both fixes the synthetic file agrees on ten of eleven findings; the remaining one is the
>   sub-part, a stated gap.

**D7. The framework checks its own artifacts, and their names live under the OSCAL4Rail `ns`.**
The check runs in the CI gate and in `tests/test_versioned_artifacts.py` for every versioned
catalog and example except `catalogs/bs-ki`. The props and part names of the framework that NIST
does not define (`country`, `language`, `source-document`, `source-chapter`, `applicability`,
`reference-language`, `assessment-criteria`) carry the OSCAL4Rail `ns`. Reason: the specification
contradicted itself on this point (`catalog-format.md` §4 and §5, C5); the NIST lists leave no
other conforming form, and a framework that asks for valid NIST OSCAL has to meet it itself. The
check stays an opt-in flag of the validator, so an adopting organisation decides when to apply it
to its own catalogs.

## Context and problem

**C1. The pinned JSON schemas do not carry the metaschema constraints.** ADR-008 pins the JSON
schemas that NIST generates from its metaschema (release assets of v1.2.3, SHA-256 in
`schemas/nist/manifest.json`). Metaschema constraints (`allowed-values`, `matches`, `expect`,
`has-cardinality` and others) are not part of a JSON schema, so the NIST pass of
`tools/validate.py` cannot see them (ADR-013).

**C2. Names are closed lists.** In the pinned release (v1.2.3, read from the resolved metaschema
modules), the `allowed-values` constraints on the names of props and parts whose `ns` is absent
or the NIST namespace carry no `allow-other`; the default is closed:

| Context | Allowed names without `ns` |
|---|---|
| `metadata` (all models) | prop: `keywords` (and `marking` on the property assembly itself) |
| `catalog/metadata` | prop: `resolution-tool`, `source-profile-uuid` |
| `group` | prop: `label`, `sort-id`, `alt-identifier`; part: `overview`, `instruction` |
| `control` | prop: `label`, `sort-id`, `alt-identifier`, `status`; part: `overview`, `statement`, `guidance`, `example`, `assessment`, `assessment-method` |
| `part` | prop: `label`, `sort-id`, `alt-identifier` |
| `back-matter/resource` | prop: `type`, `version`, `published` |

Source: `oscal_metadata_metaschema_RESOLVED.xml`, `oscal_catalog_metaschema_RESOLVED.xml` and
`oscal_control-common_metaschema_RESOLVED.xml`, release assets of `usnistgov/OSCAL` v1.2.3.
**Not verified:** how a conforming processor combines the generic and the context-specific
constraint on the same name, and the constraints of the models other than the catalog.

**C3. The lists change between versions.** The metaschema files of v1.2.1 and v1.2.3 differ.
A list copied by hand into the validator would drift, which is the problem ADR-008 solves for
the schemas.

**C4. NIST publishes the resolved modules as release assets.** The release v1.2.3 carries
`*_metaschema_RESOLVED.xml` files (entities resolved) next to the JSON schemas, so the same
channel and the same hash check as in ADR-008 apply. They parse with the Python standard
library.

**C5. The measured effect.** With the extractor and the check of this ADR, 43 names lie outside
the lists in the framework artifacts (without `catalogs/bs-ki`, a historical proof of concept and
not a conformance subject): 42 props and 1 part name (`assessment-criteria`), in 6 example
catalogs (`country`, `language`, `source-document`, `source-chapter`, `applicability`,
`reference-language`). The props of the change report (`mapping-collection`) are not affected:
the pinned mapping modules contain no name list for props. The tools and specifications define
such names themselves (`catalog-format.md` §4). They moved under the OSCAL4Rail `ns` (D7, #122).

**C6. The reference processor is NIST's.** NIST's `oscal-cli` evaluates the metaschema
constraints. Its last NIST release (1.0.3, 2024-02-02) predates OSCAL 1.2.x (not verified
whether it reads the pinned schema version), and the Metaschema-framework builds are a
third-party line outside NIST. Java is not installed on the maintainers' machines.

## Purpose

We make this decision in order to

- find names that NIST does not allow, without changing the framework when NIST changes its
  lists,
- keep the update of the OSCAL version a change of the pin, for the framework and for every
  organisation that adopts it,
- stay with the one dependency the project already accepts, the pinned NIST release, and not
  depend on third-party tooling,
- say exactly what is checked, so that "valid" is not read as more than it is.

## Constraints and decision criteria

### Constraints

- The base standard is NIST OSCAL, pinned to one version (ADR-001, ADR-008).
- Tools are minimal, portable and inspectable (ADR-007); the Python core uses `jsonschema`,
  `PyYAML` and `regex`.
- No Java or container runtime on the development machines or as a build requirement.
- The artifacts of other organisations pin their own OSCAL version.

### Decision criteria

| ID | Criterion | Weight | Definition |
|---|---|---|---|
| K1 | No third-party runtime | 3 | needs no Java, container or third-party tool in build, tests or release |
| K2 | Follows the pin | 3 | a new pinned OSCAL version is reflected without editing code |
| K3 | Breadth | 2 | covers more constraint classes than the name lists |
| K4 | Agreement demonstrable | 3 | the result can be shown to agree with the NIST reference processor |
| K5 | Maintenance burden | 2 | code and tooling the project has to keep up |
| K6 | Effort until 1.0 | 2 | work to deliver before the 1.0 release |

Not a criterion because every alternative meets it: finding names outside the NIST lists at all.

## Alternatives

| Alternative | Advantages | Disadvantages | Assessment |
|---|---|---|---|
| **E. Type the NIST names into the validator (datum)** | simplest; no new tooling; works offline | drifts with every OSCAL version (C3); each bump is a manual reading of the metaschema | the reference of the Pugh matrix below |
| **A. NIST `oscal-cli` as a required check** | the reference processor; covers all constraint classes | Java required; last NIST release (1.0.3) predates OSCAL 1.2.x, unverified for the pin; tool version is independent of the pin | kept as the optional cross-check (D6) |
| **A'. Metaschema-framework `oscal-cli` or its container image** | more current; no Java on the host with the image | third-party line outside NIST; not covered by the pin | excluded by D5 |
| **C. Build and publish our own `oscal-cli`** | full control of the version | the build chain still depends on the NIST libraries; the project owns a Java toolchain and a fork of someone else's tool; governance question at OpenRail | not chosen: effort high, benefit low |
| **D. Full constraint engine in Python** | no runtime dependency; follows the pin | large, error-prone, drifts from the reference behaviour; `tools/metapath_subset.py` covers only Rules-layer expressions | not chosen |
| **B. Derive the lists from the pinned metaschema** | stays with the NIST dependency already accepted; no Java; version change is a regeneration with a reviewable diff | the project maintains an extractor; covers one constraint class; agreement with the processor not verified by itself | chosen, together with the optional cross-check |
| **B+. B plus an optional processor run (D6)** | as B, and the agreement can be shown once | one more optional CI job | **chosen** |

### Pugh matrix

Datum: **E**, the simplest solution that would work. `+` better, `S` same, `-` worse than the
datum; the weighted sum is the sum of the weights of the `+` minus the sum of the weights of
the `-`.

| Criterion | Weight | E (datum) | A | A' | C | D | B | B+ |
|---|---|---|---|---|---|---|---|---|
| K1 No third-party runtime | 3 | S | - | - | - | S | S | S |
| K2 Follows the pin | 3 | S | - | - | S | + | + | + |
| K3 Breadth | 2 | S | + | + | + | + | S | S |
| K4 Agreement demonstrable | 3 | S | + | S | + | - | S | + |
| K5 Maintenance burden | 2 | S | S | S | - | - | S | S |
| K6 Effort until 1.0 | 2 | S | - | - | - | - | - | - |
| **Weighted sum** | | **0** | **-3** | **-6** | **-2** | **-2** | **+1** | **+4** |

Reading and limits:

- B+ ranks first, B second. The reasons are K2 (the lists follow the pin) and, for B+, K4 (the
  agreement can be shown once).
- **Sensitivity.** With K1 weighted 1 instead of 3 and K3 weighted 3 instead of 2, the sums are
  A 0, A' -3, C +1, D -1, B +1, B+ +4. B+ stays first; C draws level with B.
- The scores are the author's judgement and are open to challenge by the maintainers. The
  score of A on K2 rests on the unverified assumption that NIST 1.0.3 does not read OSCAL 1.2.x.
- E is also better on K6 than every other option; the matrix does not show that its cost comes
  later, with each OSCAL version.
- Devil's advocate: B+ costs maintained code (K5 is scored S only because E also needs manual
  work at every version bump) and covers one constraint class (K3). If NIST ships a maintained
  processor for the pinned version, A overtakes B (D5).

## Consequences

**Specifications.** `catalog-format.md` §5 states the rule "all extensions live under an `ns`"
with a status note until #122 is decided. The rule is a normative clause
(contract register entry CAT-18). ADR-008 and ADR-013 gain a `refined-by` relation.

**Tools and tests.** New: the modules in `schemas/nist/`, an extractor, the generated table, a
validator check and tests (extractor against a fixture, table up to date, check on a positive
and a negative example). `tools/fetch_oscal_schemas.py` and the manifest extend to the modules.
Enforced for the framework's artifacts by the CI gate; contract register entry CAT-18 (partial: opt-in flag, closed name lists only).

**arc42 and other documents.** arc42 §9 (row for this ADR), the decisions table next to "Schema
acquisition", and the validator description. A note in `schemas/README.md` on what the NIST
pass covers.

**Failure modes.** A row for "names outside the NIST lists pass the NIST pass" until the check
is in force.

**Easier.** The check stays within the one dependency the project already accepts and needs no
Java or third-party tooling. Version changes show as a diff of a generated table, not as silent
drift; a version update is a change of the pin plus a reviewed regeneration, for the framework
and for adopting organisations alike. The scope statement avoids implying more validation than
is done.

**Harder or riskier.** The extractor is code the project maintains and must keep in step with
the metaschema syntax; its agreement with a conforming processor was checked once (D6, result).
Only one constraint class is covered; the other metaschema constraints stay unchecked.

**No tool adds the `ns` (decided 2026-12-18, #122).** The framework offers no tool that adds the
OSCAL4Rail `ns` to the props and parts of an adopter's artifact. Such a tool could add it only
where the check finds a name, and the check does not find every name: the names of parts below a
part are not covered. An incomplete tool would suggest a complete migration. An adopter adds the
`ns` by hand, guided by the findings of `--nist-names`, and checks the result completely with
`oscal-cli` ([ADR-027](./ADR-027-nist-metaschema-check-and-known-upstream-findings.md)).

**Review trigger.** At every change of the pinned OSCAL version, and as soon as NIST provides an
official, current way to evaluate the metaschema constraints (D5).

## Links

- Issues: [#122](https://github.com/OpenRailAssociation/oscal4rail/issues/122),
  [#123](https://github.com/OpenRailAssociation/oscal4rail/issues/123)
- NIST OSCAL release v1.2.3 (resolved metaschema modules as release assets):
  <https://github.com/usnistgov/OSCAL/releases/tag/v1.2.3>
- NIST `oscal-cli`: <https://github.com/usnistgov/oscal-cli>
- [ADR-008](./ADR-008-reproducible-schema-acquisition.md),
  [ADR-013](./ADR-013-validator-consolidation.md),
  [catalog-format.md](../reference/catalog-format.md)
