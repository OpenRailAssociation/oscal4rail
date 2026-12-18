<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# How-To: Adopt OSCAL4Rail in Your Organisation

This guide shows how an organisation (a railway undertaking, an infrastructure manager, a
vendor, or any other organisation with governance requirements) introduces OSCAL4Rail for
its own requirements: where the catalogs
live, how the framework is used without copying it, and which checks run on every change.

OSCAL4Rail is the framework: it defines what a catalog item is, what a rule is, how a
change is described, how requirements are assessed and how levels of the regulatory
cascade relate as profiles. **How** your organisation writes, reviews and publishes its
requirements is your process. This guide is a recommendation for that process, not part
of the framework.

## 1. Decide what you publish and who owns it

Before any file is written, agree per governance document:

| Question | Example answer |
|----------|----------------|
| Which documents become catalogs? | internal IT standard, company guideline |
| Who is the governance owner? | the unit that issues the document today |
| Which upstream requirements does it implement? | an industry standard, a national regulation, an information security baseline |
| Which cascade level is it? | `company` (see [cascade as profiles](../reference/cascade-as-profiles.md)) |

The owner stays the author and is accountable for the content. Tools and the people who
maintain the repository only provide structure and checks.

## 2. Create your own repository and pin the framework

Your catalogs live in **your** repository, not in the OSCAL4Rail repository (Framework ≠
Content, [ADR-007](../adr/ADR-007-tooling-foundation.md)). Use the framework tools and
schemas from a pinned version instead of copying them:

```bash
git init governance-catalogs && cd governance-catalogs
git submodule add https://github.com/OpenRailAssociation/oscal4rail.git vendor/oscal4rail
git -C vendor/oscal4rail checkout <commit>   # pin; there are no release tags yet
python3 -m venv .venv && . .venv/bin/activate
pip install -e vendor/oscal4rail             # validator dependencies (pyproject.toml)
```

The NIST schemas are pinned inside the framework
([ADR-008](../adr/ADR-008-reproducible-schema-acquisition.md)); updating the submodule is
the only way they change for you. Review such an update like any other change.

A layout that the checks below assume:

```
governance-catalogs/
├── catalogs/<regulation>/<lang>/<name>.yaml        # Layer 1: catalog (verbatim requirements)
├── catalogs/<regulation>/<lang>/<name>.rules.yaml  # Layer 2: rule-set for that catalog (optional)
├── profiles/<name>.profile.yaml                    # your level over upstream catalogs (optional)
├── ci/check.sh                                     # checks for every change
├── ci/custom_renderer.py                           # your document layout (optional)
└── vendor/oscal4rail/                              # the framework, pinned
```

How to write a catalog is described in [How-to: author a catalog](./author-a-catalog.md).

## 3. Add your own fields under your own namespace

If your organisation needs fields that OSCAL4Rail does not define (an internal business
unit, a system class, an internal owner reference), add them as NIST `props` with a
namespace (`ns`) that your organisation controls. This keeps every catalog valid NIST
OSCAL and keeps your fields apart from the framework's:

```yaml
    props:
      - name: business-unit
        ns: "https://governance.example.org/ns/oscal"
        value: "it-operations"
```

