---
title: "How-To: Einen Catalog verfassen und veröffentlichen"
weight: 6
o4rlinkbase: docs/how-to/author-a-catalog.md
o4rtranslationof: docs/how-to/author-a-catalog.md
o4rsourcesha256: dd09aa142ef64b49d875892f11f319348f18bd099c832d6a172c092552292ff1
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

Diese Anleitung beschreibt, wie ein Governance Owner einen Catalog **code-first** verfasst
und bis zur Veröffentlichung bringt: Die YAML-Datei in Git ist das Requirement, und jedes
menschenlesbare Dokument wird daraus generiert. Sie setzt ein Repository voraus, das wie in
[How-to: adopt OSCAL4Rail in your organisation](./adopt-in-your-organisation.md) eingerichtet ist.

Dies ist ein empfohlener Prozess. Das Framework definiert die Formate und die Prüfungen; die
Rollen und die Freigabe unten legt Ihre Organisation fest.

## Rollen {#roles}

| Rolle | Verantwortung |
|------|----------------|
| **Governance Owner** | Autor der Requirements und für sie verantwortlich. Gibt jede veröffentlichte Version frei. |
| **Editor** | Schreibt oder ändert das YAML für den Owner (kann der Owner selbst sein). |
| **Reviewer** | Prüft Struktur und Konformität (IDs, Props, Validierung). Entscheidet nicht über den Inhalt. |
| **Maintainer** | Betreibt das Repository und die CI, merged freigegebene Requests. |

## Zwei Arten von Requirement-Text {#two-kinds-of-requirement-text}

