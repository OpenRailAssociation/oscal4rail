---
title: "How this documentation is built"
weight: 20
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

This site follows the same principle as the framework: the repository is the single
source, and everything a reader sees is generated from it (docs-as-code).

## Where the content comes from

| What you read | Source in the [repository](https://github.com/OpenRailAssociation/oscal4rail) |
|---------------|------------------------------------------|
| Documentation pages | the Markdown files under `docs/`, unchanged |
| Example catalog pages | the catalog files under `catalogs/`, rendered by a template |
| Landing page, section pages, FAQ | `website/content/` |
| Files for download and for agents | `schemas/`, `catalogs/`, `examples/`, copied unchanged |

Nothing is edited on the site itself. A correction is a change to the source file,
through a pull request like any other change.

## How it is built

- **Generator:** [Hugo](https://gohugo.io/), the generator the OpenRail Association uses
  for its own websites, with the [Relearn](https://github.com/McShelby/hugo-theme-relearn)
  theme. Colours and font follow the look of
  [openrailassociation.org](https://openrailassociation.org).
- **Mapping:** `website/data/docs-map.yaml` places every file of `docs/` in the
  navigation. A file that is not placed stops the build.
- **Hosting:** GitHub Pages, deployed from the `main` branch by
  `.github/workflows/gh-pages.yml`.
- **Languages:** the documentation is written in English. The German version of the site
  is prepared; its content follows.

The toolchain decision is recorded in a draft decision record
(`website/ADR-DRAFT-website-toolchain.md`); it will be numbered among the
[architecture decisions](/reference/architecture/adr).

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

## For agents and tools

Every documentation page is also available as Markdown at its URL (`index.md`), and
{{< o4r-llms-link >}} lists all pages and files. See
[Machine-readable files](/reference/machine-readable).

## Accessibility

The site aims at level AA of the
[Web Content Accessibility Guidelines 2.2](https://www.w3.org/TR/WCAG22/). The theme
provides a skip link, landmarks, keyboard operation and a declared page language
([Relearn accessibility](https://github.com/McShelby/hugo-theme-relearn/blob/main/ACCESSIBILITY.md)).
On top of that, this site:

- uses colours checked for a contrast of at least 4.5:1 for text, and high-contrast
  colours for code;
- underlines links in the text;
- wraps long code lines, so that no code block needs scrolling;
- marks quoted catalog text with its language, so that screen readers pronounce it
  correctly.

Pages were checked automatically with [axe-core](https://github.com/dequelabs/axe-core)
against WCAG 2.2 AA. An automated check finds only part of the possible barriers, and
the site has not been audited independently. Known gaps:

- two tables in the source documents have an empty header cell;
- German words inside English sentences (for example quoted obligation terms) are not
  marked with their language.

If something is not usable for you, please open an
[issue](https://github.com/OpenRailAssociation/oscal4rail/issues).
