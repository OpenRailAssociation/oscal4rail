# OSS Project Structure

This page describes the layout of the repository and where the rules of the project live. The
repository itself is authoritative: [OpenRailAssociation/oscal4rail](https://github.com/OpenRailAssociation/oscal4rail).

## Repository Layout

| Path | Content |
|------|---------|
| `README.md`, `LICENSE`, `LICENSES/`, `NOTICE.md`, `REUSE.toml`, `publiccode.yml` | overview, licences (Apache-2.0; NIST schemas CC0-1.0) and project metadata |
| `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `GOVERNANCE.md`, `MAINTAINERS.md`, `SECURITY.md` | rules of the project |
| `schemas/` | pinned NIST OSCAL schemas (`nist/`) and the OSCAL4Rail constraint schemas (`oscal4rail/`) |
| `tools/` | reference tools: `validate.py`, `generate_doc.py`, `change.py`, `evaluate.py`, and checks for the repository (`check_arc42_adr_sync.py`, `check_contract_register.py`, `oscal_cli_check.py`) |
| `docs/` | specifications (`reference/`), decisions (`adr/`), tutorials (`tutorials/`), how-to guides (`how-to/`), `arc42.md` and the inventory `documentation-map.md`, following the Diátaxis structure |
| `examples/` | synthetic catalogs, rule-sets, profiles, change reports, mappings and assessments |
| `catalogs/` | `bs-ki`: a historical proof of concept, not a reference catalog ([README](../catalogs/bs-ki/README.md)) |
| `tests/` | the tests of the tools and of the repository checks |
| `website/` | the documentation site, generated from `docs/` ([website/README.md](../website/README.md)) |
| `.github/` | CI workflows and code owners |

Framework and content are separate ([ADR-007](adr/ADR-007-tooling-foundation.md)): this
repository holds the framework, the examples and the documentation. The catalogs of an
organisation belong in the repository of the organisation that owns them.

## Governance and contributions

- Roles, decisions and maintainers: [GOVERNANCE.md](../GOVERNANCE.md), [MAINTAINERS.md](../MAINTAINERS.md).
- How to contribute, including the DCO sign-off on every commit: [CONTRIBUTING.md](../CONTRIBUTING.md).
- Security issues: [SECURITY.md](../SECURITY.md).
- Decisions about the framework are recorded as ADRs in [docs/adr](adr/README.md).

OSCAL4Rail is an incubation project of the [OpenRail Association](https://openrailassociation.org).
