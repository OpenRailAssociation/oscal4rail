# Schemas

Two clearly separated layers (ADR-008, ADR-007):

```
schemas/
├── nist/          NIST OSCAL base schemas — FETCHED, never edited by hand.
│                  We DERIVE from these. Reproduced from a pinned OSCAL release
│                  via tools/fetch_oscal_schemas.py, verified against manifest.json.
│   ├── manifest.json   ← single source of truth: pinned OSCAL version + SHA256
│   └── oscal-*.json    ← normalized names (oscal-<model>.json)
│
└── oscal4rail/    OSCAL4Rail constraint schemas — OUR additive layer on top of NIST.
                   Railway conventions (stable IDs, mandatory props, applicability,
                   verbatim, language declaration). Authored here. (see #9)
```

## Why fetched, not committed as hand-copies

NIST no longer tracks schemas in git; each release publishes versioned schema
assets with SHA256. Hand-copying leads to drift — the previous state in this repo
mixed OSCAL 1.1.3 (catalog) and 1.2.1 (others). The fetch tool makes the base
schema reproducible and pinned to exactly one version.

## Usage

```bash
# fetch + verify all NIST base schemas for the pinned version
python3 tools/fetch_oscal_schemas.py

# verify existing files offline (CI)
python3 tools/fetch_oscal_schemas.py --verify-only

# bump the OSCAL version: edit oscal_version + release_tag in nist/manifest.json,
# then re-fetch and rewrite checksums, review the diff, commit
python3 tools/fetch_oscal_schemas.py --update-manifest
```

Current pinned version: see `nist/manifest.json`.

### Metaschema modules and the NIST name lists (ADR-023)

The manifest also pins the resolved NIST metaschema modules (`*_metaschema_RESOLVED.xml`,
release assets, SHA-256), fetched into `nist/metaschema/`. NIST restricts the names of props
and parts without an `ns` by closed lists in these modules; a JSON schema cannot express them.
`tools/extract_nist_names.py` generates `nist/name-lists.json` from the modules; the table is
checked in so that a version bump shows what changed, and `--check` fails if it is outdated.

```bash
python3 tools/extract_nist_names.py            # regenerate after a version bump, review the diff
python3 tools/extract_nist_names.py --check    # CI: the checked-in table matches the modules
python3 tools/validate.py --nist-names FILE    # also check the names against the lists
```

`--nist-names` checks **only** the closed name lists; the report states how many of the metaschema
constraints that covers. It is an opt-in flag; the CI gate of this repository runs it on every
versioned catalog and example except `catalogs/bs-ki`
([#122](https://github.com/OpenRailAssociation/oscal4rail/issues/122)).

## `oscal4rail/` — additive constraint schemas

### `oscal4rail-catalog-constraints.schema.json`

Checks the railway conventions from
[`docs/reference/catalog-format.md`](../docs/reference/catalog-format.md) on a
catalog, **in addition to** the NIST catalog schema. It is a **standalone** Draft-07
schema and deliberately does **not** `$ref` the NIST schema (design decision on
[#3](https://github.com/OpenRailAssociation/oscal4rail/issues/3), Variant A).
Validation is therefore a **two-pass** process:

1. NIST pass — structural validity against `nist/oscal-catalog.json`.
2. OSCAL4Rail pass — railway conventions against this schema.

It **enforces** the O4R invariants (chapter-based `@id`, mandatory provenance props,
`statement` part non-empty, every `applicability` prop carries non-empty `value` +
`class`) while staying **additive**: anything else NIST allows (extra parts such as
`guidance` or `assessment-criteria`, extra props) passes untouched. Layer-4
assessment constructs are not blocked here; they get their own schema later.

**Out of scope (belongs to the validator, #5):** cross-field checks that JSON Schema
cannot express — notably the invariant that the chapter encoded in a control `@id`
equals its `source-chapter` prop (catalog-format.md §2).

### Further constraint schemas

All follow the same two-pass pattern (standalone Draft-07, no `$ref` to NIST). The
validator selects the schema by artifact subtype (`tools/validate.py`, ADR-013).

| Schema | Artifact | Specification |
|---|---|---|
| `oscal4rail-profile-cascade-constraints.schema.json` | cascade profile (one level of the Regulatory Cascade) | [`cascade-as-profiles.md`](../docs/reference/cascade-as-profiles.md) |
| `oscal4rail-profile-projection-constraints.schema.json` | projection profile: generated profile A, organisational profile B with decision records (recognised by the metadata prop `profile-kind`) | [ADR-021](../docs/adr/ADR-021-profile-projection-and-tailoring.md) |
| `oscal4rail-rules.schema.json` | rule-set (OSCAL4Rail-native root, no NIST pass) | [`rules-layer.md`](../docs/reference/rules-layer.md) |
| `oscal4rail-change.schema.json` | change report (NIST mapping-collection with the change-report marker) | [`change-format.md`](../docs/reference/change-format.md) |
