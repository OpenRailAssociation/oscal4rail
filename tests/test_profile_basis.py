# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""The profile basis: risk classes bound to an ordinal axis of the rule-set (ADR-021 D5, D7; #109)."""
import copy

import pytest

import validate

ORG = "5a3f6c1e-2b4d-4e8f-9a1b-3c5d7e9f1a2b"


def basis():
    return {"profile-basis": {
        "uuid": "3e1d2c3b-4a59-4687-9a1b-2c3d4e5f6a7b",
        "metadata": {
            "title": "Illustrative profile basis", "last-modified": "2026-12-02T00:00:00Z",
            "version": "1.0", "oscal-version": "1.2.3",
            "roles": [{"id": "risk-owner", "title": "Illustrative role that defines the risk classes"}],
            "parties": [{"uuid": ORG, "type": "organization", "name": "Example organisation"}],
            "responsible-parties": [{"role-id": "risk-owner", "party-uuids": [ORG]}],
        },
        "rule-set-ref": {"href": "example-rules.yaml", "version": "1.0"},
        "risk-classes": {"defined-by-role": "risk-owner", "classes": [
            {"id": "standard", "label": "Standard (illustrative wording)",
             "binds-to": {"scale": "protection", "value": "normal"}},
            {"id": "elevated", "label": "Erhöht (illustrative wording)",
             "binds-to": {"scale": "protection", "value": "very-high"}, "dimensions": {"transport": "rail"}},
        ]},
    }}


@pytest.fixture
def check(example_catalog, example_rules, write_yaml):
    write_yaml("example-catalog.yaml", example_catalog)
    write_yaml("example-rules.yaml", example_rules)

    def _check(doc):
        return validate.validate_file(write_yaml("basis.yaml", doc), strict=True)
    return _check


def _o4r(result):
    return result["o4r_pass"]["errors"]


def test_a_valid_basis_passes_both_passes(check):
    result = check(basis())
    assert result["subtype"] == "profile-basis"
    assert result["nist_pass"]["status"] == "pass", result["nist_pass"]["errors"]
    assert result["ok"], _o4r(result)


def test_the_metadata_is_checked_against_the_nist_definition(check):
    doc = basis()
    del doc["profile-basis"]["metadata"]["title"]
    result = check(doc)
    assert result["nist_pass"]["status"] == "fail"
    assert any("'title' is a required property" in e for e in result["nist_pass"]["errors"])


def test_a_class_bound_to_an_undeclared_scale_is_an_error(check):
    doc = basis()
    doc["profile-basis"]["risk-classes"]["classes"][0]["binds-to"]["scale"] = "criticality"
    assert any("scale 'criticality' is not declared" in e for e in _o4r(check(doc)))


def test_a_class_bound_to_a_value_outside_the_scale_is_an_error(check):
    doc = basis()
    doc["profile-basis"]["risk-classes"]["classes"][0]["binds-to"]["value"] = "extreme"
    assert any("value 'extreme' is not in the scale 'protection'" in e for e in _o4r(check(doc)))


def test_the_defining_role_must_be_declared(check):
    doc = basis()
    doc["profile-basis"]["risk-classes"]["defined-by-role"] = "ciso"
    assert any("defined-by-role 'ciso' is not a role" in e for e in _o4r(check(doc)))


def test_the_organisation_wording_is_kept_and_no_class_name_is_prescribed(check):
    doc = basis()
    doc["profile-basis"]["risk-classes"]["classes"][1]["label"] = "Kritisch – eigene Formulierung"
    assert check(doc)["ok"]


@pytest.mark.parametrize("mutate,expected", [
    (lambda b: b["risk-classes"]["classes"].append(copy.deepcopy(b["risk-classes"]["classes"][0])), "duplicate id"),
    (lambda b: b.pop("rule-set-ref"), "rule-set-ref"),
    (lambda b: b["rule-set-ref"].update(version="2.0"), "rule-set-ref.version '2.0'"),
    (lambda b: b["metadata"]["responsible-parties"][0].update({"role-id": "nobody"}), "role-id 'nobody'"),
])
def test_form_errors_are_reported(check, mutate, expected):
    doc = basis()
    mutate(doc["profile-basis"])
    assert any(expected in e for e in _o4r(check(doc))), _o4r(check(doc))
