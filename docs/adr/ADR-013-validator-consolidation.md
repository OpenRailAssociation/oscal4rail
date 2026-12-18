<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# ADR-013: Consolidated Validator (Two-Pass, Auto-Mapped O4R Constraints, Report Beside the File)

| Field | Entry |
|---|---|
| **ADR number** | 013 |
| **Status** | Accepted |
| **Summary of the decision** | The framework has one validator, `tools/validate.py`, that gives one pass or fail per artifact in two passes: the pinned NIST schema of the detected model, then, with `--strict`, the OSCAL4Rail constraints mapped by model. A model without an OSCAL4Rail schema is skipped and the skip is reported. The declared `oscal-version` is compared with the pin and reported, not enforced. Every run can write a report beside the file, in Markdown and YAML, and fails with a non-zero exit code. |
| **Relations** | amended-by [ADR-012](./ADR-012-canonical-serialization.md); refined-by [ADR-023](./ADR-023-nist-metaschema-name-constraints.md) |
| **Affected** | `tools/validate.py`, `schemas/oscal4rail/`, the CI |
| **Deciders** | Jens Grote |
| **Date** | 2026-10-20; amended 2026-11-10 |
| **Last review and reviewer** | n/a (restructured 2026-12-18, #131; the earlier form is in the Git history; the alternatives, the weights and the Pugh matrix are a reconstruction for the decider to review) |
| **Issue** | [#5](https://github.com/OpenRailAssociation/oscal4rail/issues/5), [#42](https://github.com/OpenRailAssociation/oscal4rail/issues/42), [#124](https://github.com/OpenRailAssociation/oscal4rail/issues/124), [#131](https://github.com/OpenRailAssociation/oscal4rail/issues/131) |

## Decision and rationale

**D1. One validator, two passes.** Pass 1 checks the pinned NIST schema of the detected model; pass 2,
with `--strict`, checks the OSCAL4Rail constraints mapped by model. Reason: the constraint schemas are
standalone and do not reference the NIST schema (#3), so both passes are needed for one result.

**D2. A model without an OSCAL4Rail schema is skipped and reported.** The skip does not fail the run.
Reason: coverage gaps stay visible without blocking (point 2 below). A strict coverage mode
(`--require-o4r`) is deferred (#42).

**D3. The declared `oscal-version` is reported, not enforced** (#124, point 3 below).

**D4. A report beside the file, Markdown and YAML, from one run** (point 4 below, amended by
[ADR-012](./ADR-012-canonical-serialization.md) from JSON to YAML).

**D5. A full run report and a non-zero exit code on failure** (points 5 and 6 below).

### Decision as recorded (2026-10-20, amended 2026-11-10)

A single consolidated `tools/validate` with the following behaviour:

1. **Two-pass validation.** Pass 1: NIST base schema (by detected model). Pass 2: the
   OSCAL4Rail constraints, **auto-mapped by model** (`catalog` → catalog constraints,
   `profile` → cascade constraints), enabled with `--strict`.
2. **Skip-and-report for models without an O4R schema.** When no O4R schema applies, the
   O4R pass is **skipped**, not failed. The skip is **recorded in the report** so coverage
   gaps are observable (no silent drift). A skip keeps the exit code at `0`.
3. **`oscal-version` compared against the pinned tag** (ADR-008), read from
   `schemas/nist/manifest.json`: **reported, not enforced, by decision (#124)**.
   The `oscal-version` is declared per catalog, not per control, and catalogs of a cascade may be
   written for different OSCAL versions: an upstream catalog of another owner keeps the version it
   was published in (for example the BSI Grundschutz++ catalogs declare 1.1.3), while the framework
   validates against the pinned schema. A mismatch is a recorded report finding; it does **not**
   fail the run, also not under `--strict`. If an artifact uses a construct that the pinned schema
   does not know, it fails the NIST pass for that reason.
4. **Report beside the validated file**, in **both** Markdown (human-readable) and YAML
   (machine-/agent-readable), generated from one run: `<file>.validation.md` and
   `<file>.validation.yaml` in the same directory as the validated artifact.
   *(Amended 2026-11-10: originally JSON / `<file>.validation.json`; changed to YAML to
   follow the canonical-serialization rule for tool-generated outputs,
   [ADR-012](./ADR-012-canonical-serialization.md) Decision point 5.)*
5. **Full run report** (NIST pass + O4R pass + skips + `oscal-version` check), not only the
   gaps — for traceability.
6. **Non-zero exit on failure**, clear messages (CI-ready).

#### Consciously deferred to a future release

- **`--require-o4r` (strict coverage mode).** A flag that turns a skipped O4R pass into a
  failure is out of scope here. For now, models without an O4R schema pass with a recorded
  skip. Tracked for a future release in
  [#42](https://github.com/OpenRailAssociation/oscal4rail/issues/42); not on a v0.x milestone.

#### Out of scope here (tracked elsewhere)

- The cross-field invariant "chapter encoded in a control `@id` equals its `source-chapter`
  prop" (`catalog-format.md` §2), which JSON Schema cannot express, is noted in
  `schemas/README.md` as validator work. Whether it ships in #5 or a follow-up is decided in
  #5, not pre-empted here.

## Context and problem

### Problem statement

The framework needs **one** validator that gives a single, CI-usable pass/fail for an
OSCAL4Rail artifact. Two concerns must be checked together:

1. structural validity against the pinned NIST OSCAL base schema
   ([ADR-008](./ADR-008-reproducible-schema-acquisition.md): single pinned version via
   `schemas/nist/manifest.json`), and
2. the additive OSCAL4Rail constraints
   (`schemas/oscal4rail/`, authored in the project — Framework ≠ Content,
   [ADR-007](./ADR-007-tooling-foundation.md)).

`schemas/README.md` already fixes the mechanism: the O4R constraint schemas are
**standalone** Draft-07 schemas that deliberately do **not** `$ref` the NIST schema
(Variant A, [#3](https://github.com/OpenRailAssociation/oscal4rail/issues/3)). Validation is
therefore a **two-pass** process. This ADR records the consolidation decisions for the
validator itself ([#5](https://github.com/OpenRailAssociation/oscal4rail/issues/5)).

#### Facts (verified 2026-10-20)

1. The repo contains **one** `tools/validate.py` (NIST pass only); the "two duplicate
   validate.py" premise in #5 no longer holds.
2. Two O4R constraint schemas exist, each applicable to exactly one model:
   `oscal4rail-catalog-constraints.schema.json` (→ `catalog`) and
   `oscal4rail-profile-cascade-constraints.schema.json` (→ `profile`).
3. Models without an O4R schema today: `assessment-results`, `component-definition`,
   `mapping`.
4. The pinned OSCAL version is the single source of truth in
   `schemas/nist/manifest.json` (`oscal_version: 1.2.3`); every artifact is validated against it.
   An artifact declares its own `oscal-version` (Decision point 3).

## Purpose

We make this decision in order to

- give CI one pass or fail per artifact,
- make visible which artifacts the OSCAL4Rail constraints did not check,
- keep a durable, readable record of every validation.

## Constraints and decision criteria

### Constraints

- The OSCAL4Rail constraint schemas are standalone Draft-07 schemas that do not reference the NIST
  schema (#3).
- The validator is part of the lightweight Python core ([ADR-007](./ADR-007-tooling-foundation.md)).

### Decision criteria

| ID | Criterion | Weight | Definition |
|---|---|---|---|
| K1 | One result per artifact | 3 | CI reads one pass or fail |
| K2 | Coverage visible | 3 | an unchecked model is reported, not silent |
| K3 | Minimal, inspectable | 2 | one Python tool on `jsonschema` |
| K4 | Does not block where no constraint exists | 2 | a model without OSCAL4Rail schema still passes the NIST check |

## Alternatives

| Alternative | Advantages | Disadvantages | Assessment |
|---|---|---|---|
| A. Separate validators per pass, each with its own result (datum) | simple to build | two results; skips invisible | the reference of the Pugh matrix |
| **B. One validator, two passes, skip-and-report** | one result; gaps visible | without `--require-o4r` a project cannot enforce full coverage | **chosen** |
| C. One validator that fails every model without an OSCAL4Rail schema | full coverage enforced | blocks every assessment-results, component-definition and mapping at the time | deferred as `--require-o4r` (#42) |
| D. Validation with compliance-trestle only | no own code | no OSCAL4Rail constraints; based on OSCAL 1.2.1 | a cross-check ([ADR-007](./ADR-007-tooling-foundation.md)) |

The original record states the chosen behaviour; A, C and D are a reconstruction from its text.

### Pugh matrix

Datum: **A**, separate validators. `+` better, `S` same, `-` worse than the datum; the weighted sum is the sum of the weights of the `+` minus the sum of the weights of the `-`.

| Criterion | Weight | A (datum) | B | C | D |
|---|---|---|---|---|---|
| K1 One result per artifact | 3 | S | + | + | + |
| K2 Coverage visible | 3 | S | + | + | - |
| K3 Minimal, inspectable | 2 | S | S | S | - |
| K4 Does not block where no constraint exists | 2 | S | S | - | S |
| **Weighted sum** | | **0** | **+6** | **+4** | **-2** |

Reading and limits:

- **Reconstruction.** The original record names no alternatives; A, C and D, the weights and the scores
  were assembled on 2026-12-18 from its text to make the reasoning visible. They were not the basis of
  the decision. The decider reviews them.
- **Sensitivity.** With K4 weighted 1, C reaches +5 and B stays at +6. When every model has an
  OSCAL4Rail schema, K4 no longer separates B and C; that is the review trigger for #42.

## Consequences

**Status on 2026-12-18.** Facts 2 and 3 of the context no longer hold: `schemas/oscal4rail/` has
constraint schemas for catalogs, cascade and projection profiles, profile bases, contexts, rule-sets,
change reports and assessment results. The validator also has `--foreign` (an upstream artifact,
NIST pass only), `--draft` ([ADR-026](./ADR-026-owner-approval-in-the-artifact.md)), `--previous`
(publication check of a rule-set) and `--nist-names` ([ADR-023](./ADR-023-nist-metaschema-name-constraints.md)).
The invariant "chapter in the ID equals `source-chapter`" is checked (contract register CAT-03).
`--require-o4r` is not implemented (#42, open, milestone v1.0.0).

### Consequences as recorded

#### Positive
- One inspectable, dependency-lean validator (tech-stack principle: `jsonschema`, Draft-07).
- Coverage gaps are **visible** (reported), not hidden, observability by design.
- CI gets a single pass/fail plus a durable per-file report in two formats (one run → MD + YAML).

#### Negative / Risks
- Without `--require-o4r`, a project cannot yet *enforce* that every artifact is O4R-checked;
  it can only *see* the gaps in the report. Mitigation: #42 (future release).

**Review trigger.** Every model the framework uses has an OSCAL4Rail constraints schema (then decide `--require-o4r`, #42), or the NIST metaschema constraints become part of the standard check.

## References

### Sources

- [#5](https://github.com/OpenRailAssociation/oscal4rail/issues/5) — Consolidate the validator (this work)
- [#42](https://github.com/OpenRailAssociation/oscal4rail/issues/42) — `--require-o4r` (deferred, future release)
- [#3](https://github.com/OpenRailAssociation/oscal4rail/issues/3) — two-pass constraint design (Variant A)
- [ADR-007](./ADR-007-tooling-foundation.md) — lightweight Python core; Framework ≠ Content
- [ADR-008](./ADR-008-reproducible-schema-acquisition.md) — pinned OSCAL version, `oscal-version` policy
- `schemas/README.md` — two-pass mechanism, constraint layer
