<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# Motivation – Why OSCAL4Rail?

Governance has always been written down. What changes is the medium, and with it who
can read it.

## Governance 1.0: the past

Rules lived in binders, books and handbooks. They were read by people, interpreted by
people and applied by people. A new edition replaced the old one on the shelf.

## Governance 2.0: yesterday

Rules moved into Word, Excel and PowerPoint files, wikis, SharePoint sites, whiteboards
and e-mails. They became digital, but not machine-readable, and they spread across many
places. Every reader filters free text through their own context, so the same
requirement is implemented differently in different teams and companies. When a new
version appears, nobody can see what changed at the level of a single rule.

## Governance 3.0: what we need tomorrow

In the time of agentic AI, agents read, apply and check rules, too. They need the
requirement itself, not a document about it. Governance 3.0 is therefore
**code first, document second**: the machine-readable catalog in a Git repository is
the leading source, and the documents people read are generated from it. Every change is
a reviewed change to that source, and the difference between two versions is visible
rule by rule.

OSCAL4Rail is the framework for this step. It builds on
[NIST OSCAL](https://pages.nist.gov/OSCAL/) and adds what railway governance needs; the
layers are described in the [README](../README.md) and the
[architecture documentation](arc42.md).

## What we learned on the way

Making rules machine-readable is the easy part. The hard part is that the code must
still say what its owner meant. From this follow the principles the framework is built
around:

- **Only the owner can confirm the intent.** No tool, agent or service provider can
  decide whether the code means what the owner wrote. The framework makes that check
  possible; it never replaces it.
- **Requirement text is taken over verbatim.** An assistant may help to structure a
  catalog, but it does not rephrase the rule. The owner must recognise their own text.
- **The owner reviews a document, not code.** A review document is generated back from
  the catalog, and a round-trip check confirms that it matches
  ([generate documents](how-to/generate-documents.md)).
- **Approval is an explicit, traceable act.** Who approved which version, and when, is
  recorded in the repository ([author and publish a catalog](how-to/author-a-catalog.md)).
- **A change is reviewed as a change.** The owner checks the difference between two
  versions, not the whole catalog again.
- **Existing documents are a starting point, not the publication.** Extracting rules
  from old documents gives a first draft; what is published is what the owner approved
  ([start from existing documents](how-to/migrate-existing-governance.md)).

Without these principles, machine-readable governance creates new risks: the code
drifts silently away from the owner's intent, "it is code now" suggests a precision that
nobody checked, responsibility shifts to the tool, and one wrong rule is applied
automatically to every system. Known weak points of the framework itself are listed in
[failure modes](failure-modes.md).

## Why "4Rail"

Railway rules form a deep cascade: international standards, EU law, national law,
agency decisions, industry standards, company standards and finally the decisions of
single systems and teams. Each level may only specialise the level above, never
contradict it, and a change at the top affects everything below. Trains and services
cross borders, so one system has to meet several national implementations of the same
EU rule at once. OSCAL4Rail models this cascade explicitly
([cascade as profiles](reference/cascade-as-profiles.md)).

## Where this leads

The goal is an open standard for machine-readable railway governance under the
OpenRail Association: companies publish their own rules code-first, agents check systems
against them under human control, and changes become an ordinary engineering practice.
Once regulators publish rules in a machine-readable form, OSCAL4Rail is designed to take
them over as the upstream source. The relationship to the Law-as-Code movement is
described in [ADR-005](adr/ADR-005-law-as-code-relationship.md).
