# ADR-017: Multilingual Model: Same Rule Across Languages, with an Optional `reference-language` Marker

| Field | Entry |
|---|---|
| **ADR number** | 017 |
| **Status** | Accepted |
| **Summary of the decision** | Language versions of a requirement are the same rule, never an additional one: they share the stable, chapter-based control ID, and only title and statement differ, each verbatim from its own source. The framework never translates. An optional catalog prop `reference-language` records which version governs if versions diverge: one ISO 639 code per governing language, or the reserved value `all`; `all` and codes are mutually exclusive, and absence asserts nothing. One file per language stays the model (ADR-004); a file with language-tagged parts is not adopted. |
| **Relations** | amends [ADR-004](./ADR-004-one-catalog-file-per-regulation-per-language.md) |
| **Affected** | Layer 1 (multilingual catalogs), `docs/reference/catalog-format.md` §8, `tools/validate.py` |
| **Deciders** | Jens Grote, Simon Freihart |
| **Date** | 2026-10-27 |
| **Last review and reviewer** | n/a (restructured 2026-12-18, #131; the earlier form is in the Git history; the weights and the Pugh matrix are a reconstruction for the deciders to review) |
| **Issue** | [#7](https://github.com/OpenRailAssociation/oscal4rail/issues/7), PR [#46](https://github.com/OpenRailAssociation/oscal4rail/pull/46), [#131](https://github.com/OpenRailAssociation/oscal4rail/issues/131) |

## Decision and rationale

**D1. Language versions are the same rule.** They share the control ID; only title and statement differ;
no machine translation; the owner verifies equivalence (point 1 below).

**D2. `reference-language` is an optional marker, not an instruction to translate** (point 2).

**D3. Its value is one ISO 639 code or `all`; `all` and codes are exclusive; absence asserts nothing**
(points 3 to 5). Reason: the three real cases are a single master language (BS-KI), all versions equally
authentic (EU acts) and a de-facto reference language (norms) (fact 3).

**Not decided here:** how language versions reference each other (`catalog-format.md` §8.5); whether a
regulation is carried in more than one language (the owner's choice).

### Decision as recorded (2026-10-27)

**Anchor the "same rule across languages" invariant, and add an optional
catalog-metadata prop `reference-language` to mark which language version governs if
versions diverge.**

1. **Governing invariant (recorded).** Multiple language versions are the *same*
   requirement, expressed in different languages, never an additional requirement.
   The same stable, chapter-based control ID is reused across all language versions;
   only `title` and `statement` prose differ. No machine translation; each language
   version is verbatim from its own source. The owner verifies linguistic
   equivalence (MHC). (catalog-format §8.1.)

2. **`reference-language` is an optional marker, not an instruction to translate.**
   It records a fact the owner already knows: *"if in doubt, the definition in
   language X is authoritative."* The framework never generates or derives a
   language version from this value. (catalog-format §8.2.)

3. **Value range (hard rule).** A `reference-language` prop value MUST be **either**
   a single [ISO 639] language code **or** the reserved sentinel **`all`**. No other
   values are permitted. A validator MUST reject anything else.
   - exactly one language governs → one code (e.g. BS-KI: `de`);
   - a named subset governs equally → one `reference-language` prop per code;
   - every version governs equally → a single prop with value `all`.

4. **`all` and codes are mutually exclusive.** `all` already means "every version",
   so mixing it with an explicit code is contradictory and is a finding. A non-`all`
   code SHOULD name a language the regulation actually exists in; otherwise a finding.

5. **`reference-language` is optional; absence asserts nothing.** Absence means the
   owner has not singled out a governing language. **Absence is not the same as
   `all`.**

#### Scope note (Framework ≠ Content, ADR-007)

This ADR fixes the *mechanism* (an optional marker and its value range). It does not
author regulatory content and does not decide, for any real regulation, which
language governs; that remains the owner's declaration.

## Context and problem

### Problem statement

A railway regulation may exist in several languages. BS-KI, the catalog this
framework is derived from, is published in German, French, and Italian. EU acts are
published in all official languages. Norms are often authoritative in English. The
framework must say *how* a catalog carries more than one language, without ever
translating, and without turning "the same rule in another language" into a second,
unrelated rule.

Two questions had to be separated:

1. **How is multilingualism carried structurally?** (Already specified in
   `docs/reference/catalog-format.md` §8: same chapter-based ID = same rule; two
   NIST-native patterns; language carried by `prop[name="language"]`; cross-links
   and an edge-case Control Mapping.)
2. **Which language version governs if the versions diverge?** Raised in review of
   PR #46 (`simon-frei`, verbatim): *"we need to define for multi-language controls
   which is the source/main language somewhere. you think we should integrate it
   here?"*

This ADR records the decision on question 2 and anchors the governing invariant of
question 1, because the two are tightly coupled: the marker only makes sense under
the "same rule, not a second rule" invariant.

#### Facts and constraints

1. **The framework does not translate and does not judge equivalence.** Whether two
   language versions mean the same thing is the governance owner's editorial act
   (Meaningful Human Control). The framework provides structure, not content
   (Framework ≠ Content, [ADR-007](./ADR-007-tooling-foundation.md)). Deriving
   controls in other languages from one input was explicitly ruled out by the owner.
2. **Identity lives in the ID, expression in the text.** The stable, chapter-based
   control ID (§2) is the identity of a requirement; language versions sharing that
   ID are the same rule. This was already the catalog-format invariant; this ADR
   makes it a recorded decision.
3. **Authoritativeness is a regulatory fact, not a framework choice.** Who decides
   which version governs varies by regulator:
   - BS-KI: one master language (German), French/Italian derived (*"available in
     DE/FR/IT, master = DE"*).
   - EU acts: **all** official language versions are equally authentic, with no single
     master.
   - Norms: typically a de-facto English reference.
4. **Everything must stay NIST-conformant and format-portable.** Per
   [ADR-012](./ADR-012-canonical-serialization.md), YAML leads and JSON/XML are
   generated; the language carrier must survive conversion, so it is a `prop`, not
   an XML-only `@lang` attribute (catalog-format §8.3).

## Purpose

We make this decision in order to

- keep the language versions of a requirement one rule with one identity,
- record which version governs, as a fact the owner states,
- never let the framework translate or judge equivalence.

## Constraints and decision criteria

### Constraints

The facts and constraints are recorded in the context above (framework does not translate; identity
in the ID; authoritativeness is a regulatory fact; NIST-conformant and format-portable).

### Decision criteria

| ID | Criterion | Weight | Definition |
|---|---|---|---|
| K1 | Expresses the real cases | 3 | one master, a named subset, all equally authentic |
| K2 | Explicit and set by the owner | 3 | the owner can see and sign off the intent |
| K3 | No translation by the framework | 3 | no language version is generated or derived |
| K4 | Consistent and portable | 2 | uses the existing `prop` mechanism; survives conversion |
| K5 | Minimal | 1 | no new field, no new validator rule |

## Alternatives

| Alternative | Advantages | Disadvantages | Assessment |
|---|---|---|---|
| A. Infer the primary language implicitly (datum) | no new field | breaks with one file per language; not verifiable | the reference of the Pugh matrix |
| B. Let the framework translate | — | cannot judge equivalence; silent drift | ruled out by the owner |
| C. A single mandatory main-language field | explicit | cannot express the EU case | rejected |
| **D. Optional `reference-language`, ISO 639 codes or `all`** | all three cases; explicit; `prop`-based | needs a validator rule for the value range | **chosen** |

The detailed assessment follows below.

### Pugh matrix

Datum: **A**, implicit inference. `+` better, `S` same, `-` worse than the datum; the weighted sum is the sum of the weights of the `+` minus the sum of the weights of the `-`.

| Criterion | Weight | A (datum) | B | C | D |
|---|---|---|---|---|---|
| K1 Expresses the real cases | 3 | S | S | - | + |
| K2 Explicit and set by the owner | 3 | S | - | + | + |
| K3 No translation by the framework | 3 | S | - | S | S |
| K4 Consistent and portable | 2 | S | S | + | + |
| K5 Minimal | 1 | S | - | - | - |
| **Weighted sum** | | **0** | **-7** | **+1** | **+7** |

Reading and limits:

- **Reconstruction.** The alternatives and their assessment are from the original record; the weights and the scores were assembled on 2026-12-18 to make the reasoning visible. They were not the basis of the decision. The decider reviews them.
- **Sensitivity.** With K1 weighted 1, C reaches +3 and D +5; D stays first.

### The alternatives in detail

#### Alternative A: Infer the primary language implicitly (e.g. "first language listed")
- (+) No new field.
- (−) Breaks under one file per language (so there is no single "first"
  across sibling files).
- (−) Implicit, unverifiable; the owner cannot see or sign off the intent. Rejected.

#### Alternative B: Let the framework translate / generate other-language controls
- (−) The framework cannot judge linguistic equivalence (MHC); would create silent
  drift and false precision (Goodhart). Explicitly ruled out by the owner. Rejected.

#### Alternative C: A single mandatory "main language" field
- (−) Cannot express the EU case, where **all** official versions are equally
  authentic and there is no single master. Rejected.

#### Alternative D: Optional `reference-language`, ISO 639 code(s) or `all` (CHOSEN)
- (+) Expresses all three real cases (one master / named subset / all-equal).
- (+) Explicit and owner-set → verifiable, signed off (MHC).
- (+) Consistent with the existing `prop`-based mechanism (§8.3) and with
  multi-valued props like `applicability` (§6).
- (−) Needs a small validator rule for the value range (tracked with the constraints
  schema, #3).

#### Why `all`, not a frozen 24-code list, and not `any`
- An EU act is authentic in *all official languages*, and that set changes over
  time; `all` states the intent robustly without embedding a list that silently goes
  stale. An explicit multi-code list stays available when the authoritative set is a
  fixed, named subset.
- `all` is an **all**-statement (every version is equally authoritative). `any` would
  wrongly suggest "pick any one version", inviting Goodhart (choose the convenient
  one). `all` was chosen; `any` rejected.

## Consequences

### Consequences as recorded

#### Positive
- The owner can declare governance intent explicitly and verifiably, in one marker.
- Covers single-master (BS-KI), named-subset (norms), and all-equal (EU) uniformly.
- Stays valid NIST OSCAL and format-portable (prop, survives YAML↔JSON↔XML).
- Does not expand the framework into translation or equivalence judgement (MHC,
  ADR-007 preserved).

#### Negative / Risks
- A value-range check (ISO 639 or `all`; no mixing; code must be a present language)
  must be enforced by the constraints schema/validator, tracked with #3, not built
  in this ADR.
- `reference-language` is advisory metadata; it does not and must not *enforce* which
  text a consumer reads. It records intent for human adjudication, not automated
  precedence.

Status on 2026-12-18: the value range is checked by `tools/validate.py` (contract register,
reference-language entries, enforced). The YAML, JSON, XML round trip of the multilingual examples
passes ([ADR-027](./ADR-027-nist-metaschema-check-and-known-upstream-findings.md)).

### Follow-ups (as recorded)

- Encode the value-range rule (ISO 639 code **or** `all`; mutual exclusion; code must
  name a present language) in the OSCAL4Rail constraints schema (#3) and the
  validator.
- Enable the YAML↔JSON roundtrip verification for the multilingual examples so the
  new `reference-language` prop is shown to be preserved losslessly (examples
  `README.md`; wire into CI with #5/#14).

**Review trigger.** A regulator defines authoritativeness in a way the value range cannot express, or a catalog needs the language versions in one file.

## References

### Sources

- Catalog format: `docs/reference/catalog-format.md` §8 (esp. §8.1 invariant, §8.2
  reference language, §8.3 NIST carrier, §8.7 consistency).
- Worked example: `examples/multilingual/`.
- Issue [#7](https://github.com/OpenRailAssociation/oscal4rail/issues/7); review
  discussion on PR [#46](https://github.com/OpenRailAssociation/oscal4rail/pull/46).
- [ADR-007](./ADR-007-tooling-foundation.md) (Framework ≠ Content),
  [ADR-012](./ADR-012-canonical-serialization.md) (serialization / prop portability).

[ISO 639]: https://www.iso.org/iso-639-language-code

## Relation note (as recorded)

> **Relation note (2026-12-02, [#84](https://github.com/OpenRailAssociation/oscal4rail/issues/84)).**
> The multilingual model recorded here (`catalog-format.md` §8) amends
> [ADR-004](./ADR-004-one-catalog-file-per-regulation-per-language.md): one file per
> language is the model (§8.4); a file with language-tagged parts is not adopted.
