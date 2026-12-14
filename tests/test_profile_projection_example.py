# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""The worked projection example resolves with NIST profile resolution, verbatim (#112).

Profile resolution uses compliance-trestle (the reference ecosystem, ADR-007), an optional
extra (`pip install -e ".[trestle]"`). Without it these tests are skipped with that reason;
the CI job `profile-resolution` installs the extra and sets O4R_REQUIRE_TRESTLE, so there
they run on every pull request and a missing trestle fails instead of skipping.
"""
import os
from pathlib import Path

import pytest

import o4r_common
import validate

REPO = Path(__file__).resolve().parent.parent
EXAMPLE = REPO / "examples" / "profiles" / "projection"
CATALOG = REPO / "examples" / "rules" / "example-catalog.yaml"
O4R = "https://github.com/OpenRailAssociation/oscal4rail/ns"


@pytest.mark.parametrize("name", sorted(p.name for p in EXAMPLE.glob("*.yaml")))
def test_every_example_artifact_passes_both_passes(name):
    result = validate.validate_file(EXAMPLE / name, strict=True)
    assert result["ok"], (result["nist_pass"]["errors"], result["o4r_pass"]["errors"])


@pytest.fixture(scope="module")
def trestle_root(tmp_path_factory):
    """A throwaway trestle root (trestle keeps its fetch cache there, not in the repository)."""
    root = tmp_path_factory.mktemp("trestle")
    (root / ".trestle" / "cache").mkdir(parents=True)
    return root


@pytest.fixture
def resolve(trestle_root):
    if os.environ.get("O4R_REQUIRE_TRESTLE"):
        # the CI job installs the extra; there a missing trestle is an error, not a skip
        import trestle.core.profile_resolver as resolver
    else:
        resolver = pytest.importorskip(
            "trestle.core.profile_resolver", reason="compliance-trestle not installed (optional extra 'trestle')")
    return lambda name: _resolve(resolver, trestle_root, name)


def _resolve(resolver, root, name):
    cwd = os.getcwd()
    os.chdir(EXAMPLE)  # trestle resolves relative hrefs against the working directory
    try:
        catalog = resolver.ProfileResolver.get_resolved_profile_catalog(root, EXAMPLE / name)
    finally:
        os.chdir(cwd)
    return {c.id: c for g in catalog.groups or [] for c in g.controls or []}


def _source_statements():
    doc = o4r_common.load_document(CATALOG)
    return {c["id"]: [p["prose"] for p in c["parts"] if p["name"] == "statement"] for c in o4r_common.iter_controls(doc)}


@pytest.mark.parametrize("name,expected", [
    ("profile-a-standard.yaml", ["ex-1.1"]),
    ("profile-a-elevated.yaml", ["ex-1.1", "ex-1.2", "ex-1.3"]),
    ("profile-b.yaml", ["ex-1.1"]),
])
def test_resolution_selects_the_expected_controls(resolve, name, expected):
    assert sorted(resolve(name)) == expected


@pytest.mark.parametrize("name", ["profile-a-standard.yaml", "profile-a-elevated.yaml", "profile-b.yaml"])
def test_the_resolved_statement_is_the_upstream_text_verbatim(resolve, name):
    source = _source_statements()
    titles = {c["id"]: c["title"] for c in o4r_common.iter_controls(o4r_common.load_document(CATALOG))}
    for cid, control in resolve(name).items():
        assert [p.prose for p in control.parts if p.name == "statement"] == source[cid]
        assert control.title == titles[cid]


def test_the_resolved_control_carries_its_classification(resolve):
    control = resolve("profile-b.yaml")["ex-1.1"]
    # the catalog's own props (source-chapter, applicability) live in the same namespace
    names = {"rule-id", "modality", "binding", "rank", "polarity", "tailorable"}
    classification = {p.name: p.value for p in control.props or [] if str(p.ns) == O4R and p.name in names}
    assert classification == {"rule-id": "ex-1.1", "modality": "binding", "binding": "true", "rank": "1",
                              "polarity": "required", "tailorable": "false"}
