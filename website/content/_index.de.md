---
title: "OSCAL4Rail"
description: "Maschinenlesbare Bahn-Governance auf Basis von NIST OSCAL"
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

> {{< o4r-summary >}}

OSCAL4Rail ist ein Framework, kein Content-Repository: Es definiert die Struktur, in der
Governance Owner ihre eigenen Requirements veröffentlichen, und das Tooling, das sie prüft.
Der Rule Text wird verbatim übernommen; nur der Owner eines Requirements kann bestätigen,
dass die maschinenlesbare Fassung sagt, was er gemeint hat.

Das Tutorial und die How-to guides sind ins Deutsche übersetzt. Die übrige Dokumentation
(Reference, ADRs) liegt nur auf Englisch vor; Links auf englische Seiten sind als englisch
gekennzeichnet.

## Die vier Layer und das Profile

| Baustein | Frage, die er beantwortet | Grundlage | Reference |
|-------|---------------------|-------|-----------|
| **(1) Catalog** | Was wird gefordert? (Rule Text verbatim, stabile IDs, Applicability) | [NIST OSCAL Control Layer](https://pages.nist.gov/OSCAL/learn/concepts/layer/control/) | {{< o4r-doc "/reference/specification/catalog-format" >}}, {{< o4r-doc "/reference/specification/cascade-as-profiles" >}} |
| **(2) Rules** | Unter welchen Bedingungen gilt ein Requirement? | Neu, OSCAL-nativ ({{< o4r-doc "/reference/architecture/adr/adr-018" "ADR-018" >}}) | {{< o4r-doc "/reference/specification/rules-layer" >}} |
| **(3) Change Impact** | Was hat sich zwischen zwei Versionen geändert, und was ist davon betroffen? | Neu, VCS-nativ ({{< o4r-doc "/reference/architecture/adr/adr-019" "ADR-019" >}}) | {{< o4r-doc "/reference/specification/change-format" >}} |
| **Profile** | Welche Requirements gelten für ein System, wie sind sie klassifiziert, und wo ist die Organisation, auf wessen Autorität, davon abgewichen? | [NIST OSCAL Profile model](https://pages.nist.gov/OSCAL/learn/concepts/layer/control/profile/) ({{< o4r-doc "/reference/architecture/adr/adr-021" "ADR-021" >}}, proposed) | {{< o4r-doc "/reference/specification/profile-projection" >}} |
| **(4) Assessment** | Ist ein Requirement von einem bestimmten System erfüllt? | [NIST OSCAL Assessment Layer](https://pages.nist.gov/OSCAL/learn/concepts/layer/assessment/) ({{< o4r-doc "/reference/architecture/adr/adr-020" "ADR-020" >}}) | {{< o4r-doc "/reference/specification/assessment-format" >}} |

Die Layer 1 und 4 sowie das Profile bauen auf NIST OSCAL auf; die Layer 2 und 3 sind nicht
Teil von NIST OSCAL und werden hier spezifiziert. Der Status jedes Bausteins steht auf
seiner Reference-Seite und in den {{< o4r-doc "/reference/architecture/adr" >}}.

Profiles werden zweifach eingesetzt: Jedes Level der Regulatory Cascade ist ein Profile
über dem darüberliegenden Level, und die Baseline eines Systems ist ein aus den Rules
erzeugtes Profile, das die Organisation anpasst (Tailoring), mit einer dokumentierten
Entscheidung für jede Abweichung. Profiles wählen Requirements nur aus und klassifizieren
sie; den Requirement-Text ändern sie nie. Das Assessment geht vom aufgelösten Profile des
Systems aus.

## Die Regulatory Cascade

Bahn-Requirements sind geschichtet: Internationale und EU-Regeln werden durch nationales
Recht und Agencies konkretisiert, durch Branchenstandards angepasst und von Unternehmen und
ihren Systemen umgesetzt. Jedes Level darf sein übergeordnetes Level nur spezialisieren, ihm
nie widersprechen. OSCAL4Rail bildet jedes Level als OSCAL-Catalog oder -Profile ab, sodass
die Cascade zu einer Profile Chain wird und eine Änderung auf einem Level bis zu den
darunterliegenden Leveln verfolgt werden kann. Details: {{< o4r-doc "/reference/specification/cascade-as-profiles" >}}.

## Wo Sie anfangen

Die Seite [Orientierung]({{% relref "/navigation" %}}) nennt die Einstiegspunkte nach Rolle. Kurz gesagt:

- **Neu bei OSCAL4Rail:** {{< o4r-doc "/about/motivation" >}}, danach das Tutorial {{< o4r-doc "/guides/getting-started" >}}.
- **OSCAL4Rail in Ihrer Organisation einführen:** {{< o4r-doc "/guides/how-to/adopt-in-your-organisation" >}} und {{< o4r-doc "/guides/how-to/author-a-catalog" >}}.
- **Einen Catalog veröffentlichen oder prüfen:** {{< o4r-doc "/guides/how-to" >}} und der {{< o4r-doc "/reference/examples/bs-ki-de" "historische Proof of Concept BS-KI" >}}.
- **Mitwirken:** Lesen Sie [CONTRIBUTING.md](https://github.com/OpenRailAssociation/oscal4rail/blob/main/CONTRIBUTING.md), [GOVERNANCE.md](https://github.com/OpenRailAssociation/oscal4rail/blob/main/GOVERNANCE.md) und die [offenen Issues](https://github.com/OpenRailAssociation/oscal4rail/issues). Jeder Commit trägt einen DCO-Sign-off.
- **Agents und Tools:** Beginnen Sie bei {{< o4r-llms-link >}}. Jede Seite ist auch als Markdown verfügbar (`index.md` unter der Seiten-URL, unverändert aus dem Repository); die Schemas, Catalogs und Examples werden als Dateien veröffentlicht.

OSCAL4Rail ist ein Incubation-Projekt der [OpenRail Association](https://openrailassociation.org) und steht unter der Lizenz Apache-2.0.
