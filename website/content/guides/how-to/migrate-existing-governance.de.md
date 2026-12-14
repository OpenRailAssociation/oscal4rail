---
title: "How-To: Von bestehenden Dokumenten ausgehen"
weight: 8
o4rlinkbase: docs/how-to/migrate-existing-governance.md
o4rtranslationof: docs/how-to/migrate-existing-governance.md
o4rsourcesha256: 850bc381a60b6a89c31e05c6ca11c0b735cb264468caaa887f295b4de83302a6
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

Viele Requirements existieren heute als PDF- oder Word-Dokumente. Diese Anleitung zeigt, wie
Sie sie als **Ausgangspunkt** für einen Catalog nutzen. Was auch immer die erste Version
erzeugt (Abtippen von Hand, ein Skript, Textextraktion, ein AI Assistant), das Ergebnis ist ein
**Draft**. Ein Draft wird nie direkt veröffentlicht: Er wird erst zum Catalog, nachdem der
Governance Owner ihn gegen die Quelle geprüft und freigegeben hat, über den normalen
Authoring-Prozess
([How-to: author and publish a catalog](./author-a-catalog.md)).

Nach der ersten Veröffentlichung ist der Catalog die führende Version. Das alte Dokument wird
nicht mehr bearbeitet; Dokumente für Leser werden aus dem Catalog generiert
([How-to: generate documents](./generate-documents.md)).

## Überblick {#overview}

```
Existing governance                →    OSCAL4Rail
─────────────────                       ──────────
PDF regulation document            →    OSCAL Catalog (one .yaml file)
Chapter / section                  →    Group + Control
Rule text (verbatim)               →    control.parts[statement]
Implementing provisions            →    control.parts[guidance]
Applicability table                →    control.props[applicability]
Transition document                →    catalog.back-matter.resources
Version number                     →    catalog.metadata.version
```

## Entscheidung: Was wird ein Control? {#decision-what-becomes-a-control}

Ein Control ist **ein nummeriertes Requirement** der Quelle, die kleinste Einheit, die die
Quelle selbst kennzeichnet. Nutzen Sie diese Checkliste:

- [ ] Hat das Requirement in der Quelle eine eigene Kapitelnummer? → **eigenes Control**, ID aus dieser Nummer
- [ ] Enthält ein Absatz mehrere Obligations, Bedingungen oder Ausnahmen? → **ein Control**; das Statement bleibt verbatim, und die Obligations werden zu Rules ([How-to: make requirements machine-evaluable](./make-rules-machine-evaluable.md))
- [ ] Ist der Text eine Erläuterung oder ein Beispiel zu einem Requirement? → **`guidance`-Part** dieses Controls

## Schritt 1: Ihre Quellen inventarisieren {#step-1-inventory-your-sources}

Listen Sie alle relevanten Dokumente auf, mit dem Owner jedes Dokuments:

| Dokument | Typ | Version | Owner | URL / Ablage |
|----------|------|---------|-------|---------------|
| Main standard | PDF | v1.0 | ... | ... |
| Implementing provisions | PDF | 2025-12 | ... | ... |
| Applicability matrix | XLSX | 2025-12 | ... | ... |
| Transition document | PDF | 2024-06 | ... | ... |

Halten Sie die genaue Version jeder Quelle fest; der Owner prüft den Draft später genau gegen
diese Version.

## Schritt 2: Ihr Catalog-Präfix festlegen {#step-2-define-your-catalog-prefix}

Wählen Sie ein kurzes, eindeutiges Präfix in Kleinbuchstaben:

| Standard | Präfix | Beispiel-Control-ID |
|----------|--------|-------------------|
| Example IT Guideline (intern) | `itg` | `itg-1.3` |
| Informationssicherheits-Policy (intern) | `isp` | `isp-4.2` |
| Branchenstandard, den Sie umsetzen | sein üblicher Kurzname, z. B. `std` | `std-3.1.2` |

Regel: `<prefix>-<chapter.section>`; nie eine Seitenzahl.

## Schritt 3: Den Text aus dem Dokument holen {#step-3-get-the-text-out-of-the-document}

