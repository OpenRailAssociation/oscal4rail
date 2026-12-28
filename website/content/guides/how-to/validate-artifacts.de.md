---
title: "How-To: OSCAL4Rail-Artefakte validieren"
weight: 10
o4rlinkbase: docs/how-to/validate-artifacts.md
o4rtranslationof: docs/how-to/validate-artifacts.md
o4rsourcesha256: 7dfd5650d3e2b625fb8b82f2e27fd52f0b313b5dfdf6e239b1a65b9a3fba1820
---
<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

Validieren Sie einen Catalog, ein Profile, ein Mapping oder ein Assessment mit einem einzigen
Befehl, der ein CI-taugliches Bestanden/Nicht bestanden liefert. Die Designentscheidungen hinter
dem Validator stehen in [ADR-013](../adr/ADR-013-validator-consolidation.md).

Die Befehle unten nutzen den BS-KI-Catalog dieses Repositorys als Beispieleingabe. Er ist ein
historischer Proof of Concept, kein Referenz-Catalog und kein Prüfling des Frameworks
([README](../../catalogs/bs-ki/README.md)); verstehen Sie ihn nicht als Vorbild eines
konformen Catalogs.

## Was der Validator prüft {#what-the-validator-checks}

Er führt **zwei Pässe** aus (siehe [`schemas/README.md`](../../schemas/README.md)):

1. **NIST-Basisschema** (immer): strukturelle Gültigkeit gegen das gepinnte NIST-OSCAL-Schema
   für das erkannte Modell (`schemas/nist/`, gepinnt über `manifest.json`,
   [ADR-008](../adr/ADR-008-reproducible-schema-acquisition.md)).
2. **OSCAL4Rail-Constraints** (mit `--strict`): die additiven Bahn-Konventionen
   (`schemas/oscal4rail/`), **automatisch nach Artefakt-Subtyp zugeordnet**:
   `catalog` → Catalog-Constraints, `profile` → Cascade-Constraints,
   `rule-set` → Rules-Constraints, Change Report → Change-Constraints.

Der Subtyp ist das erkannte Modell, verfeinert für `mapping-collection`, das zwei Arten von
Artefakt enthält:

- ein **Change Report** (ADR-019) wird am Marker-Prop auf Mapping-Ebene
  `o4r-artifact: change-report` erkannt und gegen die Change-Constraints geprüft;
- jedes andere Mapping ist ein gewöhnliches **Control Mapping** (z. B. Company-Subset →
  ISO 27001). Es hat kein O4R-Constraint-Schema, daher gilt nur der NIST-Pass.

Subtypen ohne O4R-Schema (z. B. `assessment-results`, `component-definition`,
`control-mapping`) überspringen den zweiten Pass. Das Überspringen wird im Report festgehalten.
Ein Skip lässt den Lauf nicht fehlschlagen.

**Foreign OSCAL (`--foreign`).** Die Cascade referenziert Upstream-Catalogs, die gültiges OSCAL
sind, aber keine OSCAL4Rail-Artefakte (sie folgen den Catalog-Konventionen nicht und sollen es
auch nicht). Deklarieren Sie sie mit `--foreign`: Der NIST-Pass läuft, der O4R-Pass wird
übersprungen, und der Report vermerkt, dass nur das NIST-Basisschema angewendet wurde.

```bash
python3 tools/validate.py --strict --foreign examples/upstream/bsi/_fetched/*-catalog.json
```

Der Validator vergleicht außerdem die `oscal-version` des Artefakts mit dem gepinnten Tag. Das
wird berichtet, nicht erzwungen (ADR-013). Ein Mismatch ist ein Finding im Report, kein Fehlschlag. Die Version wird je Catalog deklariert und
darf sich zwischen Catalogs unterscheiden, etwa wenn eine Kaskade einen Upstream-Catalog referenziert,
der für eine andere OSCAL-Version geschrieben wurde.

## Verwendung {#usage}

