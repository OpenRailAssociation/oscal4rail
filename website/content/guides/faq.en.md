---
title: "FAQ"
weight: 90
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

Short answers with a pointer to the normative source. If an answer and its
source disagree, the source applies.

## Does OSCAL4Rail replace NIST OSCAL?

No. An OSCAL4Rail catalog is a valid NIST OSCAL catalog; railway conventions are
expressed only through mechanisms NIST OSCAL already provides. Source:
[Catalog format, §1]({{% relref "/reference/specification/catalog-format#1-base-model-and-relationship-to-nist" %}}).

## Does the framework rewrite, summarise or translate rule text?

No. The rule text is carried verbatim, including line breaks and in-text
cross-references. Language versions are carried side by side under the same
control ID; the framework does not translate and does not judge whether two
language versions are equivalent. Sources:
[Catalog format, §3]({{% relref "/reference/specification/catalog-format#3-verbatim-rule-text-hard-invariant" %}}),
[ADR-017]({{% relref "/reference/architecture/adr/adr-017" %}}).

## Who confirms that a catalog matches the original requirement?

The governance owner of the requirement. Tooling can check structure and
detect differences, but only the owner can confirm that the machine-readable
version matches the intent (Meaningful Human Control). How the owner's sign-off
is recorded is being specified in
[issue #77](https://github.com/OpenRailAssociation/oscal4rail/issues/77).

## Is the BS-KI catalog on this site an official publication?

No. It is an example implementation created at Hack4Rail; it models the
standard but is not an official copy published by the standards body. Source:
[README](https://github.com/OpenRailAssociation/oscal4rail/blob/main/README.md),
section "Example Implementations".

## Can I create a catalog from a PDF with a script or an AI assistant?

As a starting point, yes; as a publication, no. Extracted or assistant-generated text is
a draft. It becomes a published catalog only after the governance owner has checked it
against the source and approved it. Sources:
[How-to: start from existing documents]({{% relref "/guides/how-to/migrate-existing-governance" %}}),
[How-to: author and publish a catalog]({{% relref "/guides/how-to/author-a-catalog" %}}).

## How do I check my own catalog?

Run the validator; it checks the NIST OSCAL schema and the OSCAL4Rail
constraints in one pass/fail result. See
[How-to: validate artifacts]({{% relref "/guides/how-to/validate-artifacts" %}}).

## Where are layers 2 and 3 defined, if they are not part of NIST OSCAL?

In this project: the [Rules layer]({{% relref "/reference/specification/rules-layer" %}})
(decisions [ADR-014]({{% relref "/reference/architecture/adr/adr-014" %}}) and
[ADR-018]({{% relref "/reference/architecture/adr/adr-018" %}})) and the
[Change Impact layer]({{% relref "/reference/specification/change-format" %}})
(decision [ADR-019]({{% relref "/reference/architecture/adr/adr-019" %}})).

## Can an AI agent use this documentation directly?

Yes. Start at {{< o4r-llms-link >}}: it lists every page as Markdown and the
schemas and catalogs as files. All of them are unchanged copies of the
repository files. For integrating catalogs into agents, see
[How-to: integrate agents]({{% relref "/guides/how-to/integrate-agents" %}}).
