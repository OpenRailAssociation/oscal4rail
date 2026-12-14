<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# Motivation – Why OSCAL4Rail?

Governance has always been written down. What changes is the medium, and with it who
can read it. Seen like software, governance has had two releases so far, and it now
needs its next major release.

## The first release: the past

Rules lived in binders, books and handbooks. They were read by people, interpreted by
people and applied by people. A new edition replaced the old one on the shelf.

## The second release: yesterday

Rules moved into Word, Excel and PowerPoint files, wikis, SharePoint sites, whiteboards
and e-mails, and so did the evidence that they are met. Requirements and evidence became
digital, but not machine-readable, and they spread across many places. The document is
the requirement: versions live in file names, reviews happen by e-mail, and a change
stays invisible until somebody happens to notice it. Every reader filters free text
through their own context, so the same requirement is implemented differently in
different teams and companies. Managing the documents takes the effort that should go
into applying the rules.

## Why the next release is inevitable

Governance keeps getting more complex and changes ever faster. European law, national
law, standards, company guidelines and project requirements build on each other, change
more often and have to be shown to be met at any time.

Documents are made to be written, and somebody has to read them. With this volume and
pace, nobody reads everything, and a compliance check against documents is practically
impossible. What is needed today is compliance in real time: knowing at any moment which
requirements apply, whether they are met, and what a change means.

Documents cannot deliver that. The next major release of governance is therefore not an
option but inevitable: **from governance as a document to living compliance and
regulation.**

## The next major release: what we need tomorrow

In the time of agentic AI, agents read, apply and check rules, too. Given only PDF and
Word, an agent interprets instead of checking; automation then only makes the guessing
faster. An agent can check reliably only against requirements that are machine-readable
and stated as checkable units: each with its own ID, answerable as met or not met, and
with every piece of evidence pointing to exactly one of them.

The next major release of governance is therefore **code first, document second**:

- the machine-readable catalog in a version control system (Git) is the leading source;
- every version is a commit, with hash, time and author;
- reviews happen in pull requests, and the difference between two versions is visible
  rule by rule;
- PDF, Word, Excel, PowerPoint, HTML and print are views generated from it. The document
  does not disappear; it is generated.

Because the rules are code, they can be brought to where the work happens. Compliance is
checked while a decision is being made, when a change is still cheap, and not afterwards.
This is what makes compliance living instead of documented.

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
- **The agent checks, a human decides.** An agent prepares findings and evidence; the
  decision and the responsibility stay with people.
- **Requirement text is taken over verbatim.** An assistant may help to structure a
  catalog, but it does not rephrase the rule. The owner must recognise their own text.
- **Prose as written today is not deterministic enough for a machine.** Moving
  today's Word documents into an OSCAL catalog, as they are or rewritten, does not make
  the rules good or deterministic. One statement often holds several obligations,
  conditions and exceptions, and words like "should" or "where possible" leave room for
  interpretation. A machine-readable catalog therefore also needs requirements that are
  clearly understandable: not readable most of the time, but unambiguous for nearly every
  requirement, with as little room for interpretation as possible.
  Making the wording clear is the owner's work; the framework helps to make the
  remaining gap visible
  ([make requirements machine-evaluable](how-to/make-rules-machine-evaluable.md)).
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

OSCAL4Rail comes from the railway sector: it was started by railway companies, for
railway governance, and railway is where it is developed and tested first.

Railway is also one of the most demanding cases. Railway rules form a deep cascade:
international standards, EU law, national law, agency decisions, industry standards,
company standards and finally the decisions of single systems and teams. Each level may
only specialise the level above, never contradict it, and a change at the top affects
everything below. Trains and services cross borders, so one system has to meet several
national implementations of the same EU rule at once. OSCAL4Rail models this cascade
explicitly ([cascade as profiles](reference/cascade-as-profiles.md)).

![Regulatory cascade in IT governance: standards bodies and law with authorities merge into industry and company standards and reach the system](images/cascade-it.svg "The cascade in IT governance, as an example: two streams, standards and law, merge n:m into the organisation's own standards and reach the system. The named documents (ISO 27001, NIS2, IT-SiG, BSI IT-Grundschutz) are examples, and the selection is not complete: the figure shows the complexity, not every rule that applies. The structure is what the framework provides.")

The framework itself is not limited to railways. Catalogs, rules, change impact and
assessment work the same way for any organisation that has to turn regulation and its
own rules into checkable requirements; an organisation adds its own fields under its own
namespace ([adopt OSCAL4Rail](how-to/adopt-in-your-organisation.md)). What railway
contributes is the level of complexity the framework is built for: an organisation with
a flatter cascade uses fewer levels, not a different framework.

## Why we start with IT, and why the rest has to follow

The first step is the governance of IT systems. There are practical reasons for this
order:

- **The primary use case is there.** Railway companies translate legal requirements into
  internal IT governance, and these company rules are today scattered across PDF and Word
  documents ([architecture documentation](arc42.md), purpose).
- **The material and its owners are reachable.** Owners of IT rules can start now, and
  part of the upstream already exists in machine-readable form: the example cascade in
  this repository selects from a catalog published by the BSI
  ([cascade as profiles](reference/cascade-as-profiles.md)).
- **One cascade has to be proven first.** A first, complete chain through all four
  layers shows that the framework works, before it is extended.

IT is not where this ends. The cascade of railway regulation is not an IT cascade, and a
railway system has to meet rules from many domains at once. The same chain of levels,
with the same mechanism, applies to other parts of railway regulation, for example
customs and freight documents, train driver certification and route knowledge, ETCS,
control-command and signalling, the design and authorisation of trains, tenders,
manufacturer specifications and the ISO and EN standards they refer to. These are
examples of where the mechanism reaches; they are not modelled in this repository today.

![Regulatory cascade in railway regulation: international standard, EU directive and TSI, national rules in Germany, Switzerland and Austria, infrastructure manager rules, and the system that must meet all of them](images/cascade-railway.svg "The same cascade in railway regulation, as an example: one European rule, several national implementations, several infrastructure managers, one cross-border system. The named documents and organisations are illustrative and the selection is not complete: the figure shows the complexity, not every rule that applies, and is not verified against the primary sources. The structure is what the framework provides.")

The other domains have to follow, because the benefit grows with the number of domains
that publish machine-readable rules. If organisations publish their rules once in a
shared, machine-readable form, another railway can use them directly instead of
translating a document, in every direction and across borders. A framework that stays
limited to IT would repeat the problem it is meant to solve, one document landscape per
domain.

## Who provides the catalogs

OSCAL4Rail is only the framework. The machine-readable catalogs must be provided by the
owners who issue the rules, not by the project. This holds for IT governance as much as
for every domain named above. The project provides the formats, checks and documents for
the owner's review; it does not write, rephrase or approve rules. A domain therefore
starts when its owners decide to publish their rules code-first; the framework is ready
for them, but it cannot do this work in their place.

## Where this leads

The goal is an open standard for machine-readable railway governance under the
OpenRail Association: companies publish their own rules code-first, agents check systems
against them under human control, and changes become an ordinary engineering practice.
Once regulators publish rules in a machine-readable form, OSCAL4Rail is designed to take
them over as the upstream source. The relationship to the Law-as-Code movement is
described in [ADR-005](adr/ADR-005-law-as-code-relationship.md).
