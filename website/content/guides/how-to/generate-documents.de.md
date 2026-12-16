---
title: "How-To: Menschenlesbare Dokumente aus einem OSCAL-Catalog generieren"
weight: 20
o4rlinkbase: docs/how-to/generate-documents.md
o4rtranslationof: docs/how-to/generate-documents.md
o4rsourcesha256: 54c5f38336922e4e500e8ab37bf291930afb2c5f7590589127526466b714bdaf
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

Rendern Sie einen maschinenlesbaren OSCAL4Rail-Catalog zurück in ein menschenlesbares Dokument,
das ein Governance Owner gegen das Original verifizieren kann. Das ist der Kern von
"Verifiability by Design" (Meaningful Human Control).

## Konzept {#concept}

Das Tool `tools/generate_doc.py` ist ein **Renderer**: Es übersetzt das OSCAL-YAML Control für
Control und verbatim in strukturiertes Markdown. Das Markdown ist das universelle
Zwischenformat; Consumer machen daraus mit gängigen Open-Source-Tools ihr Zielformat:

```
OSCAL YAML (SSOT)
      │
      ▼
tools/generate_doc.py  →  Markdown (_rendered/)
      │
      ├─→  pandoc            →  Word (.docx)
      ├─→  Hugo / template   →  HTML (corporate-styled)
      ├─→  openpyxl / XML    →  Excel (.xlsx)
      └─→  print from above  →  PDF
```

Wir bauen die **Übersetzungslogik**, nicht den Generator für das Endformat. Der Owner oder die
Organisation wählt das Ausgabeformat und wendet ihr Corporate Template an.

## Verwendung {#usage}

```bash
# render a catalog to Markdown (output: <dir>/_rendered/<name>.md)
python3 tools/generate_doc.py path/to/catalog.yaml

# render + verify round-trip (every prose value appears verbatim in the output)
python3 tools/generate_doc.py --verify path/to/catalog.yaml

# write to stdout instead of a file
python3 tools/generate_doc.py --stdout path/to/catalog.yaml

# write to a custom path
python3 tools/generate_doc.py -o out.md path/to/catalog.yaml

# mark what changed against the previous version (the owner re-verifies the delta)
python3 tools/generate_doc.py --verify --previous old/catalog.yaml path/to/catalog.yaml
```

**Änderungen gegenüber der Vorversion (`--previous`):** Das Dokument erhält einen Abschnitt
"Änderungen gegenüber Version …" mit jedem geänderten oder hinzugekommenen Control und seiner
Kategorie, und jedes dieser Controls ist dort markiert, wo es erscheint. Die Klassifikation ist
die des Change-Layers (`tools/change.py`, [change format §4](../reference/change-format.md)),
sodass Review-Dokument und Change Report dieselben Änderungen nennen. Der Abschnitt sagt, was der
Vergleich nicht abdeckt: Guidance, Parameter, weitere Props, Links und Metadaten werden nicht
verglichen ([failure modes](../failure-modes.md), L3-1), und Änderungen an Rules stehen im
Change Report des Rule-Sets. Ein gelöschtes statt zurückgezogenes Control ist ein Fehler, wie im
Change-Layer ([ADR-026](../adr/ADR-026-owner-approval-in-the-artifact.md) D6).

**Ausgabeort:** Standardmäßig wird das gerenderte Markdown nach `_rendered/<name>.md` im
Catalog-Verzeichnis geschrieben. Dieses Verzeichnis ist git-ignoriert (generiert, nicht
versioniert; dasselbe Muster wie `_fetched/`).

**Round-trip-Verifikation (`--verify`):** prüft, dass jedes Element des Catalogs gerendert wird
(oder als nicht gerendert benannt wird, siehe unten) und dass jeder Prosa-Wert, Titel und jede
Applicability-Zeile 1:1 in ihrem eigenen Abschnitt des generierten Markdowns vorkommt. Ein
Mismatch ist ein Fehler (Exit-Code ungleich null). Bei Erfolg wird ausgegeben:

```
✅ Round-trip: every element is rendered; prose, titles and applicability found in their own sections
```

Ohne `tools/custom_renderer.py` gibt jeder Lauf zuerst einen Hinweis aus, dass der neutrale
Standard-Renderer verwendet wird; das ist erwartet (siehe unten).

Was ein grünes `--verify` bedeutet und was nicht:

