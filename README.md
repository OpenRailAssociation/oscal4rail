# OSCAL4Rail

> Governance as code, built on [NIST OSCAL](https://pages.nist.gov/OSCAL/).
> Inspired by Arpad Vasarhelyi.

**OSCAL4Rail** is a framework for writing governance requirements as code: a
machine-readable catalog in Git is the leading source, documents for readers are
generated from it, and every change is reviewed and visible rule by rule. It comes from
the railway sector and is built for its deep regulatory cascade, but works for any
organisation that has to turn regulation and its own rules into checkable requirements.

**Documentation:** <https://oscal4rail.openrailassociation.org/>

## The four layers and the profile

| Building block | Answers | Basis | Specification |
|-------|---------|-------|---------------|
| **(1) Catalog** | What is required? Verbatim requirement text, stable IDs, applicability; the cascade as a profile chain | NIST OSCAL Control Layer | [catalog format](docs/reference/catalog-format.md), [cascade as profiles](docs/reference/cascade-as-profiles.md) |
| **(2) Rules** | Under which conditions does a requirement apply? | new, OSCAL-native ([ADR-018](docs/adr/ADR-018-rules-format-oscal-native.md)) | [rules layer](docs/reference/rules-layer.md) |
| **(3) Change Impact** | What changed between two versions, and what does it affect? | new, Git-native ([ADR-019](docs/adr/ADR-019-change-layer-vcs-native.md)) | [change format](docs/reference/change-format.md) |
| **Profile** | Which requirements apply to a system, how are they classified, and where did the organisation deviate, on whose authority? | [NIST OSCAL Profile model](https://pages.nist.gov/OSCAL/learn/concepts/layer/control/profile/) ([ADR-021](docs/adr/ADR-021-profile-projection-and-tailoring.md)) | [profile projection and tailoring](docs/reference/profile-projection.md) |
| **(4) Assessment** | Is a requirement met by a given system? | NIST OSCAL Assessment Layer ([ADR-020](docs/adr/ADR-020-assessment-layer-nist-profile.md)) | [assessment format](docs/reference/assessment-format.md) |

Profiles are used twice: each level of the regulatory cascade is a profile over the level
above, and a system's baseline is a profile generated from the rules and tailored by the
organisation, with a recorded decision for every deviation. Profiles only select and
classify requirements; they never change the requirement text. The assessment starts from
the system's resolved profile.

Each specification states its own status. Only the owner of a requirement can confirm
that the code says what they meant; the framework provides the structure, the checks and
the documents for that review, never the content.

## What is in this repository

| Path | Content |
|------|---------|
| `schemas/` | pinned NIST OSCAL schemas and the OSCAL4Rail constraint schemas |
| `tools/` | reference tools: `validate.py`, `generate_doc.py`, `change.py`, `evaluate.py` |
| `docs/` | specifications, decisions (ADRs), architecture, tutorial and how-to guides |
| `catalogs/`, `examples/` | example catalogs, rule-sets, profiles, change reports and assessments |
| `website/` | the documentation site, generated from `docs/` ([website/README.md](website/README.md)) |

The example catalogs under `examples/` are synthetic and show the framework at work.
`catalogs/bs-ki` is different: it carries the Swiss passenger-information standard BS-KI
as a historical proof of concept from the Hack4Rail challenge. It is not a reference
catalog, is not maintained by this project and is not an official publication of the
standards body; see [catalogs/bs-ki/README.md](catalogs/bs-ki/README.md). The commands
below use a synthetic example catalog.

## Try it

```bash
git clone https://github.com/OpenRailAssociation/oscal4rail.git
cd oscal4rail
python3 -m venv .venv && . .venv/bin/activate
pip install -e .

# validate a catalog (NIST schema + OSCAL4Rail constraints)
python3 tools/validate.py --strict --report none examples/rules/example-catalog.yaml

# generate the review document an owner reads, with round-trip check
python3 tools/generate_doc.py --verify -o review.md examples/rules/example-catalog.yaml
```

To write your own first catalog, follow the
[tutorial](docs/tutorials/getting-started.md).

## Contributing

Contributions are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md). Every commit carries a
DCO sign-off. Roles and decisions: [GOVERNANCE.md](GOVERNANCE.md),
[MAINTAINERS.md](MAINTAINERS.md). Security issues: [SECURITY.md](SECURITY.md).

OSCAL4Rail is an incubation project of the
[OpenRail Association](https://openrailassociation.org).

## License

- Framework, tools and documentation: [Apache-2.0](LICENSE)
- NIST OSCAL schemas: [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/)
- Third-party notices: [NOTICE.md](NOTICE.md)