```bash
# NIST pass only
python3 tools/validate.py examples/rules/example-catalog.yaml

# both passes (NIST + OSCAL4Rail constraints)
python3 tools/validate.py --strict examples/rules/example-catalog.yaml

# validate several files; suppress the per-file stdout summary
python3 tools/validate.py --strict --quiet catalogs/**/*.yaml

# do not write report files (stdout summary only)
python3 tools/validate.py --strict --report none examples/rules/example-catalog.yaml

# a draft before the owner's approval: a missing approval is a note, not an error (ADR-026)
python3 tools/validate.py --strict --draft catalogs/<regulation>/<lang>/<name>.yaml

# publication check (ADR-022): no control id of the previous published version is missing
python3 tools/validate.py --strict --previous old/example-catalog.yaml examples/rules/example-catalog.yaml

# the same check for a rule set: no rule-id of the previous published version is missing or
# governs another control (ADR-018)
python3 tools/validate.py --strict --previous old/example-rules.yaml examples/rules/example-rules.yaml
```

**Exit-Code:** `0`, wenn jede Datei besteht; ungleich null, wenn ein NIST-Pass fehlschlägt oder
ein O4R-Pass fehlschlägt, während `--strict` gesetzt ist. Skips und `oscal-version`-Mismatches
ändern den Exit-Code nicht.

## Der Validation Report {#the-validation-report}

Standardmäßig schreibt der Validator einen vollständigen Lauf-Report neben die validierte
Datei, in zwei Formaten aus einem Lauf:

- `<name>.validation.md` — menschenlesbar
- `<name>.validation.yaml` — maschinen-/agentenlesbar

> Diese Report-Dateien werden generiert, nicht versioniert. Die Source of Truth ist der
> Catalog plus der Validator. Sie sind über `.gitignore` ausgeschlossen
> (`*.validation.md`, `*.validation.yaml`) und werden bei Bedarf und in der CI neu erzeugt.

### Report-Struktur (Beispiel) {#report-structure-example}

Markdown (`example-catalog.validation.md`):

```markdown
# Validation report — `example-catalog.yaml`

- **Generated:** 2026-12-28T09:58:25Z
- **Mode:** strict=True · foreign=False · require-o4r=False (deferred, #42)
- **Model:** `catalog`
- **Subtype:** `catalog`
- **Overall:** ✅ PASS

## NIST base schema (pass 1)
- Schema: `oscal-catalog.json`
- Status: ✅ pass

## OSCAL4Rail constraints (pass 2)
- Schema: `oscal4rail-catalog-constraints.schema.json`
- Status: ✅ pass

## oscal-version (reported, not enforced — ADR-013)
- Artifact: `1.2.3`
- Pinned: `1.2.3`
- Match: True
```

YAML (`example-catalog.validation.yaml`, derselbe Lauf):

```yaml
generated: '2026-12-28T09:58:25Z'
validator: tools/validate.py
mode:
  strict: true
  foreign: false
  require_o4r: false
result:
  file: example-catalog.yaml
  previous: null
  draft: false
  model: catalog
  subtype: catalog
  nist_pass:
    status: pass
    schema: oscal-catalog.json
    errors: []
    skipped_constraints: {}
  o4r_pass:
    status: pass
    schema: oscal4rail-catalog-constraints.schema.json
    errors: []
    reason: null
    skipped_constraints: {}
    notes: []
  oscal_version:
    artifact: 1.2.3
    pinned: 1.2.3
    match: true
    note: null
  nist_names:
    status: not-run
    errors: []
    scope: null
    reason: null
  ok: true
```

### Status-Werte {#status-values}

| Feld | Werte | Bedeutung |
|-------|--------|---------|
| `nist_pass.status` | `pass` / `fail` / `error` | strukturelle Gültigkeit gegen das NIST-Schema |
| `o4r_pass.status` | `pass` / `fail` / `skipped` / `not-run` | `skipped` = kein O4R-Schema für dieses Modell; `not-run` = `--strict` nicht gesetzt |
| `oscal_version.match` | `true` / `false` / `null` | `null` = Artefakt deklariert keine `oscal-version`; `false` wird berichtet, nicht erzwungen |
| `ok` | `true` / `false` | Gesamtergebnis (bestimmt den Exit-Code) |

