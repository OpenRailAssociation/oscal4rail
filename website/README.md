<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# Website

Source of the OSCAL4Rail website. The site follows the same principle as the
framework: the repository is the single source, and everything a reader sees is
generated from it.

## Where the content comes from

| What the reader sees | Source |
|----------------------|--------|
| Documentation pages | the Markdown files under `docs/`, unchanged |
| Example catalog pages | the catalog files under `catalogs/`, rendered by a template |
| Landing page, section pages, navigation guide, FAQ, accessibility | `website/content/` |
| Files for download and for agents | `schemas/`, `catalogs/`, `examples/`, copied unchanged |

Nothing is edited on the site itself. A correction is a change to the source file,
through a pull request like any other change.

## How it is built

- **Generator:** [Hugo](https://gohugo.io/) (version pinned in `mise.toml`), the
  generator the OpenRail Association uses for its own websites, with the
  [Relearn](https://github.com/McShelby/hugo-theme-relearn) theme as a Hugo module
  (`go.mod`). Colours and font follow the look of
  [openrailassociation.org](https://openrailassociation.org).
- **Mapping:** `data/docs-map.yaml` places every file of `docs/` in the navigation;
  `content/_content.gotmpl` renders them. A file that is not placed stops the build.
- **Hosting:** GitHub Pages, deployed from the `main` branch by
  `.github/workflows/gh-pages.yml`.
- **Languages:** the documentation is written in English. The German version of the
  site is prepared; its content follows.
- **Decision record:** `ADR-DRAFT-website-toolchain.md` (to be numbered among the ADRs).

## Build and check locally

```bash
mise run test        # tests of the build script
mise run build -b /  # build into website/public with baseURL /
mise run linkcheck   # local links of that build
mise run preview     # local server (hugo server) with live reload
```

## What the build checks

Every build, also for every pull request, fails if one of these checks fails:

- every file under `docs/` appears on the site exactly once;
- every link between documentation files resolves;
- the Markdown variant of every page is byte-identical to its source file;
- every published schema, catalog and example is byte-identical to the file in the
  repository and tracked in Git;
- no link inside the site is broken.

Catalog text is shown verbatim, in its source language. Generated pages never
translate, shorten or rephrase it.
