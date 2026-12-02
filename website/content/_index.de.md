---
title: "OSCAL4Rail"
description: "Maschinenlesbare Bahn-Governance auf Basis von NIST OSCAL"
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

> {{< o4r-summary >}}

{{% callout style="info" title="Sprache" %}}
Diese Seite ist eine Übersetzung der englischen Startseite; Englisch ist die
maßgebliche Fassung. Die Dokumentation selbst liegt derzeit nur auf Englisch
vor.
{{% /callout %}}

OSCAL4Rail ist ein Framework, kein Inhalts-Repository: Es legt die Struktur fest,
in der Governance-Owner ihre eigenen Vorgaben veröffentlichen, und das Werkzeug,
das sie prüft. Regeltext wird wörtlich übernommen; nur der Owner einer Vorgabe
kann bestätigen, dass die maschinenlesbare Fassung sagt, was er gemeint hat.

## Die vier Ebenen

| Ebene | Beantwortete Frage | Basis | Referenz |
|-------|--------------------|-------|----------|
| **(1) Catalog** | Was ist gefordert? (wörtlicher Regeltext, stabile IDs, Anwendbarkeit) | [NIST OSCAL Control Layer](https://pages.nist.gov/OSCAL/learn/concepts/layer/control/) | [Catalog format]({{% relref path="/reference/catalog-format" lang="en" %}}), [Cascade as profiles]({{% relref path="/reference/cascade-as-profiles" lang="en" %}}) |
| **(2) Rules** | Unter welchen Bedingungen gilt eine Vorgabe? | Neu, OSCAL-nativ ([ADR-018]({{% relref path="/reference/adr/adr-018" lang="en" %}})) | [Rules layer]({{% relref path="/reference/rules-layer" lang="en" %}}) |
| **(3) Change Impact** | Was hat sich zwischen zwei Versionen geändert, und was ist betroffen? | Neu, VCS-nativ ([ADR-019]({{% relref path="/reference/adr/adr-019" lang="en" %}})) | [Change Impact layer]({{% relref path="/reference/change-format" lang="en" %}}) |
| **(4) Assessment** | Erfüllt ein System eine Vorgabe? | [NIST OSCAL Assessment Layer](https://pages.nist.gov/OSCAL/learn/concepts/layer/assessment/) | in Arbeit |

Ebene 1 und 4 sind Profile über NIST OSCAL; Ebene 2 und 3 sind nicht Teil von
NIST OSCAL und werden hier spezifiziert. Der Stand jeder Ebene steht auf ihrer
Referenzseite und in den [Architekturentscheidungen]({{% relref path="/reference/adr" lang="en" %}}).

## Die regulatorische Kaskade

Bahn-Vorgaben sind geschichtet: Internationale und EU-Regeln werden durch
nationales Recht und Behörden konkretisiert, durch Branchenstandards angepasst
und von Unternehmen und ihren Systemen umgesetzt. Jede Ebene darf ihre
übergeordnete Ebene nur spezialisieren, ihr nie widersprechen. OSCAL4Rail
bildet jede Ebene als OSCAL-Catalog oder -Profile ab; so wird die Kaskade zu
einer Profilkette, und eine Änderung auf einer Ebene lässt sich bis in die
darunterliegenden Ebenen verfolgen. Details:
[Regulatory cascade as an OSCAL profile chain]({{% relref path="/reference/cascade-as-profiles" lang="en" %}}).

## Einstieg

- **Neu bei OSCAL4Rail:** [Motivation]({{% relref path="/about/motivation" lang="en" %}}), danach das [Getting-started-Tutorial]({{% relref path="/guides/getting-started" lang="en" %}}).
- **OSCAL4Rail im eigenen Unternehmen einführen:** [Adopt OSCAL4Rail]({{% relref path="/guides/how-to/adopt-in-your-organisation" lang="en" %}}) und [Author and publish a catalog]({{% relref path="/guides/how-to/author-a-catalog" lang="en" %}}).
- **Katalog veröffentlichen oder prüfen:** [How-to-Anleitungen]({{% relref path="/guides/how-to" lang="en" %}}) und der [Beispielkatalog BS-KI]({{% relref path="/reference/catalogs/bs-ki-de" lang="en" %}}).
- **Mitarbeiten:** [CONTRIBUTING.md](https://github.com/OpenRailAssociation/oscal4rail/blob/main/CONTRIBUTING.md), [GOVERNANCE.md](https://github.com/OpenRailAssociation/oscal4rail/blob/main/GOVERNANCE.md) und die [offenen Issues](https://github.com/OpenRailAssociation/oscal4rail/issues). Jeder Commit trägt einen DCO-Sign-off.
- **Agenten und Werkzeuge:** Einstieg über {{< o4r-llms-link >}}. Jede Seite gibt es auch als Markdown (`index.md` unter der Seiten-URL, unverändert aus dem Repository); Schemas, Kataloge und Beispiele werden als Dateien veröffentlicht.

OSCAL4Rail ist ein Incubation-Projekt der [OpenRail Association](https://openrailassociation.org) unter der Lizenz Apache-2.0.