Textextraktion hilft, die Struktur zu finden, und spart Tipparbeit. Für ein PDF zum Beispiel mit
[markitdown](https://github.com/microsoft/markitdown):

```bash
pip install 'markitdown[pdf]'
markitdown your-regulation.pdf > fulltext.txt
grep -n -E "^[0-9]+\.[0-9]+ +[A-ZÄÖÜ]" fulltext.txt | grep -v '\.\.\.\.'
```

Welche Überschriften am Zeilenanfang erscheinen, hängt von der markitdown-Version und vom
PDF-Layout ab; prüfen Sie die Liste gegen das Inhaltsverzeichnis des Dokuments.

Extrahierter Text ist noch nicht der Requirement-Text: Seitenköpfe, Fußzeilen, Tabellen und
Silbentrennung landen mitten in Sätzen. Kopieren Sie jedes Statement in den Draft und
vergleichen Sie es mit dem Dokument.

Ein AI Assistant darf dieses Kopieren übernehmen und die YAML-Struktur aufbauen. Es gelten die
Grenzen aus
[How-to: author a catalog, Schritt 3](./author-a-catalog.md#step-3-use-an-assistant-within-limits):
Der Assistant kopiert, er formuliert nie um.

## Schritt 4: Die übrigen Dokumente zuordnen {#step-4-map-the-other-documents}

| Dokumenttyp | Einbindung |
|---------------|-------------|
| Main regulation | `statement`-Part (verbatim) |
| Implementing provisions | `guidance`-Part im betreffenden Control |
| Annex mit Beispielen/Vorlagen | `guidance`-Part |
| Transition document | `back-matter`-Resource |
| Querverweis auf andere Standards | `back-matter`-Resource |

## Schritt 5: Applicability {#step-5-applicability}

Wenn die Quelle eine Applicability-Matrix hat (wer was erfüllen muss), übernehmen Sie sie
Wert für Wert:

```yaml
props:
  - name: applicability
    ns: https://github.com/OpenRailAssociation/oscal4rail/ns
    value: mandatory   # the obligation word used by the source
    class: "<context>"
    remarks: "optional: distinction between mandatory/recommended contexts"
```

Gibt es keine formale Matrix, ist die Obligation je Kontext eine Entscheidung des Owners. Ein
Editor oder ein Assistant darf Werte aus dem Wortlaut **vorschlagen** ("must" → `mandatory`,
"should" → `recommended`, oder die Entsprechungen in der Quellsprache); kennzeichnen Sie sie
als Vorschläge für das Review des Owners.

## Schritt 6: Den Draft gegen die Quelle prüfen {#step-6-check-the-draft-against-the-source}

Bevor der Owner prüft, kontrollieren Sie maschinell, dass jedes Statement im Quelltext
vorkommt. Ein kleines Skript dafür (halten Sie es in Ihrem Repository):

```python
"""Draft check: is every statement of a catalog found verbatim in the extracted source text?

Usage: python3 verbatim_check.py <catalog.yaml> <source-fulltext.txt>
Whitespace (line breaks, double spaces) is normalised on both sides; everything else
must match character by character. A hit is not a sign-off: the owner still reads every
control. A miss means the statement was changed, mis-extracted or comes from elsewhere.
"""
import re
import sys

import yaml


def norm(text):
    return re.sub(r"\s+", " ", text).strip()


def controls(groups):
    for group in groups:
        yield from group.get("controls", [])
        yield from controls(group.get("groups", []))


catalog = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))["catalog"]
source = norm(open(sys.argv[2], encoding="utf-8").read())
missing = 0
for control in controls(catalog["groups"]):
    for part in control.get("parts", []):
        if part["name"] == "statement":
            found = norm(part["prose"]) in source
            missing += not found
            print(f"{'found  ' if found else 'MISSING'} {control['id']}")
sys.exit(1 if missing else 0)
```

Rechnen Sie mit Fehltreffern. In einem Test mit einem Catalog, der aus einem veröffentlichten
Standard übernommen wurde (der [BS-KI-PoC-Catalog](../../catalogs/bs-ki/de/bs-ki-de.yaml) dieses
Projekts, Text extrahiert mit markitdown 0.1.9), fand das Skript 25 von 42 Statements. Die
meisten der 17 Fehltreffer entstehen durch Seitenköpfe und Tabellenfragmente, die den Satz im
extrahierten Text unterbrechen. Einige weisen auf echte Abweichungen im Catalog hin: ein
Statement, das in die Überschrift des nächsten Kapitels hineinläuft, oder Tabellenzellen und
Listenmarker in anderer Reihenfolge als im Dokument. Das Skript kann diese Fälle nicht
unterscheiden; der Owner kann es. Jedes `MISSING` ist ein Control, das der Owner Zeile für
Zeile mit dem Originaldokument vergleicht.

## Schritt 7: Den Draft an den Authoring-Prozess übergeben {#step-7-hand-the-draft-to-the-authoring-process}

Ab hier folgt der Draft [How-to: author and publish a catalog](./author-a-catalog.md),
Schritte 4 bis 8: validieren, Review-Dokument generieren, Review und Freigabe durch den Owner,
Merge. Der Owner liest das generierte Dokument neben dem Originaldokument; erst nach der
Freigabe wird der Catalog veröffentlicht.

Spätere Versionen der Regulation sind Änderungen am Catalog in Git, vom Change-Tool berichtet,
keine neuen Extraktionen, die ihn überschreiben
([Change Impact layer](../reference/change-format.md)). Ändert sich das Quelldokument einer
Regulation, die Sie nicht besitzen (zum Beispiel ein Upstream-Standard), ist die erneute
Extraktion der neuen Version ein neuer Draft, und der Vergleich mit dem veröffentlichten Catalog
zeigt, was sich geändert hat:

```bash
python3 tools/change.py --from catalogs/my-catalog.yaml --to drafts/my-catalog-v2.yaml --summary
```

## Häufige Fallstricke {#common-pitfalls}

| Fallstrick | Lösung |
|----------|----------|
| Den extrahierten Draft veröffentlichen | Ein Draft wird erst nach Review und Freigabe des Owners veröffentlicht |
| Rule Text umformulieren oder "aufräumen" | Verbatim kopieren; nur Extraktionsartefakte (Seitenköpfe, Silbentrennung) korrigieren, und den Owner bestätigen lassen |
| Seitenzahlen als IDs verwenden | Kapitelnummern verwenden; sie sind stabil |
| Einen Absatz in mehrere Controls aufteilen | Die Nummerierung der Quelle beibehalten; mehrere Obligations als Rules ausdrücken |
| Annexe vergessen | Als `guidance` oder `back-matter` einbinden |
| Das alte Dokument nach der Veröffentlichung bearbeiten | Der Catalog ist die führende Version; Dokumente daraus generieren |