- Es ist eine Aussage über die **Rendering Fidelity**: Das generierte Dokument zeigt die Prosa,
  die im YAML steht.
- Es ist **keine** Aussage über die Intention. Ob das YAML sagt, was der Governance Owner
  meint, kann nur der Owner bestätigen, der das generierte Dokument liest und freigibt
  (Meaningful Human Control). Das Tool bereitet dieses Review vor; es ersetzt es nicht, und eine
  bestandene Prüfung ist keine Freigabe.

## Was die Ausgabe enthält {#what-the-output-contains}

Für jedes Control:

- **Überschrift** mit Kapitelreferenz der Quelle und Titel (z. B. `### 2.1 – Control title`)
- **Statement**-Prosa, verbatim aus dem Catalog (kein Umformulieren, kein Umordnen)
- **Guidance**-Parts als Unterabschnitte (wenn vorhanden)
- **Applicability-Tabelle** mit dem Obligation Level je Kontext
- **Source-Document**-Referenzen (wenn vorhanden)
- **Tabelle "Additional properties"** für jedes andere Prop (siehe unten)
- **Andere Parts** (jeder Part, der weder Statement noch Guidance ist) und **verschachtelte
  Parts**, jeweils unter einer eigenen Unterüberschrift
- **Sprachlabel** (`> Sprache: …`) vor einem Part, der ein `language`-Prop trägt, damit
  mehrsprachige Statements unterscheidbar bleiben
- **Parameter** und **Links** als Listen
- **Kind-Controls** als Unterabschnitte ihres übergeordneten Controls

Über Controls hinaus:

- Catalog-Metadaten (Titel, Version, Land, Sprache, Quell-URL, Veröffentlichungs- und
  Änderungsdatum, OSCAL-Version, Remarks, Links) als Kopfblock; jedes andere Metadaten-Prop
  erscheint zusätzlich in einer generischen Tabelle.
- "Verantwortung und Freigabe": die Rollen und Parteien und die Freigabe der Version durch den
  Owner, oder der Hinweis, dass die Version nicht freigegeben ist
  ([catalog format §4.3](../reference/catalog-format.md)).
- Mit `--previous` die Änderungen gegenüber der Vorversion (siehe Verwendung).
- Groups mit eigenen Parts, Parametern, Links und Props; Controls direkt unter dem Catalog.
- Back-Matter-Resources (Titel, UUID, Beschreibung, Zitation, Dateireferenzen, Props) in einem
  abschließenden Abschnitt "Ressourcen".

Ein Prop, das mehr trägt, als sein eigenes Layout zeigt (zum Beispiel ein `language`-Prop mit
`remarks` oder ein zweites `language`-Prop), wird zusätzlich in der generischen Tabelle
aufgeführt, damit sein Inhalt nicht verloren geht.

### Vollständigkeit: gerendert oder gemeldet {#completeness-rendered-or-reported}

Der Renderer lässt keinen Inhalt stillschweigend fallen. Für jede Elementart hat er eine feste
Liste der Keys, die er rendert. `--verify` läuft durch den Catalog und meldet jeden Key, der
nicht auf dieser Liste steht, mit Ort und Name:

```
❌ Round-trip verification failed (1 finding(s)):
  - metadata: `roles` is not rendered
```

Ein Catalog, der ein OSCAL-Element verwendet, das der Renderer noch nicht kennt (zum Beispiel
`metadata.roles`, Parameter-`constraints`, eine `class` an einem Control), erzeugt also kein
unvollständiges Dokument mit grünem Haken. Er schlägt fehl und benennt, was fehlt. Zwei
Kennungen werden bewusst nicht gerendert, weil sie keinen eigenen Inhalt tragen: die
Catalog-`uuid` und die `id` eines Parts.

### Section Marker {#section-markers}

Jeder Metadaten-Block, jede Group, jedes Control und das Back-Matter beginnt mit einem
HTML-Kommentar wie `<!-- o4r:control <regulation>-2.1 -->`. Die Marker sind im gerenderten
Markdown unsichtbar und werden von pandoc verworfen. `--verify` nutzt sie, um jedes Element in
seinem eigenen Abschnitt zu prüfen: Titel, jeder Prosa-Wert und die Applicability-Tabelle eines
Controls müssen im Abschnitt dieses Controls gefunden werden, nicht bloß irgendwo im Dokument.
Prosa, die unter dem falschen Control landet, oder eine Applicability-Zeile, die von den Props
abweicht, ist ein Finding.

