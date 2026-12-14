<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# Failure Modes

How the framework layers can produce a wrong or misleading result, how that shows, and
what protects against it. This is a living document: a change to a layer specification or
reference tool that adds, removes or mitigates a failure mode updates this table in the
same pull request ([CONTRIBUTING.md](https://github.com/OpenRailAssociation/oscal4rail/blob/main/CONTRIBUTING.md),
Definition of Done). Introduced for [#87](https://github.com/OpenRailAssociation/oscal4rail/issues/87).

Each row cites the specification it follows from. "Observed" means the behaviour was
reproduced with the reference tool on `main` (date and commit given).

## Layer 1: Catalog and the NIST pass

Reference: [catalog-format.md §5](reference/catalog-format.md),
[ADR-023](adr/ADR-023-nist-metaschema-name-constraints.md). Reference tool: `tools/validate.py`.

| # | Failure mode | Effect | How it shows | Protection | Source |
|---|--------------|--------|--------------|------------|--------|
| L1-1 | A prop or part name that NIST does not allow without an `ns`; the JSON schema does not carry the metaschema constraints | The artifact passes the NIST pass, a processor that evaluates the metaschema constraints rejects it | Observed 2026-12-14: 43 names in 6 example catalogs pass `validate.py` without `--nist-names` | `validate.py --nist-names` checks the closed lists generated from the pinned metaschema; the CI gate runs it on every versioned artifact except `catalogs/bs-ki`, an adopting organisation applies the flag to its own catalogs | ADR-023 D3, D4, D7 |
| L1-2 | A green result of `--nist-names` is read as "valid against the NIST metaschema" | False assurance | The report says "NIST name lists: pass" | The report states the scope: the closed name lists are checked, the other metaschema constraints are not evaluated; agreement with a conforming processor is not verified | ADR-023 D4, D6 |

## Layer 3: Change Impact

Reference: [Change Impact layer](reference/change-format.md),
[ADR-019](adr/ADR-019-change-layer-vcs-native.md),
[ADR-022](adr/ADR-022-lifecycle-nist-status.md). Reference tool: `tools/change.py`.

| # | Failure mode | Effect | How it shows | Protection | Source |
|---|--------------|--------|--------------|------------|--------|
| L3-1 | A change outside the compared fields (a `guidance` part, examples, params, other props, links, metadata) | Not reported: the report says "0 change(s)" although the catalog changed | Observed 2026-12-03 (`main@7f6d6bb`): guidance added, `--summary` printed `0 change(s)`; title and `applicability` changes are reported (`content-changed`, `control.title` / `control.applicability`) | Review the Git diff of the catalog in the pull request; the compared fields are fixed by the specification | §4.1 "Not compared"; [#73](https://github.com/OpenRailAssociation/oscal4rail/issues/73), [#74](https://github.com/OpenRailAssociation/oscal4rail/issues/74) |
| L3-2 | A control ID is renamed or renumbered | The tool stops with an error and writes no report: the old ID is missing from the new state | Observed 2026-12-03: `error: control id(s) itg-1.1 of the old state … missing from the new state …; a control is retired with the status prop, never deleted (ADR-022)` | Stable IDs from the chapter number; retire the old control with the `status` prop and a `superseded-by` link, add the new one | §4.2 "No deletion", §4.6 step 1, ADR-022 |
| L3-3 | No rule-set (L2) is supplied | Rule lifecycle and strength are not derivable; a tightening shows only as `content-changed` (or not at all if no compared L1 field changed) | No `tightened` / `relaxed` / `inverted` and no rule lifecycle categories in the report | Supply `--rules-from` / `--rules-to`; the degradation is intended, never a guess | §4.5 "Honest degradation", §4.6 step 4 |
| L3-4 | The wording of a statement makes an obligation stronger or weaker, but L2 is unchanged | Classified as `content-changed`, not as `tightened` / `relaxed`: strength is never derived from prose | `changed-field: control.statement` without rank or polarity values | The owner reads the statement diff; L2 is updated with the statement in the same change | §4.4 ("never from the prose") |
| L3-5 | One edit touches several fields (e.g. a rule becomes `deprecated` and `relaxed`) | Only the governance-primary category is the classification | One category per control; further changed fields only as `also-changed` props | Reviewers read the `also-changed` props and the diff; the precedence is fixed (rule lifecycle > control lifecycle > strength > content) | §4.2 "Precedence" |
| L3-6 | A control is deleted instead of retired | The tool stops with an error and writes no report (same message as L3-2) | Error naming the missing control ID | Retire with the control `status` prop (`withdrawn`, `deprecated`, `superseded`) instead of deleting | §4.2 "No deletion", ADR-022 |
| L3-7 | The catalog file was moved or renamed between the two refs | Git-native mode fails for the old ref | Observed 2026-12-03: `git show HEAD~1:b/c.yaml failed: fatal: path 'b/c.yaml' exists on disk, but not in 'HEAD~1'` | Compare with `--from` / `--to` files, or keep one stable path per regulation | §4.6 (states identified by Git ref or file) |
| L3-8 | A schema-valid report is read as "the change is correct" | False assurance | Green NIST and O4R validation | Validation means well-formed and conformant only; correctness and intent stay with the owner | §7 "What validation does and does not mean" |
| L3-9 | The described impact or required action is executed without a decision | Automated action beyond what the organisation allowed | Consumer acts on `required action` | The report describes, it does not decide or act; the using organisation sets the autonomy boundary | §5, §6 |

## Layer 4: Assessment

To be added with the Assessment layer specification.
