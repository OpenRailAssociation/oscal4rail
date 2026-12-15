---
title: "Getting Started mit OSCAL4Rail"
weight: 10
o4rlinkbase: docs/tutorials/getting-started.md
o4rtranslationof: docs/tutorials/getting-started.md
o4rsourcesha256: c77e50b14a0ec0a838dc517178c96dae856205071694cb3b8e4198b2d63f79bd
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

In diesem Tutorial schreiben Sie Ihren ersten OSCAL4Rail-Catalog direkt als Code, validieren
ihn, generieren das Dokument, das ein Owner prüfen würde, und sehen, wie eine Änderung
berichtet wird. Sie handeln als Governance Owner einer kleinen, fiktiven IT-Guideline: Sie
schreiben die Requirements selbst, sind also ihr Autor.

**Dauer:** ca. 20 Minuten
**Voraussetzungen:** Python 3.10+, pip, git

## Schritt 1: Das Repository holen und die Abhängigkeiten installieren {#step-1-get-the-repository-and-install-dependencies}

```bash
git clone https://github.com/OpenRailAssociation/oscal4rail.git
cd oscal4rail
python3 -m venv .venv && . .venv/bin/activate
pip install -e .                # validator dependencies (pyproject.toml)
```

Alle folgenden Befehle laufen im Repository-Root.

## Schritt 2: Ihren ersten Catalog schreiben {#step-2-write-your-first-catalog}

Der Catalog ist das Requirement selbst, keine Kopie eines Dokuments. Legen Sie
`my-catalog/my-first-catalog.yaml` an:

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

Ersetzen Sie `YOUR-UUID-HERE` durch eine generierte UUID; das NIST-Schema weist den Platzhalter
zurück.

Was die Teile bedeuten:

- **`id`** stammt aus der Kapitelnummer Ihrer Guideline (`itg-1.1`: Kapitel 1, Abschnitt 1),
  nie aus einer Seitenzahl, damit sie über Versionen hinweg stabil bleibt.
