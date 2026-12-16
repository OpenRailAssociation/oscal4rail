<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# How-To: Author and Publish a Catalog

This guide describes how a governance owner writes a catalog **code-first** and brings it
to publication: the YAML file in Git is the requirement, and every human-readable document
is generated from it. It assumes a repository set up as in
[How-to: adopt OSCAL4Rail in your organisation](./adopt-in-your-organisation.md).

This is a recommended process. The framework defines the formats and the checks; the
roles and the approval below are your organisation's to decide.

## Roles

| Role | Responsibility |
|------|----------------|
| **Governance owner** | Author of the requirements and accountable for them. Approves every published version. |
| **Editor** | Writes or changes the YAML for the owner (may be the owner). |
| **Reviewer** | Checks structure and conformance (IDs, props, validation). Does not decide content. |
| **Maintainer** | Runs the repository and CI, merges approved requests. |

## Two kinds of requirement text

- **Existing text** (a requirement that is already in force, from a document or an
  upstream catalog) is copied **verbatim**: unchanged, with its line breaks, never
  summarised or rephrased ([catalog format §3](../reference/catalog-format.md#3-verbatim-rule-text-hard-invariant)).
- **New text** (a requirement your organisation creates code-first) is written by the
  owner in the `statement`. The owner is its author, also when an assistant helped with
  the wording, and is responsible for it.

## Step 1: Work on a branch

Every change is a branch and a merge or pull request; `main` holds only published
versions.

```bash
git switch -c feat/<catalog>-<change>
```

## Step 2: Write the catalog

Follow the structure of the [getting-started tutorial](../tutorials/getting-started.md):

- **IDs** come from the chapter numbers of the requirement
  (`<prefix>-<chapter>`, e.g. `itg-1.3`), never from page numbers. Once published, an ID
  is never reused or renumbered.
- **Mandatory metadata props:** `country`, `language`, `source-document`; on every control
  a `statement` part and a `source-chapter` prop. For a code-first catalog the source
  document is the catalog itself; name it in `source-document`.
- **Applicability:** one `applicability` prop per context, with the obligation word of
  your catalog as `value` ([catalog format §6](../reference/catalog-format.md#6-applicability-model)).
- **Your own fields** go under your own namespace
  ([adopt, step 3](./adopt-in-your-organisation.md#3-add-your-own-fields-under-your-own-namespace)).

## Step 3: Use an assistant, within limits

An AI assistant can speed up the work. Its output is always a **proposal**: the editor
checks it, the owner decides.

| An assistant may | An assistant must not |
|------------------|-----------------------|
| create the YAML structure, IDs and mandatory props | rephrase, shorten or "improve" existing requirement text |
| propose applicability entries from a matrix the owner provides | decide obligation levels or contexts on its own |
| explain and fix validation errors | change the text of a `statement` to make validation pass |
| propose how a statement splits into rules ([make requirements machine-evaluable](./make-rules-machine-evaluable.md)) | merge the proposal without the owner's review |
| draft new requirement text when the owner asks for it | publish anything |

Instructions that keep an assistant inside these limits (adapt to your tool):

```text
You help to write an OSCAL4Rail catalog in YAML.
- Copy requirement text verbatim from the source I give you. Never rephrase, shorten,
  translate or reorder it. If text is unclear, ask me instead of guessing.
- IDs come from chapter numbers. Never use page numbers.
- Do not invent applicability, obligation levels or requirements.
- Mark every value you were not given explicitly as a proposal.
- After each change, I run the validator; fix only the reported errors.
```

No assistant is part of OSCAL4Rail; the validator below is the check that applies to
every result, whoever wrote it.

## Step 4: Validate

```bash
python3 vendor/oscal4rail/tools/validate.py --strict --draft catalogs/<regulation>/<lang>/<name>.yaml
```

`--draft` checks the catalog before the owner's approval: everything is checked, and a
missing approval of the version is reported as a note
(`[draft: this version is not approved yet]`). Without `--draft`, a catalog without the
approval of its version fails (step 7).

The validator checks the NIST schema and the OSCAL4Rail constraints and writes a report
(Markdown and YAML) beside the file; `--report none` suppresses it
([How-to: validate artifacts](./validate-artifacts.md)).
A green result means the catalog is well-formed and conformant. It says nothing about
whether the content is right; that is the owner's review in step 6.

## Step 5: Make the requirements machine-evaluable (optional)

If machines should decide which requirements apply to a system, split the prose into rules.
How far you go is your decision:
[How-to: make requirements machine-evaluable](./make-rules-machine-evaluable.md).

## Step 6: Generate the review document

```bash
python3 vendor/oscal4rail/tools/generate_doc.py --verify -o review/<name>.md \
  catalogs/<regulation>/<lang>/<name>.yaml
```

`--verify` checks that the document shows every element of the catalog. The owner reads
this document, not the YAML. In the request, CI produces the same document
([adopt, step 5](./adopt-in-your-organisation.md#5-run-the-same-checks-on-every-change)).

## Step 7: Owner review and approval

In the merge or pull request the owner reads:

1. the **review document** (does it say what I mean?),
2. the **change report** of CI (which rules changed, and how), and
3. the **Git diff** (for parts the change report does not compare, such as guidance, see
   [failure modes](../failure-modes.md), L3-1).

The owner then records the approval in the catalog itself: an approval action in
`metadata.actions` that names the owner's role and party, the date and the version
([catalog format §4.3](../reference/catalog-format.md), [ADR-026](../adr/ADR-026-owner-approval-in-the-artifact.md)).
The record travels with the catalog and depends on no feature of the version control system or
the forge (DCO trailer, signed commit, approval of the request); these may be part of your
process, but they are not the record. Who approves, and how, is your organisation's decision.
After the approval, the catalog validates without `--draft`.

## Step 8: Merge is publication

The maintainer merges the approved request. From then on:

- the catalog on `main` is the published version;
- documents for readers (Word, PDF, intranet) are generated from that state only
  ([How-to: generate documents](./generate-documents.md));
- consumers (tools, agents) read it from the repository.

For each published change, raise `metadata.version` and set `metadata.last-modified`.
A rule-set bound to the catalog carries the same `metadata.version`
([rules layer §2](../reference/rules-layer.md#2-placement-and-version-coupling-adr-014)).

## Later changes

The same eight steps apply. In addition:

- generate the review document with `--previous <previous version>`, so the owner sees which
  controls changed and re-verifies only those
  ([How-to: generate documents](./generate-documents.md));
- keep IDs stable; a changed requirement keeps its ID;
- retire a requirement through its rule status (`deprecated`, `superseded`, `withdrawn`)
  instead of deleting it, so that downstream owners keep a trace
  ([change format §4.2](../reference/change-format.md#42-change-categories-per-control));
- if the catalog started from an existing document, see
  [How-to: start from existing documents](./migrate-existing-governance.md).
