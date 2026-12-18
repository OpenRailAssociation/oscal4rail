# ADR-007: compliance-trestle as Tooling Foundation for OSCAL4Rail

| Field | Entry |
|---|---|
| **ADR number** | 007 |
| **Status** | Accepted |
| **Summary of the decision** | The framework defines structure, schemas, tools and methods and never authors, interprets or approves regulatory content (Framework ≠ Content). Its tools are a lightweight Python core (`tools/validate.py`, `tools/change.py`, `tools/generate_doc.py`, `tools/evaluate.py`) with few dependencies. `compliance-trestle` is the reference ecosystem for cross-checks and for consumers, not a runtime dependency; `oscal-deep-diff` is superseded for Layer 3 by ADR-019. The original choice of trestle plus a railway plugin (2026-08-03) is kept below as history. |
| **Relations** | refined-by [ADR-015](./ADR-015-oscal-agent-tooling-landscape.md); refined-by [ADR-019](./ADR-019-change-layer-vcs-native.md); refined-by [ADR-020](./ADR-020-assessment-layer-nist-profile.md) |
| **Affected** | Every framework tool; `pyproject.toml` (dependencies); the boundary between framework and content cited by later ADRs |
| **Deciders** | Jens Grote |
| **Date** | 2026-08-03 (proposed); addendum 2026-09-29; 2026-12-02 (accepted as amended) |
| **Last review and reviewer** | n/a (restructured 2026-12-18, #131; the earlier form is in the Git history; the criteria and the Pugh matrix are a reconstruction for the decider to review) |
| **Issue** | [#82](https://github.com/OpenRailAssociation/oscal4rail/issues/82), [#131](https://github.com/OpenRailAssociation/oscal4rail/issues/131) |

## Decision and rationale

D1 to D4 state the decision as amended on 2026-12-02 (the amendment is kept unchanged below).

**D1. Framework ≠ Content.** The framework defines structure, schemas, tools and methods. It never
authors, interprets or approves regulatory content; rule text, vocabularies, values and decisions are
the owner's. Reason: only the owner can verify that the code says what they meant; later ADRs cite
this boundary as "Framework ≠ Content (ADR-007)".

**D2. The engine line is a lightweight Python core.** `tools/validate.py` (two-pass validation,
[ADR-013](./ADR-013-validator-consolidation.md)), `tools/change.py` (Layer 3,
[ADR-019](./ADR-019-change-layer-vcs-native.md)), `tools/generate_doc.py` (regenerator), and since
then `tools/evaluate.py` ([ADR-021](./ADR-021-profile-projection-and-tailoring.md)). Dependencies:
`jsonschema`, `PyYAML`, `regex`. Reason: an inspectable, dependency-lean core in one runtime
(addendum of 2026-09-29).

**D3. `compliance-trestle` is the reference ecosystem, not a runtime dependency.** It is used for
cross-checks (validation, profile resolution) and is the integration point for consumers
([ADR-015](./ADR-015-oscal-agent-tooling-landscape.md): `compliance-trestle-mcp` for agents). The
`trestle-oscal4rail` plugin of the original decision is not built; it stays an option.

**D4. `oscal-deep-diff` is superseded for Layer 3** by the VCS-native interpretation of ADR-019, in the
Python core; no second runtime. It remains a reference.

**Not decided here:** the pinned OSCAL version ([ADR-008](./ADR-008-reproducible-schema-acquisition.md));
how a consumer integrates agents (ADR-015).

### Original decision (2026-08-03)

**Alternative B: compliance-trestle + oscal-deep-diff as tooling foundation.**

Railway-specific logic will be implemented as a trestle plugin (`trestle-oscal4rail`), adding the following commands:

| Command | Function |
|----------|----------|
| `trestle oscal4rail cascade` | Analyze cascade levels (profile chain) |
| `trestle oscal4rail diff` | Semantic diff with Railway classification (tightened/relaxed/added/removed) |
| `trestle oscal4rail assess` | Generate assessment template with Railway evaluation scale |
| `trestle oscal4rail validate` | Check Railway constraints in addition to NIST schema |

Structural diffing is delegated to oscal-deep-diff (as subprocess or ported subset).

## Context and problem

OSCAL4Rail requires tooling for:
1. Validation of OSCAL artifacts (Catalogs, Profiles, Assessments)
2. Profile Resolution (Cascade level → resolved Catalog)
3. Change Detection (Layer 3: structured diff between Catalog versions)
4. AI-Agent integration (MCP server for automated compliance checking)

For each of these functions, existing open-source tools are available. The question is: **Build a custom CLI from scratch or build on existing tooling ecosystems?**

### Evaluation results (2026-08-03)

#### compliance-trestle v4.2.0

Evaluated on 2026-08-03 with BS-KI v1.0 Catalog:

```
$ trestle import -f bs-ki-de.yaml -o bs-ki-de
✅ Import successful

$ trestle validate -a
✅ VALID (3 unreferenced UUIDs in back-matter — warning, not error)

$ trestle author profile-resolve -n sbb-subset -o resolved-sbb
✅ Resolved Catalog contains only the 5 selected controls
✅ Props and statements fully preserved
✅ Link rel="resolution-source" to source catalog
```

Workspace structure mirrors all OSCAL models:
```
catalogs/ profiles/ assessment-plans/ assessment-results/
component-definitions/ mapping-collections/ system-security-plans/
plan-of-action-and-milestones/
```

#### oscal-deep-diff v1.0.0

Evaluated on 2026-08-03 with BS-KI v1.0 → simulated v2.0:

```
Changes inserted:
- Threshold 800 → 500 (text change in bs-ki-2.1)
- Applicability recommended → binding (obligation tightened)
- New control bs-ki-2.99 (added)

Result:
✅ All 3 changes detected
✅ JSON pointer to changed fields
✅ New control identified as "rightOnly"
✅ Performance: 7ms for 42 controls
```

Output format:
```json
{
  "changes": [
    {"change": "property_changed", "leftPointer": "/catalog/groups/0/controls/0/parts/0/prose", ...},
    {"change": "property_changed", "leftPointer": "/catalog/groups/0/controls/0/props/2/value", ...},
    {"change": "array_changed", "rightOnly": [{"rightElement": {"id": "bs-ki-2.99", ...}}]}
  ],
  "score": 230
}
```

## Purpose

We make this decision in order to

- keep the framework tools minimal, portable and inspectable,
- not rebuild what existing OSCAL tools already do well, and use them as a cross-check,
- draw one line between what the framework does and what the owner does.

## Constraints and decision criteria

### Constraints

- The authoritative check is the pinned NIST schema ([ADR-008](./ADR-008-reproducible-schema-acquisition.md)).
- The prerequisites of the framework tools are Python and Git ([ADR-019](./ADR-019-change-layer-vcs-native.md)).

### Decision criteria

| ID | Criterion | Weight | Definition |
|---|---|---|---|
| K1 | Minimal, portable, inspectable | 3 | one runtime, few dependencies, readable code |
| K2 | Agrees with the pinned schema | 3 | checks against the OSCAL version the framework pins |
| K3 | Development effort | 2 | work to build and maintain |
| K4 | Independent of an external project | 2 | the framework does not stop when a dependency changes its course |
| K5 | Railway semantics under own control | 2 | the classification (tightened, relaxed, ...) and the O4R constraints are the framework's |
| K6 | Profile resolution and agent integration available | 1 | these functions exist somewhere in the ecosystem |

## Alternatives

| Alternative | Advantages | Disadvantages | Assessment |
|---|---|---|---|
| A. Custom CLI for everything, incl. profile resolution and MCP server (datum) | full control | high effort; profile resolution alone is complex | the reference of the Pugh matrix |
| B. compliance-trestle + oscal-deep-diff + railway plugin (decision of 2026-08-03) | profile resolution and MCP exist; community | two runtimes; >30 dependencies; trestle on OSCAL 1.2.1 | superseded by the amendment |
| C. oscal-cli (NIST, Java) | official reference | Java runtime; no plugin architecture; no MCP server | not the engine; a cross-check ([ADR-027](./ADR-027-nist-metaschema-check-and-known-upstream-findings.md)) |
| **D. Lightweight Python core, trestle as reference ecosystem** | one runtime, three dependencies; trestle for what the core does not do | the core is code the project maintains | **chosen** (amendment of 2026-12-02) |

The detailed assessment of A to C follows below.

### Pugh matrix

Datum: **A**, a custom CLI for everything. `+` better, `S` same, `-` worse than the datum; the
weighted sum is the sum of the weights of the `+` minus the sum of the weights of the `-`.

| Criterion | Weight | A (datum) | B | C | D |
|---|---|---|---|---|---|
| K1 Minimal, portable, inspectable | 3 | S | - | - | + |
| K2 Agrees with the pinned schema | 3 | S | - | + | S |
| K3 Development effort | 2 | S | + | + | + |
| K4 Independent of an external project | 2 | S | - | S | S |
| K5 Railway semantics under own control | 2 | S | S | - | S |
| K6 Profile resolution and agent integration available | 1 | S | + | S | + |
| **Weighted sum** | | **0** | **-5** | **0** | **+6** |

Reading and limits:

- **Reconstruction.** The alternatives A to C and their assessment are from the original record; D is
  the amended decision. The criteria and the scores were assembled on 2026-12-18 to make the reasoning
  visible; they were not the basis of the decision. The decider reviews them.
- **Sensitivity.** With K1 weighted 1, D stays first with +4; B reaches -3. For B, K2 is `-` because
  trestle 5.2.1 is based on OSCAL 1.2.1 while the framework pins 1.2.3 (compatibility note below).

### Alternative A: Custom CLI (`oscal4rail` Python tool)

- Custom validator (`validate.py` — exists already as prototype)
- Custom profile resolution
- Custom diff tooling (`diff.py`)
- Custom MCP server

**Advantages:**
- Full control over implementation and UX
- No external dependency
- Lightweight, tailored to railway requirements

**Disadvantages:**
- High development effort (profile resolution alone is complex)
- OSCAL schema updates must be tracked manually
- No community contributing
- MCP server must be built from scratch

### Alternative B: compliance-trestle + oscal-deep-diff

- **compliance-trestle** (IBM/OSCAL-Compass, Apache 2.0, Python) for: Import, Validate, Profile Resolution, Workspace management, Plugin architecture
- **oscal-deep-diff** (NIST, Public Domain, TypeScript/Node) for: Structured diff between OSCAL documents
- **compliance-trestle-mcp** (OSCAL-Compass) for: AI-Agent integration via MCP
- Railway-specific logic as **trestle plugin** (`trestle-oscal4rail`)

**Advantages:**
- Profile resolution works out-of-the-box (evaluated with BS-KI)
- Validation against OSCAL 1.2.1 schema built-in
- Plugin architecture allows Railway extensions without fork
- MCP server already exists
- Active community (IBM, GSA, FedRAMP use it)
- oscal-deep-diff reliably detects Control-level changes (evaluated)

**Disadvantages:**
- Dependency on external project (governance risk)
- trestle is Python, oscal-deep-diff is TypeScript (two runtimes)
- trestle has many dependencies (>30 packages)
- Railway-specific semantics (tightened/relaxed) must still be built yourself

### Alternative C: oscal-cli (NIST, Java)

- Official NIST reference implementation
- Validation, profile resolution, conversion

**Advantages:**
- Official reference
- Most correct implementation

**Disadvantages:**
- Java runtime required
- No plugin architecture
- No MCP server
- Less agile-authoring-friendly

## Consequences

### Positive
- Fast time-to-value: profile resolution, validation, import work immediately
- MCP server for AI agents exists
- Community connection to OSCAL-Compass ecosystem
- FedRAMP plugin as reference for own railway plugin

### Negative
- Two runtimes (Python + Node.js) for the complete stack
- Governance risk: dependency on IBM-led OSS project
- oscal-deep-diff is not published on npm (must be installed from GitHub)

### Measures
- trestle plugin as separate package (`trestle-oscal4rail`), not as fork
- oscal-deep-diff subset for required diff logic optionally port to Python (eliminates Node dependency)
- Fallback: If trestle is discontinued, plugin code can be extracted as standalone CLI

**Review trigger.** A framework function needs profile resolution or another capability that only an
external tool provides, or `compliance-trestle` follows the pinned OSCAL version.

## References

- [compliance-trestle](https://github.com/oscal-compass/compliance-trestle) – Apache 2.0
- [compliance-trestle-mcp](https://github.com/oscal-compass/compliance-trestle-mcp) – MCP server
- [oscal-deep-diff](https://github.com/usnistgov/oscal-deep-diff) – Public Domain
- [oscal-cli](https://github.com/usnistgov/oscal-cli) – NIST reference (Java)
- [compliance-trestle-fedramp](https://github.com/oscal-compass/compliance-trestle-fedramp) – Reference for sectoral plugin

---

## Amendments

> **Amendment (2026-12-02, [#82](https://github.com/OpenRailAssociation/oscal4rail/issues/82)).
> Accepted as amended with the merge of the v0.9 pull request
> ([#127](https://github.com/OpenRailAssociation/oscal4rail/pull/127)).** Later accepted decisions build on this ADR and refine it; this
> amendment states the decision as it stands, so that there is one current state.
>
> 1. **Framework ≠ Content (the boundary later ADRs cite as "ADR-007").** The framework
>    defines structure, schemas, tools and methods. It never authors, interprets or
>    approves regulatory content; rule text, vocabularies, values and decisions are the
>    owner's. ADR-008, -009, -010, -012, -013, -014, -015, -017, -018, -019, -020 and -022 cite this
>    boundary as "Framework ≠ Content (ADR-007)". The original text below does not state
>    it in these words; this amendment makes it explicit.
> 2. **The engine line is a lightweight Python core**, as the 2026-09-29 addendum below
>    decided for the foundation and as built: `tools/validate.py` (two-pass validation,
>    [ADR-013](./ADR-013-validator-consolidation.md)), `tools/change.py` (Layer 3,
>    [ADR-019](./ADR-019-change-layer-vcs-native.md)), `tools/generate_doc.py`
>    (regenerator). Dependencies: `jsonschema`, `PyYAML`, `regex`.
> 3. **`compliance-trestle` is the reference ecosystem, not a runtime dependency.** It is
>    used for cross-checks (validation, profile resolution) and is the integration point
>    for consumers ([ADR-015](./ADR-015-oscal-agent-tooling-landscape.md):
>    `compliance-trestle-mcp` for agents). The `trestle-oscal4rail` plugin of the original
>    decision is not built; it stays an option, without an issue.
> 4. **`oscal-deep-diff` is superseded for Layer 3** by ADR-019 (VCS-native
>    interpretation in the Python core; no second runtime). It remains a reference.
>
> **Compatibility note (verified 2026-12-02).** The framework pins NIST OSCAL **1.2.3**
> (`schemas/nist/manifest.json`, [ADR-008](./ADR-008-reproducible-schema-acquisition.md)).
> The current `compliance-trestle` release **5.2.1** reports "Trestle version v5.2.1 based
> on OSCAL version 1.2.1" (`trestle version`). Checked with it: `trestle import` and
> `trestle validate -a` accept the PoC catalog BS-KI, the rules example catalog and
> the change report `examples/change/example-change.yaml` (a NIST `mapping-collection`;
> trestle 5.2.1 ships the Mapping model). Consequences: (a) the authoritative check is the
> pinned 1.2.3 schema in `tools/validate.py`; a trestle result is a cross-check against
> 1.2.1, not a substitute; (b) a construct that exists only in 1.2.3 would not be known to
> trestle 5.2.1; none is used by the framework today (verified for the artifacts above
> only); (c) the Mapping model is usable with trestle for import and validation, so the
> Layer 3 report and the control mappings stay consumable by trestle-based tools.

### Addendum (2026-09-29): Engine Line for the Foundation (Build vs. Adopt)

Clarification as part of foundation work (WP0). Does **not** revoke the decision above,
but sharpens the order for the *first viable foundation*.

**Updated facts (2026-09-29):**
- `compliance-trestle` is now a **CNCF Sandbox Project** (no longer solely
  IBM-driven) — the governance risk from "Consequences/Negative" has decreased.
- NIST provides schemas as versioned release assets (→ [ADR-008](./ADR-008-reproducible-schema-acquisition.md)),
  enabling the validation core **without** trestle.

**Decision for the foundation phase (WP1–WP4):**

The foundation's *engine line* is a **lightweight Python core** (`jsonschema`,
Draft-07, minimal/portable/inspectable — tech stack principle). The tools decided on in ADR-007
remain valid, but in clearly delimited roles:

| Function | Foundation (standard) | Optional reference/backend |
|----------|-----------------------|----------------------------|
| Schema retrieval | NIST release assets + SHA256 (ADR-008) | `oscal-cli`/`make schemas` (audit/fallback) |
| Validation | own Python validator (NIST schema + O4R constraints) | `oscal-cli` / `trestle validate` (cross-check) |
| Profile resolution | (later) | `compliance-trestle` (already evaluated) |
| Diff (Change Engine) | Python diff over OSCAL-JSON + Railway classification | `oscal-deep-diff` as reference/backend |
| AI-Agent integration | out of scope of foundation | `compliance-trestle-mcp` (consumer side) |

**Rationale:** For the governance pitch, an **inspectable, dependency-lean core**
is more valuable than a multi-runtime stack. `trestle`/`oscal-deep-diff`/`oscal-cli` remain the
reference for cross-checks and for functions beyond the foundation (profile resolution,
MCP). The trestle-plugin option (ADR-007 core) is thus **not rejected**, but deferred to the
time after the foundation.