- **`statement`** enthält den Requirement-Text. Sie haben ihn geschrieben, er gehört also
  Ihnen. Übernimmt ein Catalog ein Requirement, das anderswo bereits existiert, wird der Text
  **verbatim** kopiert, einschließlich seiner Zeilenumbrüche
  ([catalog format §3](../reference/catalog-format.md#3-verbatim-rule-text-hard-invariant)).
- **`applicability`** gibt die Obligation je Kontext an. Die Wörter (`mandatory`,
  `recommended`) und die Kontexte (`system.production`, `system.test`) sind Ihr eigenes
  Vokabular; das Framework schreibt sie nicht vor.
- **`applicability-dimension`** benennt die Dimensionen dieses Kontexts, in der Reihenfolge des
  Pfads: `system.production` ist der Wert `system` von `scope` und der Wert `production` von
  `environment`. Ein Catalog, der `applicability`-Klassen gleicher Länge nutzt, deklariert seine
  Dimensionen; ohne sie schlägt der Validator fehl
  ([catalog format §6.3](../reference/catalog-format.md)).
- **`country`, `language`, `source-document`** in den Metadaten und **`source-chapter`** an
  jedem Control sind Pflicht-Props von OSCAL4Rail. Bei einem als Code geschriebenen Catalog
  nennt `source-document` die Guideline, die der Catalog veröffentlicht.
- **`cascade-level`** ist ebenfalls Pflicht: die Ebene der regulatorischen Kaskade, zu der der
  Catalog gehört, hier `company` für eine eigene Guideline der Organisation. Es ist Ihre
  Angabe, einer der Werte `international`, `eu`, `national`, `agency`, `industry`, `company`,
  `system` ([Catalog-Format §5](../reference/catalog-format.md)). Solange ein Catalog aktuell
  ist, trägt er keinen Status-Prop; `lifecycle-status` kommt erst hinzu, wenn er zum Beispiel
  zurückgezogen wird.
- **`ns`** an jedem dieser Props ist der OSCAL4Rail-Namespace. NIST erlaubt ohne Namespace nur
  eine kurze, geschlossene Liste von Prop-Namen (`label`, `sort-id`, `alt-identifier` und
  wenige weitere); jeder andere Name braucht einen `ns`. `validate.py --nist-names` prüft das
  ([ADR-023](../adr/ADR-023-nist-metaschema-name-constraints.md)).

## Schritt 3: Validieren {#step-3-validate}

```bash
python3 tools/validate.py --strict --nist-names --report none my-catalog/my-first-catalog.yaml
# ✅ my-catalog/my-first-catalog.yaml  (nist=pass, o4r=pass)
```

`--strict` ergänzt den NIST-Schema-Pass um den Pass der OSCAL4Rail-Constraints. Ohne
`--report none` schreibt der Validator einen Markdown- und einen YAML-Report neben die Datei;
lesen Sie ihn, wenn eine Prüfung fehlschlägt. Ein grünes Ergebnis bedeutet "wohlgeformt und
konform", nicht "der Inhalt ist richtig": Das ist das Review des Owners im nächsten Schritt.

## Schritt 4: Das Review-Dokument generieren {#step-4-generate-the-review-document}

Owner prüfen ein Dokument, kein YAML. Generieren Sie es und prüfen Sie, dass es alles zeigt:

```bash
python3 tools/generate_doc.py --verify -o my-catalog/review.md my-catalog/my-first-catalog.yaml
```

```
✅ my-catalog/my-first-catalog.yaml → my-catalog/review.md
✅ Round-trip: every element is rendered; prose, titles and applicability found in their own sections
```

Das Tool gibt zuerst einen Hinweis aus, dass kein Custom Renderer konfiguriert ist; das ist
erwartet. Öffnen Sie `my-catalog/review.md`: Das liest und gibt der Owner frei.

## Schritt 5: Den Catalog ändern und die Änderung sehen {#step-5-change-the-catalog-and-see-the-change}

Behalten Sie die aktuelle Version und fügen Sie dann ein zweites Requirement hinzu:

```bash
cp my-catalog/my-first-catalog.yaml my-catalog/my-first-catalog.v1.yaml
```

Hängen Sie dieses Control an `controls` an (nach `itg-1.1`, gleiche Einrückung):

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

Validieren Sie erneut und vergleichen Sie dann die beiden Versionen:

```bash
python3 tools/validate.py --strict --nist-names --report none my-catalog/my-first-catalog.yaml
python3 tools/change.py --from my-catalog/my-first-catalog.v1.yaml --to my-catalog/my-first-catalog.yaml --summary
```

```
1 change(s):
  itg-1.2: added (changed: control-existence)
```

In einem echten Repository sind die beiden Versionen Git-Commits, und der Vergleich läuft bei
jedem Merge oder Pull Request
([How-to: adopt OSCAL4Rail](../how-to/adopt-in-your-organisation.md)).

## Nächste Schritte {#next-steps}

- [How-to: author and publish a catalog](../how-to/author-a-catalog.md): der vollständige
  Prozess mit Rollen, Assistant-Unterstützung und Freigabe
- [How-to: make requirements machine-evaluable](../how-to/make-rules-machine-evaluable.md):
  Prosa in Rules zerlegen
- [How-to: adopt OSCAL4Rail in your organisation](../how-to/adopt-in-your-organisation.md)
- [How-to: start from existing documents](../how-to/migrate-existing-governance.md), wenn Ihre
  Requirements heute als PDF oder Word vorliegen
- [Reference: OSCAL4Rail catalog format](../reference/catalog-format.md) und ein vollständiger
  Catalog, der verbatim aus einem echten Standard übernommen wurde und als historischer
  Proof of Concept erhalten bleibt (kein Referenz-Catalog, siehe dessen
  [README](../../catalogs/bs-ki/README.md)):
  [BS-KI](../../catalogs/bs-ki/de/bs-ki-de.yaml)
