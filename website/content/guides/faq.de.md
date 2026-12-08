---
title: "FAQ"
weight: 90
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

Kurze Antworten mit Verweis auf die normative Quelle. Widersprechen sich eine Antwort und
ihre Quelle, gilt die Quelle. Die Quellen liegen auf Englisch vor.

## Ersetzt OSCAL4Rail NIST OSCAL?

Nein. Ein OSCAL4Rail-Catalog ist ein gültiger NIST-OSCAL-Catalog; Bahn-Konventionen
werden ausschließlich über Mechanismen ausgedrückt, die NIST OSCAL bereits bietet. Quelle:
{{< o4r-doc "/reference/specification/catalog-format#1-base-model-and-relationship-to-nist" "Catalog format, §1" >}}.

## Schreibt das Framework Rule Text um, fasst ihn zusammen oder übersetzt ihn?

Nein. Der Rule Text wird verbatim übernommen, einschließlich Zeilenumbrüchen und
Querverweisen im Text. Sprachfassungen stehen nebeneinander unter derselben Control-ID; das
Framework übersetzt nicht und beurteilt nicht, ob zwei Sprachfassungen gleichwertig sind.
Quellen:
{{< o4r-doc "/reference/specification/catalog-format#3-verbatim-rule-text-hard-invariant" "Catalog format, §3" >}},
{{< o4r-doc "/reference/architecture/adr/adr-017" "ADR-017" >}}.

## Wer bestätigt, dass ein Catalog dem ursprünglichen Requirement entspricht?

Der Governance Owner des Requirements. Tools können die Struktur prüfen und Unterschiede
erkennen, aber nur der Owner kann bestätigen, dass die maschinenlesbare Fassung seiner
Absicht entspricht (Meaningful Human Control). Wie die Freigabe des Owners festgehalten
wird, wird in
[Issue #77](https://github.com/OpenRailAssociation/oscal4rail/issues/77) spezifiziert.

## Ist der BS-KI-Catalog auf dieser Website eine offizielle Veröffentlichung?

Nein. Er ist eine Example Implementation, die beim Hack4Rail entstanden ist; sie bildet
den Standard ab, ist aber keine offizielle Kopie der Standardisierungsstelle. Quelle:
[README](https://github.com/OpenRailAssociation/oscal4rail/blob/main/README.md),
Abschnitt "Example Implementations".

## Kann ich einen Catalog mit einem Skript oder einem KI-Assistenten aus einem PDF erzeugen?

Als Ausgangspunkt ja, als Veröffentlichung nein. Extrahierter oder von einem Assistenten
erzeugter Text ist ein Entwurf. Zu einem veröffentlichten Catalog wird er erst, nachdem der
Governance Owner ihn gegen die Quelle geprüft und freigegeben hat. Quellen:
{{< o4r-doc "/guides/how-to/migrate-existing-governance" "How-to: start from existing documents" >}},
{{< o4r-doc "/guides/how-to/author-a-catalog" "How-to: author and publish a catalog" >}}.

## Wie prüfe ich meinen eigenen Catalog?

Führen Sie den Validator aus; er prüft das NIST-OSCAL-Schema und die OSCAL4Rail-Constraints
in einem Ergebnis (bestanden oder nicht bestanden). Siehe
{{< o4r-doc "/guides/how-to/validate-artifacts" "How-to: validate artifacts" >}}.

## Wo sind die Layer 2 und 3 definiert, wenn sie nicht Teil von NIST OSCAL sind?

In diesem Projekt: die {{< o4r-doc "/reference/specification/rules-layer" "Rules layer" >}}
(Entscheidungen {{< o4r-doc "/reference/architecture/adr/adr-014" "ADR-014" >}} und
{{< o4r-doc "/reference/architecture/adr/adr-018" "ADR-018" >}}) und die
{{< o4r-doc "/reference/specification/change-format" "Change Impact layer" >}}
(Entscheidung {{< o4r-doc "/reference/architecture/adr/adr-019" "ADR-019" >}}).

## Kann ein AI Agent diese Dokumentation direkt verwenden?

Ja. Beginnen Sie bei {{< o4r-llms-link >}}: Dort sind alle Seiten als Markdown sowie die
Schemas und Catalogs als Dateien aufgeführt. Alle sind unveränderte Kopien der
Repository-Dateien. Zur Einbindung von Catalogs in Agents siehe
{{< o4r-doc "/guides/how-to/integrate-agents" "How-to: integrate agents" >}}.
