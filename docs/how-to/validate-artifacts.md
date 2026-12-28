# How-To: Validate OSCAL4Rail Artifacts

Validate a catalog, profile, mapping or assessment with a single command that
gives one CI-usable pass/fail. See [ADR-013](../adr/ADR-013-validator-consolidation.md)
for the design decisions behind the validator.

The commands below use the BS-KI catalog of this repository as sample input. It is a
historical proof of concept, not a reference catalog and not a conformance subject
([README](../../catalogs/bs-ki/README.md)); do not take it as the model of a
conforming catalog.

## What the validator checks

It runs **two passes** (see [`schemas/README.md`](../../schemas/README.md)):

1. **NIST base schema** (always): structural validity against the pinned NIST
   OSCAL schema for the detected model (`schemas/nist/`, pinned via
   `manifest.json`, [ADR-008](../adr/ADR-008-reproducible-schema-acquisition.md)).
2. **OSCAL4Rail constraints** (with `--strict`): the additive railway
   conventions (`schemas/oscal4rail/`), **auto-mapped by artifact subtype**:
   `catalog` → catalog constraints, `profile` → cascade constraints,
   `rule-set` → rules constraints, change report → change constraints.

The subtype is the detected model, refined for `mapping-collection`, which
carries two kinds of artifact:

- a **change report** (ADR-019) is recognised by the mapping-level marker prop
  `o4r-artifact: change-report` and checked against the change constraints;
- any other mapping is an ordinary **control mapping** (e.g. company subset →
  ISO 27001). It has no O4R constraint schema, so only the NIST pass applies.

Subtypes without an O4R schema (e.g. `assessment-results`,
`component-definition`, `control-mapping`) skip the second pass. The skip is
recorded in the report. A skip does not fail the run.

**Foreign OSCAL (`--foreign`).** The cascade references upstream catalogs that
are valid OSCAL but not OSCAL4Rail artifacts (they do not follow the catalog
conventions and are not meant to). Declare them with `--foreign`: the NIST pass
runs, the O4R pass is skipped, and the report states that only the NIST base
schema was applied.

```bash
python3 tools/validate.py --strict --foreign examples/upstream/bsi/_fetched/*-catalog.json
```

The validator also compares the artifact's `oscal-version` against the pinned
tag. This is reported, not enforced (ADR-013). A mismatch is a report finding,
not a failure. The version is declared per catalog and may differ between catalogs, for
example when a cascade references an upstream catalog written for another OSCAL version.

## Usage

```bash
# NIST pass only
python3 tools/validate.py examples/rules/example-catalog.yaml

# both passes (NIST + OSCAL4Rail constraints)
python3 tools/validate.py --strict examples/rules/example-catalog.yaml

# validate several files; suppress the per-file stdout summary
python3 tools/validate.py --strict --quiet catalogs/**/*.yaml

# do not write report files (stdout summary only)
python3 tools/validate.py --strict --report none examples/rules/example-catalog.yaml

# a draft before the owner's approval: a missing approval is a note, not an error (ADR-026)
python3 tools/validate.py --strict --draft catalogs/<regulation>/<lang>/<name>.yaml

# publication check (ADR-022): no control id of the previous published version is missing
python3 tools/validate.py --strict --previous old/example-catalog.yaml examples/rules/example-catalog.yaml

# the same check for a rule set: no rule-id of the previous published version is missing or
# governs another control (ADR-018)
python3 tools/validate.py --strict --previous old/example-rules.yaml examples/rules/example-rules.yaml
```

**Exit code:** `0` if every file passes; non-zero if any NIST pass fails, or any
O4R pass fails while `--strict` is set. Skips and `oscal-version` mismatches do
not change the exit code.

## The validation report

By default the validator writes a full run report beside the validated file, in
two formats from one run:

- `<name>.validation.md` — human-readable
- `<name>.validation.yaml` — machine-/agent-readable

> These report files are generated, not versioned. The source of truth is the
> catalog plus the validator. They are excluded via `.gitignore`
> (`*.validation.md`, `*.validation.yaml`) and regenerated on demand and in CI.

### Report structure (example)

Markdown (`example-catalog.validation.md`):

```markdown
# Validation report — `example-catalog.yaml`

- **Generated:** 2026-12-28T09:58:25Z
- **Mode:** strict=True · foreign=False · require-o4r=False (deferred, #42)
- **Model:** `catalog`
- **Subtype:** `catalog`
- **Overall:** ✅ PASS

## NIST base schema (pass 1)
- Schema: `oscal-catalog.json`
- Status: ✅ pass

## OSCAL4Rail constraints (pass 2)
- Schema: `oscal4rail-catalog-constraints.schema.json`
- Status: ✅ pass

## oscal-version (reported, not enforced — ADR-013)
- Artifact: `1.2.3`
- Pinned: `1.2.3`
- Match: True
```

