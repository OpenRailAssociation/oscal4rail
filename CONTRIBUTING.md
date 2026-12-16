# Contributing to OSCAL4Rail

Thank you for contributing! OSCAL4Rail is an open standard maintained by the OpenRail community.

## Types of Contributions

| Type | How |
|------|-----|
| New catalog | Extract a regulation and submit a PR |
| Catalog correction | Open an issue or submit a PR with the fix |
| Tooling improvement | PR against `tools/` |
| Documentation | PR against `docs/` |
| New use case / example | PR against `docs/examples/` |

## Core Principle: Verbatim Only

**Never paraphrase regulation text.** Every `statement` in a control must be a verbatim quote from the source document. If the source text is unclear or ambiguous, add a `guidance` part with your interpretation — but keep the `statement` unchanged.

## Language Policy

**All framework artifacts are written in English** — documentation, ADRs, code comments, commit messages, issues, and user stories.

**The only exception is verbatim catalog content**, which stays in its source language (e.g. `catalogs/bs-ki/de/` holds the German BS-KI text verbatim). This exception follows directly from the Verbatim Only principle above: a catalog reproduces its source document, so its language is the source's language.

Rationale: OSCAL4Rail is an international, cross-organisation framework (DB, SBB, ÖBB, and beyond). A single working language keeps the framework contributable by everyone and ready for the OpenRail Association.

### File naming (prose docs)

Prose documents under `docs/` (specs, how-tos, tutorials) are English-first. The
English version is the default and is **suffixless** (e.g. `catalog-format.md`).
A translation carries a language suffix (`catalog-format.de.md`). ADRs keep their
own `ADR-NNN-<slug>.md` scheme.

This filename-suffix convention applies **only to prose docs** — never to OSCAL
artifacts or schemas (see below).

## Serialization (OSCAL artifacts)

OSCAL has three interchangeable serializations (XML, JSON, YAML). This project
uses **one canonical serialization and generates the others** — see
[ADR-012](docs/adr/ADR-012-canonical-serialization.md).

- **YAML is canonical.** Catalogs, profiles, mappings, and assessment results are
  authored, reviewed, and committed as `.yaml`. YAML is the single source of truth.
- **JSON and XML are generated, never hand-maintained.** Produce them from the
  canonical YAML with the official OSCAL tools (`oscal-cli convert`;
  `compliance-trestle` for authoring/validation). Do not write a custom converter.
- **Schemas are JSON Schema** (`.schema.json`, Draft-07). One schema validates all
  three serializations.
- **Language is not carried by the file extension** for OSCAL artifacts. It lives in
  `metadata/props[name="language"]` and the directory level
  `catalogs/<regulation>/<lang>/`.

## Submitting a New Catalog

