# Getting Started with OSCAL4Rail

In this tutorial you write your first OSCAL4Rail catalog directly as code, validate it,
generate the document an owner would review, and see how a change is reported. You act as
the governance owner of a small, fictional IT guideline: you write the requirements
yourself, so you are their author.

**Time:** ~20 minutes
**Prerequisites:** Python 3.10+, pip, git

## Step 1: Get the repository and install dependencies

```bash
git clone https://github.com/OpenRailAssociation/oscal4rail.git
cd oscal4rail
python3 -m venv .venv && . .venv/bin/activate
pip install -e .                # validator dependencies (pyproject.toml)
```

All commands below run from the repository root.

## Step 2: Write your first catalog

The catalog is the requirement itself, not a copy of a document. Create
`my-catalog/my-first-catalog.yaml`:

```yaml
catalog:
  uuid: "YOUR-UUID-HERE"  # python3 -c "import uuid; print(uuid.uuid4())"
  metadata:
    title: "Example IT Guideline"
    last-modified: "2026-12-02T00:00:00Z"
    version: "1.0"
    oscal-version: "1.2.3"
    props:
      - name: country
        ns: https://oscal4rail.openrailassociation.org/ns
        value: "DE"
      - name: language
        ns: https://oscal4rail.openrailassociation.org/ns
        value: "en"
      - name: source-document
        ns: https://oscal4rail.openrailassociation.org/ns
        value: "example-it-guideline"
      - name: cascade-level
        ns: https://oscal4rail.openrailassociation.org/ns
        value: "company"
      - name: applicability-dimension
        ns: https://oscal4rail.openrailassociation.org/ns
        value: "scope"
      - name: applicability-dimension
        ns: https://oscal4rail.openrailassociation.org/ns
        value: "environment"
  groups:
    - id: itg-1
      title: "Access and logging"
      controls:
        - id: itg-1.1
          title: "Logging of administrative access"
          parts:
            - name: statement
              prose: |-
                Every administrative access to a production system must be logged.
                The log must record who accessed the system, when, and which action was taken.
          props:
            - name: source-chapter
              ns: https://oscal4rail.openrailassociation.org/ns
              value: "1.1"
            - name: applicability
              ns: https://oscal4rail.openrailassociation.org/ns
              value: "mandatory"
              class: "system.production"
            - name: applicability
              ns: https://oscal4rail.openrailassociation.org/ns
              value: "recommended"
              class: "system.test"
```

Replace `YOUR-UUID-HERE` with a generated UUID; the NIST schema rejects the placeholder.

What the parts mean:

- **`id`** comes from the chapter number of your guideline (`itg-1.1`: chapter 1,
  section 1), never from a page number, so it stays stable across versions.
