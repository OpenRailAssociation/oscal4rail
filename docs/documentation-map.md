<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# Documentation Inventory

Every document of the project, with its type, audience, purpose and status. Inventory
for [#86](https://github.com/OpenRailAssociation/oscal4rail/issues/86), last checked
against the v0.9 close-out on 2026-12-14. Readers looking for where to start: the website has a
navigation guide ("Find your way").

## Structure

The documentation follows [Diátaxis](https://diataxis.fr/): tutorials (learning),
how-to guides (tasks), reference (normative description) and explanation (background).
The website groups them into three sections; the mapping of each file to its page is
`website/data/docs-map.yaml`, and the build fails if a file under `docs/` is not mapped.
How the website is built and checked is described in `website/README.md`.

| Website section | Diátaxis types | Folder in `docs/` |
|-----------------|----------------|-------------------|
| What we are | explanation | `motivation.md`; project history: `openrail-incubation-proposal.md`, `experiments/` |
| How-to and FAQ | tutorial, how-to | `tutorials/`, `how-to/`; contributing: `documentation-map.md` (this inventory), `oss-structure.md` |
| Reference | reference, explanation (decisions) | specification by layer: `reference/`; architecture: `arc42.md`, `failure-modes.md`, `adr/` (with conventions and template); examples: `examples/` and the catalogs |

The documentation is written in English. The German version of the site is prepared
and says so; its content follows.

## Status values

- **current**: checked against `main`; commands run as written.
- **draft / proposed / accepted**: the status declared in the document itself (specs and ADRs).
- **outdated**: known deviations from `main`; the document says so at the top.
- **illustrative**: shows intended use; not runnable as written.
- **historical**: a record of a past decision or plan; not maintained.
- **not re-checked**: not part of this check; changes are planned elsewhere (see note).

The owner of every document is the project maintainers (`MAINTAINERS.md`); content of
example catalogs belongs to the respective governance owner.

## Inventory

### Repository root

| Document | Type | Audience | Purpose | Status |
|----------|------|----------|---------|--------|
| `README.md` | explanation | everyone | entry point, quick start | outdated: layers 2 and 3, clone URL, links ([#79](https://github.com/OpenRailAssociation/oscal4rail/issues/79)) |
| `CONTRIBUTING.md` | how-to | contributors | contribution process, Definition of Done | current ([#87](https://github.com/OpenRailAssociation/oscal4rail/issues/87)) |
| `GOVERNANCE.md` | reference | contributors, maintainers | roles and decision making | not re-checked |
| `MAINTAINERS.md` | reference | everyone | maintainers | not re-checked |
| `SECURITY.md` | how-to | reporters | reporting security issues | not re-checked |
| `NOTICE.md` | reference | users | third-party licences | not re-checked |
| `CODE_OF_CONDUCT.md` | reference | everyone | code of conduct | not re-checked |

### `docs/`

| Document | Type | Audience | Purpose | Status |
|----------|------|----------|---------|--------|
| `motivation.md` | explanation | newcomers | why OSCAL4Rail exists: the next major release of governance, lessons learned, rail origin | rewritten; content to be checked by the maintainers |
| `oss-structure.md` | explanation | contributors | repository layout and pointers to the rules of the project | current (rewritten against the repository, 2026-12-28) |
| `openrail-incubation-proposal.md` | explanation | OpenRail, contributors | Stage 1 incubation questionnaire (accepted 2026-09-30) | historical |
| `documentation-map.md` | reference | maintainers, contributors | this inventory | current |
| `../catalogs/bs-ki/README.md` | explanation | maintainers, contributors | BS-KI is a historical proof of concept from Hack4Rail: not a reference catalog, not a conformance subject, not maintained here; known deviations | new (2026-12-14) |
| `tutorials/getting-started.md` | tutorial | newcomers | first catalog written as code: validate, review document, change report | current (run 2026-12-14: the catalog of the tutorial passes `validate.py --strict --nist-names`) |
| `how-to/write-good-governance.md` | how-to | governance owners, editors | what makes a requirement clear and checkable: one obligation, defined words, explicit conditions, cascade, change | new (2026-12-09); content to be checked by the maintainers; no German translation yet |
| `how-to/adopt-in-your-organisation.md` | how-to | organisations introducing OSCAL4Rail | own repository, pinned framework, own namespace, profile, CI checks | current (run 2026-12-03) |
| `how-to/author-a-catalog.md` | how-to | governance owners, editors | code-first authoring, assistant limits, review and approval, publication | current (run 2026-12-02; tools used are unchanged in behaviour by v0.9) |
| `how-to/make-rules-machine-evaluable.md` | how-to | governance owners, editors | split prose into rules; means of compliance (AMC link); self-check of machine-evaluability | current (run 2026-12-03) |
| `how-to/validate-artifacts.md` | how-to | catalog authors | run the validator | current (commands run 2026-12-28); examples use a synthetic example catalog |
| `how-to/generate-documents.md` | how-to | governance owners, tool builders | render a catalog for owner review | current (run 2026-12-03) |
| `how-to/integrate-agents.md` | how-to | agent builders | load and query catalogs in agents | current (run 2026-12-02; uses no framework tool) |
| `how-to/migrate-existing-governance.md` | how-to | governance owners | start from existing documents: extraction gives a draft, never a publication | current (run 2026-12-02; `change.py` file mode unchanged by v0.9) |
| `how-to/select-and-tailor-with-profiles.md` | how-to | system owners, organisations | baseline of a system as a profile: generate from the rules, tailor with decision records, validate, resolve | current (run 2026-12-03); ADR-021 accepted |
| `how-to/verify-it-systems.md` | how-to | system owners | self-assessment of a system with the Assessment layer | current (commands run 2026-12-28) |
| `reference/catalog-format.md` | reference | catalog authors, tool builders | Layer 1 catalog profile | draft |
| `reference/cascade-as-profiles.md` | reference | catalog authors | regulatory cascade as profile chain | draft |
| `reference/profile-projection.md` | reference | catalog authors, tool builders | Layer 1 profile projection and tailoring | as declared (ADR-021 accepted) |
| `reference/rules-layer.md` | reference | catalog authors, tool builders | Layer 2 | as declared in the document |
| `reference/change-format.md` | reference | tool builders | Layer 3 | as declared in the document |
| `reference/assessment-format.md` | reference | tool builders, assessors | Layer 4 | draft |
| `contract-register.yaml` | reference | maintainers | every MUST clause with its enforcement and test | checked by `tools/check_contract_register.py` |
| `arc42.md` | explanation | architects, maintainers | architecture documentation | outdated ([#79](https://github.com/OpenRailAssociation/oscal4rail/issues/79), [#85](https://github.com/OpenRailAssociation/oscal4rail/issues/85)) |
| `failure-modes.md` | reference | maintainers, reviewers | how layers can fail and what protects | current for L3 (re-observed 2026-12-03); L4 not yet written |
| `adr/README.md` | reference | ADR authors | ADR conventions: status values, relations | current |
| `adr/TEMPLATE.md` | reference | ADR authors | ADR template: header table with the summary of the decision first, decision, context, criteria, alternatives with a Pugh matrix, consequences | current |
| `adr/ADR-001` … `adr/ADR-029` | explanation | maintainers | architecture decisions; every ADR follows the structure of the template ([#131](https://github.com/OpenRailAssociation/oscal4rail/issues/131)); ADR-001 to ADR-004 keep their original record | as declared in each ADR |
| `examples/scenarios.md` | explanation | decision makers | use cases on the synthetic examples; every command runs (2026-12-28) | illustrative |
| `examples/assessment-walkthrough.md` | tutorial | assessors, tool builders | an assessment against a synthetic catalog, end to end | as declared in the document |
| `experiments/rulemapping-pilot.md` | explanation | maintainers | Rulemapping builder pilot (BS-KI 2.1) | historical |
| `experiments/rulemapping/README.md` | reference | maintainers | analysis of the Rulemapping export format | historical |
| `experiments/l4-assessment-exploration.md` | explanation | maintainers | exploration of the Assessment layer as a NIST profile | historical |
| `experiments/oscal-alternatives-analysis.md` | explanation | maintainers | the analysis behind ADR-001: the situation of OSCAL, the candidates, the assessment per layer | historical (2026-11-16/17) |
| `experiments/rules-format-candidate-analyses.md` | explanation | maintainers | the nine candidate analyses behind ADR-016, graded per criterion | historical (2026-10-29) |

## Deviations found in this check

| Document | Deviation | Resolution |
|----------|-----------|------------|
| `tutorials/getting-started.md` | built around PDF extraction instead of code-first authoring (rewritten); then built on BS-KI text instead of requirements the reader writes (now a fictional, sector-neutral IT guideline); before that: example catalog failed validation (no `last-modified`, missing mandatory props); statement shortened; `tools/extract.py` does not exist; link to `reference/format.md` broken; validator output changed | fixed |
| `how-to/generate-documents.md` | `--verify` described narrower than it checks | fixed |
| `how-to/integrate-agents.md` | `walk_groups` undefined; example output shortened catalog titles and listed 5 of 24 controls; later: built on BS-KI and pointed to a non-existing `diff.py` (now the sector-neutral Example IT Guideline and `tools/change.py`) | fixed |
| `how-to/migrate-existing-governance.md` | presented extraction as the way to publication (now: draft only, owner approval); `tools/diff.py` does not exist; archive copies instead of Git history (ADR-019); chapter grep pattern | fixed |
| `how-to/verify-it-systems.md` | `tools/filter.py`, `diff.py`, `filter-diff.py`, `verify.py` do not exist; evidence format is not OSCAL | rewritten on the Assessment layer with tools that exist (commands run 2026-12-28) |
| `examples/scenarios.md` | `tools/filter.py`, `diff.py`, `impact-analysis.py` do not exist; invented BS-KI changes and figures | rewritten on the synthetic examples and the tools that exist |
| `oss-structure.md` | planned layout differed from the repository; catalog owners, release process and adoption plan that nothing in the repository confirms | rewritten against the repository |
| `adr/ADR-007`, `adr/ADR-008` | links `./adr/…` pointed to a non-existing folder | fixed |
| `failure-modes.md` | L3-1, L3-2, L3-6 described the behaviour before v0.9 (titles and applicability not compared; deleted controls reported as `removed`) | fixed; re-observed 2026-12-03 |
| `how-to/adopt-in-your-organisation.md`, `tutorials/getting-started.md`, `how-to/author-a-catalog.md` | change-report field names (`rule.modality.rank`), validation report format (YAML, not JSON), section anchor of the change format | fixed |
