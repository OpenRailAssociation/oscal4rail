# ADR-008: Reproducible Schema Acquisition and OSCAL Version Policy

| Field | Entry |
|---|---|
| **ADR number** | 008 |
| **Status** | Accepted |
| **Summary of the decision** | The NIST base schemas are retrieved as the official release assets of one pinned OSCAL release tag and verified against SHA-256 checksums kept in a manifest in the repository; they live in `schemas/nist/`, apart from the OSCAL4Rail constraints. A version upgrade is a deliberate commit that changes the tag and the checksums. Building the schemas from the metaschema is the documented fallback. The `oscal-version` an artifact declares is reported against the pin, not enforced. |
| **Relations** | refined-by [ADR-023](./ADR-023-nist-metaschema-name-constraints.md) |
| **Affected** | `tools/fetch_oscal_schemas.py`, `schemas/nist/manifest.json`, `schemas/nist/`, `tools/validate.py`, the CI |
| **Deciders** | Jens Grote |
| **Date** | 2026-09-29 |
| **Last review and reviewer** | n/a (restructured 2026-12-18, #131; the earlier form is in the Git history; the criteria and the Pugh matrix are a reconstruction for the decider to review) |
| **Issue** | [#32](https://github.com/OpenRailAssociation/oscal4rail/issues/32), [#131](https://github.com/OpenRailAssociation/oscal4rail/issues/131) |

## Decision and rationale

**D1. The NIST schemas are retrieved as release assets of one pinned tag.** A tool downloads the
official `oscal_<model>_schema.json` of the configured release tag and verifies each file against a
SHA-256 checksum stored in a manifest. Reason: NIST no longer tracks schemas in the Git repository
but publishes them as release assets (C1, C3); a manual copy drifts (C5). The tool is
`tools/fetch_oscal_schemas.py` (the original text names it `tools/fetch-oscal-schemas`, to be
implemented in WP1); since ADR-023 it also retrieves the resolved metaschema modules.

**D2. The NIST schemas are kept apart from the OSCAL4Rail constraints.** `schemas/nist/` holds what
is fetched, `schemas/oscal4rail/` the additive constraints. Reason: Framework ≠ Content
([ADR-007](./ADR-007-tooling-foundation.md)); the NIST base is never edited.

**D3. The version is pinned in one place and upgraded deliberately.** The manifest holds the tag and
the checksums; an upgrade changes them in a reviewed commit. CI always validates against the pinned
version. Reason: one source of truth for the version (resolves #32).

**D4. The declared `oscal-version` is reported, not enforced.** An artifact declares its own version;
catalogs of a cascade may be written for different OSCAL versions. The validator checks every artifact
against the pinned schema and reports a different declaration ([ADR-013](./ADR-013-validator-consolidation.md), #124).

**D5. Building from the metaschema is the fallback.** `make schemas` from the NIST source is documented
as an audit and fallback path.

The detailed decision and the version policy as recorded follow below.

**Alternative A as standard path.** OSCAL4Rail retrieves the NIST base schemas via a
tool `tools/fetch-oscal-schemas` (implementation in WP1), which:

1. reads a **configured OSCAL release tag** (Default: current stable, currently `v1.2.3`);
2. downloads the official `oscal_<model>_schema.json` from the release;
3. verifies each file against a **stored SHA256 checksum** (manifest in repo);
4. places the schemas in a `schemas/nist/` directory, **clearly separated** from the additive
   OSCAL4Rail Constraints Layer (`schemas/oscal4rail/`).

**Alternative B (`make schemas`) is documented as an audit/fallback path** in case assets are
ever unavailable or a from-source verification is needed.

### OSCAL Version Policy (resolves Issue #32)

- **Rolling against an explicit release tag**, not against `main`/`develop`.
- The target tag is at **one** place (manifest: tag + SHA256 per model) — Single Source of Truth.
- A version upgrade is a conscious, traceable commit (bump tag, update checksums,
  run Change Engine against own catalogs).
- The `oscal-version` field is the artifact's own declaration, one per catalog. It need not equal the
  pinned tag: catalogs of a cascade may be written for different OSCAL versions (an upstream catalog of
  another owner keeps its version). The validator checks every artifact against the pinned schema and
  reports a deviation (ADR-013).
- CI validates against the pinned version always.

## Context and problem

A core goal of the OSCAL4Rail Foundation is: **The Base Schema must always be retrievable
from the current NIST-OSCAL versions** — not
stored as a manually copied, drifting hand copy in the repo.

The current state confirms the problem: The schemas stored in the SSOT
(`schemas/oscal-catalog.json` etc.) declare `oscal-version` **1.1.3**, although
documentation and ADR-007 assumed 1.2.1. A manual copying process demonstrably
leads to version drift and inconsistency.

Facts (verified 2026-09-29):

1. **NIST no longer tracks schemas in the Git repo.** Since `v1.1.0` artifacts
   (schemas, converters) are *no longer* versioned, but **generated as release assets**
   ([OSCAL build/README](https://github.com/usnistgov/OSCAL/blob/main/build/README.md):
   *"As of v1.1.0, artifacts are no longer tracked in the OSCAL git repository. Instead
   artifacts are generated as part of a release."*).
2. **OSCAL is generated from a metaschema.** JSON Schema (Draft-07) and XSD are generated
   deterministically from the metaschema modules
   ([NIST/CSRC](https://csrc.nist.gov/Projects/open-security-controls-assessment-language/oscal-tools-and-metaschemas):
   *"OSCAL Schemas are generated using Metaschema modeling language."*).
3. **Each release delivers ready, verified JSON schema assets** with SHA256 checksum, e.g.
   for v1.2.3 (release 2026-08-07): `oscal_catalog_schema.json`, `oscal_profile_schema.json`,
   `oscal_assessment-results_schema.json`, `oscal_assessment-plan_schema.json`,
   `oscal_component-definition_schema.json`, `oscal_mapping_schema.json` under the pattern
   `https://github.com/usnistgov/OSCAL/releases/download/<tag>/oscal_<model>_schema.json`.
   Live test of the catalog asset for v1.2.3: HTTP 200 (verified).
4. **Current stable is v1.2.3** (patch release, focus Security/Dependencies/Build),
   successor to v1.2.2 and v1.2.1.

## Purpose

We make this decision in order to

- make the base schema retrievable, exactly versioned, from the official NIST source,
- exclude version drift such as the 1.1.3 finding,
- keep the toolchain minimal.

## Constraints and decision criteria

### Constraints

- The framework tools are minimal and portable ([ADR-007](./ADR-007-tooling-foundation.md)): no Java,
  Maven or NodeJS in the standard path.
- The NIST schemas are not edited.

### Decision criteria

| ID | Criterion | Weight | Definition |
|---|---|---|---|
| K1 | Reproducible and exactly versioned | 3 | the same tag gives the same schema, checked by checksum |
| K2 | Minimal stack | 3 | no build toolchain beyond Python |
| K3 | Independent of the release assets | 1 | works if NIST ever stops publishing assets |
| K4 | Effort per upgrade | 2 | work to move to a new OSCAL version |

## Alternatives

| Alternative | Advantages | Disadvantages | Assessment |
|---|---|---|---|
| **A. Retrieve release assets with SHA-256 verification** | no build stack; tag and checksum pin the version | trusts the NIST release assets (mitigated by checksum and official source) | **chosen** |
| B. Build the schemas from the metaschema (`make schemas`) | full from-source reproducibility | heavy build stack; slower | the fallback |
| C. Manual copy in the repository (status quo before, datum) | no tool | drifts; the 1.1.3 finding | the reference of the Pugh matrix |

The detailed assessment of A and B follows below.

### Pugh matrix

Datum: **C**, the manual copy. `+` better, `S` same, `-` worse than the datum; the weighted sum is the
sum of the weights of the `+` minus the sum of the weights of the `-`.

| Criterion | Weight | C (datum) | A | B |
|---|---|---|---|---|
| K1 Reproducible and exactly versioned | 3 | S | + | + |
| K2 Minimal stack | 3 | S | S | - |
| K3 Independent of the release assets | 1 | S | S | + |
| K4 Effort per upgrade | 2 | S | + | - |
| **Weighted sum** | | **0** | **+5** | **-1** |

Reading and limits:

- **Reconstruction.** A and B and their assessment are from the original record; C is the state the
  record describes as the problem. The criteria and the scores were assembled on 2026-12-18 to make
  the reasoning visible; they were not the basis of the decision. The decider reviews them.
- **Sensitivity.** With K2 weighted 1, B reaches +1 and A stays at +5. A stays first.
- For A and C, K3 is `S`: in both, the schemas once retrieved are kept in the repository.

### Alternative A: Retrieve release assets (curl + SHA256-verify)

A lean tool pulls the official `oscal_<model>_schema.json` per configured release tag and verifies them against stored SHA256 checksums.

- (+) No build stack (no Maven/NodeJS/Java/Saxon/libxml)
- (+) Deterministic: tag + checksum pin exact schema version
- (+) Matches tech stack principle "minimal, portable, inspectable"
- (−) Trusts NIST release assets (mitigated by checksum + official source)

### Alternative B: Build schemas locally from metaschema (`make schemas`)

`git checkout <tag> --recurse-submodules` + `make schemas` generates schemas from source.

- (+) Full from-source reproducibility
- (−) Heavy build stack (Maven, NodeJS, libxml, Java/Saxon) — contradicts "minimal, portable"
- (−) Higher maintenance burden, slower

## Consequences

### Positive
- Schema always reproducible and exactly versioned retrievable (core goal met)
- No heavy build stack in standard case
- Version drift (like the 1.1.3 finding) is structurally excluded
- Clear separation NIST base vs. O4R constraints (Framework ≠ Content, ADR-007)

### Negative / Risks
- Dependency on availability of NIST release assets (mitigated: checksums + fallback B)
- Checksum manifest must be maintained on every version bump (conscious, documented)

### Actions (as recorded)

1. WP1: Implement `tools/fetch-oscal-schemas` (path A) incl. SHA256 manifest for `v1.2.3`.
2. WP1: Separate `schemas/nist/` (fetched) and `schemas/oscal4rail/` (constraints); replace old
   `schemas/oscal-*.json` (1.1.3).
3. WP2: Validator reports the declared `oscal-version` against the pinned tag (reported, not enforced, ADR-013).
4. Document `make schemas`-fallback in `docs/how-to/`.

Status on 2026-12-18: actions 1 to 3 are done (`tools/fetch_oscal_schemas.py`, run with
`--verify-only` in CI; `schemas/nist/` and `schemas/oscal4rail/` separated; the declared version
reported by the validator). Action 4 is **not done**: no how-to describes the `make schemas` fallback. It is recorded as
technical debt TD-9 for after 1.0 (`docs/arc42.md` §11).

**Review trigger.** NIST stops publishing release assets, or changes how the metaschema is published.

## References

- [OSCAL Releases](https://github.com/usnistgov/OSCAL/releases) — versioned schema assets + SHA256
- [OSCAL build/README](https://github.com/usnistgov/OSCAL/blob/main/build/README.md) — artifacts generated as release, `make schemas`
- [NIST/CSRC OSCAL Tools & Metaschemas](https://csrc.nist.gov/Projects/open-security-controls-assessment-language/oscal-tools-and-metaschemas)
- [oscal-cli](https://github.com/usnistgov/oscal-cli) — can generate schemas from metaschema (Alternative B, reference)
- Related: Issue #32 (OSCAL Version Upgrade Strategy), [ADR-007](./ADR-007-tooling-foundation.md)
