# Profile projection and tailoring: worked example

A complete, illustrative example of [ADR-021](../../../docs/adr/ADR-021-profile-projection-and-tailoring.md)
over the public example catalog [`examples/rules/example-catalog.yaml`](../../rules/example-catalog.yaml).
Reference: [`docs/reference/profile-projection.md`](../../../docs/reference/profile-projection.md).

> **Illustrative only.** The rule-set, the context dimensions, the risk classes, the
> roles, the parties, the authority and the decisions are placeholders. They are not the
> content of any organisation or regulation (Framework ≠ Content, ADR-007). The catalog
> text is never changed: the profiles only select and classify.

## The chain

```
examples/rules/example-catalog.yaml        catalog (L1), verbatim statements
        │ selected and classified by
profile-a-elevated.yaml                    generated profile A: rules.yaml + complete context
        │ imported and tailored by
profile-b.yaml                             organisational profile B: two exclusions, each with a decision record

rules.yaml                                 rule-set (L2) the A profiles are derived from
profile-basis.yaml                         the organisation's risk classes and authority (one per organisation)
```

| File | What it shows |
|---|---|
| `rules.yaml` | three rules; `ex-1.2` is declared `tailorable`; `ex-1.2` and `ex-1.3` read the ordinal scale `protection` |
| `profile-basis.yaml` | risk classes `standard` (protection `normal`) and `elevated` (protection `high`); the authority role `board` (company level, scope `*`, valid 2026 to 2027) |
| `context-standard.yaml`, `context-elevated.yaml` | the two systems: location `stop`, transport `rail`, and their risk class |
| `profile-a-standard.yaml` | **case A**: generated for the `standard` system (protection `normal`); only `ex-1.1` applies, no per-control record |
| `profile-a-elevated.yaml` | generated for the `elevated` system (protection `high`); all three controls apply and are classified |
| `profile-b.yaml` | **case B**: excludes `ex-1.2` on a **risk** basis (tailorable, class `elevated`) and `ex-1.3` on an **authority** basis (role `board`) |

## Check it

```bash
# which rules apply, and the generated profiles A (never edited by hand)
python3 tools/evaluate.py applies --rules examples/profiles/projection/rules.yaml \
  --context examples/profiles/projection/context-elevated.yaml
python3 tools/evaluate.py profile --rules examples/profiles/projection/rules.yaml \
  --context examples/profiles/projection/context-elevated.yaml -o examples/profiles/projection/profile-a-elevated.yaml

# both passes for every artifact (NIST + OSCAL4Rail, including the checks across artifacts)
python3 tools/validate.py --strict examples/profiles/projection/*.yaml

# NIST profile resolution (compliance-trestle, optional extra: pip install -e ".[trestle]"),
# run from this directory because trestle resolves relative hrefs against the working directory;
# trestle needs a workspace directory for its cache, so use a temporary one
cd examples/profiles/projection
TRESTLE_ROOT=$(mktemp -d) && mkdir -p "$TRESTLE_ROOT/.trestle/cache"
python3 -c "import sys; from pathlib import Path; from trestle.core.profile_resolver import ProfileResolver as R; \
c = R.get_resolved_profile_catalog(Path(sys.argv[1]), Path('profile-b.yaml').resolve()); \
print([x.id for g in c.groups for x in g.controls])" "$TRESTLE_ROOT"
```

Resolving `profile-b.yaml` yields `ex-1.1` only, with the statement text identical to the
catalog and the classification props of profile A. The test
`tests/test_profile_projection_example.py` checks this, and that every statement of the
resolved catalogs equals the catalog's text verbatim; `tests/test_evaluate.py` checks that
the generator reproduces both profiles A byte for byte.
