---
title: "How-To: OSCAL4Rail in Ihrer Organisation einführen"
weight: 5
o4rlinkbase: docs/how-to/adopt-in-your-organisation.md
o4rtranslationof: docs/how-to/adopt-in-your-organisation.md
o4rsourcesha256: 54cc00f4e3b8d1d04a891eafb205c8fde83d5832c5e2a321da0abd0ea97ea7c4
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

Diese Anleitung zeigt, wie eine Organisation (ein Eisenbahnverkehrsunternehmen, ein
Infrastrukturbetreiber, ein Hersteller oder jede andere Organisation mit Governance-Requirements)
OSCAL4Rail für ihre eigenen Requirements einführt: wo die Catalogs liegen, wie das Framework
genutzt wird, ohne es zu kopieren, und welche Prüfungen bei jeder Änderung laufen.

OSCAL4Rail ist das Framework: Es definiert, was ein Catalog-Item ist, was eine Rule ist, wie
eine Änderung beschrieben wird, wie Requirements bewertet werden (Assessment) und wie die Level
der Regulatory Cascade als Profiles zueinander in Beziehung stehen. **Wie** Ihre Organisation ihre
Requirements schreibt, prüft und veröffentlicht, ist Ihr Prozess. Diese Anleitung ist eine
Empfehlung für diesen Prozess und kein Teil des Frameworks.

## 1. Entscheiden, was Sie veröffentlichen und wer es verantwortet {#1-decide-what-you-publish-and-who-owns-it}

Bevor eine Datei geschrieben wird, klären Sie je Governance-Dokument:

| Frage | Beispielantwort |
|----------|----------------|
| Welche Dokumente werden Catalogs? | interner IT-Standard, Unternehmensrichtlinie |
| Wer ist der Governance Owner? | die Einheit, die das Dokument heute herausgibt |
| Welche Upstream-Requirements setzt es um? | ein Branchenstandard, eine nationale Regulation, eine Informationssicherheits-Baseline |
| Welches Cascade Level ist es? | `company` (siehe [cascade as profiles](../reference/cascade-as-profiles.md)) |

Der Owner bleibt Autor und für den Inhalt verantwortlich. Tools und die Personen, die das
Repository pflegen, liefern nur Struktur und Prüfungen.

## 2. Ein eigenes Repository anlegen und das Framework pinnen {#2-create-your-own-repository-and-pin-the-framework}

Ihre Catalogs liegen in **Ihrem** Repository, nicht im OSCAL4Rail-Repository (Framework ≠
Content, [ADR-007](../adr/ADR-007-tooling-foundation.md)). Nutzen Sie die Framework-Tools und
-Schemas aus einer gepinnten Version, statt sie zu kopieren:

```bash
git init governance-catalogs && cd governance-catalogs
git submodule add https://github.com/OpenRailAssociation/oscal4rail.git vendor/oscal4rail
git -C vendor/oscal4rail checkout <commit>   # pin; there are no release tags yet
python3 -m venv .venv && . .venv/bin/activate
pip install -e vendor/oscal4rail             # validator dependencies (pyproject.toml)
```

Die NIST-Schemas sind im Framework gepinnt
([ADR-008](../adr/ADR-008-reproducible-schema-acquisition.md)); ein Update des Submodules ist
der einzige Weg, auf dem sie sich für Sie ändern. Prüfen Sie ein solches Update wie jede
andere Änderung.

Ein Layout, das die folgenden Prüfungen voraussetzen:

```
governance-catalogs/
├── catalogs/<regulation>/<lang>/<name>.yaml        # Layer 1: catalog (verbatim requirements)
├── catalogs/<regulation>/<lang>/<name>.rules.yaml  # Layer 2: rule-set for that catalog (optional)
├── profiles/<name>.profile.yaml                    # your level over upstream catalogs (optional)
├── ci/check.sh                                     # checks for every change
├── ci/custom_renderer.py                           # your document layout (optional)
└── vendor/oscal4rail/                              # the framework, pinned
```

Wie man einen Catalog schreibt, steht in [How-to: author a catalog](./author-a-catalog.md).

## 3. Eigene Felder unter dem eigenen Namespace ergänzen {#3-add-your-own-fields-under-your-own-namespace}

Wenn Ihre Organisation Felder braucht, die OSCAL4Rail nicht definiert (eine interne Business
Unit, eine Systemklasse, eine interne Owner-Referenz), ergänzen Sie sie als NIST-`props` mit
einem Namespace (`ns`), den Ihre Organisation kontrolliert. So bleibt jeder Catalog gültiges
NIST OSCAL, und Ihre Felder bleiben von denen des Frameworks getrennt:

