# Getting Started with OSCAL4Rail

This tutorial walks you through creating and validating your first OSCAL4Rail catalog from a regulation document.

**Time:** ~30 minutes
**Prerequisites:** Python 3.10+, pip, git

## Step 1: Get the repository and install dependencies

```bash
git clone https://github.com/OpenRailAssociation/oscal4rail.git
cd oscal4rail
python3 -m venv .venv && . .venv/bin/activate
pip install -e .                # validator dependencies (pyproject.toml)
pip install 'markitdown[pdf]'   # PDF text extraction
```

All commands below run from the repository root.

## Step 2: Get the source documents

For this tutorial we use the Swiss BS-KI standard (publicly available):

```bash
mkdir -p my-catalog/source
curl -o my-catalog/source/BS-KI_DE.pdf \
  https://www.oev-info.ch/sites/default/files/2026-01/BS-KI_DE.pdf
curl -o my-catalog/source/Matrix_BS-KI_DE.xlsx \
  https://www.oev-info.ch/sites/default/files/2025-12/Matrix_BS-KI_DE.xlsx
```

## Step 3: Extract the PDF text

```bash
markitdown my-catalog/source/BS-KI_DE.pdf > my-catalog/source/bs-ki-fulltext.txt
```

You now have the full text. Locate the chapters by their number:

```bash
grep -n -E "^[0-9]+\.[0-9]+ +[A-ZÄÖÜ]" my-catalog/source/bs-ki-fulltext.txt | grep -v '\.\.\.\.' | head
```

Output with markitdown 0.1.9 (line numbers and which headings appear at the start of a
line depend on the markitdown version and the PDF layout):

```
451:1.1 Gesetzliche Grundlagen
504:1.2 Verbindlichkeit, Inkrafttreten und Übergangsfrist
526:1.3 Geltungsbereich
1047:3.2  Informationen zur Fahrt
...
```

Use the chapter number, not the page number, as the basis of the control ID: chapter
numbers are stable across layouts.

## Step 4: Create your first control manually

Create `my-catalog/my-first-catalog.yaml`. Copy the rule text **exactly** as it is in the
source, including its line breaks: the statement is a verbatim quote, never a summary
([catalog format, §3](../reference/catalog-format.md#3-verbatim-rule-text-hard-invariant)).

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
`country`, `language` and `source-document` are mandatory OSCAL4Rail metadata props,
`source-chapter` is mandatory on every control.

## Step 5: Validate

```bash
python3 tools/validate.py --strict --report none my-catalog/my-first-catalog.yaml
# ✅ my-catalog/my-first-catalog.yaml  (nist=pass, o4r=pass)
```

`--strict` adds the OSCAL4Rail constraint pass to the NIST schema pass. Without
`--report none`, the validator writes a Markdown and a JSON report beside the file; read
the report when a check fails. Details: [How-to: validate artifacts](../how-to/validate-artifacts.md).

## Step 6: Compare with the complete example catalog

The repository contains the complete BS-KI example catalog. Validate it the same way and
use it as a reference for groups, guidance parts and the applicability matrix:

```bash
python3 tools/validate.py --strict --report none catalogs/bs-ki/de/bs-ki-de.yaml
# ✅ catalogs/bs-ki/de/bs-ki-de.yaml  (nist=pass, o4r=pass)  [oscal-version mismatch (reported)]
```

The oscal-version note is reported, not enforced: the example declares OSCAL 1.1.3, while
the validator pins 1.2.3 (ADR-013). An automated PDF-to-catalog extraction tool is not
part of the repository.

## Next Steps

- [How-to: Migrate your existing governance](../how-to/migrate-existing-governance.md)
- [How-to: Integrate into AI agents](../how-to/integrate-agents.md)
- [Reference: OSCAL4Rail catalog format](../reference/catalog-format.md)
