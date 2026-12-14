---
title: "OSCAL4Rail"
description: "Machine-readable railway governance on top of NIST OSCAL"
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

> {{< o4r-summary >}}

OSCAL4Rail is a framework, not a content repository: it defines the structure in
which governance owners publish their own requirements, and the tooling that
checks it. Rule text is carried verbatim; only the owner of a requirement can
confirm that the machine-readable version says what they meant.

## The four layers and the profile

| Building block | Question it answers | Basis | Reference |
|-------|---------------------|-------|-----------|
| **(1) Catalog** | What is required? (verbatim rule text, stable IDs, applicability) | [NIST OSCAL Control Layer](https://pages.nist.gov/OSCAL/learn/concepts/layer/control/) | [Catalog format]({{% relref "/reference/specification/catalog-format" %}}), [cascade as profiles]({{% relref "/reference/specification/cascade-as-profiles" %}}) |
| **(2) Rules** | Under which conditions does a requirement apply? | New, OSCAL-native ([ADR-018]({{% relref "/reference/architecture/adr/adr-018" %}})) | [Rules layer]({{% relref "/reference/specification/rules-layer" %}}) |
| **(3) Change Impact** | What changed between two versions, and what does it affect? | New, VCS-native ([ADR-019]({{% relref "/reference/architecture/adr/adr-019" %}})) | [Change Impact layer]({{% relref "/reference/specification/change-format" %}}) |
| **Profile** | Which requirements apply to a system, how are they classified, and where did the organisation deviate, on whose authority? | [NIST OSCAL Profile model](https://pages.nist.gov/OSCAL/learn/concepts/layer/control/profile/) ([ADR-021]({{% relref "/reference/architecture/adr/adr-021" %}}), proposed) | [Profile projection and tailoring]({{% relref "/reference/specification/profile-projection" %}}) |
| **(4) Assessment** | Is a requirement fulfilled by a given system? | [NIST OSCAL Assessment Layer](https://pages.nist.gov/OSCAL/learn/concepts/layer/assessment/) ([ADR-020]({{% relref "/reference/architecture/adr/adr-020" %}})) | [Assessment layer]({{% relref "/reference/specification/assessment-format" %}}) |

Layers 1 and 4 and the profile build on NIST OSCAL; layers 2 and 3 are not part of NIST
OSCAL and are specified here. The status of each building block is stated in its
reference page and in the [architecture decisions]({{% relref "/reference/architecture/adr" %}}).

Profiles are used twice: each level of the regulatory cascade is a profile over the level
above, and a system's baseline is a profile generated from the rules and tailored by the
organisation, with a recorded decision for every deviation. Profiles only select and
classify requirements; they never change the requirement text. The assessment starts from
the system's resolved profile.

## The regulatory cascade

Railway requirements are layered: international and EU rules are specialised by
national law and agencies, adapted by industry standards, and implemented by
companies and their systems. Each level may only specialise its parent, never
contradict it. OSCAL4Rail models every level as an OSCAL catalog or profile, so
that the cascade becomes a profile chain and a change at one level can be traced
to the levels below. Details: [Regulatory cascade as an OSCAL profile chain]({{% relref "/reference/specification/cascade-as-profiles" %}}).

## Where to start

The [navigation guide]({{% relref "/navigation" %}}) lists the entry points by role. In short:

- **New to OSCAL4Rail:** [Motivation]({{% relref "/about/motivation" %}}), then the [getting-started tutorial]({{% relref "/guides/getting-started" %}}).
- **Introducing OSCAL4Rail in your organisation:** [adopt OSCAL4Rail]({{% relref "/guides/how-to/adopt-in-your-organisation" %}}) and [author and publish a catalog]({{% relref "/guides/how-to/author-a-catalog" %}}).
- **Publishing or checking a catalog:** [How-to guides]({{% relref "/guides/how-to" %}}) and the [historical proof of concept BS-KI]({{% relref "/reference/examples/bs-ki-de" %}}).
- **Contributing:** read [CONTRIBUTING.md](https://github.com/OpenRailAssociation/oscal4rail/blob/main/CONTRIBUTING.md), [GOVERNANCE.md](https://github.com/OpenRailAssociation/oscal4rail/blob/main/GOVERNANCE.md) and the [open issues](https://github.com/OpenRailAssociation/oscal4rail/issues). Every commit carries a DCO sign-off.
- **Agents and tools:** start at {{< o4r-llms-link >}}. Every page is also available as Markdown (`index.md` at the page URL, unchanged from the repository), and the schemas, catalogs and examples are published as files.

OSCAL4Rail is an incubation project of the [OpenRail Association](https://openrailassociation.org), licensed under Apache-2.0.
