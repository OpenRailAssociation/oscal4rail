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
reproduced with the reference tool on `main` (date given).

## Layer 3: Change Impact

Reference: [Change Impact layer](reference/change-format.md),
[ADR-019](adr/ADR-019-change-layer-vcs-native.md). Reference tool: `tools/change.py`.

| # | Failure mode | Effect | How it shows | Protection | Source |
|---|--------------|--------|--------------|------------|--------|
| L3-1 | A change outside the `statement` (guidance part, title, L1 `applicability` prop) | Not reported: the report says "0 change(s)" although the catalog changed | Observed 2026-12-02: guidance added, title and an `applicability` value changed, `--summary` printed `0 change(s)` | Review the Git diff of the catalog in the pull request; complete detection is open | §4.1 vs. §4.4 step 2; [#73](https://github.com/OpenRailAssociation/oscal4rail/issues/73), [#74](https://github.com/OpenRailAssociation/oscal4rail/issues/74) |
| L3-2 | A control ID is renamed or renumbered | Reported as one `removed` and one `added` control; the link between old and new rule is lost | Observed 2026-12-02: `bs-ki-2.1: removed`, `bs-ki-2.1-neu: added` (two one-sided entries instead of one change) | Stable IDs from the chapter number; retire with lifecycle `superseded` and `superseded-by` instead of renaming | §4.4 step 1 ("identity across versions"), catalog format §2 |
| L3-3 | No rule-set (L2) is supplied | Strength and lifecycle are not derivable; a tightening or deprecation shows only as `content-changed` (or not at all if the statement is unchanged) | No `tightened` / `relaxed` / `inverted` / lifecycle categories in the report | Supply `--rules-from` / `--rules-to`; the degradation is intended, never a guess | §4.3 "Honest degradation", §4.4 step 4 |
| L3-4 | The wording of a statement makes an obligation stronger or weaker, but L2 is unchanged | Classified as `content-changed`, not as `tightened` / `relaxed`: strength is never derived from prose | `changed-field: statement` without rank or polarity values | The owner reads the statement diff; L2 is updated with the statement in the same change | §4.2 ("never from the prose") |
| L3-5 | One edit touches several dimensions (e.g. `deprecated` and `relaxed`) | Only the governance-primary category is the classification; the others are at most secondary notes | One category per control | Reviewer reads secondary notes and the diff; precedence is fixed (lifecycle > strength > existence/content) | §4.1 "Precedence" |
| L3-6 | A rule is deleted instead of retired | `removed` without lifecycle trace; downstream owners lose the audit trail | `source-gap-summary` entry | Prefer `withdrawn` / `deprecated` / `superseded` over a hard delete | §4.1 note on `removed` |
| L3-7 | The catalog file was moved or renamed between the two refs | Git-native mode fails for the old ref | Observed 2026-12-02: `git show HEAD~1:<new path> failed … not in 'HEAD~1'` | Compare with `--from` / `--to` files, or keep one stable path per regulation | §4.4 (states identified by Git ref or file) |
| L3-8 | A schema-valid report is read as "the change is correct" | False assurance | Green NIST and O4R validation | Validation means well-formed and conformant only; correctness and intent stay with the owner | §7 "What validation does and does not mean" |
| L3-9 | The described impact or required action is executed without a decision | Automated action beyond what the organisation allowed | Consumer acts on `required action` | The report describes, it does not decide or act; the using organisation sets the autonomy boundary | §5, §6 |

## Layer 4: Assessment

To be added with the Assessment layer specification.
