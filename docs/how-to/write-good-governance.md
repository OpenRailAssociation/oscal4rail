<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# How-To: Write Good Governance Requirements

Putting requirements into a machine-readable catalog does not make them good. A catalog
is only as clear as the requirements in it. This guide is for the people who write
requirements: what makes a requirement clear to a reader and checkable for a machine,
before it is split into rules ([How-to: make requirements machine-evaluable](./make-rules-machine-evaluable.md))
or published ([How-to: author a catalog](./author-a-catalog.md)).

This is guidance for owners, not part of the framework. The framework does not write,
rephrase or approve requirements; that stays with the owner
([motivation](../motivation.md)). The examples are fictional, from the Example IT
Guideline of the [tutorial](../tutorials/getting-started.md).

## The principle

A good requirement means the same to every reader and can be answered with "met" or
"not met". If two teams can read the same sentence and implement it differently, the
sentence is the problem, not the teams. Machines make this visible: an agent that checks
a requirement can only be as exact as the requirement is.

## 1. One requirement, one obligation

A statement that holds several obligations cannot be met or not met; it can only be met
in part. Give each obligation its own requirement with its own ID, so a system can be
assessed, and a change reviewed, per obligation.

| Hard to check | Easier to check |
|---------------|-----------------|
| "Production systems must use multi-factor authentication, keep access logs and review accounts every year." | three requirements: multi-factor authentication; access logs; yearly account review |

Signals that a statement holds more than one obligation: several modal verbs, a list
inside a sentence, "and" between two duties, different duties for different contexts.

## 2. Say how binding it is, in the same words every time

Choose a small set of words for the strength of an obligation, define each once, and use
only these. A common choice is the one of
[RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) (*must*, *should*, *may*); your
language and your organisation may use others. What matters is that "must" never means
"should" in another chapter.

Words that leave room for interpretation, such as "appropriate", "where possible", "as
necessary", "in due time" or "state of the art", need a definition or a measurable
replacement. If the room is intended, say who decides and on what basis.

## 3. Write the condition and the exception into the requirement

State when the requirement applies and what is excluded, in the requirement itself and
not in a footnote or a different document.

- **When:** the context in which it applies (for example a system class).
- **Threshold:** a number with its unit, never "small" or "large".
- **Exception:** who may deviate, under which condition, and what replaces the
  requirement.

> Administrative access to production systems must use multi-factor authentication. For
> systems with fewer than 50 users, multi-factor authentication may be omitted for access
> from the internal network.

The threshold (50 users) and the exception (internal network) are explicit. A machine
can evaluate both ([rules layer](../reference/rules-layer.md)); a reader does not have
to guess.

## 4. Make it checkable

Ask for every requirement: how would someone find out that it is met, and what would
they look at? If there is no answer, the requirement is a wish, not a requirement.

- Name the **object** the requirement is about (a system, a process, a document).
- State the **observable result**, not the effort ("access logs are retained for 90
  days", not "logging is taken seriously").
- If a judgement by a person is needed, say so; a requirement that only a person can
  judge is legitimate, but it should not look like one a machine can check.

## 5. Define terms once

Use one term for one thing. If a word has a special meaning (for example "production
system"), define it once and refer to the definition. The same thing under two names
reads as two things, and a machine treats it so.

## 6. Keep the requirement apart from the explanation

Put the requirement into the statement and keep everything else out of it:

| Belongs in the statement | Belongs beside it |
|--------------------------|-------------------|
| what must be, and for whom | the reason ("why we require this") |
| condition, threshold, exception | hints on how to comply, accepted means of compliance |
| | examples, background, history |

The framework keeps these apart on purpose: the verbatim statement in one part,
interpretation and "how to comply" in other places
([catalog format](../reference/catalog-format.md)). Mixing them makes the statement
longer, harder to check and harder to change.

## 7. In a cascade: specialise, do not repeat or contradict

A requirement at one level of the cascade may only specialise the level above it, never
contradict it ([cascade as profiles](../reference/cascade-as-profiles.md)).

- **Refer, do not copy.** Select the upstream requirement by its ID instead of retyping
  it; a copy goes out of date silently.
- **Add only what your level adds.** A company standard states what the company requires
  beyond the law or the standard it implements.
- **Do not weaken.** If a lower level needs an exception to the upper level, it is a
  recorded deviation with an authority behind it, not a quiet change of wording
  ([profile projection and tailoring](../reference/profile-projection.md)).

## 8. Write for change

Requirements change; make the change visible.

- Change a requirement as a change: one reason, one reviewable difference, in a pull
  request with the owner's approval.
- Do not reword a requirement for style while changing its content in the same commit;
  the reviewer then cannot see what changed.
- Keep IDs stable. A requirement keeps its ID when its wording changes; a new ID means a
  new requirement ([catalog format](../reference/catalog-format.md)).

## Checklist before you publish

- [ ] Every requirement holds one obligation.
- [ ] The strength of each obligation uses a defined word.
- [ ] Conditions, thresholds (with unit) and exceptions are in the requirement.
- [ ] For each requirement it is clear how to find out that it is met.
- [ ] Special terms are defined once.
- [ ] Reasons, hints and examples are not part of the statement.
- [ ] Requirements of a lower level specialise, and refer to, the level above.
- [ ] The owner has read the generated review document and approved the version
      ([How-to: generate documents](./generate-documents.md)).

## What this guide does not do

It does not decide what your requirements say, and it does not replace the owner's
review. Tools and assistants can point to a sentence that looks like several
obligations; whether it is, and how to split it, is the owner's decision.