## Custom Properties und unternehmensspezifische Renderer {#custom-properties-and-company-specific-renderers}

Der Renderer kennt die Props des OSCAL4Rail-Metaschemas strukturell (`statement`,
`applicability`, `source-chapter`, `country`, `language`, `source-document`). **Jedes andere
Prop wird generisch gerendert**, in einer Tabelle "Weitere Eigenschaften" / "Weitere Metadaten"
mit `name`, `value`, `ns`, `class` und `remarks`.

Das bedeutet zweierlei:

1. **Custom- bzw. unternehmensspezifische Props werden nie stillschweigend verworfen.** Ein Prop
   unter Ihrem eigenen Namespace, zum Beispiel:

   ```yaml
   props:
     - name: internal-owner
       ns: https://company.example/ns
       value: Department XY
       remarks: internal only
   ```

   erscheint automatisch in der generischen Tabelle; Sie müssen den Generator **nicht** ändern,
   damit Ihre Props angezeigt werden. Das schützt vor Silent Drift: Wenn ein Feld im Catalog
   existiert, sieht der Owner es im gerenderten Dokument.

2. **Das Schema wird sich weiterentwickeln.** Wenn spätere Milestones das OSCAL4Rail-Schema
   erweitern (neue Layer, neue Props), fällt jedes neue Prop zumindest in die generische
   Tabelle. Verdient ein neues Prop ein *eigenes* Layout, erweitern Sie den Renderer explizit
   (siehe unten). Halten Sie den Generator synchron mit dem Schema, das er rendert.

### Einen unternehmensspezifischen Renderer bauen {#building-a-company-specific-renderer}

Unternehmensspezifisches Rendering lebt in einer **separaten Datei**,
`tools/custom_renderer.py`. Sie bearbeiten nur diese Datei; der Core (`tools/generate_doc.py`)
wird nie angefasst, sodass er upgradefähig bleibt, wenn sich Schema und Core weiterentwickeln.

**Setup (einmalig):**

```bash
cp tools/custom_renderer.example.py tools/custom_renderer.py
```

`tools/custom_renderer.py` ist **git-ignoriert und gehört dem Anwender**: Framework-Updates
überschreiben sie nie, Ihre Anpassung übersteht also ein `git pull`. Die versionierte
`tools/custom_renderer.example.py` ist die Vorlage; Updates können sie auffrischen, damit Sie
vergleichen können. Fehlt `custom_renderer.py`, läuft der Core trotzdem (er gibt einen Hinweis
aus und rendert nichts Zusätzliches; unbekannte Props bleiben in der generischen Tabelle).

Der Core importiert `custom_renderer` und ruft dessen `render()` für jedes Control auf. Um einem
Custom-Prop ein eigenes Layout zu geben:

1. Implementieren Sie das Layout in `render(ctrl, depth)`:

   ```python
   def render(ctrl, depth):
       lines = []
       owner = next((p["value"] for p in ctrl.get("props", [])
                     if p.get("name") == "internal-owner"), None)
       if owner:
           lines.append(f"> Owner: {owner}")
           lines.append("")
       return lines
   ```

2. Fügen Sie den Prop-Namen in derselben Datei zu `CLAIMED_PROPS` hinzu, damit er aus der
   generischen Tabelle entfernt und nicht doppelt angezeigt wird:

   ```python
   CLAIMED_PROPS = {"internal-owner"}
   ```

Alles, was Sie nicht auf diese Weise beanspruchen, erscheint weiter in der generischen Tabelle,
sodass die Ausgabe vollständig bleibt. Das ist der Toolkit-Ansatz: ein neutraler Core-Renderer
plus eine separate Unternehmensdatei, mit dem OSCAL-YAML stets als Single Source of Truth.

## Beispiel-Pipelines: Markdown zum Zielformat {#example-pipelines-markdown-to-target-format}

Das gerenderte Markdown ist Eingabe für Standard-Tools. Unten stehen Rezepte; passen Sie sie an
Ihr Corporate Template an.

### Markdown → Word (.docx) {#markdown--word-docx}

```bash
pandoc path/to/_rendered/catalog.md \
  -o catalog.docx \
  --reference-doc=corporate-template.docx
```

`pandoc` bildet Markdown-Überschriften auf Word-Formatvorlagen ab. Liefern Sie ein
`--reference-doc` mit den Überschriften-, Schrift- und Randformaten Ihrer Organisation; pandoc
wendet sie automatisch an.

