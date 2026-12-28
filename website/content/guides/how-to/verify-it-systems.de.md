---
title: "How-To: IT-Systeme gegen einen Catalog verifizieren"
weight: 40
o4rlinkbase: docs/how-to/verify-it-systems.md
o4rtranslationof: docs/how-to/verify-it-systems.md
o4rsourcesha256: f6dda50c36ca2b66647a134bdc12f91eefddfcdbe0e6bfb5b5885fdefab8b834
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

Diese Anleitung zeigt, wie Sie ein System mit dem Assessment Layer (Layer 4) gegen einen Catalog prüfen: welche Anforderungen für das System gelten, wie das Assessment-Ergebnis geschrieben und geprüft wird und wie Sie bei einer Änderung des Catalogs finden, was neu zu bewerten ist. Referenz: [assessment-format.md](../reference/assessment-format.md); Entscheidung: [ADR-020](../adr/ADR-020-assessment-layer-nist-profile.md).

> **Wer entscheidet.** Das Framework liefert die Struktur und die Prüfungen der Form. Ob ein System eine Anforderung erfüllt, ist das Urteil des Assessors. Ob der Catalog sagt, was sein Owner gemeint hat, verifiziert der Owner (Meaningful Human Control). Ein bestandener Validator heißt: das Ergebnis ist wohlgeformt, nicht: es ist richtig.

Die Befehle unten laufen auf den synthetischen Beispielen dieses Repositorys. Ersetzen Sie die Pfade durch Ihren eigenen Catalog, Ihr Rule-Set und Ihren Kontext.

## Schritt 1: Herausfinden, was für das System gilt {#step-1-find-what-applies-to-the-system}

Das System wird durch einen Kontext beschrieben: die Werte der Applicability-Dimensionen, zum Beispiel `location: stop` und `transport: rail` ([assessment-format.md §8.1](../reference/assessment-format.md)). Der Evaluator liest Rule-Set und Kontext und meldet, welche Regeln gelten:

```bash
python3 tools/evaluate.py applies \
  --rules examples/profiles/projection/rules.yaml \
  --context examples/profiles/projection/context-standard.yaml
```

Jede Regel steht mit `applies`, der Regel oder dem Ausdruck, der entschieden hat, und, falls die Regel einen Lifecycle hat, mit ihrem Zustand. Die Baseline des Systems als Profil schreiben Sie mit `tools/evaluate.py profile` ([How-to: select and tailor with profiles](./select-and-tailor-with-profiles.md)).

## Schritt 2: Das Assessment-Ergebnis schreiben {#step-2-write-the-assessment-result}

Das Assessment ist ein NIST-`assessment-results`-Dokument mit einem Finding je bewertetem Control, dem vierstufigen Urteil, den Belegen als Observations und der menschlichen Freigabe des Ergebnisses ([Walkthrough](../examples/assessment-walkthrough.md)). Der Anforderungstext steht nicht im Ergebnis; er bleibt im Catalog (Framework ≠ Content, [ADR-007](../adr/ADR-007-tooling-foundation.md)).

## Schritt 3: Das Ergebnis prüfen {#step-3-check-the-result}

```bash
python3 tools/validate.py --strict examples/assessment/stop-information/assessment-result.yaml
```

Der Validator prüft das NIST-Schema und das OSCAL4Rail-Profil: Jedes Urteil stimmt mit seinem NIST-Zustand überein, das Control jedes Findings ist geprüft und existiert im Catalog, und jedes Ergebnis erklärt seine menschliche Freigabe.

## Schritt 4: Sehen, welche Regeln erfüllt und welche offen sind {#step-4-see-which-rules-are-satisfied-and-which-are-open}

Mit einem Rule-Set berechnet der Evaluator aus dem Ergebnis, welche geltenden Regeln erfüllt, nicht erfüllt oder noch offen sind:

```bash
python3 tools/evaluate.py status \
  --rules <rule-set.yaml> --context <context.yaml> --result <assessment-result.yaml>
```

## Schritt 5: Nach einer Catalog-Änderung neu bewerten {#step-5-re-assess-after-a-catalog-update}

Wenn eine neue Version des Catalogs veröffentlicht ist, benennt das Change-Tool, was sich geändert hat. Bewerten Sie nur diese Controls neu:

```bash
python3 tools/change.py --summary \
  --from examples/rules/example-catalog.yaml --to examples/change/v1.1/example-catalog.yaml \
  --rules-from examples/rules/example-rules.yaml --rules-to examples/change/v1.1/example-rules.yaml
```

Die Ausgabe nennt jedes geänderte Control mit seiner Kategorie, zum Beispiel `added`, `tightened`, `content-changed` oder `withdrawn` ([change-format.md](../reference/change-format.md)). In einem Git-Repository vergleicht `tools/change.py <base-ref> <head-ref> <catalog-path>` zwei Refs.

## In der CI prüfen {#check-in-ci}

Lassen Sie den Validator in der Pipeline des Systems auf das Ergebnis laufen. Ein fehlschlagender Exit-Code blockiert den Merge eines fehlerhaften Ergebnisses:

```bash
python3 tools/validate.py --strict compliance/assessment-result.yaml
```

Ob die Urteile richtig sind, kann die Pipeline nicht entscheiden. Das bleibt beim Assessor und, für den Inhalt des Catalogs, bei dessen Owner.
