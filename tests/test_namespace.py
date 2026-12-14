# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""One OSCAL4Rail namespace, spelled the same everywhere (ADR-024, #80)."""
import json
import subprocess
from pathlib import Path

import pytest

import change
import evaluate
import o4r_common
import validate

REPO = Path(__file__).resolve().parent.parent
BASE = "https://oscal4rail.openrailassociation.org/ns"
# the retired forms: the GitHub path and the unresolvable openrail.org host
RETIRED = ("github.com/OpenRailAssociation/oscal4rail/ns", "oscal4rail.openrail.org")
# files that name the retired forms on purpose: historical exploration records keep the wording
# of their time, the decision record states what was retired, and this test lists the forms
HISTORICAL = ("docs/experiments/", "docs/adr/ADR-024-", "tests/test_namespace.py")


def test_the_tools_share_one_definition():
    assert o4r_common.O4R_NS == BASE
    assert o4r_common.O4R_CHANGE_NS == f"{BASE}/change"
    assert validate.O4R_NS is o4r_common.O4R_NS and evaluate.O4R_NS is o4r_common.O4R_NS
    assert change.O4R_CHANGE_NS is o4r_common.O4R_CHANGE_NS


def test_the_namespace_is_an_absolute_https_uri_without_a_trailing_slash():
    assert o4r_common.O4R_NS.startswith("https://") and not o4r_common.O4R_NS.endswith("/")


def _constants_in_schemas() -> list[tuple[str, str]]:
    found = []

    def walk(node, name):
        if isinstance(node, dict):
            for key, value in node.items():
                if key in ("const", "enum", "default"):
                    values = value if isinstance(value, list) else [value]
                    found.extend((name, v) for v in values if isinstance(v, str) and "oscal4rail" in v and v.startswith("http"))
                walk(value, name)
        elif isinstance(node, list):
            for item in node:
                walk(item, name)

    for path in sorted((REPO / "schemas" / "oscal4rail").glob("*.json")):
        walk(json.loads(path.read_text(encoding="utf-8")), path.name)
    return found


def test_the_schemas_use_only_the_known_namespaces():
    constants = _constants_in_schemas()
    assert constants, "no namespace constant found in the schemas"
    for schema, value in constants:
        assert value in (o4r_common.O4R_NS, o4r_common.O4R_CHANGE_NS), f"{schema}: {value}"


def test_the_change_schema_pins_the_change_namespace():
    schema = json.loads((REPO / "schemas" / "oscal4rail" / "oscal4rail-change.schema.json").read_text(encoding="utf-8"))
    assert o4r_common.O4R_CHANGE_NS in json.dumps(schema)


def test_no_versioned_file_uses_a_retired_form():
    try:
        files = subprocess.check_output(["git", "ls-files"], cwd=REPO, text=True).splitlines()
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("not a git checkout")
    offenders = []
    for rel in files:
        if rel.startswith(HISTORICAL) or rel.startswith("website/public/"):
            continue
        try:
            text = (REPO / rel).read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        offenders += [f"{rel}: {form}" for form in RETIRED if form in text]
    assert offenders == []
