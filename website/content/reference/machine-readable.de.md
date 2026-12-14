---
title: "Maschinenlesbare Dateien"
weight: 40
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

Alles auf dieser Website gibt es auch in einer Form, die Tools und Agents lesen können,
ohne HTML zu parsen. Alle Dateien sind unveränderte Kopien der Dateien im
[Repository](https://github.com/OpenRailAssociation/oscal4rail); der Build prüft das
Byte für Byte.

## Einstiegspunkte für Agents

- {{< o4r-llms-link >}}: ein Index aller Seiten (als Markdown) und aller unten genannten
  Dateien, nach dem [llms.txt-Vorschlag](https://llmstxt.org/).
- `llms-full.txt` im selben Ordner: alle Dokumentationsseiten in Menüreihenfolge in einer Datei.
- `index.md` unter der URL jeder Dokumentationsseite: die Seite als Markdown, identisch mit
  ihrer Quelldatei. Jede HTML-Seite verweist darauf mit `rel="alternate" type="text/markdown"`.

## Schemas

Die NIST-OSCAL-Schemas (fixiert, CC0-1.0) und die OSCAL4Rail-Constraint Schemas.

{{< o4r-files dir="schemas" >}}

## Catalogs

Catalogs in ihrer kanonischen YAML-Form. Der Text ist verbatim in der Sprache der
Quelle. `bs-ki` ist ein historischer Proof of Concept und kein Referenz-Catalog
([README](https://github.com/OpenRailAssociation/oscal4rail/blob/main/catalogs/bs-ki/README.md)).

{{< o4r-files dir="catalogs" >}}

## Examples

Example Profiles, Rule-Sets, Mappings und Change Reports, die in der Dokumentation
verwendet werden. Von außen bezogene Daten, die für manche Beispiele geladen werden
(Fremdlizenzen), werden nicht veröffentlicht.

{{< o4r-files dir="examples" >}}
