# OSCAL4Rail Catalog Format (Railway Profile over NIST OSCAL)

**Status:** Draft · **Layer:** 1 (Catalog) · **Base:** NIST OSCAL Catalog model
**Issue:** [#2](https://github.com/OpenRailAssociation/oscal4rail/issues/2)

This is a **reference specification** of the railway-specific conventions that an
OSCAL4Rail catalog follows *in addition to* the NIST OSCAL Catalog model. NIST
defines the structure; this document defines the conventions a railway governance
catalog must obey so that every catalog uses the same ID scheme, applicability
model, and mandatory fields.

> **Framework ≠ Content** ([ADR-007](../adr/ADR-007-tooling-foundation.md)). This
> document specifies the *shape* of a catalog. It never prescribes regulatory
> content. Rule text is authored by the governance owner and carried verbatim.

The conventions below were **observed on a proof of concept**, not invented: the
Swiss *Nationaler Branchenstandard Kundeninformation* (BS-KI),
[`catalogs/bs-ki/de/bs-ki-de.yaml`](../../catalogs/bs-ki/de/bs-ki-de.yaml). Every
rule in this spec cites a verbatim example from that catalog.

BS-KI is a **historical artifact** of the Hack4Rail challenge, built to show that the
method works. It is **not a reference catalog and not a conformance subject** of the
framework: the framework does not own the standard, does not maintain the catalog and
does not bring it into line with this specification. Where the catalog deviates from
the spec, the spec is right and the catalog stays as it is. See
[`catalogs/bs-ki/README.md`](../../catalogs/bs-ki/README.md).

Source of the standard itself:
<https://www.oev-info.ch/de/branchenstandard/nationaler-branchenstandard-kundeninformation>

---

## 1. Base model and relationship to NIST

An OSCAL4Rail catalog **is** a valid NIST OSCAL `catalog`. It MUST validate against
the pinned NIST OSCAL Catalog schema (`schemas/nist/oscal-catalog.json`, version
pinned in `schemas/nist/manifest.json`, see [ADR-008] and `schemas/README.md`).

Railway conventions are expressed **only** through mechanisms NIST already provides:

| Convention carried via | NIST mechanism |
|---|---|
| Stable IDs | `group/@id`, `control/@id` |
| Verbatim rule text | `control/parts[name="statement"]/prose` |
| Applicability | `control/props[name="applicability"]` (`value` + `class`) |
| Provenance | `metadata/props` and `control/props[name="source-chapter"]` |
| Language / country | `metadata/props[name="language" | "country"]` |

The props in this table that NIST does not define (`applicability`, `source-chapter`,
`language`, `country`) carry the OSCAL4Rail namespace (`ns`), see §4 and §5.

OSCAL4Rail does **not** fork NIST and does **not** add new top-level fields. The
additive constraints are validated by a separate OSCAL4Rail constraints schema
(see [#3](https://github.com/OpenRailAssociation/oscal4rail/issues/3)); this spec is
the human-readable contract that schema enforces.

---

## 2. ID scheme

**Rule.** IDs are **chapter-based**, never page-based. The chapter number from the
source regulation is the stable identity of a control; page numbers change between
layouts and reprints and MUST NOT appear in an ID.

**Format.**

```
<regulation>-<chapter>[.<section>][-<context>]
```

- `<regulation>` — short, lowercase, stable slug of the regulation (e.g. `bs-ki`).
- `<chapter>` — top-level chapter number → used for `group/@id`.
- `<chapter>.<section>` — chapter and section → used for `control/@id`.
- `[-<context>]` — optional suffix for a context-specific variant of the same rule.

**Verbatim example** (BS-KI):

```yaml
groups:
- id: bs-ki-2                 # group = chapter 2
  title: Allgemeine Informationsinhalte der Kundeninformation
  controls:
  - id: bs-ki-2.1             # control = chapter.section 2.1
    title: Aktuelle Uhrzeit
```

**Invariant.** The chapter number encoded in the ID MUST equal the value of the
mandatory `source-chapter` prop on the same control (§4). This double-encoding lets
a tool cross-check that IDs were derived from chapters, not reassigned by hand.

```yaml
  - id: bs-ki-2.1
    props:
    - name: source-chapter
      ns: https://oscal4rail.openrailassociation.org/ns
      value: '2.1'            # equals the chapter part of the ID
```

---

## 3. Verbatim rule text (hard invariant)

**Rule.** The normative rule text is carried **verbatim** in a part named
`statement`. The text is a 1:1 copy of the source regulation — no paraphrasing, no
summarizing, no LLM rewriting. The governance owner must be able to recognize their
own wording unchanged. This protects against *silent drift* and *Goodhart's law*
(“machine-readable” must never become a proxy that replaces fidelity to intent).

**Where.** `control/parts[name="statement"]/prose`.

**What is preserved.** Original line breaks, bullet markers, and in-text
cross-references (e.g. “siehe Abschnitt 6.5”) are kept as written. Cross-references
are **not** rewritten into links in the statement text; they remain part of the
verbatim quote.

**Verbatim example** (BS-KI 2.1, unchanged from source):

```yaml
    parts:
    - name: statement
      prose: 'Bei Haltestellen mit weniger als 800 Ein- und Aussteigern pro Tag kann auf die Angabe der
        Uhrzeit verzichtet werden.


        Die aktuelle Uhrzeit ist für die Kundschaft ein zentrales Element zur Orientierung. Sie kann analog
        oder digital dargestellt werden (Informationen zur Darstellung siehe Abschnitt 6.5).'
```

**Invariant.** A `statement` part MUST exist and MUST NOT be empty for every
control. Interpretation, guidance, and “how to comply” belong to other layers
(Rules/AMC, Layer 2), never inside the verbatim statement.

---

## 4. Mandatory props beyond NIST OSCAL

NIST does not require provenance for governance use. OSCAL4Rail does, so that every
statement can be traced back to its exact source and verified by the owner.

These props are not NIST names. NIST allows only a short, closed list of prop names without a
namespace (for example `keywords` in the metadata, `label`, `sort-id` and `alt-identifier` on
controls); the lists are generated from the pinned metaschema in `schemas/nist/name-lists.json`
([ADR-023](../adr/ADR-023-nist-metaschema-name-constraints.md)). Every prop of this section
therefore carries the OSCAL4Rail namespace `https://oscal4rail.openrailassociation.org/ns`
in its `ns` field (§5).

### 4.1 Catalog metadata props (`catalog/metadata/props`)

| prop `name` | Required | Meaning | BS-KI value (verbatim) |
|---|---|---|---|
| `country` | yes | ISO country of the regulation | `CH` |
| `language` | yes | ISO 639-1 language of this file | `de` |
| `reference-language` | recommended when multilingual | Language(s) that *govern* if versions diverge; [ISO 639] code(s) or the sentinel `all` (§8.2) | `de` |
| `source-document` | yes | Source file the catalog was extracted from | `BS-KI_DE.pdf` |
| `source-url` | recommended | Canonical public URL of the source | `https://www.oev-info.ch/...` |
| `source-version` | recommended | Version label used by the source | `'1.0'` |
| `source-date` | recommended | Publication date of the source | `2026-01` |

**Example** (the values are those of BS-KI; the props are written as this specification
requires, with the `ns` that the BS-KI file predates):

```yaml
  metadata:
    title: Nationaler Branchenstandard Kundeninformation (BS-KI)
    props:
    - name: country
      ns: https://oscal4rail.openrailassociation.org/ns
      value: CH
    - name: language
      ns: https://oscal4rail.openrailassociation.org/ns
      value: de
    - name: source-document
      ns: https://oscal4rail.openrailassociation.org/ns
      value: BS-KI_DE.pdf
    - name: source-version
      value: '1.0'
    - name: source-date
      value: 2026-01
```

**OSCAL version.** `metadata/oscal-version` is a NIST field, declared per catalog. It need not equal
the version the framework pins ([ADR-008](../adr/ADR-008-reproducible-schema-acquisition.md)): catalogs of
a cascade may be written for different OSCAL versions, and an upstream catalog of another owner keeps the
version it was published in. The validator checks every catalog against the pinned schema and reports
a different declared version without failing the run ([ADR-013](../adr/ADR-013-validator-consolidation.md)).

### 4.2 Control-level prop (`control/props`)

| prop `name` | Required | Meaning |
|---|---|---|
| `source-chapter` | yes | Original chapter number, carried verbatim; equals the chapter part of the control ID (§2) |

### 4.3 The owner's approval (`metadata.actions`)

A published version of a catalog carries the governance owner's approval in the catalog
itself, as a NIST OSCAL approval action ([ADR-026](../adr/ADR-026-owner-approval-in-the-artifact.md)): NIST defines the action type
`approval` as "An approval of a document instance's content". The approval depends on no
feature of a version control system or forge (DCO trailer, signed commit or tag,
pull-request approval); version control provides the history only. Which roles approve, and
by which process, is the organisation's decision.

An approval action **MUST** have `type: approval`, `system: http://csrc.nist.gov/ns/oscal`, a
`date` and at least one `responsible-parties` entry whose `role-id` is declared in
`metadata.roles` and whose `party-uuids` are declared in `metadata.parties`. It **MUST**
carry the OSCAL4Rail prop `catalog-version`, equal to `metadata.version`: an approval applies
to the version that carries it. With `--strict`, a catalog **MUST** carry an approval of its
version; with `--strict --draft`, a missing approval, or an approval of the previous version,
is reported as a note, so that a draft can be checked before the owner's review.

```yaml
  metadata:
    version: '1.0'
    roles:
    - id: governance-owner           # the organisation's role
      title: Governance owner
    parties:
    - uuid: <party uuid>
      type: organization
      name: <the organisation or person that approves>
    actions:
    - uuid: <action uuid>
      date: '2026-12-15T00:00:00Z'
      type: approval
      system: http://csrc.nist.gov/ns/oscal
      props:
      - name: catalog-version
        ns: https://oscal4rail.openrailassociation.org/ns
        value: '1.0'
      responsible-parties:
      - role-id: governance-owner
        party-uuids:
        - <party uuid>
```

The framework checks the form: the action is present, its role and parties are declared, its
version matches. It does not check that the right person approved; that is the
organisation's process and its repository permissions.

---

## 5. Metadata profile layers (incl. the organization-specific block)

> **Status.** This section rests on [ADR-009](../adr/ADR-009-adaptive-metadata-model.md)
> as amended by [ADR-025](../adr/ADR-025-one-lifecycle-pattern-and-core-props.md). The core props and the `ns` rule are enforced by the
> tools; the jurisdiction and org layers are specified, no tool checks them yet.

The mandatory props in §4 are the **core** provenance fields. Beyond them,
OSCAL4Rail uses **one** metadata model that adapts by *layering profiles*, never by
forking the schema. This is the subject of
[ADR-009](../adr/ADR-009-adaptive-metadata-model.md); the catalog format references
its mechanism, it does not redefine it.

Extensions are carried **only** through NIST `prop` with an organizational
namespace (`ns`) — the NIST-sanctioned extension point, so every OSCAL4Rail catalog
stays valid NIST OSCAL (ADR-008). Three layers:

| Layer | `ns` (pattern) | Who owns it | What it carries |
|---|---|---|---|
| **Core** | `…/ns` | OSCAL4Rail | Sector-wide, jurisdiction-neutral: `cascade-level` (mandatory), `lifecycle-status` (optional) ([ADR-025](../adr/ADR-025-one-lifecycle-pattern-and-core-props.md)) |
| **Jurisdiction** | `…/ns/jurisdiction/<country-code>` | Owner SSOT (generated) | Country/regime-specific props and enums: `theme-maingroup`, `theme-subgroup`, `legal-space`, `scope-structure` |
| **Org / variant** | `…/ns/org/<org-id>` | Adopting organization | **The company-/vehicle-series-specific block** — the native “addendum” home: `deviates-from`, `exception-for`, `vehicle-series` |

The mandatory props of §4 and the applicability props of §6 are in the core namespace
(`…/ns` is `https://oscal4rail.openrailassociation.org/ns`, [ADR-024](../adr/ADR-024-oscal4rail-namespace.md)). The constraints schema requires the namespace on
the mandatory props of §4 (`country`, `language`, `source-document`, `cascade-level`, `source-chapter`);
a prop of that name in another namespace does not satisfy it.

**The organization-specific block.** The `org/<org-id>` layer is where a specific
undertaking, infrastructure manager, or vendor places its own fields. Per ADR-009:

- *“Adaptation means selecting and layering profiles, never editing or forking the
  schema.”*
- A native **addendum** specialization **is an OSCAL profile** that imports and
  concretizes a parent catalog and may carry local deviations; conformance flows
  downward (a child may specialize, never contradict its parent — ADR-006 (a)).

**Framework ≠ Content boundary (ADR-007).** This spec documents only the *mechanism*
(the `ns` extension point and the profile layer). The **content** of an org block —
the concrete company fields and values — is owned by the adopting organization and
“kept in the adopting organization’s private repository, not here” (ADR-009). The
framework MUST NOT author or silently extend an owner’s org-specific vocabulary.

**Invariant.** A catalog **MUST** carry the core prop `cascade-level`, with a value of the
`cascade-level` vocabulary ([cascade-as-profiles.md §4](./cascade-as-profiles.md)). The core
prop `lifecycle-status` is optional; if present, its value **MUST** be one of
`experimental`, `deprecated`, `superseded`, `withdrawn`, and a catalog without it is current.
Jurisdiction and org props are optional at the framework level and become mandatory only when the
corresponding profile is selected. No extension may collide with a NIST field name;
all extensions live under an `ns`. A prop or part whose name NIST does not define for its
context **MUST** carry an `ns`.

> **The core props ([ADR-025](../adr/ADR-025-one-lifecycle-pattern-and-core-props.md)).** `cascade-level` is the level of the regulatory
> cascade the catalog belongs to; its value is the owner's declaration and is not set by the
> framework (ADR-007). `lifecycle-status` says what happened to the catalog as an entry,
> with the words of the control status (§7.1, [ADR-022](../adr/ADR-022-lifecycle-nist-status.md)).
> It states no validity, which comes from the rules layer (ADR-022), and it is not derived
> to the controls or from them. Both are checked by the constraints schema.
> `catalogs/bs-ki` does not carry `cascade-level` (historical proof of concept,
> `catalogs/bs-ki/README.md`).
> The rule that every extension lives under an `ns` is in force and checked by
> `tools/validate.py --nist-names` ([ADR-023](../adr/ADR-023-nist-metaschema-name-constraints.md));
> the CI gate runs it on every versioned catalog and example except `catalogs/bs-ki`
> (contract register entry CAT-18).

---

## 6. Applicability model

A single rule often applies **differently** depending on context: binding in one
transport mode, only recommended in another. OSCAL4Rail models this with one
`applicability` prop **per context**, where:

- **`value`** = the **obligation** level in that context, and
- **`class`** = the **context** the obligation applies to.

**Verbatim example** (BS-KI 2.1 — the same rule, two obligation levels across
contexts):

```yaml
    props:
    - name: applicability
      ns: https://oscal4rail.openrailassociation.org/ns
      value: verbindlich
      class: haltestelle.bahn
      remarks: v e – verbindlich (abgeltungsberechtigt), empfohlen (eigenwirtschaftlich)
    - name: applicability
      ns: https://oscal4rail.openrailassociation.org/ns
      value: empfohlen
      class: haltestelle.bus-tram-metro
    - name: applicability
      ns: https://oscal4rail.openrailassociation.org/ns
      value: empfohlen
      class: haltestelle.schiff
    - name: applicability
      ns: https://oscal4rail.openrailassociation.org/ns
      value: empfohlen
      class: haltestelle.seilbahn
    - name: applicability
      ns: https://oscal4rail.openrailassociation.org/ns
      value: verbindlich
      class: fahrzeug-innen.bahn
```

### 6.1 Obligation (the `value`)

The obligation vocabulary is **defined by the regulation**, not by the framework.
In BS-KI the two observed values are `verbindlich` and `empfohlen`, with the
regulation’s own gloss carried verbatim in `remarks`:

> `v e – verbindlich (abgeltungsberechtigt), empfohlen (eigenwirtschaftlich)`

**Rule.** The set of allowed obligation values is a per-catalog decision and SHOULD
be stated once (in metadata remarks or the catalog’s source gloss). OSCAL4Rail does
not impose a universal obligation enum, because obligation terms are regulatory
content (ADR-007).

### 6.2 Context (the `class`)

The `class` is a **dot-separated context path**, read most-significant-first. It
expresses a point in a multi-dimensional context space. In BS-KI the dimensions
are *location* × *transport mode*, plus non-physical contexts such as data delivery:

| Dimension | Observed values (verbatim from BS-KI) |
|---|---|
| location | `haltestelle`, `fahrzeug-innen`, `fahrzeug-aussen.{seite,front,heck}`, `daten.einlieferung` |
| transport mode | `bahn`, `bus-tram-metro`, `schiff`, `seilbahn` |

Examples of composed classes actually used:
`haltestelle.bahn`, `fahrzeug-innen.schiff`, `fahrzeug-aussen.seite.bus-tram-metro`,
`daten.einlieferung`.

**Rule (MECE).** For a given catalog, the context dimensions and their allowed
values form a controlled vocabulary. The vocabulary MUST be:

- *mutually exclusive* — a context path denotes exactly one point in the space, and
- *collectively exhaustive* — every context in which a rule can apply has a path.

Not every context is `location.transport`. BS-KI uses `daten.einlieferung` (data
delivery) — a non-physical context. The model is therefore “a context class drawn
from the catalog’s controlled vocabulary”, **not** a fixed `location×transport`
grid. A catalog MAY define its own dimensions; it MUST declare them (§6.3, contract register
`docs/contract-register.yaml`, entry CAT-08; a known limit applies to class paths of unequal
length).

### 6.3 Declaring the vocabulary

Because `class` values are a controlled vocabulary, a catalog MUST make the allowed
dimensions and values declarable so a validator can reject typos (e.g.
`haltstelle.bahn` in a catalog whose location values are `haltestelle` and
`fahrzeug-innen`; contract register entry CAT-09). The declaration is made in the catalog's
own metadata, in the OSCAL4Rail namespace; the names and values are the owner's, the
framework defines none.

**Declaring the dimensions.** A catalog names its dimensions with one metadata prop
`applicability-dimension` per dimension, in the order of the class path:

```yaml
  metadata:
    props:
    - name: applicability-dimension
      ns: https://oscal4rail.openrailassociation.org/ns
      value: location
    - name: applicability-dimension
      ns: https://oscal4rail.openrailassociation.org/ns
      value: transport
```

With the declaration, every `class` MUST have one segment per declared dimension, and the
rules layer can be checked against the catalog: `context('<dimension>')` must name a
declared dimension (or an ordinal scale of the rule-set), and the static applicability
must agree with the rules ([rules-layer.md §7](./rules-layer.md)). A catalog that uses
`applicability` classes of the same length and declares no dimension fails the validator.

**Declaring the allowed values.** A catalog MAY declare the allowed values of a dimension
with one metadata prop `applicability-value` per value. The `class` of the prop names the
dimension, the `value` is one path segment (no dot):

```yaml
    - name: applicability-value
      ns: https://oscal4rail.openrailassociation.org/ns
      class: location
      value: stop
    - name: applicability-value
      ns: https://oscal4rail.openrailassociation.org/ns
      class: location
      value: vehicle-interior
```

For a dimension with declared values, the segment of every `class` at that dimension's
position MUST be one of them; anything else is a typo and an error. A dimension without
declared values is not restricted. A value that names a dimension the catalog does not
declare, a value with a dot, and a value declared twice are errors. A declared value that no
control uses is allowed: the vocabulary may be wider than its current use.

**Known limit: class paths of unequal length.** The declaration is positional: segment *n*
belongs to dimension *n*. A catalog whose class paths differ in length (optional or nested
dimensions, as in the BS-KI proof of concept with `daten.einlieferung` and
`fahrzeug-aussen.seite.bahn`) cannot declare its dimensions this way. Such a catalog is not
checked for a declaration, and its values are not enforced. No catalog in use needs it so
far; it is taken up when an owner catalog does ([#118](https://github.com/OpenRailAssociation/oscal4rail/issues/118)).

**Invariant.** `class` MUST NOT be empty on an `applicability` prop. An empty or
missing context makes the obligation meaningless.

---

## 7. Groups and controls

- A `group` corresponds to a **chapter** of the regulation; `group/@id` is
  `<regulation>-<chapter>`.
- A `control` corresponds to a **section**; `control/@id` is
  `<regulation>-<chapter>.<section>`.
- Group and control `title` are carried verbatim from the regulation’s headings.

**Verbatim example:**

```yaml
- id: bs-ki-2
  title: Allgemeine Informationsinhalte der Kundeninformation
  controls:
  - id: bs-ki-2.1
    title: Aktuelle Uhrzeit
  - id: bs-ki-2.2
    title: Name der Haltestelle
```

### 7.1 Lifecycle of a control (ADR-022)

A control is **never deleted**. When a requirement is phased out, replaced or merged into
another one, the control stays in the catalog and states its lifecycle with the NIST OSCAL
control prop `status` ([ADR-022](../adr/ADR-022-lifecycle-nist-status.md)). This keeps
every published id resolvable for the rules, mappings, profiles and change reports that
refer to it.

**Rule (closed set).** `props[name="status"]` on a control, in the default OSCAL namespace
(no `ns`), takes exactly one of four NIST values. The descriptions are quoted from the
NIST OSCAL v1.2.3 catalog metaschema:

| `status` value | NIST description (verbatim) |
|---|---|
| `experimental` | "This control is a pilot or proposed control; not yet required." |
| `deprecated` | "This control will be withdrawn. The withdrawn timeline or milestone may be described in the remarks." |
| `superseded` | "This control has been superseded by the artifact indicated by one or more "superseded-by" links or as described in the remarks." |
| `withdrawn` | "The control is no longer used. It may have been retired, incorporated into another control, or moved to a different control." |

A control without a `status` prop is current. The NIST values `reserved`, `conditional`
and `modified` are not used in an OSCAL4Rail catalog (reasons in ADR-022, Decision point 2);
a validator rejects them and any other value. At most one `status` prop per control.

**Successor.** The successor of a retired control is named with link relations on the
control (`links[rel=...]/@href`, typically a fragment `#<control-id>`): `incorporated-into`
and `moved-to`, which NIST enumerates for control links, and, for `superseded`,
`superseded-by`, which the NIST description of that status names (the NIST list of link
relations allows other values).

**Statement stays.** A retired control keeps its non-empty verbatim `statement` (§3). NIST
allows dropping it for `withdrawn` and `superseded`; OSCAL4Rail does not, so the owner and
every downstream reader still find the original wording.

**No deletion (publication check).** A control id that exists in the previous published
version of the catalog MUST exist in the new version. This is checked against the previous
version, given explicitly to the validator (`validate.py --strict --previous <file>`). A
missing id is an error at publication, not a change category.

**Two lifecycles.** The control status says what happened to the catalog entry. Whether a
rule is in force is stated by the rule status in the rules layer
([rules-layer.md §3.2](./rules-layer.md)). The two are separate facts about separate
objects; neither is derived from the other, and no tool checks whether they fit together
(that is content, ADR-019 D8).

```yaml
  - id: ex-1.3
    title: Example of a retired requirement
    props:
    - name: source-chapter
      ns: https://oscal4rail.openrailassociation.org/ns
      value: '1.3'
    - name: status
      value: withdrawn
    links:
    - href: '#ex-1.2'
      rel: incorporated-into
    parts:
    - id: ex-1.3_smt
      name: statement
      prose: The verbatim text of the requirement as last published.
```

The example uses an invented placeholder regulation (`ex`), not a real one.

---

## 8. Multilingual model

A regulation may exist in several languages; carrying more than one is **optional**. A catalog
declares **one** language, and a regulation that exists in several is carried as one catalog per
language (§8.4). The framework records *how* the language versions relate, using only NIST OSCAL
mechanisms. It does not decide which languages a regulation has, and it does not translate.

### 8.1 The governing invariant: same rule, not a second rule

**Multiple language versions are the *same* requirement, expressed in different
languages, never an additional requirement.** The identity of a requirement lives
in its **stable, chapter-based ID** (§2), not in its text. Two language versions
that share the same control ID are, by definition, *one and the same rule*; a
different ID would wrongly turn “the same rule in another language” into a second,
unrelated rule.

Consequences that follow directly from this invariant:

- **ID = identity, language = expression.** The same stable ID is reused across all
  language versions of a requirement. Chapter numbers and IDs stay consistent across
  languages; only `title` and the `statement` prose (the *linguistic* content) differ.
- **The author/owner decides the languages.** A requirement may exist in one
  language, or in many (identified by an [ISO 639] code). The framework imposes
  neither a minimum set nor completeness; the set of languages is edited by the
  governance owner to suit their need.
- **No machine translation (verbatim invariant, §3 restated).** Each language
  version is verbatim from *its own* language source. The framework never generates
  a translation and never paraphrases one language from another.
- **The owner verifies the linguistic equivalence (Meaningful Human Control).**
  Whether a language version faithfully expresses *the same* requirement is judged by
  the governance owner, not by the framework and not by any tool. A shared ID is the
  framework’s *claim* of sameness; confirming that claim is the owner’s editorial act.

### 8.2 Reference language: which language version governs

§8.1 says every language version is the *same* rule. In practice the versions can
drift apart: a translation is sharpened, a typo is fixed on one side only. The
framework therefore lets the owner **declare which language version governs if the
versions diverge**, through an optional catalog-metadata prop
`reference-language` (§4.1).

This is a **marker, not an instruction to translate.** The framework never generates
a language version from another and never derives controls in other languages from
a `reference-language` value. The prop only records a fact the owner already knows:
*"if in doubt, the definition in language X is authoritative."* Which version is
authoritative is a regulatory fact owned by the author/owner, not a framework
decision (Framework ≠ Content, ADR-007; Meaningful Human Control).

**Value range (hard rule).** The value of a `reference-language` prop MUST be
either:

- a single [ISO 639] language code (e.g. `de`), or
- the reserved sentinel **`all`**, meaning *all language versions present are equally
  authoritative*, so no single version governs.

No other values are permitted. A validator MUST reject anything that is neither a
well-formed ISO 639 code nor the exact token `all`.

**One authoritative language, or several, or all: three cases.**

| Case | How to express it | Example |
|---|---|---|
| exactly one language governs | one `reference-language` prop with that ISO 639 code | BS-KI: `de` in the `de`, `fr`, and `it` files alike (“available in D/F/I, master = D”) |
| a named subset governs equally | one `reference-language` prop per authoritative language | a norm authoritative in `en` and `fr` |
| every version governs equally | a single `reference-language` prop with value `all` | an EU regulation whose official language versions are all equally authentic |

**Invariants.**

- `all` MUST NOT be combined with any ISO 639 code; the two forms are mutually
  exclusive (`all` already means “every version”, so adding a code is contradictory).
- Every non-`all` `reference-language` code SHOULD name a language that the
  regulation actually exists in (a catalog with that `language` prop). A
  `reference-language` pointing at a language that is not present is a finding.
- `reference-language` is **optional**. Its absence asserts nothing: the owner has
  simply not singled out a governing language. Absence is not the same as `all`.

Why `all` and not a frozen 24-code list for the EU case: EU acts are authentic in
*all official languages*, and that set changes over time. `all` states the
regulatory intent (“every official version is equally authentic”) robustly, without
embedding a list that silently goes stale when the set of languages changes. An
explicit multi-code list remains available when the authoritative set is a fixed,
named subset rather than “all”.

### 8.3 Carrying language: NIST mechanism

NIST OSCAL (the pinned [1.2.3] JSON model, `schemas/nist/manifest.json`) does **not**
expose an XML-style `@lang` attribute in its JSON schema. Language is therefore
carried, NIST-conformantly, through a **`prop` named `language`** whose value is an
[ISO 639] code (§4.1). This is the mechanism §8.4 and §8.5 build on.

**Why a `prop`, not `@lang` (format-portability).** The leading format is YAML;
the other serializations are produced from it with standard OSCAL tooling. Choosing
`prop[name="language"]` keeps the language carrier identical across YAML, JSON, and
XML, because `prop` exists in all three OSCAL serializations. An XML-only `@lang`
attribute would not survive a conversion to the JSON/YAML model. The worked example
was round-tripped YAML↔JSON with the official OSCAL toolset
([compliance-trestle]) with no loss, and the `language` props are preserved. XML
output, when needed, is produced from the JSON model with NIST’s own
XML/JSON converter. OSCAL4Rail neither forks that path nor invents its own.

### 8.4 One catalog per language

A catalog carries **one** language, declared in its metadata (`language`, §4.1). A regulation that
exists in several languages is carried as **one catalog per language**: the same chapter-based
control IDs in every file (§8.1), and the language versions referencing each other (§8.5). This is
the decision of [ADR-004](../adr/ADR-004-one-catalog-file-per-regulation-per-language.md).

A catalog without such references is a monolingual catalog and declares nothing more. Whether a
regulation is carried in more than one language at all is the owner's choice (§8.1). A catalog does
not carry several language versions of a statement as parallel parts of one control.

```
catalogs/<regulation>/<lang>/<regulation>-<lang>.yaml
```

Each language file declares its own `metadata/props[name="language"]` and a `source-document`
pointing at that language’s source. The same control ID (`<regulation>-<chapter.section>`) denotes
the same requirement in every sibling file. This is what makes the files linkable.

A worked, synthetic example of the model and the edge-case mapping lives in
[`examples/multilingual/`](../../examples/multilingual/README.md). It uses an invented placeholder
regulation, not a real one (Framework ≠ Content, ADR-007).

### 8.5 Cross-reference between language files

Sibling language files reference each other through NIST `metadata/links`. The
`link` assembly provides `href`, `rel`, `media-type`, and `text`.

- `rel` is an open `TokenDatatype` in NIST (its only predefined example value is
  `reference`). OSCAL4Rail uses the conventional value **`alternate`** to mean “an
  alternate language version of the same catalog”. This is an OSCAL4Rail convention,
  not a NIST-defined relationship value; it is declared here so a validator can
  recognize it.
- `text` SHOULD name the target language (e.g. the ISO 639 code) so the link is
  self-describing.
- An `alternate` link MUST point to an existing catalog that declares a language other than that of the catalog carrying the link.
- The target SHOULD link back, so the language versions can be found from each side.

```yaml
  metadata:
    props:
    - name: language
      ns: https://oscal4rail.openrailassociation.org/ns
      value: fr
    links:
    - rel: alternate
      href: ../de/example-de.yaml
      text: de
```

### 8.6 Edge case: divergent chapter numbering

The normal case needs no mapping: the same chapter-based ID *is* the equivalence.
But if a language version numbers its chapters differently (so the chapter-based IDs
cannot match), the equivalence is made explicit with a NIST **Control Mapping**
(`schemas/nist/oscal-mapping.json`), not a bespoke construct:

- a `map` entry whose `sources` and `targets` are `mapping-item`s of `type: control`
  (the NIST-defined subject types are `control` and `statement`),
- carrying `relationship` (an open token; OSCAL4Rail uses **`equivalent`**) together
  with the schema-required `matching-rationale`.

This reuses exactly the mechanism the Regulatory Cascade uses at framework
boundaries ([cascade-as-profiles]); here both sides are the *same* regulation in two
languages.

### 8.7 Consistency (what is checked)

- **`alternate` links (§8.5):** `tools/validate.py --strict` follows each local `alternate` link
  and fails if the target does not exist, is not a catalog, declares no language, or declares the
  same language as the catalog carrying the link (contract register entry CAT-19). A target that
  does not link back is reported as a note; a link to a URL is not followed.
- **Sibling control IDs:** a control ID present in one language file SHOULD be present in all
  sibling files of the same regulation and version; an unmatched ID is a finding (unless an §8.6
  mapping explicitly bridges it). Not checked by a tool yet.
- **`reference-language` (§8.2):** each `reference-language` value MUST be a
  well-formed [ISO 639] code or the exact token `all`; `all` MUST NOT be mixed with
  codes; and a non-`all` code that names a language not present in the regulation is
  a finding.
- The checks only report *structural* divergence. They never assert that
  two language texts *mean* the same thing; that remains the owner’s editorial
  judgment (§8.1, Meaningful Human Control).

[ISO 639]: https://www.iso.org/iso-639-language-code
[1.2.3]: https://github.com/usnistgov/OSCAL/releases/tag/v1.2.3
[cascade-as-profiles]: cascade-as-profiles.md
[compliance-trestle]: https://github.com/oscal-compass/compliance-trestle

---

## 9. Known inconsistencies (to be resolved, not silently fixed)

Honest status, so the spec does not overstate precision:

1. **Obligation vocabulary** is observed, not yet declared. §6.1/§6.3 define *where*
   it will be declared; the enforcing schema is [#3]. The context dimensions can be
   declared (§6.3) only for catalogs whose class paths all have the same length.
2. **Context vocabulary** is likewise observed from BS-KI. A second catalog (e.g.
   TSI Telematics) is needed to confirm the model generalizes.
3. **Core props (§5)** are in force ([ADR-025](../adr/ADR-025-one-lifecycle-pattern-and-core-props.md));
   `catalogs/bs-ki` does not declare `cascade-level`, which is the owner's declaration.

---

## 10. Acceptance checklist (traceability to #2)

| #2 acceptance criterion | Section |
|---|---|
| ID scheme `<regulation>-<chapter.section>[-<context>]`, chapter-based, never page-based | §2 |
| Applicability model documented (context × obligation) | §6 |
| Multilingual model (same rule across languages; patterns A/B; cross-link and equivalence mapping) | §8 |
| Mandatory props beyond NIST (`source-chapter`, `source-document`) | §4 |
| Verbatim quoting documented as a hard invariant | §3 |

---

[ADR-007]: ../adr/ADR-007-tooling-foundation.md
[ADR-008]: ../adr/ADR-008-reproducible-schema-acquisition.md
[#3]: https://github.com/OpenRailAssociation/oscal4rail/issues/3
