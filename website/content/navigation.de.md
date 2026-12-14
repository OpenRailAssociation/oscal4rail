---
title: "Orientierung"
weight: 5
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

Wo Sie anfangen, je nachdem, was Sie vorhaben. Jede Seite dieser Website wird aus dem
[Repository](https://github.com/OpenRailAssociation/oscal4rail) erzeugt: Das Repository
ist die einzige Quelle, und eine Korrektur ist ein Pull Request auf die Quelldatei.
Das Tutorial und die How-to guides sind ins Deutsche übersetzt. Die übrige Dokumentation
(Reference, ADRs) liegt nur auf Englisch vor; Links auf englische Seiten sind als englisch
gekennzeichnet.

## Nach Rolle

| Sie sind … | Beginnen Sie hier | Danach |
|-----------|------------|------|
| neu bei OSCAL4Rail | {{< o4r-doc "/about/motivation" >}} | {{< o4r-doc "/guides/getting-started" >}}, [FAQ]({{% relref "/guides/faq" %}}) |
| eine Organisation, die OSCAL4Rail einführt | {{< o4r-doc "/guides/how-to/adopt-in-your-organisation" >}} | {{< o4r-doc "/reference/specification/cascade-as-profiles" >}} |
| Governance Owner oder Editor | {{< o4r-doc "/guides/how-to/author-a-catalog" >}} | {{< o4r-doc "/guides/how-to/make-rules-machine-evaluable" >}}, {{< o4r-doc "/guides/how-to/migrate-existing-governance" >}}, {{< o4r-doc "/guides/how-to/generate-documents" >}} |
| Catalog-Autor oder Tool-Builder | {{< o4r-doc "/reference/specification" >}} | {{< o4r-doc "/guides/how-to/validate-artifacts" >}}, {{< o4r-doc "/reference/examples/bs-ki-de" "historischer Proof of Concept BS-KI" >}} |
| für ein System verantwortlich | {{< o4r-doc "/guides/how-to/select-and-tailor-with-profiles" >}} | {{< o4r-doc "/reference/specification/profile-projection" >}}, {{< o4r-doc "/reference/specification/assessment-format" >}} |
| dabei, einen Agent zu bauen | {{< o4r-doc "/guides/how-to/integrate-agents" >}} | [Maschinenlesbare Dateien]({{% relref "/reference/machine-readable" %}}) |
| Contributor oder Maintainer | [CONTRIBUTING.md](https://github.com/OpenRailAssociation/oscal4rail/blob/main/CONTRIBUTING.md) | {{< o4r-doc "/reference/architecture" >}}, {{< o4r-doc "/guides/contributing/documentation-inventory" >}} |

## Nach Bereich

- **[Was wir sind]({{% relref "/about" %}})**: warum es OSCAL4Rail gibt und woher das
  Projekt kommt.
- **[How-to und FAQ]({{% relref "/guides" %}})**: das Tutorial, How-to guides für konkrete
  Aufgaben, Antworten auf wiederkehrende Fragen und wie man mitwirkt.
- **[Reference]({{% relref "/reference" %}})**: die Spezifikation jedes Layers, die
  Architecture und ihre Decisions, Examples und die Dateien zum Herunterladen und für
  Agents.

Die Bereiche folgen [Diátaxis](https://diataxis.fr/): Lernen (Tutorial), Aufgaben
(How-to guides), Beschreibung (Reference) und Hintergrund (Explanation).

## Sprachen

Englisch ist die primäre Quelle. Deutsch wird bereitgestellt (die Seiten dieser Website, das
Tutorial und die How-to guides); Französisch und Italienisch
sind zumindest für die Core Documentation, die FAQ und die How-to guides geplant. Weitere
Sprachen sind nicht geplant. Wenn Sie die Dokumentation in einer anderen Sprache
benötigen oder bei den Übersetzungen ins Französische und Italienische oder in eine
andere Sprache mithelfen möchten, eröffnen Sie bitte ein
[Issue](https://github.com/OpenRailAssociation/oscal4rail/issues). Der Content im Git
selbst (Catalogs, Schemas, Examples) wird nicht übersetzt.

## Für Agents und Tools

Beginnen Sie bei {{< o4r-llms-link >}}. Jede Seite ist auch als Markdown unter ihrer URL
verfügbar (`index.md`); siehe [Maschinenlesbare Dateien]({{% relref "/reference/machine-readable" %}}).