```yaml
    props:
      - name: business-unit
        ns: "https://governance.example.org/ns/oscal"
        value: "it-operations"
```

Die Werte und das Vokabular dieser Felder sind Ihr Content und bleiben in Ihrem Repository
([catalog format §5](../reference/catalog-format.md#5-metadata-profile-layers-incl-the-organization-specific-block)).
Die Namespace-URI des Frameworks selbst ist noch nicht entschieden
([#80](https://github.com/OpenRailAssociation/oscal4rail/issues/80)); legen Sie Ihre Felder
nicht darunter ab.

## 4. Ihr Level der Cascade als Profile modellieren {#4-model-your-level-of-the-cascade-as-a-profile}

Wo Ihre Requirements Upstream-Requirements auswählen oder spezialisieren, drücken Sie Ihr Level
als OSCAL-Profile über dem Upstream-Catalog aus: Es importiert den Upstream-Catalog und wählt
die Controls aus, die für Sie gelten, ohne ihren Text zu kopieren. Das Framework-Beispiel ist
[`examples/profiles/company-over-bsi-grundschutz.profile.yaml`](../../examples/profiles/company-over-bsi-grundschutz.profile.yaml);
der Mechanismus ist in [cascade as profiles](../reference/cascade-as-profiles.md) beschrieben.

Eigener Requirement-Text (was Ihre Organisation hinzufügt) gehört in Ihren eigenen Catalog,
nicht in das Profile.

Welche Ihrer Requirements für ein einzelnes System gelten und wo Sie abweichen, ist eine zweite
Verwendung von Profiles: [How-to: select and tailor with profiles](./select-and-tailor-with-profiles.md).

## 5. Bei jeder Änderung dieselben Prüfungen ausführen {#5-run-the-same-checks-on-every-change}

Jede Änderung an einem Catalog ist ein Merge oder Pull Request. Ein CI-neutrales Skript für
diesen Request (rufen Sie es aus GitHub Actions, GitLab CI oder einem anderen Runner auf):

```bash
#!/usr/bin/env bash
# Checks for every merge request / pull request. Usage: ci/check.sh <base-ref>
set -euo pipefail
BASE="${1:?base ref, e.g. origin/main}"
O4R=vendor/oscal4rail/tools
PY="${PYTHON:-python3}"

# 1. Validate every artifact (NIST schema + OSCAL4Rail constraints). --draft: a version under
#    review may not carry the owner's approval yet; that is a note here. The published state on
#    the default branch is validated without --draft, where a missing approval fails (ADR-026).
git ls-files -z -- 'catalogs/*.yaml' 'profiles/*.yaml' | xargs -0 "$PY" "$O4R/validate.py" --strict --draft --report none

# 2. Change report for every catalog whose catalog or rule-set file changed
#    (only if the catalog already existed in BASE).
for f in $(git diff --name-only "$BASE"...HEAD -- catalogs | grep -E '\.yaml$' | sed 's/\.rules\.yaml$/.yaml/' | sort -u); do
  if git cat-file -e "$BASE:$f" 2>/dev/null; then
    echo "== change report: $f"
    r="${f%.yaml}.rules.yaml"
    rules=()
    if [ -f "$r" ] && git cat-file -e "$BASE:$r" 2>/dev/null; then
      rules=(--rules-from "$BASE:$r" --rules-to "HEAD:$r")
    fi
    "$PY" "$O4R/change.py" "$BASE" HEAD "$f" ${rules[@]+"${rules[@]}"} --summary
  else
    echo "== new catalog: $f"
  fi
done

# 3. Review document for the owner, with round-trip check.
mkdir -p review
for f in $(git ls-files -- 'catalogs/*.yaml' | grep -v '\.rules\.yaml$'); do
  "$PY" "$O4R/generate_doc.py" --verify --quiet -o "review/$(basename "${f%.yaml}").md" "$f"
done
```

Ausgabe für einen Request, der eine nur empfohlene Rule verbindlich gemacht hat (die Example IT
Guideline aus [How-to: make requirements machine-evaluable](./make-rules-machine-evaluable.md),
Rule `itg-1.3-test` von `recommended` auf `mandatory` geändert):

```
✅ catalogs/example-it-guideline/en/example-it-guideline.rules.yaml  (nist=skipped, o4r=pass)
✅ catalogs/example-it-guideline/en/example-it-guideline.yaml  (nist=pass, o4r=pass)
== change report: catalogs/example-it-guideline/en/example-it-guideline.yaml
1 change(s):
  itg-1.3: tightened (changed: rule.modality.rank)
```

- Schritt 1 lässt den Request bei jedem Validierungsfehler scheitern.
- Schritt 2 sagt den Reviewern, was sich auf Rule-Ebene geändert hat, für einen geänderten
  Catalog oder ein geändertes Rule-Set. Er vergleicht Statement, Titel, Applicability und
  Status jedes Controls, und mit einem Rule-Set auch die Rules. Andere Teile wie Guidance
  werden nicht verglichen ([failure modes](../failure-modes.md), L3-1); Reviewer lesen deshalb
  zusätzlich den Git-Diff. Ein Control, das verschwunden ist, stoppt das Skript: Controls
  werden über einen Status außer Kraft gesetzt, nie gelöscht (L3-6).
- Schritt 3 erzeugt das Dokument, das der Owner liest (`review/<name>.md`), geprüft darauf, dass
  es jedes Element des Catalogs enthält. Veröffentlichen Sie es als CI-Artefakt des Requests.

Das Dokumentlayout lässt sich an Ihr Corporate Template anpassen, ohne das Framework zu
ändern: Halten Sie Ihren Renderer in Ihrem Repository (einmal aus
`vendor/oscal4rail/tools/custom_renderer.example.py` nach `ci/custom_renderer.py` kopiert) und
legen Sie dieses Verzeichnis auf den Python-Pfad, zum Beispiel
`PYTHONPATH=ci ci/check.sh origin/main`
([How-to: generate documents](./generate-documents.md)). Ohne ihn gibt das Tool einen Hinweis
aus und nutzt sein neutrales Layout.

Schützen Sie den Main Branch: Änderungen nur über einen Request, mit der Freigabe des Owners
im Artefakt (siehe [How-to: author a catalog](./author-a-catalog.md), Schritt 7). Auf dem Main
Branch validieren Sie ohne `--draft`, damit eine veröffentlichte Version ohne Freigabe scheitert:

```bash
git ls-files -z -- 'catalogs/*.yaml' 'profiles/*.yaml' | xargs -0 "$PY" "$O4R/validate.py" --strict --report none
```

**Wer vor der Veröffentlichung einer Version prüft, entscheiden Sie.** Das Framework
funktioniert mit und ohne Pflicht-Review in Ihrer Forge: Es hält die Freigabe des Owners im
Artefakt fest, prüft ihre Form und hängt von keiner Funktion der Forge ab
([ADR-026](../adr/ADR-026-owner-approval-in-the-artifact.md) D3, D8). Wir empfehlen, dass der
Owner einer Vorgabe auch ihre Veröffentlichung prüft: Benennen Sie die Governance-Owner als
Code Owner ihrer Kataloge (zum Beispiel in `CODEOWNERS`) und verlangen Sie ihr Review vor
einem Merge. Wer die Vorgabe verantwortet, sieht dann jede Änderung vor der Veröffentlichung,
auch wenn ein Assistent sie vorbereitet hat (Human in the Lead). Ob und wie Ihre Organisation
das umsetzt, ist Teil ihres Governance-Prozesses.

## 6. Die Consumer anbinden {#6-connect-the-consumers}

Der gemergte Stand von `main` ist der veröffentlichte Stand. Alles andere liest daraus:

- **Dokumente** (Word, PDF, Intranet-Seiten) werden aus dem gemergten Catalog generiert und nie
  von Hand bearbeitet ([How-to: generate documents](./generate-documents.md)).
- **Agents und Tools** laden Catalogs und Rule-Sets direkt
  ([How-to: integrate agents](./integrate-agents.md)).
- **Maschinelle Auswertung:** Wie weit Ihre Requirements maschinell ausgewertet werden können,
  hängt davon ab, wie sie in Rules zerlegt sind; siehe
  [How-to: make requirements machine-evaluable](./make-rules-machine-evaluable.md).

## 7. Was außerhalb des Frameworks bleibt {#7-what-stays-outside-the-framework}

| Ihres | Das des Frameworks |
|-------|-----------------|
| Requirement-Text, Owner, Freigabe | Catalog-, Rule-, Change- und Assessment-Formate, Profiles |
| Ihre Feldnamen, Vokabulare und deren Werte | der Erweiterungspunkt (`ns`) |
| Ihr Repository, CI, Branch Protection | der Validator, das Change-Tool und der Document Generator |
| wie weit Sie Ihre Requirements formalisieren | die Mittel, sie zu formalisieren |

Wenn Ihr Prozess etwas braucht, das das Framework nicht bietet, eröffnen Sie ein Issue im
[OSCAL4Rail-Repository](https://github.com/OpenRailAssociation/oscal4rail/issues),
statt das Format zu umgehen.