The values and the vocabulary of these fields are your content and stay in your
repository ([catalog format §5](../reference/catalog-format.md#5-metadata-profile-layers-incl-the-organization-specific-block)).
The framework's own namespace URI is not decided yet
([#80](https://github.com/OpenRailAssociation/oscal4rail/issues/80)); do not place your
fields under it.

## 4. Model your level of the cascade as a profile

Where your requirements select or specialise upstream requirements, express your level
as an OSCAL profile over the upstream catalog: it imports the upstream catalog and selects
the controls that apply to you, without copying their text. The framework example is
[`examples/profiles/company-over-bsi-grundschutz.profile.yaml`](../../examples/profiles/company-over-bsi-grundschutz.profile.yaml);
the mechanism is described in [cascade as profiles](../reference/cascade-as-profiles.md).

Requirement text of your own (what your organisation adds) goes into your own catalog,
not into the profile.

Which of your requirements apply to a single system, and where you deviate, is a second
use of profiles: [How-to: select and tailor with profiles](./select-and-tailor-with-profiles.md).

## 5. Run the same checks on every change

Every change to a catalog is a merge or pull request. A CI-neutral script for that
request (call it from GitHub Actions, GitLab CI or any other runner):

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

Output for a request that made a rule binding that was only recommended (the Example IT
Guideline from [How-to: make requirements machine-evaluable](./make-rules-machine-evaluable.md),
rule `itg-1.3-test` changed from `recommended` to `mandatory`):

```
✅ catalogs/example-it-guideline/en/example-it-guideline.rules.yaml  (nist=skipped, o4r=pass)
✅ catalogs/example-it-guideline/en/example-it-guideline.yaml  (nist=pass, o4r=pass)
== change report: catalogs/example-it-guideline/en/example-it-guideline.yaml
1 change(s):
  itg-1.3: tightened (changed: rule.modality.rank)
```

- Step 1 fails the request on any validation error.
- Step 2 tells reviewers what changed at rule level, for a changed catalog or a changed
  rule-set. It compares the statement, title, applicability and status of every control,
  and with a rule-set also the rules. Other parts such as guidance are not compared
  ([failure modes](../failure-modes.md), L3-1), so reviewers also read the Git diff. A
  control that disappeared stops the script: controls are retired with a status, never
  deleted (L3-6).
- Step 3 produces the document the owner reads (`review/<name>.md`), checked to contain
  every element of the catalog. Publish it as a CI artifact of the request.

The document layout can be adapted to your corporate template without touching the
framework: keep your renderer in your repository (copied once from
`vendor/oscal4rail/tools/custom_renderer.example.py` to `ci/custom_renderer.py`) and put
that directory on the Python path, for example `PYTHONPATH=ci ci/check.sh origin/main`
([How-to: generate documents](./generate-documents.md)). Without it, the tool prints a
note and uses its neutral layout.

Protect the main branch: changes only through a request, with the owner's approval recorded
in the artifact (see [How-to: author a catalog](./author-a-catalog.md), step 7). On the main
branch, validate without `--draft`, so that a published version without its approval fails:

```bash
git ls-files -z -- 'catalogs/*.yaml' 'profiles/*.yaml' | xargs -0 "$PY" "$O4R/validate.py" --strict --report none
```

**Who reviews before a version is published is your decision.** The framework works with or
without a required review on your forge: it records the owner's approval in the artifact and
checks its form, and it depends on no forge feature
([ADR-026](../adr/ADR-026-owner-approval-in-the-artifact.md) D3, D8). We recommend that the
owner of a requirement also reviews its publication: name the governance owners as code
owners of their catalogs (for example in `CODEOWNERS`) and require their review before a
merge. The person who is responsible for the requirement then sees every change before it is
published, also when an assistant prepared it (human in the lead). Whether, and how, your
organisation does this is part of its governance process.

## 6. Connect the consumers

The merged state of `main` is the published state. Everything else reads from it:

- **Documents** (Word, PDF, intranet pages) are generated from the merged catalog, never
  edited by hand ([How-to: generate documents](./generate-documents.md)).
- **Agents and tools** load catalogs and rule-sets directly
  ([How-to: integrate agents](./integrate-agents.md)).
- **Machine evaluation:** how far your requirements can be evaluated by a machine depends
  on how they are split into rules; see
  [How-to: make requirements machine-evaluable](./make-rules-machine-evaluable.md).

## 7. What stays outside the framework

| Yours | The framework's |
|-------|-----------------|
| requirement text, owners, approval | catalog, rule, change and assessment formats, profiles |
| your field names, vocabularies and their values | the extension point (`ns`) |
| your repository, CI, branch protection | the validator, change tool and document generator |
| how far you formalise your requirements | the means to formalise them |

If your process needs something the framework does not provide, open an issue in the
[OSCAL4Rail repository](https://github.com/OpenRailAssociation/oscal4rail/issues)
instead of working around the format.
