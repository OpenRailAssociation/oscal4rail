# Getting Started with OSCAL4Rail

In this tutorial you write your first OSCAL4Rail catalog directly as code, validate it,
generate the document an owner would review, and see how a change is reported. You act as
the governance owner of a small catalog; as requirement text we use two chapters of the
BS-KI example catalog.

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
    title: "My First OSCAL4Rail Catalog"
    last-modified: "2026-12-02T00:00:00Z"
    version: "1.0"
    oscal-version: "1.2.3"
    props:
      - name: country
        value: "CH"
      - name: language
        value: "de"
      - name: source-document
        value: "BS-KI_DE.pdf"
  groups:
    - id: bs-ki-2
      title: "Allgemeine Informationsinhalte der Kundeninformation"
      controls:
        - id: bs-ki-2.1
          title: "Aktuelle Uhrzeit"
          parts:
            - name: statement
              prose: |-
                Bei Haltestellen mit weniger als 800 Ein- und Aussteigern pro Tag kann auf die Angabe der
                Uhrzeit verzichtet werden.

                Die aktuelle Uhrzeit ist für die Kundschaft ein zentrales Element zur Orientierung. Sie kann analog
                oder digital dargestellt werden (Informationen zur Darstellung siehe Abschnitt 6.5).
          props:
            - name: source-chapter
              value: "2.1"
            - name: applicability
              value: "verbindlich"
              class: "haltestelle.bahn"
            - name: applicability
              value: "empfohlen"
              class: "haltestelle.bus-tram-metro"
```

Replace `YOUR-UUID-HERE` with a generated UUID; the NIST schema rejects the placeholder.

What the parts mean:

- **`id`** comes from the chapter number (`bs-ki-2.1`), never from a page number, so it
  stays stable across versions.
- **`statement`** holds the requirement text. Here it is an existing requirement, so it is
  copied **verbatim**, including its line breaks
  ([catalog format §3](../reference/catalog-format.md#3-verbatim-rule-text-hard-invariant)).
  For a requirement you create yourself, you write the text here; you are its author.
- **`applicability`** states the obligation per context.
- **`country`, `language`, `source-document`** in the metadata and **`source-chapter`** on
  every control are mandatory OSCAL4Rail props.

## Step 3: Validate

```bash
python3 tools/validate.py --strict --report none my-catalog/my-first-catalog.yaml
# ✅ my-catalog/my-first-catalog.yaml  (nist=pass, o4r=pass)
```

`--strict` adds the OSCAL4Rail constraint pass to the NIST schema pass. Without
`--report none`, the validator writes a Markdown and a JSON report beside the file; read
it when a check fails. A green result means "well-formed and conformant", not "the
content is right": that is the owner's review in the next step.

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
Open `my-catalog/review.md`: this is what the owner reads and approves.

## Step 5: Change the catalog and see the change

Keep the current version, then add chapter 2.2 to the catalog:

```bash
cp my-catalog/my-first-catalog.yaml my-catalog/my-first-catalog.v1.yaml
```

Append this control to `controls` (after `bs-ki-2.1`, same indentation):

```yaml
        - id: bs-ki-2.2
          title: "Name der Haltestelle"
          parts:
            - name: statement
              prose: |-
                Die Beschriftung der Haltestelle mit ihrem Namen (gemäss Abschnitt 6.4) ist das Grundelement
                der räumlichen Orientierung (siehe auch Abschnitt 2.4). Sie dient sowohl der Bestätigung, dass
                sich die Haltestelle tatsächlich an diesem Ort befindet, als auch der Bestätigung, an der richtigen
                Haltestelle zu sein.

                Es ist sicherzustellen, dass die Beschriftung beim Zugang zur Haltestelle und, soweit sinnvoll, aus
                dem Fahrzeug heraus ersichtlich ist. Der Name der Haltestelle kann dazu einmal oder mehrfach
                angebracht werden.
          props:
            - name: source-chapter
              value: "2.2"
            - name: applicability
              value: "verbindlich"
              class: "haltestelle.bahn"
```

Validate again, then compare the two versions:

```bash
python3 tools/validate.py --strict --report none my-catalog/my-first-catalog.yaml
python3 tools/change.py --from my-catalog/my-first-catalog.v1.yaml --to my-catalog/my-first-catalog.yaml --summary
```

```
1 change(s):
  bs-ki-2.2: added (changed: control-existence)
```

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
- [Reference: OSCAL4Rail catalog format](../reference/catalog-format.md)
