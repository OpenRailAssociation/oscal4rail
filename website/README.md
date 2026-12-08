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
- **Languages:** English is the primary source. German is provided: the pages under
  `website/content/` (landing page, navigation, FAQ, accessibility, section pages,
  machine-readable files), the tutorial and the how-to guides. The reference and the ADRs
  stay English; the German pages link to them, marked as English. French and Italian are
  planned, at least for the core documentation, the FAQ and the how-to guides; their home
  pages are online as placeholders that say the translation is in preparation and link to
  the English site (see "Add a language"). The content in Git itself (catalogs, schemas,
  examples) is not translated: a catalog exists in the language of its source
  ([ADR-017](../docs/adr/ADR-017-multilingual-reference-language.md)). Further languages
  are not planned; volunteers who want another language, or want to help with French and
  Italian, are welcome to open an
  [issue](https://github.com/OpenRailAssociation/oscal4rail/issues).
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

## Add a language

Translations cover the website pages, the tutorial and the how-to guides (German today; French and
Italian planned, at least for the core documentation, the FAQ and the how-to guides);
never the content in Git (catalogs, schemas, examples). `docs/` stays English: a
translation of a documentation file lives next to the website pages, not in `docs/`.
A translation is a draft until the governance owner has read and approved it.

1. **Switch on the language.** French and Italian are already active in `hugo.toml`
   with a placeholder home page; `disabled = true` takes a language offline again. For
   another language, add a `[languages.xx]` block (`label`, `locale`, `weight`) and a
   placeholder `_index.xx.md` after the pattern of `_index.fr.md`.
2. **Translate the pages.** For every `website/content/**/*.en.md` add a `*.xx.md` with
   the same path and `weight`. The placeholder `_index.xx.md` is replaced by the
   translation of `_index.en.md`.
3. **Translate a documentation file** (a how-to guide or the tutorial) as
   `website/content/guides/how-to/<name>.xx.md` (the tutorial: `guides/getting-started.xx.md`). Its front matter names the source and
   the SHA-256 of the source it was translated from:

   ```yaml
   title: "..."            # translated title (the page has no level-1 heading)
   weight: 6               # as in data/docs-map.yaml
   o4rlinkbase: docs/how-to/<name>.md        # relative links resolve as in the source
   o4rtranslationof: docs/how-to/<name>.md
   o4rsourcesha256: <sha256 of that file>
   ```

   Keep the body in step with the source: same headings in the same order, each with the
   explicit anchor of the English heading (`## Schritt 1: ... {#step-1-define-your-system-scope}`),
   the same link targets (copy them unchanged) and the same fenced code blocks (code is
   not translated). Technical terms stay English. `scripts/check_translations.py` runs
   in `mise run build` and fails if one of these differs, or if the source file changed
   after the translation (then re-verify the translation and update the hash).
4. **Link to documentation pages with `o4r-doc`,** not with `relref`, from website pages:
   `{{< o4r-doc "/guides/getting-started" >}}` links to the page in your language if it
   exists and to the English page, marked as English, otherwise; a second argument sets
   the link text.
5. **List the children of a section with `o4r-reference-children`.** It lists pages in
   your language where they exist and the English ones otherwise. A translated section
   needs an `_index.xx.md` (see `guides/how-to/_index.de.md`).
6. **Add the footer strings** in `i18n/xx.toml` (copy `i18n/en.toml`). Without that
   file the footer is English, marked as English. The theme's own strings (menu, search)
   come with Relearn.
7. **Check:** `mise run build -b /` (fails on broken `o4r-doc` targets) and an axe-core
   check of the new pages, because the accessibility page states that pages were checked.

Catalog pages for another language (for example BS-KI in French or Italian) are separate
from this: they need a catalog extracted from the source in that language
([ADR-017](../docs/adr/ADR-017-multilingual-reference-language.md)), never a translation
of the German one.