## Optional: die NIST-Regeln mit oscal-cli prüfen {#optional-check-the-nist-constraints-with-oscal-cli}

Die NIST-JSON-Schemas enthalten nicht alle NIST-Regeln (erlaubte Werte, Kardinalität, Verweise).
Das NIST-Werkzeug `oscal-cli` prüft sie. Wenn Sie es installieren (es braucht Java), prüfen Sie
Ihre Artefakte mit der Prüfung des Frameworks, die auch die Fehler des NIST-Metaschemas selbst kennt
([ADR-027](../adr/ADR-027-nist-metaschema-check-and-known-upstream-findings.md)):

```bash
export OSCAL_CLI=/path/to/oscal-cli/bin/oscal-cli
python3 tools/oscal_cli_check.py validate catalogs/*.yaml profiles/*.yaml
python3 tools/oscal_cli_check.py roundtrip catalogs/*.yaml
```

Artefakte, die keine NIST-Modelle sind (Rule-Set, Change-Report, ...), werden als `not checked`
aufgeführt; `tools/validate.py` deckt sie ab. Die CI des Framework-Repositorys führt diese Prüfung
auf seinen Beispielen aus; übernehmen Sie diesen Job (`.github/workflows/ci.yml`, Job `oscal-cli`),
wenn Sie ihn in Ihrer CI wollen.

## Ein Artefakt auf 0.9 anheben {#upgrading-an-artifact-to-09}

Ein Artefakt, das für eine frühere Version geschrieben wurde, scheitert mit `--strict` aus den
folgenden Gründen. Jede Änderung ist ein Breaking Change des Formats; der Validator nennt die Stelle.

| Änderung | Was zu tun ist | Referenz |
|---|---|---|
| Ein Prop oder Part, dessen Namen NIST für seinen Kontext nicht definiert, hat keinen `ns` | `ns: https://oscal4rail.openrailassociation.org/ns` ergänzen; mit `--strict --nist-names` prüfen, das nur die geschlossenen Namenslisten abdeckt; die vollständige Prüfung ist `oscal-cli` ([ADR-027](../adr/ADR-027-nist-metaschema-check-and-known-upstream-findings.md)). Kein Werkzeug ergänzt den `ns` für Sie, weil es nicht jeden Namen finden könnte, der ihn braucht ([ADR-023](../adr/ADR-023-nist-metaschema-name-constraints.md), Konsequenzen) | [catalog-format.md](../reference/catalog-format.md) §5, [ADR-023](../adr/ADR-023-nist-metaschema-name-constraints.md) |
| Der Katalog hat kein `cascade-level` | Die Ebene der Kaskade angeben, zu der der Katalog gehört; der Wert ist Sache des Owners | [ADR-025](../adr/ADR-025-one-lifecycle-pattern-and-core-props.md) D6 |
| Ein Rule-Set verwendet `active` | Stattdessen den optionalen Regel-`status` verwenden | [ADR-025](../adr/ADR-025-one-lifecycle-pattern-and-core-props.md) |
| Ein Change-Report hat kein `lifecycle`, oder seine Props haben keinen `ns` | Mit `tools/change.py` neu erzeugen | [change-format.md](../reference/change-format.md) |
| Eine Version hat keine Freigabe | Die Freigabe als NIST-`approval`-Action erfassen, oder den Entwurf mit `--strict --draft` prüfen | [ADR-026](../adr/ADR-026-owner-approval-in-the-artifact.md) |
| Ein Decision Record von Profile B nennt eine ältere `catalog-version` | Die aktuelle Katalogversion eintragen | [profile-projection.md](../reference/profile-projection.md) |

## Verwandtes {#related}

- [ADR-013](../adr/ADR-013-validator-consolidation.md) — Validator-Konsolidierung
- [ADR-008](../adr/ADR-008-reproducible-schema-acquisition.md) — gepinnte OSCAL-Version
- [`schemas/README.md`](../../schemas/README.md) — Zwei-Pässe-Mechanismus, Constraint-Layer
- Issue #42 — `--require-o4r` Strict-Coverage-Modus (künftiges Release)
