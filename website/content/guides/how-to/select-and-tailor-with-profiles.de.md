---
title: "How-To: Requirements für ein System mit Profiles auswählen und anpassen"
linkTitle: "Select and tailor with profiles"
weight: 9
o4rlinkbase: docs/how-to/select-and-tailor-with-profiles.md
o4rtranslationof: docs/how-to/select-and-tailor-with-profiles.md
o4rsourcesha256: 7c41364903e629f8a623ea167fac288d6ee9e0f26f83ed43cb9f8402585f8634
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

Diese Anleitung zeigt, wie eine Organisation festhält, welche Requirements für eines ihrer
Systeme gelten, und wie sie dokumentiert, wo sie abweicht. Das Ergebnis ist ein
[OSCAL-Profile](https://pages.nist.gov/OSCAL/learn/concepts/layer/control/profile/): eine
Baseline ausgewählter Controls aus einem Catalog. Seine Auflösung (Resolution) ergibt den
Catalog, der für das System gilt; ein Assessment beginnt dort.

Der Mechanismus ist in
[profile projection and tailoring](../reference/profile-projection.md) spezifiziert. Die
zugehörige Entscheidung, [ADR-021](../adr/ADR-021-profile-projection-and-tailoring.md), ist noch
*Proposed*, die Spezifikation also vorläufig. Profiles werden auch für die Level der Regulatory
Cascade verwendet; diese Verwendung ist in [cascade as profiles](../reference/cascade-as-profiles.md)
und in [How-to: adopt OSCAL4Rail](./adopt-in-your-organisation.md), Schritt 4, beschrieben.

## Das Prinzip {#the-principle}

- **Die Rules entscheiden, was gilt.** Die Applicability-Logik liegt einmal im Rule-Set
  ([rules layer](../reference/rules-layer.md)). Ein Profile wird daraus abgeleitet, nicht ein
  zweites Mal geschrieben.
- **Profile A wird generiert, nie bearbeitet.** Es ergibt sich aus dem Rule-Set und einer
  vollständigen Beschreibung des Systems (dem Context).
- **Profile B gehört der Organisation.** Es importiert Profile A und kann Controls ausschließen.
  Jeder Ausschluss braucht einen Decision Record: wer entschieden hat, auf welcher Grundlage,
  wann und wer freigegeben hat. Ein Control einzuschließen, das Profile A nicht ausgewählt hat,
  ist eine strengere Wahl und braucht keinen Record.
- **Profiles wählen aus und klassifizieren; sie ändern nie den Requirement-Text.** NIST erlaubt
  einem Profile, Control-Text zu ändern; OSCAL4Rail nutzt das nicht
  ([profile projection §3.4](../reference/profile-projection.md#34-the-verbatim-boundary)).

## Das Beispiel {#the-example}

Alle Befehle nutzen das illustrative Beispiel in
[`examples/profiles/projection/`](../../examples/profiles/projection/README.md) über dem
Catalog `examples/rules/example-catalog.yaml`. Seine Kontexte, Risk Classes, Rollen und
Entscheidungen sind Platzhalter. Führen Sie die Befehle nach `pip install -e .` im
Repository-Root aus.

| Datei | Rolle |
|------|------|
| `rules.yaml` | das Rule-Set: wann jedes Control gilt |
| `profile-basis.yaml` | die Risk Classes, Rollen und Parteien der Organisation |
| `context-elevated.yaml` | die Beschreibung eines Systems |
| `profile-a-elevated.yaml` | Profile A, für dieses System generiert |
| `profile-b.yaml` | Profile B, das Tailoring der Organisation mit zwei Decision Records |

## Schritt 1: Die Profile Basis definieren (einmal je Organisation) {#step-1-define-the-profile-basis-once-per-organisation}

Die Profile Basis deklariert die Risk Classes sowie die Rollen und Parteien, die entscheiden
dürfen. Sie ist Content der Organisation; das Framework definiert nichts davon. Auszug aus
`profile-basis.yaml`:

```yaml
  risk-classes:
    defined-by-role: risk-owner
    classes:
    - id: standard
      label: Standard (illustrative wording)
      binds-to:
        scale: protection
        value: normal
    - id: elevated
      label: Erhöht (illustrative wording)
      binds-to:
        scale: protection
        value: high
```

Eine Risk Class bindet an einen Wert einer ordinalen Skala, die das Rule-Set deklariert
(`ordinal-scales` in `rules.yaml`).

## Schritt 2: Das System beschreiben {#step-2-describe-the-system}

Der Context nennt jede Dimension, die die Rules lesen, und die Risk Class des Systems.
`context-elevated.yaml`:

```yaml
context:
  evaluation-date: '2026-12-02'
  dimensions:
    location: stop
    transport: rail
  risk-class: elevated
  profile-basis: profile-basis.yaml
```

Der Context muss vollständig sein: Eine Dimension, die eine Rule liest und die der Context nicht
nennt, ist ein Fehler, nie eine Vermutung.

## Schritt 3: Sehen, welche Rules gelten {#step-3-see-which-rules-apply}

```bash
python3 tools/evaluate.py applies --rules examples/profiles/projection/rules.yaml \
  --context examples/profiles/projection/context-elevated.yaml
```

Ausgabe (Auszug):

```yaml
  context:
    location: stop
    protection: high
    transport: rail
  rules:
  - rule-id: ex-1.1
    control-id: ex-1.1
    lifecycle: current
    applies: true
    decided-by: applies-when
    expression: context('location') = 'stop' and context('transport') = 'rail'
```

Die Risk Class `elevated` ist zu `protection: high` geworden. Alle drei Rules gelten. Mit
`context-standard.yaml` (protection `normal`) gilt nur `ex-1.1`.

## Schritt 4: Profile A generieren {#step-4-generate-profile-a}

```bash
python3 tools/evaluate.py profile --rules examples/profiles/projection/rules.yaml \
  --context examples/profiles/projection/context-elevated.yaml \
  -o examples/profiles/projection/profile-a-elevated.yaml
```

Schreiben Sie Profile A neben das Rule-Set: Seine Links sind relativ zu dem Ort, an den es
geschrieben wird. Profile A wählt die anwendbaren Controls aus und fügt ihre Klassifikation
(Rule, Modality) als Props hinzu. Es wird nie von Hand bearbeitet; ändern sich Rule-Set oder
Context, generieren Sie es neu. Im Beispielverzeichnis generiert, ist die Datei byte-identisch mit
der im Repository.

## Schritt 5: In Profile B anpassen, mit einem Decision Record je Ausschluss {#step-5-tailor-in-profile-b-with-a-decision-record-per-exclusion}

Profile B importiert Profile A und listet auf, was die Organisation nicht anwendet. Auszug aus
`profile-b.yaml`:

```yaml
  imports:
  - href: profile-a-elevated.yaml
    include-all: {}
    exclude-controls:
    - with-ids:
      - ex-1.2
      - ex-1.3
```

Jedes ausgeschlossene Control hat einen Decision Record in `back-matter`, eine Resource mit dem
Prop `o4r-artifact: tailoring-decision`. Er nennt das Control und die Catalog-Version, die
Grundlage, die verantwortliche Rolle und Partei, das Entscheidungsdatum, die Profile-Version und
wer wann freigegeben hat; die Begründung ist die Resource-`description`, wie vom Entscheider
geschrieben. Die vollständige Feldliste steht in
[profile projection §5](../reference/profile-projection.md#5-profile-b-and-the-decision-record).

Es gibt zwei Grundlagen:

- **risk**: nur zulässig, wenn die Rule des Controls `tailorable: true` deklariert, und nur mit
  einer Risk Class der Profile Basis (im Beispiel: `ex-1.2`);
- **authority**: eine Rolle der Profile Basis entscheidet, mit einer zitierten Grundlage, einem
  Scope und einer Gültigkeitsdauer (im Beispiel: `ex-1.3`, Rolle `board`).

## Schritt 6: Validieren {#step-6-validate}

```bash
python3 tools/validate.py --strict --report none examples/profiles/projection/*.yaml
```

```
✅ examples/profiles/projection/context-elevated.yaml  (nist=skipped, o4r=pass)
✅ examples/profiles/projection/context-standard.yaml  (nist=skipped, o4r=pass)
✅ examples/profiles/projection/profile-a-elevated.yaml  (nist=pass, o4r=pass)
✅ examples/profiles/projection/profile-a-standard.yaml  (nist=pass, o4r=pass)
✅ examples/profiles/projection/profile-b.yaml  (nist=pass, o4r=pass)
✅ examples/profiles/projection/profile-basis.yaml  (nist=pass, o4r=pass)
✅ examples/profiles/projection/rules.yaml  (nist=skipped, o4r=pass)
```

Der Validator prüft unter anderem dateiübergreifend: Profile A passt zu den Rules und zum
Context; jeder Ausschluss in Profile B hat einen Record und jeder Record einen Ausschluss;
Rollen, Parteien und Risk Classes existieren in der Profile Basis; eine Risk-Grundlage wird nur
für eine tailorable Rule verwendet. Fehlt der Record für `ex-1.3`, schlägt Profile B fehl, und
der Report sagt:

```
control ex-1.3: excluded without a decision record (ADR-021 D4)
```

## Schritt 7: Das Profile auflösen (optional) {#step-7-resolve-the-profile-optional}

Die standardmäßige NIST Profile Resolution macht aus Profile B den Catalog, der für das System
gilt. Mit [compliance-trestle](https://github.com/oscal-compass/compliance-trestle)
(`pip install -e ".[trestle]"`), ausgeführt im Beispielverzeichnis, weil trestle relative Links
gegen das Arbeitsverzeichnis auflöst. Trestle braucht ein Workspace-Verzeichnis für seinen Cache;
nutzen Sie ein temporäres:

```bash
cd examples/profiles/projection
TRESTLE_ROOT=$(mktemp -d) && mkdir -p "$TRESTLE_ROOT/.trestle/cache"
python3 -c "import sys; from pathlib import Path; from trestle.core.profile_resolver import ProfileResolver as R; \
c = R.get_resolved_profile_catalog(Path(sys.argv[1]), Path('profile-b.yaml').resolve()); \
print([x.id for g in c.groups for x in g.controls])" "$TRESTLE_ROOT"
```

```
['ex-1.1']
```

`ex-1.2` und `ex-1.3` sind mit ihren Records ausgeschlossen; das Statement von `ex-1.1` ist der
Catalog-Text, unverändert.

## Schritt 8: Review und Freigabe {#step-8-review-and-sign-off}

Profile B und seine Records ändern sich über einen Merge oder Pull Request wie ein Catalog. Der
Record nennt, wer wann freigegeben hat, in Profile B selbst; das hängt an keiner Funktion des
Versionskontrollsystems ([ADR-026](../adr/ADR-026-owner-approval-in-the-artifact.md)). Weil jede Entscheidung eine Resource mit stabiler UUID ist, zeigt der Diff von
Profile B genau, welche Entscheidungen hinzugefügt, geändert oder entfernt wurden, und Reviewer
prüfen nur dieses Delta.

## Wie es weitergeht {#what-comes-next}

Der [Assessment layer](../reference/assessment-format.md) geht vom aufgelösten Profile B eines
Systems aus, wertet die Rules aus und prüft, dass jeder Decision Record zulässig ist. Der
[Assessment Walkthrough](../examples/assessment-walkthrough.md) zeigt ein Assessment von Anfang
bis Ende.
