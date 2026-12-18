# ADR-012: Canonical Serialization — YAML Leading, JSON/XML Generated via OSCAL Tools

| Field | Entry |
|---|---|
| **ADR number** | 012 |
| **Status** | Accepted |
| **Summary of the decision** | YAML is the one canonical serialization of every OSCAL4Rail artifact and the only one edited or reviewed by hand; JSON and XML are generated with the official OSCAL tools and never maintained. Schemas stay JSON Schema. Language is carried by metadata and directory, never by the file extension. Since 2026-11-10 the rule also covers the outputs of the framework tools: their machine-readable form is YAML, a human-readable companion is Markdown. |
| **Relations** | amends [ADR-013](./ADR-013-validator-consolidation.md); refined-by [ADR-027](./ADR-027-nist-metaschema-check-and-known-upstream-findings.md) |
| **Affected** | Every artifact; the reports of `tools/validate.py` and the other tools; `CONTRIBUTING.md` |
| **Deciders** | Jens Grote |
| **Date** | 2026-10-16; amended 2026-11-10 |
| **Last review and reviewer** | n/a (restructured 2026-12-18, #131; the earlier form is in the Git history; the weighted Pugh matrix of the main decision is a reconstruction for the decider to review) |
| **Issue** | [#131](https://github.com/OpenRailAssociation/oscal4rail/issues/131) |

## Decision and rationale

**D1. YAML is canonical.** It is the single source of truth and the only serialization edited or
reviewed by hand. Reason: owner readability and `git diff` readability, the core of verifiability by
design (point 1 below).

**D2. JSON and XML are generated with the official OSCAL tools.** No own converter. Reason: conversion
is solved by NIST tools ([ADR-007](./ADR-007-tooling-foundation.md)); since
[ADR-027](./ADR-027-nist-metaschema-check-and-known-upstream-findings.md) the round trip is checked, and the
converted files are not a verbatim source (three documented normalisations).

**D3. Schemas stay JSON Schema; language is never in the file extension** (points 3 and 4 below).

**D4. Tool outputs follow the same rule** (amendment of 2026-11-10, point 5 below): YAML for the
machine-readable report, Markdown for the human-readable companion.

### Decision as recorded (2026-10-16, amended 2026-11-10)

**Adopt a single canonical serialization and generate the others.**

1. **YAML is the canonical, leading serialization** for all OSCAL4Rail instance
   artifacts (catalogs, and later profiles, mappings, assessment results). It is the
   SSOT and the only serialization edited or reviewed by hand.
   - Rationale: YAML wins on owner readability and `git diff` readability — which is
     exactly the project's "verifiability by design" core. The PoC and the current
     repo already live this.
2. **JSON and XML are generated, never hand-maintained.** They are produced on demand
   from the canonical YAML using the **official OSCAL tools** — `oscal-cli convert`
   for serialization conversion, `compliance-trestle` for authoring/validation/profile
   resolution. We do not write a custom converter (consistent with ADR-007: build on
   existing tooling, do not reinvent).
3. **Schemas stay JSON Schema** (Draft-07, ADR-008). One schema validates all three
   serializations because they share the same model.
4. **Language is never carried by the file extension.** For OSCAL artifacts, the
   language lives in `metadata/props[name="language"]` and the directory level
   `catalogs/<regulation>/<lang>/` — see `docs/reference/catalog-format.md` §4, §8.
   The `.en`/`.de` filename suffix convention applies **only to prose docs**
   (Markdown), not to OSCAL artifacts or schemas.
5. **Tool-generated outputs follow the same canonical rule (amended 2026-11-10).**
   Where a framework tool emits a machine-readable report or output (e.g. the
   `tools/validate.py` validation report), the machine-readable serialization is
   **YAML** — the one leading format — never a second machine format such as JSON.
   A human-readable companion is **Markdown** (`<name>.validation.md`); the
   machine-readable report is **YAML** (`<name>.validation.yaml`). This keeps the
   intent "always one machine format" true for the framework's own outputs, not only
   for instance artifacts, and avoids silently mixing JSON and YAML. Rationale:
   consistency (one format to read and diff) and Goodhart protection — the framework
   must practise the single-format rule it specifies. Schemas remain JSON Schema
   (point 3): that is the standard's own format, not a serialization choice.

#### Scope note (Framework ≠ Content, ADR-007)

This ADR fixes the *mechanism* (which serialization leads, which tool converts). It
does not change any catalog content.

**The framework stays a framework.** This canonical-serialization rule binds the
*framework's own* artifacts and outputs only. How an implementing organization
serializes *its* artifacts is left to that organization: JSON, XML and YAML are
equally valid there (OSCAL's three interchangeable serializations). The framework
neither requires nor privileges one for consumers; "YAML is canonical" is an internal
convention for what OSCAL4Rail itself authors and ships, not a restriction on use.

**Framework verification tools always work with YAML.** The framework's own tools
(`tools/validate.py`, `tools/change.py`, `tools/generate_doc.py`) treat YAML as their
canonical working and output serialization — generated machine-readable output is YAML
(`*.validation.yaml`, change notifications), human-readable output is Markdown. A tool
MAY *read* input in JSON/XML (consumer freedom, above), but its own working/output
format is YAML. A third-party NIST reader that requires JSON internally (e.g.
`compliance-trestle`) is an external tool, not a framework output; converting to JSON
to feed it is that tool's implementation detail, not a framework serialization.

## Context and problem

### Problem statement

OSCAL defines a single information model with **three interchangeable serializations**
— XML, JSON, and YAML — that are convertible into one another without loss. The
project must decide how it carries catalogs (and later profiles, mappings,
assessments) in the repository:

- **either** maintain the same content word-for-word in all three serializations, or
- **choose one leading (canonical) serialization** and generate the other two.

This is the same class of problem already decided for the base schemas in
[ADR-008](./ADR-008-reproducible-schema-acquisition.md): a hand-maintained copy
drifts. Maintaining three parallel serializations of every catalog would multiply
that risk by three and break the Single Source of Truth principle — the very
problem OSCAL4Rail exists to solve (silent drift, Goodhart's law: "it's
machine-readable" must not replace fidelity to a single source of truth).

#### Facts (verified 2026-10-16)

1. **An earlier internal proof of concept used YAML as the leading format**, with JSON
   only as an occasional second representation: 46 YAML files vs. 3 JSON, some catalogs
   with a parallel `.json`. No XML was used. (Inspected 2026-10-16.)
2. **The framework repo is already YAML-leading.** The only catalog,
   `catalogs/bs-ki/de/bs-ki-de.yaml`, is YAML; the fetched NIST schemas are JSON
   (ADR-008); `schemas/oscal4rail/` (constraints schema, #3) is JSON Schema.
3. **A lossless serialization roundtrip holds for BS-KI.** A model-level roundtrip
   YAML → JSON → YAML on `bs-ki-de.yaml` is identity (`YAML==JSON==YAML` all true,
   9 controls preserved). This is a principle proof via PyYAML/json, not the
   production tool.
4. **The official OSCAL tool validates the catalog.** `compliance-trestle v5.2.0`
   (OSCAL 1.2.1) imports the YAML natively and reports, verbatim:
   `VALID: Model … passed the Validator to confirm the model passes all registered
   validation tests.` `trestle` reads/writes YAML natively and has **no** `convert`
   subcommand.
5. **Serialization conversion is a NIST-provided, solved problem.** OSCAL schemas
   and converters are generated deterministically from the metaschema; the NIST
   `oscal-cli convert` command converts between XML/JSON/YAML. (See ADR-008 facts
   1–2 and NIST OSCAL tooling.)

#### Not yet verified

- `oscal-cli convert` (Java-based) was **not** executed locally (tool not
  installed). The lossless YAML↔JSON↔XML conversion via `oscal-cli` is therefore
  asserted from NIST documentation and the model-level roundtrip, not yet
  demonstrated end-to-end in this repo. Tracked for CI (#5 / later #14).

## Purpose

We make this decision in order to

- keep one source per artifact,
- keep a change readable for the owner in one diff,
- practise the single-format rule in the framework's own outputs.

## Constraints and decision criteria

### Constraints

- The NIST models define all three serializations; one schema validates all of them (point 3 below).
- The owner verifies what they read; a form they do not read is not a verified form.

### Decision criteria

| ID | Criterion | Weight | Definition |
|---|---|---|---|
| K1 | Single source of truth | 3 | one editable form per artifact |
| K2 | One readable diff | 3 | a change shows once, in a form the owner reads |
| K3 | Nothing own to build | 2 | conversion by existing tools |
| K4 | Convenient for consumers | 1 | a consumer gets JSON or XML without a step |

The choice of the canonical format among YAML, JSON and XML is recorded below as it was made.

## Alternatives

| Alternative | Advantages | Disadvantages | Assessment |
|---|---|---|---|
| A. Maintain all three serializations word-for-word (datum) | every form readable without a tool | three sources; every change three times; drift | the reference of the Pugh matrix |
| **B. One canonical serialization, the others generated by OSCAL tools** | one source; nothing to build; one diff | a consumer runs the converter | **chosen** |
| C. One canonical serialization, the others generated by an own converter | one source; full control | code to build and keep in step with OSCAL | not chosen (ADR-007) |

Alternative C is a reconstruction; A and B are assessed in detail below.

### Pugh matrix

Datum: **A**, all three maintained. `+` better, `S` same, `-` worse than the datum; the weighted sum is the sum of the weights of the `+` minus the sum of the weights of the `-`.

| Criterion | Weight | A (datum) | B | C |
|---|---|---|---|---|
| K1 Single source of truth | 3 | S | + | + |
| K2 One readable diff | 3 | S | + | + |
| K3 Nothing own to build | 2 | S | S | - |
| K4 Convenient for consumers | 1 | S | - | - |
| **Weighted sum** | | **0** | **+5** | **+3** |

Reading and limits:

- **Reconstruction.** The alternatives and their assessment are from the original record; the weights and the scores were assembled on 2026-12-18 to make the reasoning visible. They were not the basis of the decision. The decider reviews them. Alternative C is added by the reconstruction.
- **Sensitivity.** With K3 weighted 1, C reaches +4 and B stays at +5. B stays first.

### The alternatives in detail

#### Alternative A: Maintain all three serializations word-for-word
- (+) All three forms visible directly in the repo, no tool needed to read any.
- (−) **Breaks SSOT** — three independently editable sources that must stay identical.
- (−) Every change edits 3 files, 3 reviews; `git diff` shows each change three times,
  making owner verification *harder*, not easier.
- (−) Drift is a question of *when*, not *if* (same failure mode as ADR-008).

#### Alternative B: One canonical serialization + generated others (CHOSEN)
- (+) SSOT preserved; one source, two generated artifacts.
- (+) Conversion is a solved NIST problem — nothing to build, just invoke.
- (+) `git diff` stays unambiguous → owner verification remains feasible.
- (−) A consumer who needs XML/JSON must run the converter (one command) if the
  generated artifact is not committed.
- (−) Generated artifacts must be produced reproducibly (CI) or they go stale.

#### Choice of canonical format (Pugh, reference = YAML)

| Criterion | YAML | JSON | XML |
|---|---|---|---|
| Owner readability (verbatim check) | + | S | − |
| Diff readability (`git diff`) | + | S | − |
| Schema/tooling (JSON Schema Draft-07 native) | S | + | − |
| PoC practice / lived | + | S | − |
| NIST convertibility to the other two | S | S | S |

YAML leads on the two criteria that *are* the project's USP (readability, diff).

## Consequences

### Consequences as recorded

#### Positive
- One source of truth per artifact; `git diff` stays meaningful for owner sign-off.
- No custom converter to maintain; conversion delegated to official OSCAL tooling.
- Every OSCAL4Rail YAML remains valid OSCAL (trestle VALID, verified) and thus
  convertible to JSON/XML by standard tools.
- Consistent with ADR-007 (tooling foundation) and ADR-008 (reproducible, pinned).

#### Negative / Risks
- Generated JSON/XML can go stale unless regenerated in CI (follow-up: #5/#14).
- `oscal-cli` is Java-based → an extra runtime dependency when XML/JSON output is
  needed; `trestle` (Python) covers authoring/validation but not conversion.
- The end-to-end `oscal-cli convert` roundtrip in this repo is still **to be
  verified** (see "Not yet verified").

Status on 2026-12-18: the round trip is checked by `tools/oscal_cli_check.py roundtrip`
([ADR-027](./ADR-027-nist-metaschema-check-and-known-upstream-findings.md), TD-3 resolved); it is not an
identity, the XML export changes typography in markup. `CONTRIBUTING.md` states the serialization rule.

### Follow-ups (as recorded)

- Verify `oscal-cli convert` YAML→JSON→XML→YAML roundtrip on BS-KI (identity check),
  then record the exact command in `docs/` and wire it into CI (#5 → #14).
- State the serialization/conversion rule in `CONTRIBUTING.md` and `README.md`.

**Review trigger.** NIST changes the conversion tools or a serialization, or an owner needs to review a form other than YAML.

## References

- [NIST OSCAL serializations](https://pages.nist.gov/OSCAL/learn/concepts/layer/), [`oscal-cli`](https://github.com/metaschema-framework/oscal-cli)
- [ADR-007](./ADR-007-tooling-foundation.md), [ADR-008](./ADR-008-reproducible-schema-acquisition.md),
  [ADR-013](./ADR-013-validator-consolidation.md), [ADR-027](./ADR-027-nist-metaschema-check-and-known-upstream-findings.md)