### Markdown → HTML {#markdown--html}

```bash
# simple standalone page
pandoc path/to/_rendered/catalog.md \
  -o catalog.html --standalone --css=corporate.css

# or feed the rendered .md into a static-site generator (e.g. Hugo)
# that applies your site theme
```

### OSCAL YAML → Excel (.xlsx) {#oscal-yaml--excel-xlsx}

Excel funktioniert am besten, wenn es direkt aus dem YAML erzeugt wird (eine Zeile je Control),
nicht aus dem Markdown-Zwischenformat:

```python
import yaml
from openpyxl import Workbook

data = yaml.safe_load(open("path/to/catalog.yaml"))
wb = Workbook()
ws = wb.active
ws.append(["ID", "Chapter", "Title", "Statement", "Applicability", "Obligation"])

def walk(obj):
    for ctrl in obj.get("controls", []):
        props = ctrl.get("props", [])
        chapter = next((p["value"] for p in props if p["name"] == "source-chapter"), "")
        prose = next((p["prose"] for p in ctrl.get("parts", []) if p["name"] == "statement"), "")
        for p in props:
            if p["name"] == "applicability":
                ws.append([ctrl["id"], chapter, ctrl["title"], prose, p.get("class",""), p["value"]])
    for sub in obj.get("groups", []):
        walk(sub)

for g in data["catalog"]["groups"]:
    walk(g)

wb.save("catalog.xlsx")
```

### Jedes der obigen → PDF {#any-of-the-above--pdf}

PDF ist ein Druckformat. Erzeugen Sie es aus Word oder HTML:

```bash
# from HTML (via weasyprint)
weasyprint catalog.html catalog.pdf

# from Word (via LibreOffice)
libreoffice --headless --convert-to pdf catalog.docx

# from Markdown directly (pandoc + LaTeX or weasyprint)
pandoc catalog.md -o catalog.pdf
```

## Traceability: die Stelle im Catalog finden {#traceability-finding-the-spot-in-the-catalog}

Die Verifikationsschleife funktioniert nur, wenn der Owner auf das reagieren kann, was er
findet. Wenn er beim Lesen des gerenderten Dokuments einen Fehler entdeckt, muss er wissen,
**wo im Catalog** er ihn beheben kann.

Zwei Mechanismen unterstützen das:

1. **Source-Referenz je Control.** Jedes Control im gerenderten Markdown trägt eine
   Referenzzeile mit Catalog-Pfad und Control-ID:

   ```markdown
   ### 2.1 – Control title

   > 📍 `path/to/catalog.yaml` · ID: `<regulation>-2.1`
   ```

   Der Owner sucht im YAML nach `id: <regulation>-2.1` und landet beim genauen Control.

2. **Navigationshinweise bei Verifikationsfehlern.** Hat `--verify` ein Finding innerhalb eines
   Controls, meldet es den Ort im Catalog, das Problem, einen Ausschnitt und einen sofort
   ausführbaren Suchbefehl:

   ```
   ❌ Round-trip verification failed (1 finding(s)):
     - <regulation>-2/<regulation>-2.1/part `statement`: prose not found verbatim in its own section
       snippet: "First characters of the affected prose..."
       find it in the catalog: grep -n "id: <regulation>-2.1" path/to/catalog.yaml
   ```

Die Control-ID ist der stabile, kapitelbasierte Schlüssel (nie seitenbasiert); sie übersteht
Umformatierungen und ist der verlässliche Anker zwischen dem lesbaren Dokument und der Source of
Truth.

## Round-trip-Vertrag {#round-trip-contract}

Die Invariante: **Die Prosa im generierten Dokument muss mit der Prosa im YAML identisch sein.**
Kein Umformulieren, kein Zusammenfassen, kein Umordnen innerhalb eines Controls. Der Governance
Owner liest das generierte Dokument und muss seinen eigenen Text Wort für Wort wiedererkennen.

`--verify` prüft das automatisch. Führen Sie es in der CI aus, um Rendering-Regressionen zu
finden. Es prüft das Rendering gegen das YAML, nicht das YAML gegen die Intention des Owners;
das bleibt die Freigabe des Owners (siehe [Verwendung](#usage)).

## Verwandtes {#related}

- [ADR-013](../adr/ADR-013-validator-consolidation.md): Validator (validiert die Eingabe)
- Issue #6: dieses Tool
