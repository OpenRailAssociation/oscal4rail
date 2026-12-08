---
title: "Accessibility"
hidden: true
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

This site aims at level AA of the
[Web Content Accessibility Guidelines 2.2](https://www.w3.org/TR/WCAG22/). The theme
provides a skip link, landmarks, keyboard operation and a declared page language
([Relearn accessibility](https://github.com/McShelby/hugo-theme-relearn/blob/main/ACCESSIBILITY.md)).
On top of that, this site:

- uses colours checked for a contrast of at least 4.5:1 for text, and high-contrast
  colours for code;
- underlines links in the text;
- wraps long code lines, so that no code block needs scrolling;
- marks quoted catalog text with its language, so that screen readers pronounce it
  correctly.

## How it was checked

Pages were checked automatically with [axe-core](https://github.com/dequelabs/axe-core)
against WCAG 2.2 AA. An automated check finds only part of the possible barriers, and
the site has not been audited independently.

## Known gaps

- two tables in the source documents have an empty header cell;
- German words inside English sentences (for example quoted obligation terms) are not
  marked with their language.

## Feedback

If something is not usable for you, please open an
[issue](https://github.com/OpenRailAssociation/oscal4rail/issues).