1. Fork the repository
2. Create a branch: `feat/catalog-<name>-<language>` (e.g. `feat/catalog-tsi-tat-en`)
3. Create the YAML (see the [getting-started tutorial](docs/tutorials/getting-started.md))
4. Validate: `python3 tools/validate.py --strict --draft catalogs/<your-catalog>.yaml`
   (`--draft` until the owner's approval is recorded, see below)
5. Add source files to the PR description (or link to them)
6. Submit a PR with title: `feat(catalog): add <regulation> <language>`

### Required fields

The OSCAL4Rail constraints (`tools/validate.py --strict`) require `country`, `language`,
`source-document` and `cascade-level` in the catalog metadata, the owner's approval of the
version in `metadata.actions` ([catalog format §4.3](docs/reference/catalog-format.md); with
`--draft` a missing approval is a note), and a `statement` part and a `source-chapter` prop on
every control:

```yaml
catalog:
  metadata:
    props:
      - name: country
        ns: https://oscal4rail.openrailassociation.org/ns
        value: "CH"
      - name: language
        ns: https://oscal4rail.openrailassociation.org/ns
        value: "de"
      - name: source-document
        ns: https://oscal4rail.openrailassociation.org/ns
        value: "source-file.pdf"
      - name: cascade-level                 # declared by the owner of the regulation
        ns: https://oscal4rail.openrailassociation.org/ns
        value: "industry"
  groups:
    - id: bs-ki-2
      controls:
        - id: <regulation-prefix>-<chapter>        # e.g. bs-ki-2.1
          title: "Rule title as in the source"
          parts:
            - name: statement
              prose: |-
                Rule text exactly as in the source, including line breaks,
                without added quotation marks.
          props:
            - name: source-chapter
              ns: https://oscal4rail.openrailassociation.org/ns
              value: "2.1"
```

A complete, validated example is in the
[getting-started tutorial](docs/tutorials/getting-started.md).

## Submitting a Catalog Correction

1. Open an issue with:
   - Control ID
   - Current text
   - Correct text
   - Source: document name, page number, chapter
2. Or submit a PR directly with the fix

## Working on the Tools

The tools under `tools/` are plain Python scripts (Python 3.10 or newer). Their
dependencies are declared in `pyproject.toml`:

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -e ".[test]"
pytest
```

A change to a tool comes with a test under `tests/`: one that fails without the
change and passes with it.

## Definition of Done

A pull request is ready for review when the checks for its type are met. A pull request
of several types meets all of them.

| Type | Done when |
|------|-----------|
| **Every PR** | Conventional Commit title; every commit signed off (DCO, see below); new files carry an SPDX header and `reuse lint` passes; `pytest` passes; the website builds (`mise run build`, see `website/`); English text (catalog content excepted) |
| **ADR** | written from [`docs/adr/TEMPLATE.md`](docs/adr/TEMPLATE.md) with all consequence fields filled; status and relations as in [`docs/adr/README.md`](docs/adr/README.md); linked from arc42 §9 (`python3 tools/check_arc42_adr_sync.py` passes); `docs/documentation-map.md` and `website/data/docs-map.yaml` updated |
| **Spec** (`docs/reference/`) | every new or changed MUST clause has an entry in the contract register ([`docs/contract-register.yaml`](docs/contract-register.yaml), checked by `tools/check_contract_register.py`) with its enforcement status (enforced by which tool and test, or not yet and why); examples in the spec are verbatim and validate; `docs/failure-modes.md` updated if a failure mode changes |
| **Tool** (`tools/`) | a test under `tests/` that fails without the change and passes with it; a tool that enforces a clause adds or updates the test for exactly that clause and names it in the contract register; `--help` and the how-to describe the same behaviour |
| **Example / catalog** | validates with `tools/validate.py --strict`; rule text verbatim from the source; source document named; the governance owner's approval is recorded in the artifact (catalog format §4.3), or the example is marked as illustrative |
| **Documentation** | commands run against `main` as written; status at the top if a page is outdated, illustrative or historical; `docs/documentation-map.md` and `website/data/docs-map.yaml` updated for new or moved files |

### Review methods

- **Clause-to-test traceability.** A specification clause that uses MUST is either
  enforced (a tool checks it and a test proves the check) or listed as not enforced in
  the contract register. Reviewers check the register entry, not only the text.
- **Failure modes.** A change to a layer specification or reference tool checks
  [`docs/failure-modes.md`](docs/failure-modes.md): does it add, remove or mitigate a row?
- **Run what you document.** Reviewers of a how-to or tutorial run at least the commands
  they changed.

## Developer Certificate of Origin (DCO)

Every commit is signed off under the [Developer Certificate of Origin](https://developercertificate.org/),
as required by the OpenRail Association. Sign off with `git commit -s`; this adds
`Signed-off-by: Your Name <your.email@example.org>`. A forgotten sign-off on the last
commit is fixed with `git commit --amend --signoff`.

## Commit Message Convention

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
feat(catalog): add bs-ki FR catalog
fix(bs-ki): correct verbatim quote in control bs-ki-2.5
docs: add how-to for migrating existing governance
chore: update NIST schema to v1.1.3
```

## Code of Conduct

Be respectful. This is a technical project serving the public good. Disagreements about regulation interpretation should be resolved by reference to the source document and, if needed, by consulting the relevant standards body.
