# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""Constraints schema for projection profiles (ADR-021, #108).

Positive fixtures pass both the NIST profile schema and the projection constraints;
every negative fixture fails the constraints for the reason stated in its name.
"""
import copy

import pytest

import validate

O4R = "https://github.com/OpenRailAssociation/oscal4rail/ns"
SCHEMA = validate.O4R_DIR / "oscal4rail-profile-projection-constraints.schema.json"
NIST = validate.NIST_DIR / "oscal-profile.json"
PARTY = "5a3f6c1e-2b4d-4e8f-9a1b-3c5d7e9f1a2b"


def _p(name, value, **extra):
    return {"name": name, "ns": O4R, "value": value, **extra}


def _meta(*props):
    return {"title": "t", "last-modified": "2026-12-02T00:00:00Z", "version": "1.0", "oscal-version": "1.2.3",
            "props": list(props)}


def generated():
    return {"profile": {
        "uuid": "7b3f6e2a-9c41-4d8e-bf2a-1e7c0a9d2f45",
        "metadata": _meta(_p("profile-kind", "generated"), _p("rule-set-uuid", "0e0e0e0e-0000-4000-8000-000000000001"),
                          _p("rule-set-version", "1.0"), _p("evaluation-date", "2026-12-02"),
                          _p("context", "stop", **{"class": "location"}), _p("context", "rail", **{"class": "transport"})),
        "imports": [{"href": "catalog.yaml", "include-controls": [{"with-ids": ["ex-1.1"]}]}],
        "merge": {"as-is": True},
        "modify": {"alters": [{"control-id": "ex-1.1", "adds": [{"position": "ending", "props": [
            _p("rule-id", "ex-1.1"), _p("modality", "binding"), _p("binding", "true"), _p("rank", "1"),
            _p("polarity", "required"), _p("tailorable", "false")]}]}]},
    }}


def record(**overrides):
    fields = {"control-id": "ex-1.1", "catalog-version": "1.0", "basis": "authority", "responsible-role": "board",
              "responsible-party": PARTY, "decision-date": "2026-12-01", "profile-version": "1.0",
              "signed-off-by": PARTY, "signed-off-date": "2026-12-01", "authority-role": "board"}
    fields.update(overrides)
    props = [_p("o4r-artifact", "tailoring-decision")] + [_p(k, v) for k, v in fields.items() if v is not None]
    return {"uuid": "9d8c7b6a-5f4e-4d3c-8b2a-1f0e9d8c7b6a", "title": "Decision", "description": "The rationale.",
            "props": props}


def organisational(*records):
    doc = {"profile": {
        "uuid": "7b3f6e2a-9c41-4d8e-bf2a-1e7c0a9d2f46",
        "metadata": _meta(_p("profile-kind", "organisational"),
                          _p("generated-profile-uuid", "7b3f6e2a-9c41-4d8e-bf2a-1e7c0a9d2f45")),
        "imports": [{"href": "profile-a.yaml", "include-all": {},
                     "exclude-controls": [{"with-ids": ["ex-1.1"]}]}],
        "merge": {"as-is": True},
    }}
    if records:
        doc["profile"]["back-matter"] = {"resources": list(records)}
    return doc


def _errors(doc):
    found, skipped = validate._run_schema(SCHEMA, doc)
    assert skipped == {}, skipped
    return found


# --- positive -------------------------------------------------------------------------

@pytest.mark.parametrize("doc", [generated(), organisational(record()), organisational(record(
    basis="risk", **{"authority-role": None, "risk-class": "standard"}))], ids=["A", "B-authority", "B-risk"])
def test_positive_fixtures_pass_nist_and_constraints(doc):
    nist, _ = validate._run_schema(NIST, doc)
    assert nist == []
    assert _errors(doc) == []


# --- negative -------------------------------------------------------------------------

def _mutate(base, fn):
    doc = copy.deepcopy(base)
    fn(doc["profile"])
    return doc


NEGATIVE = {
    "no profile-kind": (generated(), lambda p: p["metadata"]["props"].pop(0), "'prop-profile-kind'"),
    "unknown profile-kind": (generated(), lambda p: p["metadata"]["props"][0].update(value="manual"), "manual"),
    "generated without rule-set-uuid": (generated(), lambda p: p["metadata"]["props"].pop(1), "'prop-rule-set-uuid'"),
    "generated without context": (generated(), lambda p: [p["metadata"]["props"].pop() for _ in range(2)], "'prop-context'"),
    "context without dimension": (generated(), lambda p: p["metadata"]["props"][4].pop("class"), "class"),
    "generated without include-controls": (
        generated(), lambda p: p["imports"][0].update({"include-all": {}}) or p["imports"][0].pop("include-controls"),
        "include-controls"),
    "removes is not allowed": (
        generated(), lambda p: p["modify"]["alters"][0].update(removes=[{"by-name": "statement"}]), "modify.alters.0"),
    "adds of parts is not allowed": (
        generated(), lambda p: p["modify"]["alters"][0]["adds"][0].update(parts=[{"name": "statement", "prose": "x"}]),
        "parts"),
    "adds of a title is not allowed": (
        generated(), lambda p: p["modify"]["alters"][0]["adds"][0].update(title="Other"), "title"),
    "set-parameters is not allowed": (
        generated(), lambda p: p["modify"].update({"set-parameters": [{"param-id": "x", "values": ["1"]}]}), "modify"),
    "rank not a positive integer": (
        generated(), lambda p: p["modify"]["alters"][0]["adds"][0]["props"][3].update(value="high"), "'high'"),
    "polarity outside its axis": (
        generated(), lambda p: p["modify"]["alters"][0]["adds"][0]["props"][4].update(value="maybe"), "'maybe'"),
    "organisational without generated-profile-uuid": (
        organisational(), lambda p: p["metadata"]["props"].pop(1), "'prop-generated-profile-uuid'"),
}


@pytest.mark.parametrize("name", NEGATIVE)
def test_negative_fixture_fails_for_its_reason(name):
    base, fn, expected = NEGATIVE[name]
    errors = _errors(_mutate(base, fn))
    assert errors, f"{name}: expected a failure"
    assert any(expected in e for e in errors), errors


@pytest.mark.parametrize("field", ["control-id", "catalog-version", "basis", "responsible-role", "responsible-party",
                                   "decision-date", "profile-version", "signed-off-by", "signed-off-date"])
def test_a_decision_record_without_a_required_field_fails(field):
    errors = _errors(organisational(record(**{field: None})))
    assert any(f"'record-{field}'" in e for e in errors), errors


def test_a_decision_record_without_rationale_fails():
    rec = record()
    rec.pop("description")
    assert any("description" in e for e in _errors(organisational(rec)))


def test_a_risk_basis_needs_the_risk_class():
    errors = _errors(organisational(record(basis="risk", **{"authority-role": None})))
    assert any("'record-risk-class'" in e for e in errors), errors


def test_an_authority_basis_needs_the_authority_role():
    errors = _errors(organisational(record(**{"authority-role": None})))
    assert any("'record-authority-role'" in e for e in errors), errors


def test_a_basis_outside_risk_or_authority_fails():
    assert any("'custom'" in e for e in _errors(organisational(record(basis="custom"))))


def test_a_resource_that_is_not_a_record_is_not_constrained():
    other = {"uuid": "1d8c7b6a-5f4e-4d3c-8b2a-1f0e9d8c7b6a", "title": "Any resource"}
    assert _errors(organisational(other)) == []