- **`statement`** holds the requirement text. You wrote it, so it is yours. When a
  catalog takes over a requirement that already exists elsewhere, the text is copied
  **verbatim**, including its line breaks
  ([catalog format §3](../reference/catalog-format.md#3-verbatim-rule-text-hard-invariant)).
- **`applicability`** states the obligation per context. The words (`mandatory`,
  `recommended`) and the contexts (`system.production`, `system.test`) are your own
  vocabulary; the framework does not prescribe them.
- **`applicability-dimension`** names the dimensions of that context, in the order of the
  path: `system.production` is the value `system` of `scope` and the value `production` of
  `environment`. A catalog that uses `applicability` classes of the same length declares its
  dimensions; the validator fails without them
  ([catalog format §6.3](../reference/catalog-format.md)).
- **`country`, `language`, `source-document`** in the metadata and **`source-chapter`** on
  every control are mandatory OSCAL4Rail props. For a catalog written as code,
  `source-document` names the guideline the catalog publishes.
- **`cascade-level`** is mandatory too: the level of the regulatory cascade the catalog
  belongs to, here `company` for an organisation's own guideline. It is your declaration,
  one of `international`, `eu`, `national`, `agency`, `industry`, `company`, `system`
  ([catalog format §5](../reference/catalog-format.md)). A catalog has no status prop
  while it is current; `lifecycle-status` is added only when it is, for example, withdrawn.
- **`ns`** on each of these props is the OSCAL4Rail namespace. NIST allows only a short,
  closed list of prop names without a namespace (`label`, `sort-id`, `alt-identifier` and a
  few more); every other name needs an `ns`. `validate.py --nist-names` checks it
  ([ADR-023](../adr/ADR-023-nist-metaschema-name-constraints.md)).

## Step 3: Validate

```bash
python3 tools/validate.py --strict --draft --nist-names --report none my-catalog/my-first-catalog.yaml
# ✅ my-catalog/my-first-catalog.yaml  (nist=pass, o4r=pass)  [draft: this version is not approved yet (ADR-026)]
```

`--strict` adds the OSCAL4Rail constraint pass to the NIST schema pass. `--draft` says that
the catalog is still a draft: the owner has not approved it yet, and the validator reports that
as a note instead of an error (step 5). Without `--report none`, the validator writes a
Markdown and a YAML report beside the file; read it when a check fails. A green result means
"well-formed and conformant", not "the content is right": that is the owner's review in the
next step.

## Step 4: Generate the review document

Owners review a document, not YAML. Generate it and check that it shows everything:

```bash
python3 tools/generate_doc.py --verify -o my-catalog/review.md my-catalog/my-first-catalog.yaml
```

```
✅ my-catalog/my-first-catalog.yaml → my-catalog/review.md
✅ Round-trip: every element is rendered; prose, titles and applicability found in their own sections
```

The tool first prints a note that no custom renderer is configured; that is expected.
Open `my-catalog/review.md`: this is what the owner reads and approves. Under
"Verantwortung und Freigabe" it notes that version 1.0 is not approved yet.

## Step 5: Record the owner's approval

The owner approves a version in the catalog itself
([catalog format §4.3](../reference/catalog-format.md)). Add these entries to `metadata`, after
`props` and with the same indentation, and replace the two placeholders with generated UUIDs
(the same party UUID in both places):

```yaml
    roles:
      - id: governance-owner
        title: "Governance owner"
    parties:
      - uuid: "YOUR-PARTY-UUID"
        type: organization
        name: "Example Organisation"
    actions:
      - uuid: "YOUR-ACTION-UUID"
        date: "2026-12-15T00:00:00Z"
        type: approval
        system: http://csrc.nist.gov/ns/oscal
        props:
          - name: catalog-version
            ns: https://oscal4rail.openrailassociation.org/ns
            value: "1.0"
        responsible-parties:
          - role-id: governance-owner
            party-uuids:
              - "YOUR-PARTY-UUID"
```

Validate without `--draft`: version 1.0 is now approved.

```bash
python3 tools/validate.py --strict --nist-names --report none my-catalog/my-first-catalog.yaml
# ✅ my-catalog/my-first-catalog.yaml  (nist=pass, o4r=pass)
```

The approval names who approved which version, and when. It is part of the catalog, so it
travels with it, wherever the repository is hosted. Which roles approve, and by which process,
is your organisation's decision.

## Step 6: Change the catalog and see the change

Keep the current version, then set `version: "1.1"` in the metadata and add a second
requirement:

```bash
cp my-catalog/my-first-catalog.yaml my-catalog/my-first-catalog.v1.yaml
```

Append this control to `controls` (after `itg-1.1`, same indentation):

```yaml
        - id: itg-1.2
          title: "Review of administrative accounts"
          parts:
            - name: statement
              prose: |-
                Administrative accounts must be reviewed at least once a year.
                Accounts that are no longer needed must be removed.
          props:
            - name: source-chapter
              ns: https://oscal4rail.openrailassociation.org/ns
              value: "1.2"
            - name: applicability
              ns: https://oscal4rail.openrailassociation.org/ns
              value: "mandatory"
              class: "system.production"
```

Validate the draft of version 1.1, then compare the two versions:

```bash
python3 tools/validate.py --strict --draft --nist-names --report none my-catalog/my-first-catalog.yaml
python3 tools/change.py --from my-catalog/my-first-catalog.v1.yaml --to my-catalog/my-first-catalog.yaml --summary
```

```
1 change(s):
  itg-1.2: added (changed: control-existence)
```

The validator notes that the approval still names version 1.0: the draft of 1.1 needs the
owner's approval, recorded as in step 5 with `value: "1.1"`.

In a real repository the two versions are Git commits, and the comparison runs on every
merge or pull request ([How-to: adopt OSCAL4Rail](../how-to/adopt-in-your-organisation.md)).

## Next Steps

- [How-to: author and publish a catalog](../how-to/author-a-catalog.md): the full process
  with roles, assistant support and approval
- [How-to: make requirements machine-evaluable](../how-to/make-rules-machine-evaluable.md):
  split prose into rules
- [How-to: adopt OSCAL4Rail in your organisation](../how-to/adopt-in-your-organisation.md)
- [How-to: start from existing documents](../how-to/migrate-existing-governance.md), if
  your requirements exist as PDF or Word today
- [Reference: OSCAL4Rail catalog format](../reference/catalog-format.md), and a complete
  catalog taken over verbatim from a real standard, kept as a historical proof of concept
  (not a reference catalog, see its [README](../../catalogs/bs-ki/README.md)):
  [BS-KI](../../catalogs/bs-ki/de/bs-ki-de.yaml)
