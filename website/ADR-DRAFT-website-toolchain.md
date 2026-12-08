<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# ADR-0xx (draft): Website toolchain: Hugo, Relearn and GitHub Pages, generated from the repository

**Status:** Proposed (draft; number and place in `docs/adr/` are assigned after PR 1 is merged)

**Date:** 2026-12-02

**Deciders:** Jens Grote

**Issue:** [#36](https://github.com/OpenRailAssociation/oscal4rail/issues/36)

## Context

OSCAL4Rail needs a public website that explains the framework, guides contributors and
publishes the reference documentation. Three constraints shape the choice:

1. **Single source.** The repository is the source of truth (Docs-as-Code). The site must
   be generated from `docs/`, `catalogs/`, `schemas/` and `examples/`; it must not hold
   copies that can drift.
2. **Verbatim.** Catalog text is shown unchanged in its source language
   ([catalog-format §3](../docs/reference/catalog-format.md)). Any machine-readable variant
   of a page must be identical to its source.
3. **OpenRail conventions.** The OpenRail infrastructure accepts "either using GitHub Pages
   or our Uberspace account" for websites
   ([technical-committee, infrastructure](https://github.com/OpenRailAssociation/technical-committee/blob/main/docs/infrastructure/_index.md)).
   The OpenRail websites are built with Hugo: `website` (Hugo 0.170.1 via `mise`),
   `technical-committee` (Hugo, hugo-book), `osrd-website` (Hugo, Docsy),
   `hack4rail-website` and `landscape` (Hugo).

## Decision

1. **Generator: Hugo**, pinned with `mise` (`mise.toml`), as in the OpenRail website repository.
2. **Theme: [hugo-theme-relearn](https://github.com/McShelby/hugo-theme-relearn)** (MIT),
   imported as a Hugo module pinned to a release commit. It supports several languages
   natively. English is the primary source. German is provided (the pages under
   `website/content/`, the tutorial and the how-to guides, with a language switcher on every
   page; the German pages link to the reference and the ADRs, which stay English, marked as
   English). A translated documentation file is checked against its English
   source by `scripts/check_translations.py` (source hash, code blocks, link targets,
   heading anchors). French and Italian are planned, at least for
   the core documentation, the FAQ and the how-to guides (active with a placeholder home
   page that says the translation is in preparation), not for the content in Git
   (catalogs, schemas, examples). Further
   languages are added without moving existing URLs.
3. **Design:** only design tokens (colours, font) aligned with the OpenRail look, in one
   own variant file (`website/assets/css/theme-oscal4rail.css`). No code or assets are taken
   from the OpenRail website theme (CC BY 3.0) or from osrd-design/osrd-ui (GPL-3.0/LGPL-3.0).
4. **Hosting: GitHub Pages**, deployed by `.github/workflows/gh-pages.yml` with the official
   Pages actions (OIDC, no deploy token). Uberspace is not needed: no staging environment
   and no redirect rules are required.
5. **Content from the repository:** `docs/` is mounted and turned into pages by a content
   adapter following `website/data/docs-map.yaml`; catalogs are rendered by a template from
   the YAML. Links between documentation files are resolved as on GitHub; an unresolvable
   link fails the build.
6. **Machine-readable output:** `llms.txt` ([llmstxt.org](https://llmstxt.org/)),
   `llms-full.txt`, an `index.md` per page and the schemas, catalogs and examples as files.
   `website/scripts/build_machine_readable.py` writes them and fails the build unless every
   published file is byte-identical to its source and tracked in Git.

## Consequences

- Owners keep editing Markdown and YAML in the repository; the site follows on merge.
- The build is a verification step: unmapped documents, broken links and modified artifacts
  stop the deployment.
- Relearn has no Go-module version tags; the pin is a commit and updates are reviewed by hand.
- English is the primary source; translations are derived and may lag. The source
  hash of each translation makes drift visible: the build fails when an English source
  changes after its translation. The reference and the ADRs exist in
  English only, and the German pages link to them and mark them as English. The language switcher (adapted from Relearn) offers
  every language on every page and leads to the home page of a language without a
  translation.
- Accessibility target is WCAG 2.2 level AA: contrast of the colour variant checked per
  colour pair, links underlined, high-contrast syntax colours, wrapped code blocks, no
  inline copy buttons below the minimum target size, language of quoted catalog text
  marked. Each build is checked with axe-core; this is not an independent audit.

## Alternatives considered

- **MkDocs (Material)**: fits the Python tooling, but no OpenRail website uses it for
  production; Hugo is the organisation's convention.
- **hugo-book**: used by the OpenRail project handbook; multilingual support is less
  developed than in Relearn.
- **hugo-theme-learn**: the original of Relearn; last release 2.5.0 (2020).
