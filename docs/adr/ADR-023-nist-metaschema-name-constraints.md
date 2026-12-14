<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# ADR-023: NIST Metaschema Name Constraints, Derived from the Pinned Release

**Status:** Proposed

**Status note:** Proposed on 2026-12-14. It decides how the framework checks the closed
name lists of the NIST metaschema and where it relies on NIST. It does not decide which
OSCAL4Rail props live under the OSCAL4Rail `ns` ([#122](https://github.com/OpenRailAssociation/oscal4rail/issues/122)).

**Relations:** refines [ADR-008](./ADR-008-reproducible-schema-acquisition.md); refines [ADR-013](./ADR-013-validator-consolidation.md)

**Date:** 2026-12-14

**Deciders:** Jens Grote

**Issue:** [#122](https://github.com/OpenRailAssociation/oscal4rail/issues/122), [#123](https://github.com/OpenRailAssociation/oscal4rail/issues/123)

## Context

1. **The pinned JSON schemas do not carry the metaschema constraints.** ADR-008 pins the
   JSON schemas that NIST generates from its metaschema (release assets of v1.2.3, SHA-256
   in `schemas/nist/manifest.json`). Constraints of the metaschema (`allowed-values`,
   `matches`, `expect`, `has-cardinality` and others) are not part of a JSON schema, so the
   NIST pass of `tools/validate.py` cannot see them (ADR-013).
2. **Names are closed lists.** In the pinned release (v1.2.3, read from the resolved
   metaschema modules), the `allowed-values` constraints on the names of props and parts
   whose `ns` is absent or the NIST namespace carry no `allow-other`; the default is closed:

   | Context | Allowed names without `ns` |
   |---|---|
   | `metadata` (all models) | prop: `keywords` (and `marking` on the property assembly itself) |
   | `catalog/metadata` | prop: `resolution-tool`, `source-profile-uuid` |
   | `group` | prop: `label`, `sort-id`, `alt-identifier`; part: `overview`, `instruction` |
   | `control` | prop: `label`, `sort-id`, `alt-identifier`, `status`; part: `overview`, `statement`, `guidance`, `example`, `assessment`, `assessment-method` |
   | `part` | prop: `label`, `sort-id`, `alt-identifier` |
   | `back-matter/resource` | prop: `type`, `version`, `published` |

   Source: `oscal_metadata_metaschema_RESOLVED.xml`, `oscal_catalog_metaschema_RESOLVED.xml`
   and `oscal_control-common_metaschema_RESOLVED.xml`, release asset of
   `usnistgov/OSCAL` v1.2.3. Not verified: how a conforming processor (`oscal-cli`)
   combines the generic and the context-specific constraint on the same name.
3. **The lists change between versions.** The metaschema files of v1.2.1 and v1.2.3 differ.
   A list copied by hand into the validator would drift, which is the problem ADR-008 solves
   for the schemas.
4. **NIST publishes the resolved modules as release assets.** The release v1.2.3 carries
   `*_metaschema_RESOLVED.xml` files (entities resolved) next to the JSON schemas, so the same
   channel and the same hash check as in ADR-008 apply. They parse with the Python standard
   library.
5. **The measured effect.** In the framework artifacts (without `catalogs/bs-ki`, which is a
   historical proof of concept and not a conformance subject) 59 props in 21 files and 1 part
   name (`assessment-criteria`) lie outside these lists. The tools and specifications
   currently define such names themselves (`catalog-format.md` §4). Whether they move under the
   OSCAL4Rail `ns` is decided in #122, not here.
6. **The reference processor is NIST's.** NIST's `oscal-cli` evaluates the metaschema
   constraints. Its last NIST release (1.0.3, 2024-02-02) predates OSCAL 1.2.x, and the
   Metaschema-framework builds are a third-party line. The project does not want to depend on
   either as a build or release requirement.

## Decision

**D1. The closed name lists are derived from the pinned NIST metaschema, never typed in.**
The link to the NIST upstream is deliberate: it is what lets the framework, and every
organisation that adopts it, move to a newer OSCAL version by changing the pin (ADR-008).
The validator therefore reads no hand-kept list of NIST names. A change of the pinned OSCAL
version changes the lists by regeneration, not by editing code, and the same holds for an
adopting organisation that pins another version.

**D2. The resolved metaschema modules are pinned like the JSON schemas.** The
`*_metaschema_RESOLVED.xml` release assets needed for the models the framework validates are
fetched by `tools/fetch_oscal_schemas.py` from the release of the pinned version and verified
by SHA-256 from `schemas/nist/manifest.json` (ADR-008, offline `--verify-only` in CI). The
exact set of modules is fixed in the implementation and recorded in the manifest.

**D3. A deterministic extractor generates a checked-in table.** A small standard-library
script reads the pinned modules and writes the allowed names per context, with the version and
the SHA-256 of each source. The table is versioned so that a version bump shows the change as a
diff; a test regenerates it and fails if it differs from the checked-in table.

**D4. The validator enforces the table in the NIST pass.** A prop or part whose `ns` is absent
or is the NIST namespace, and whose name is not in the list for its context, is an error.
The check covers only these closed name lists. The validation report says so ("checked:
closed name lists of the NIST metaschema, version X; not checked: the other metaschema
constraints"); the framework does not claim full metaschema validation.

**D5. The framework relies on NIST and revisits this decision when NIST provides more.** The
reference for the constraints is the NIST metaschema. If NIST provides an official, current and
verifiable way to evaluate the constraints for the pinned version (a maintained NIST processor
release for OSCAL 1.2.x, or the constraints as machine-readable data), the project uses it
instead of, or as a cross-check of, the extractor and revisits this ADR. This is reviewed at
every change of the pinned OSCAL version. No third-party repository, build or container image is
a dependency of the build, the tests or the release.

**D6. A processor run is an optional cross-check.** Running a NIST processor against the
artifacts is allowed as an additional CI job and as a one-time check of the extractor
([#123](https://github.com/OpenRailAssociation/oscal4rail/issues/123)). It is not required
for a pull request to pass, and its absence is no gap in the gate.

**D7. This ADR provides the mechanism, not the namespace decision.** Which of the framework's
own props and part names move under the OSCAL4Rail `ns` is decided in #122. Until then the
rule is not switched on for the framework artifacts.

## Consequences

### On specifications
`catalog-format.md` §5 states the rule "all extensions live under an `ns`" with a status
note until #122 is decided. Once switched on, it becomes a normative clause (with an
entry in `docs/contract-register.yaml`). ADR-008 and ADR-013 gain a `refined-by` relation.

### On tools and tests
New: the modules in `schemas/nist/`, an extractor, the generated table, a validator check and
tests (extractor against a fixture, table up to date, check on a positive and a negative
example). `tools/fetch_oscal_schemas.py` and the manifest extend to the modules. Not enforced
yet; tracked in #122.

### On arc42 and other documents
arc42 §9 (row for this ADR), the decisions table next to "Schema acquisition", and the
validator description. A note in `schemas/README.md` on what the NIST pass covers.

### On failure modes
A row for "names outside the NIST lists pass the NIST pass" until the check is in force.

### Positive / negative
- (+) The check stays within the one dependency the project already accepts (the pinned NIST
  release) and needs no Java or third-party tooling.
- (+) Version changes are visible as a diff of a generated table, not as silent drift. The
  upstream link to NIST stays what it is meant to be: a version update is a change of the pin
  plus a reviewed regeneration, for the framework and for adopting organisations alike.
- (+) The honest scope statement avoids implying more validation than is done.
- (−) The extractor is code the project maintains and must keep in step with the metaschema
  syntax; its agreement with a conforming processor is not verified until D6 is run once.
- (−) Only one constraint class is covered; other metaschema constraints stay unchecked.

## Alternatives considered

- **Use NIST `oscal-cli` as a required check.** Official, but Java is required, the last NIST
  release (1.0.3) predates OSCAL 1.2.x (not verified whether it reads the pinned schema
  version), and the project would depend on a runtime it does not control. Kept as the optional
  cross-check (D6).
- **Use the Metaschema-framework `oscal-cli` build or its container image.** More current, but
  a third-party line outside NIST; excluded by D5.
- **Build and publish our own `oscal-cli`.** The build chain still depends on the NIST
  libraries, and the project would own a Java toolchain and a fork of someone else's tool.
- **Implement a full constraint engine in Python.** Large, error-prone, and it would drift from
  the reference behaviour. `tools/metapath_subset.py` covers only the Rules-layer expressions.
- **Type the NIST names into the validator.** Drifts with every OSCAL version (the files of
  v1.2.1 and v1.2.3 already differ); excluded by D1.
- **Do nothing.** Leaves the NIST pass blind to constraints and the specification
  contradicting itself (`catalog-format.md` §4 and §5).