- **Bestehender Text** (ein bereits gültiges Requirement, aus einem Dokument oder einem
  Upstream-Catalog) wird **verbatim** übernommen: unverändert, mit seinen Zeilenumbrüchen, nie
  zusammengefasst oder umformuliert ([catalog format §3](../reference/catalog-format.md#3-verbatim-rule-text-hard-invariant)).
- **Neuer Text** (ein Requirement, das Ihre Organisation code-first erstellt) wird vom Owner
  im `statement` geschrieben. Der Owner ist sein Autor, auch wenn ein Assistant bei der
  Formulierung geholfen hat, und trägt die Verantwortung dafür.

## Schritt 1: Auf einem Branch arbeiten {#step-1-work-on-a-branch}

Jede Änderung ist ein Branch und ein Merge oder Pull Request; `main` enthält nur
veröffentlichte Versionen.

```bash
git switch -c feat/<catalog>-<change>
```

## Schritt 2: Den Catalog schreiben {#step-2-write-the-catalog}

Folgen Sie der Struktur des [Getting-started-Tutorials](../tutorials/getting-started.md):

- **IDs** stammen aus den Kapitelnummern des Requirements
  (`<prefix>-<chapter>`, z. B. `itg-1.3`), nie aus Seitenzahlen. Eine veröffentlichte ID
  wird nie wiederverwendet oder umnummeriert.
- **Pflicht-Metadaten-Props:** `country`, `language`, `source-document`; an jedem Control
  ein `statement`-Part und ein `source-chapter`-Prop. Bei einem Code-first-Catalog ist das
  Quelldokument der Catalog selbst; nennen Sie ihn in `source-document`.
- **Applicability:** ein `applicability`-Prop je Kontext, mit dem Obligation-Wort Ihres
  Catalogs als `value` ([catalog format §6](../reference/catalog-format.md#6-applicability-model)).
- **Eigene Felder** kommen unter Ihren eigenen Namespace
  ([adopt, Schritt 3](./adopt-in-your-organisation.md#3-add-your-own-fields-under-your-own-namespace)).

## Schritt 3: Einen Assistant einsetzen, in Grenzen {#step-3-use-an-assistant-within-limits}

Ein AI Assistant kann die Arbeit beschleunigen. Seine Ausgabe ist immer ein **Vorschlag**:
der Editor prüft ihn, der Owner entscheidet.

| Ein Assistant darf | Ein Assistant darf nicht |
|------------------|-----------------------|
| die YAML-Struktur, IDs und Pflicht-Props erzeugen | bestehenden Requirement-Text umformulieren, kürzen oder "verbessern" |
| Applicability-Einträge aus einer vom Owner gelieferten Matrix vorschlagen | Obligation Levels oder Kontexte selbst festlegen |
| Validierungsfehler erklären und beheben | den Text eines `statement` ändern, damit die Validierung besteht |
| vorschlagen, wie ein Statement in Rules zerfällt ([make requirements machine-evaluable](./make-rules-machine-evaluable.md)) | den Vorschlag ohne Review des Owners mergen |
| neuen Requirement-Text entwerfen, wenn der Owner darum bittet | irgendetwas veröffentlichen |

Anweisungen, die einen Assistant innerhalb dieser Grenzen halten (passen Sie sie an Ihr Tool an):

```text
You help to write an OSCAL4Rail catalog in YAML.
- Copy requirement text verbatim from the source I give you. Never rephrase, shorten,
  translate or reorder it. If text is unclear, ask me instead of guessing.
- IDs come from chapter numbers. Never use page numbers.
- Do not invent applicability, obligation levels or requirements.
- Mark every value you were not given explicitly as a proposal.
- After each change, I run the validator; fix only the reported errors.
```

Kein Assistant ist Teil von OSCAL4Rail; der unten genannte Validator ist die Prüfung, die für
jedes Ergebnis gilt, wer auch immer es geschrieben hat.

## Schritt 4: Validieren {#step-4-validate}

```bash
python3 vendor/oscal4rail/tools/validate.py --strict --draft catalogs/<regulation>/<lang>/<name>.yaml
```

`--draft` prüft den Catalog vor der Freigabe des Owners: Alles wird geprüft, und eine fehlende
Freigabe der Version wird als Hinweis gemeldet (`[draft: this version is not approved yet]`).
Ohne `--draft` scheitert ein Catalog ohne die Freigabe seiner Version (Schritt 7).

Der Validator prüft das NIST-Schema und die OSCAL4Rail-Constraints und schreibt einen Report
(Markdown und YAML) neben die Datei; `--report none` unterdrückt ihn
([How-to: validate artifacts](./validate-artifacts.md)).
Ein grünes Ergebnis bedeutet, dass der Catalog wohlgeformt und konform ist. Es sagt nichts
darüber aus, ob der Inhalt richtig ist; das ist das Review des Owners in Schritt 6.

## Schritt 5: Die Requirements maschinell auswertbar machen (optional) {#step-5-make-the-requirements-machine-evaluable-optional}

Wenn Maschinen entscheiden sollen, welche Requirements für ein System gelten, zerlegen Sie
den Prosatext in Rules. Wie weit Sie gehen, entscheiden Sie:
[How-to: make requirements machine-evaluable](./make-rules-machine-evaluable.md).

## Schritt 6: Das Review-Dokument generieren {#step-6-generate-the-review-document}

```bash
python3 vendor/oscal4rail/tools/generate_doc.py --verify -o review/<name>.md \
  catalogs/<regulation>/<lang>/<name>.yaml
```

`--verify` prüft, dass das Dokument jedes Element des Catalogs zeigt. Der Owner liest dieses
Dokument, nicht das YAML. Im Request erzeugt die CI dasselbe Dokument
([adopt, Schritt 5](./adopt-in-your-organisation.md#5-run-the-same-checks-on-every-change)).

## Schritt 7: Review und Freigabe durch den Owner {#step-7-owner-review-and-approval}

Im Merge oder Pull Request liest der Owner:

1. das **Review-Dokument** (sagt es, was ich meine?),
2. den **Change Report** der CI (welche Rules haben sich wie geändert) und
3. den **Git-Diff** (für Teile, die der Change Report nicht vergleicht, etwa Guidance, siehe
   [failure modes](../failure-modes.md), L3-1).

Danach hält der Owner die Freigabe im Catalog selbst fest: eine Approval-Action in
`metadata.actions`, die Rolle und Partei des Owners, das Datum und die Version nennt
([catalog format §4.3](../reference/catalog-format.md), [ADR-026](../adr/ADR-026-owner-approval-in-the-artifact.md)).
Der Nachweis reist mit dem Catalog und hängt an keiner Funktion des Versionskontrollsystems oder
der Forge (DCO-Trailer, signierter Commit, Freigabe des Requests); diese können Teil Ihres
Prozesses sein, sind aber nicht der Nachweis. Wer freigibt und wie, entscheidet Ihre
Organisation. Nach der Freigabe validiert der Catalog ohne `--draft`.

## Schritt 8: Der Merge ist die Veröffentlichung {#step-8-merge-is-publication}

Der Maintainer merged den freigegebenen Request. Ab dann gilt:

- der Catalog auf `main` ist die veröffentlichte Version;
- Dokumente für Leser (Word, PDF, Intranet) werden nur aus diesem Stand generiert
  ([How-to: generate documents](./generate-documents.md));
- Consumer (Tools, Agents) lesen ihn aus dem Repository.

Erhöhen Sie bei jeder veröffentlichten Änderung `metadata.version` und setzen Sie
`metadata.last-modified`. Ein an den Catalog gebundenes Rule-Set trägt dieselbe
`metadata.version`
([rules layer §2](../reference/rules-layer.md#2-placement-and-version-coupling-adr-014)).

## Spätere Änderungen {#later-changes}

Es gelten dieselben acht Schritte. Zusätzlich:

- generieren Sie das Review-Dokument mit `--previous <Vorversion>`, damit der Owner sieht,
  welche Controls sich geändert haben, und nur diese erneut prüft
  ([How-to: generate documents](./generate-documents.md));
- halten Sie IDs stabil; ein geändertes Requirement behält seine ID;
- nehmen Sie ein Requirement über seinen Rule-Status (`deprecated`, `superseded`,
  `withdrawn`) außer Kraft, statt es zu löschen, damit nachgelagerte Owner eine Spur behalten
  ([change format §4.2](../reference/change-format.md#42-change-categories-per-control));
- wenn der Catalog aus einem bestehenden Dokument entstanden ist, siehe
  [How-to: start from existing documents](./migrate-existing-governance.md).
