# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""The owner's approval of a version is a NIST approval action in the artifact (ADR-026)."""
import subprocess
import sys

import pytest

import validate


def _meta(doc):
    root = "catalog" if "catalog" in doc else "rule-set"
    return doc[root]["metadata"]


def _approval(doc):
    return _meta(doc)["actions"][0]


def _o4r(result):
    return result["o4r_pass"]


@pytest.fixture(params=["catalog", "rule-set"])
def artifact(request, example_catalog, example_rules, write_yaml):
    """Validate the example catalog or rule-set after a mutation; the rule-set sits beside its catalog."""
    def _validate(mutate=None, draft=False):
        write_yaml("example-catalog.yaml", example_catalog)
        doc = example_catalog if request.param == "catalog" else example_rules
        if mutate:
            mutate(doc)
        name = "example-catalog.yaml" if request.param == "catalog" else "example-rules.yaml"
        return validate.validate_file(write_yaml(name, doc), strict=True, draft=draft)
    _validate.kind = request.param
    return _validate


def test_an_approved_version_passes(artifact):
    result = artifact()
    assert _o4r(result)["status"] == "pass", _o4r(result)["errors"]


def test_a_version_without_approval_fails(artifact):
    result = artifact(lambda d: _meta(d).pop("actions"))
    assert _o4r(result)["status"] == "fail"
    assert any("is not approved" in e for e in _o4r(result)["errors"]), _o4r(result)["errors"]


def test_a_draft_without_approval_is_a_note(artifact):
    result = artifact(lambda d: _meta(d).pop("actions"), draft=True)
    assert _o4r(result)["status"] == "pass", _o4r(result)["errors"]
    assert any("is not approved" in n and "--draft" in n for n in _o4r(result)["notes"])


def test_an_approval_of_another_version_fails(artifact):
    def stale(doc):
        _meta(doc)["version"] = "9.9" if artifact.kind == "catalog" else _meta(doc)["version"]
        if artifact.kind == "rule-set":
            _approval(doc)["props"][0]["value"] = "0.9"
    result = artifact(stale)
    assert any("approves version" in e for e in _o4r(result)["errors"]), _o4r(result)["errors"]


def test_in_a_draft_the_approval_of_the_previous_version_is_a_note(artifact):
    def bump(doc):
        _meta(doc)["version"] = "1.1"
    result = artifact(bump, draft=True) if artifact.kind == "catalog" else artifact(
        lambda d: _approval(d)["props"][0].update(value="0.9"), draft=True)
    assert not any("approves version" in e for e in _o4r(result)["errors"]), _o4r(result)["errors"]
    assert any("approves version" in n and "--draft" in n for n in _o4r(result)["notes"])


def test_a_present_approval_is_checked_in_full_also_in_a_draft(artifact):
    result = artifact(lambda d: _approval(d)["responsible-parties"][0].update({"role-id": "ceo"}), draft=True)
    assert _o4r(result)["status"] == "fail"
    assert any("role 'ceo' is not declared" in e for e in _o4r(result)["errors"]), _o4r(result)["errors"]


@pytest.mark.parametrize("mutate,expected", [
    (lambda a: a.pop("date"), "has no date"),
    (lambda a: a.pop("responsible-parties"), "names no responsible party"),
    (lambda a: a["responsible-parties"][0]["party-uuids"].append("00000000-0000-4000-8000-000000000000"),
     "is not declared in metadata.parties"),
    (lambda a: a.pop("props"), "names no"),
])
def test_the_form_of_an_approval_is_checked(artifact, mutate, expected):
    result = artifact(lambda d: mutate(_approval(d)))
    assert any(expected in e for e in _o4r(result)["errors"]), _o4r(result)["errors"]


def test_an_action_of_another_type_is_not_an_approval(artifact):
    result = artifact(lambda d: _approval(d).update(type="request-changes"))
    assert any("is not approved" in e for e in _o4r(result)["errors"]), _o4r(result)["errors"]


def test_draft_needs_strict(repo):
    result = subprocess.run([sys.executable, "tools/validate.py", "--draft", "--report", "none",
                             "examples/rules/example-catalog.yaml"], capture_output=True, text=True, cwd=repo)
    assert result.returncode == 2 and "--draft relaxes a check of the OSCAL4Rail pass" in result.stderr