YAML (`example-catalog.validation.yaml`, same run):

```yaml
generated: '2026-12-28T09:58:25Z'
validator: tools/validate.py
mode:
  strict: true
  foreign: false
  require_o4r: false
result:
  file: example-catalog.yaml
  previous: null
  draft: false
  model: catalog
  subtype: catalog
  nist_pass:
    status: pass
    schema: oscal-catalog.json
    errors: []
    skipped_constraints: {}
  o4r_pass:
    status: pass
    schema: oscal4rail-catalog-constraints.schema.json
    errors: []
    reason: null
    skipped_constraints: {}
    notes: []
  oscal_version:
    artifact: 1.2.3
    pinned: 1.2.3
    match: true
    note: null
  nist_names:
    status: not-run
    errors: []
    scope: null
    reason: null
  ok: true
```

### Status values

| Field | Values | Meaning |
|-------|--------|---------|
| `nist_pass.status` | `pass` / `fail` / `error` | structural validity against the NIST schema |
| `o4r_pass.status` | `pass` / `fail` / `skipped` / `not-run` | `skipped` = no O4R schema for this model; `not-run` = `--strict` not set |
| `oscal_version.match` | `true` / `false` / `null` | `null` = artifact declares no `oscal-version`; `false` is reported, not enforced |
| `ok` | `true` / `false` | overall result (drives the exit code) |

## Optional: check the NIST constraints with oscal-cli

The NIST JSON schemas do not contain all NIST rules (allowed values, cardinality, references).
The NIST `oscal-cli` checks them. If you install it (it needs Java), run it on your artifacts
with the framework's check, which also knows the defects of the NIST metaschema itself
([ADR-027](../adr/ADR-027-nist-metaschema-check-and-known-upstream-findings.md)):

```bash
export OSCAL_CLI=/path/to/oscal-cli/bin/oscal-cli
python3 tools/oscal_cli_check.py validate catalogs/*.yaml profiles/*.yaml
python3 tools/oscal_cli_check.py roundtrip catalogs/*.yaml
```

Artifacts that are not NIST models (rule-set, change report, ...) are listed as `not checked`;
`tools/validate.py` covers them. The CI of the framework repository runs this check on its
examples; copy that job (`.github/workflows/ci.yml`, job `oscal-cli`) if you want it in your CI.

## Upgrading an artifact to 0.9

An artifact written for an earlier version fails `--strict` for the following reasons. Each
change is a breaking change of the format; the validator names the place.

| Change | What to do | Reference |
|---|---|---|
| A prop or a part whose name NIST does not define for its context has no `ns` | Add `ns: https://oscal4rail.openrailassociation.org/ns`; check with `--strict --nist-names`, which covers the closed name lists only; the complete check is `oscal-cli` ([ADR-027](../adr/ADR-027-nist-metaschema-check-and-known-upstream-findings.md)). No tool adds the `ns` for you, because it could not find every name that needs one ([ADR-023](../adr/ADR-023-nist-metaschema-name-constraints.md), consequences) | [catalog-format.md](../reference/catalog-format.md) §5, [ADR-023](../adr/ADR-023-nist-metaschema-name-constraints.md) |
| The catalog has no `cascade-level` | Declare the level of the cascade the catalog belongs to; the value is the owner's | [ADR-025](../adr/ADR-025-one-lifecycle-pattern-and-core-props.md) D6 |
| A rule-set uses `active` | Use the optional rule `status` instead | [ADR-025](../adr/ADR-025-one-lifecycle-pattern-and-core-props.md) |
| A change report has no `lifecycle`, or its props have no `ns` | Generate it again with `tools/change.py` | [change-format.md](../reference/change-format.md) |
| A version has no approval | Record the approval as a NIST `approval` action, or check the draft with `--strict --draft` | [ADR-026](../adr/ADR-026-owner-approval-in-the-artifact.md) |
| A decision record of profile B names an older `catalog-version` | Name the current catalog version | [profile-projection.md](../reference/profile-projection.md) |

## Related

- [ADR-013](../adr/ADR-013-validator-consolidation.md) — validator consolidation
- [ADR-008](../adr/ADR-008-reproducible-schema-acquisition.md) — pinned OSCAL version
- [`schemas/README.md`](../../schemas/README.md) — two-pass mechanism, constraint layer
- Issue #42 — `--require-o4r` strict coverage mode (future release)
