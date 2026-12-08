---
title: "How-To: IT-Systeme gegen OSCAL4Rail-Catalogs verifizieren"
weight: 40
o4rlinkbase: docs/how-to/verify-it-systems.md
o4rtranslationof: docs/how-to/verify-it-systems.md
o4rsourcesha256: aea6da259fc27adecbd06947914ed1ec2561fdffbaa0ce2886eb560a86be29ce
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

> **Status: veraltet.** Geprüft gegen `main` am 2026-12-02 (#86). Die Schritte 2 und 5 und
> das CI-Gate rufen Tools auf, die im Repository nicht existieren (`tools/filter.py`,
> `tools/diff.py`, `tools/filter-diff.py`, `tools/verify.py`). Die Evidence-Datei in
> Schritt 4 ist ein formloses Beispiel, nicht das OSCAL-Assessment-Results-Format von
> Layer 4. Die unten genannten "Verification Levels" L1 bis L4 sind nicht die
> Framework-Layer L1 bis L4. Heute funktioniert: der Vergleich zweier Catalog-Versionen mit
> `tools/change.py` (siehe
> [How-to: migrate existing governance](./migrate-existing-governance.md), Schritt 7) und
> das Filtern von Controls nach Applicability in Python (siehe
> [How-to: integrate agents](./integrate-agents.md)). Diese Anleitung wird auf Basis des
> Assessment Layers neu geschrieben.

Diese Anleitung beschreibt, wie Sie eine strukturierte Compliance-Prüfung Ihrer IT-Systeme gegen einen OSCAL4Rail-Regulation-Catalog durchführen.

## Was "Verification" in OSCAL4Rail bedeutet {#what-verification-means-in-oscal4rail}

Verification beantwortet die Frage: **Setzt unser System alle anwendbaren Regulations korrekt um?**

Das ist kein formales Audit, sondern ein strukturiertes, wiederholbares Self-Assessment mit maschinenlesbaren Rules.

## Verification Levels {#verification-levels}

| Level | Methode | Automatisierung |
|-------|--------|-----------|
| L1 – Scope | Welche Rules gelten für mein System? | Automatisch (Filter nach channel/transport-mode) |
| L2 – Coverage | Deckt mein System alle anwendbaren Rules ab? | Teilautomatisch (LLM + menschliche Prüfung) |
| L3 – Correctness | Entspricht meine Implementierung dem Rule Text? | Menschliche Prüfung mit KI-Unterstützung |
| L4 – Change | Was hat sich im letzten Regulation-Update geändert? | Automatisch (Diff-Tool) |

## Schritt 1: Den Scope Ihres Systems festlegen {#step-1-define-your-system-scope}

Beantworten Sie diese Fragen:

```yaml
# system-scope.yaml
system:
  name: "Zurich HB Departure Boards"
  operator: "SBB"
  channels:
    - haltestelle
    - daten.einlieferung
  transport_modes:
    - bahn
    - bus-tram-metro
  regulation_catalogs:
    - bs-ki-de.yaml
```

## Schritt 2: Anwendbare Controls filtern {#step-2-filter-applicable-controls}

```bash
python3 tools/filter.py \
  --catalog catalogs/bs-ki/de/bs-ki-de.yaml \
  --channel haltestelle \
  --transport bahn \
  --obligation verbindlich
```

Ausgabe: Liste der Controls, die für Ihren Scope **verbindlich** sind.

## Schritt 3: Self-Assessment-Checkliste {#step-3-self-assessment-checklist}

Für jedes anwendbare Control erzeugt das System eine Checkliste:

```markdown
## Compliance Checklist – BS-KI haltestelle × bahn

### bs-ki-2.1 – Aktuelle Uhrzeit
**Rule (excerpt, verbatim):** «Bei Haltestellen mit weniger als 800 Ein- und Aussteigern pro Tag kann auf die Angabe der
Uhrzeit verzichtet werden. Die aktuelle Uhrzeit ist für die Kundschaft ein zentrales Element zur Orientierung. …»

- [ ] System displays current time at this station
- [ ] Exception applied if <800 daily passengers (document the threshold)

### bs-ki-2.2 – Name der Haltestelle
**Rule (excerpt, verbatim):** «Die Beschriftung der Haltestelle mit ihrem Namen (gemäss Abschnitt 6.4) ist das
Grundelement der räumlichen Orientierung (siehe auch Abschnitt 2.4). …»

- [ ] Station name is displayed at station entrance
- [ ] Station name is visible from the vehicle
```

## Schritt 4: Den Compliance-Status verfolgen {#step-4-track-compliance-status}

Verwenden Sie eine einfache YAML-Evidence-Datei:

```yaml
# compliance/zurich-hb-2026.yaml
assessment:
  system: "Zurich HB Departure Boards"
  date: "2026-06-24"
  catalog: "bs-ki-de v1.0"
  assessor: "assessor@example.org"

controls:
  bs-ki-2.1:
    status: compliant
    evidence: "NTP-synchronized clock displayed on all main boards"
    assessed: "2026-06-24"
  bs-ki-2.2:
    status: compliant
    evidence: "Station name on all 12 platforms"
    assessed: "2026-06-24"
  bs-ki-2.3:
    status: non-compliant
    gap: "Platform numbering not consistent with regulation 3.10"
    remediation: "Update platform signs Q3 2026"
    assessed: "2026-06-24"
```

## Schritt 5: Nach einem Regulation-Update neu bewerten {#step-5-re-assess-after-regulation-update}

Wenn eine neue Catalog-Version veröffentlicht wird:

```bash
# 1. Get the diff
python3 tools/diff.py \
  catalogs/history/bs-ki-de_v1.0.yaml \
  catalogs/bs-ki/de/bs-ki-de.yaml \
  --output diff-v1.0-v2.0.yaml

# 2. Filter: which changed controls affect my system?
python3 tools/filter-diff.py \
  --diff diff-v1.0-v2.0.yaml \
  --scope system-scope.yaml

# Output:
# CHANGED: bs-ki-2.1 (threshold changed: 800 → 500 passengers)
# NEW: bs-ki-2.10 (new rule added in v2.0)
```

Bewerten Sie nur die Controls neu, die sich tatsächlich geändert haben, nicht den gesamten Catalog.

## Integration in CI/CD {#integration-with-cicd}

Fügen Sie Ihrer Deployment-Pipeline ein OSCAL4Rail-Compliance-Gate hinzu:

```yaml
# .github/workflows/compliance-check.yml
- name: Check OSCAL4Rail compliance
  run: |
    python3 tools/verify.py \
      --catalog catalogs/bs-ki/de/bs-ki-de.yaml \
      --evidence compliance/zurich-hb-2026.yaml \
      --fail-on non-compliant
```

Das blockiert das Deployment, wenn eine verbindliche Rule ohne dokumentiertes Remediation-Datum als `non-compliant` markiert ist.
