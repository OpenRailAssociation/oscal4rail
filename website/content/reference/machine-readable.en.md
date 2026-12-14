---
title: "Machine-readable files"
weight: 40
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

Everything on this site is also available in a form that tools and agents can read
without parsing HTML. All files are unchanged copies of the files in the
[repository](https://github.com/OpenRailAssociation/oscal4rail); the build checks
that byte by byte.

## Entry points for agents

- {{< o4r-llms-link >}}: an index of all pages (as Markdown) and all files below,
  following the [llms.txt proposal](https://llmstxt.org/).
- `llms-full.txt` in the same folder: all documentation pages in menu order, in one file.
- `index.md` at the URL of every documentation page: the page as Markdown, identical to
  its source file. Each HTML page links it with `rel="alternate" type="text/markdown"`.

## Schemas

The NIST OSCAL schemas (pinned, CC0-1.0) and the OSCAL4Rail constraint schemas.

{{< o4r-files dir="schemas" >}}

## Catalogs

Catalogs in their canonical YAML form. The text is verbatim in the language of
the source. `bs-ki` is a historical proof of concept, not a reference catalog
([README](https://github.com/OpenRailAssociation/oscal4rail/blob/main/catalogs/bs-ki/README.md)).

{{< o4r-files dir="catalogs" >}}

## Examples

Example profiles, rule-sets, mappings and change reports used in the documentation.
Upstream data that is fetched for some examples (third-party licences) is not published.

{{< o4r-files dir="examples" >}}
