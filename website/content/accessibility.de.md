---
title: "Barrierefreiheit"
hidden: true
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

Diese Website strebt die Stufe AA der
[Web Content Accessibility Guidelines 2.2](https://www.w3.org/TR/WCAG22/) an. Das Theme
bietet einen Skip Link, Landmarks, Tastaturbedienung und eine deklarierte Seitensprache
([Relearn accessibility](https://github.com/McShelby/hugo-theme-relearn/blob/main/ACCESSIBILITY.md)).
Darüber hinaus gilt für diese Website:

- Farben sind auf ein Kontrastverhältnis von mindestens 4,5:1 für Text geprüft, für Code
  werden kontrastreiche Farben verwendet;
- Links im Text sind unterstrichen;
- lange Codezeilen werden umgebrochen, sodass kein Codeblock gescrollt werden muss;
- zitierter Catalog-Text ist mit seiner Sprache ausgezeichnet, damit Screen Reader ihn
  korrekt aussprechen.

## Wie geprüft wurde

Die Seiten wurden automatisch mit [axe-core](https://github.com/dequelabs/axe-core)
gegen WCAG 2.2 AA geprüft. Eine automatische Prüfung findet nur einen Teil der möglichen
Barrieren, und die Website wurde nicht unabhängig geprüft.

## Bekannte Lücken

- zwei Tabellen in den Quelldokumenten haben eine leere Kopfzelle;
- englische Wörter innerhalb deutscher Sätze (zum Beispiel Fachbegriffe wie Catalog oder
  Profile) sind nicht mit ihrer Sprache ausgezeichnet.

## Rückmeldung

Wenn Ihnen etwas nicht zugänglich ist, öffnen Sie bitte ein
[Issue](https://github.com/OpenRailAssociation/oscal4rail/issues).
