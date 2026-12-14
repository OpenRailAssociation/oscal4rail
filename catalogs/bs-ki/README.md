<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# BS-KI: historical proof of concept

`de/bs-ki-de.yaml` carries the Swiss *Nationaler Branchenstandard Kundeninformation*
(BS-KI) as an OSCAL4Rail catalog. Source of the standard:
<https://www.oev-info.ch/de/branchenstandard/nationaler-branchenstandard-kundeninformation>

## What this is

- A **proof of concept** from the Hack4Rail 2026 challenge (team A38). It was the first
  catalog written to find out whether the method works at all: verbatim requirement
  text, stable IDs, applicability, round trip back to a readable document.
- A **historical artifact**. It is kept as it is, unchanged, so that the origin of the
  framework stays traceable.
- An **observation base** of the specification and **sample input** for the tests and
  for the commands in the README.

## What this is not

- **Not a reference catalog** and **not a conformance subject** of the framework. The
  framework is a framework (ADR-007, Framework ≠ Content): the owners of a standard
  write and maintain its catalog. This project is not the owner of BS-KI, so it does
  not develop the catalog further, does not correct it and does not bring it into line
  with newer versions of the specification.
- **Not an official publication** of the standards body, and not approved by it.
- **Not a statement about what a conforming catalog looks like.** Where this catalog
  and the specification differ, the specification is right.

## Known deviations from the current specification

Recorded so that nobody mistakes it for a defect to be fixed here. It is **not corrected on
purpose**. The declared `oscal-version: 1.1.3` is not a deviation: the version is declared per
catalog and may differ from the pinned 1.2.3 ([ADR-013](../../docs/adr/ADR-013-validator-consolidation.md)).

| Deviation | Detail |
|-----------|--------|
| Metadata props without `ns` | `country`, `language`, `source-url`, `source-document`, `source-version` and `source-date` carry no `ns`. The NIST OSCAL metaschema (v1.2.1, `oscal_metadata_metaschema.xml`, constraint `oscal-metadata-prop-name-values`) allows only `keywords` for metadata props without `ns`. Read from the metaschema source; **not verified with `oscal-cli`** ([#122](https://github.com/OpenRailAssociation/oscal4rail/issues/122)). |

## Consequences for the tooling

- BS-KI stays a versioned artifact but is **not part of the strict gate**: the CI step
  "Validate every versioned catalog and example" and
  `tests/test_versioned_artifacts.py` (`NOT_CONFORMANCE_SUBJECTS`) exclude it, with this
  README as the stated reason.
- A catalog is validated against the specification only if it claims to follow it. BS-KI
  does not claim that; a rule that the validator enforces for conforming catalogs does
  not turn BS-KI into a defect.
- Changes to the tools must keep BS-KI readable (tests and the commands in the README
  use it), but never require a change to this catalog.
