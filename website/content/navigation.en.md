---
title: "Find your way"
weight: 5
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

Where to start, depending on what you want to do. Every page of this site is generated
from the [repository](https://github.com/OpenRailAssociation/oscal4rail): the repository
is the single source, and a correction is a pull request to the source file.

## By role

| You are … | Start here | Then |
|-----------|------------|------|
| new to OSCAL4Rail | [Motivation]({{% relref "/about/motivation" %}}) | [Getting started]({{% relref "/guides/getting-started" %}}), [FAQ]({{% relref "/guides/faq" %}}) |
| an organisation introducing OSCAL4Rail | [Adopt OSCAL4Rail in your organisation]({{% relref "/guides/how-to/adopt-in-your-organisation" %}}) | [Regulatory cascade as profiles]({{% relref "/reference/specification/cascade-as-profiles" %}}) |
| a governance owner or editor | [Author and publish a catalog]({{% relref "/guides/how-to/author-a-catalog" %}}) | [Make requirements machine-evaluable]({{% relref "/guides/how-to/make-rules-machine-evaluable" %}}), [Start from existing documents]({{% relref "/guides/how-to/migrate-existing-governance" %}}), [Generate documents]({{% relref "/guides/how-to/generate-documents" %}}) |
| a catalog author or tool builder | [Specification by layer]({{% relref "/reference/specification" %}}) | [Validate artifacts]({{% relref "/guides/how-to/validate-artifacts" %}}), [historical proof of concept BS-KI]({{% relref "/reference/examples/bs-ki-de" %}}) |
| responsible for a system | [Select and tailor with profiles]({{% relref "/guides/how-to/select-and-tailor-with-profiles" %}}) | [Profile projection and tailoring]({{% relref "/reference/specification/profile-projection" %}}), [Assessment layer]({{% relref "/reference/specification/assessment-format" %}}) |
| building an agent | [Integrate agents]({{% relref "/guides/how-to/integrate-agents" %}}) | [Machine-readable files]({{% relref "/reference/machine-readable" %}}) |
| a contributor or maintainer | [CONTRIBUTING.md](https://github.com/OpenRailAssociation/oscal4rail/blob/main/CONTRIBUTING.md) | [Architecture]({{% relref "/reference/architecture" %}}), [Documentation inventory]({{% relref "/guides/contributing/documentation-inventory" %}}) |

## By section

- **[What we are]({{% relref "/about" %}})**: why OSCAL4Rail exists and where the
  project comes from.
- **[How-to and FAQ]({{% relref "/guides" %}})**: the tutorial, guides for concrete
  tasks, answers to recurring questions, and how to contribute.
- **[Reference]({{% relref "/reference" %}})**: the specification of each layer, the
  architecture and its decisions, examples, and the files for download and for agents.

The sections follow [Diátaxis](https://diataxis.fr/): learning (tutorial), tasks
(how-to guides), description (reference) and background (explanation).

## Languages

English is the primary source. German is provided (the pages of this site, the tutorial
and the how-to guides); French and Italian are planned, at
least for the core documentation, the FAQ and the how-to guides. Further languages are
not planned. If you would like the documentation in another language, or want to help
with the French and Italian translations or with another language, please open an
[issue](https://github.com/OpenRailAssociation/oscal4rail/issues). The content in Git
itself (catalogs, schemas, examples) is not translated.

## For agents and tools

Start at {{< o4r-llms-link >}}. Every page is also available as Markdown at its URL
(`index.md`); see [Machine-readable files]({{% relref "/reference/machine-readable" %}}).
