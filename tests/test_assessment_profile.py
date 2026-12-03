# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""The railway assessment profile over NIST assessment-results (ADR-020 as amended, #26).

One test per rule of the constraints schema, plus the cross-check between the
compliance-level prop and the binary NIST state. Form only, never adequacy (ADR-019 D8).
"""
import copy
import shutil

import pytest
import yaml

import validate

O4R = "https://github.com/OpenRailAssociation/oscal4rail/ns"


@pytest.fixture
def check(repo, tmp_path):
    shutil.copy(repo / "examples/assessment/example-catalog.yaml", tmp_path / "example-catalog.yaml")
    base = yaml.safe_load((repo / "examples/assessment/example-assessment-result.yaml").read_text(encoding="utf-8"))

    def _check(mutate=None):
        doc = copy.deepcopy(base)
        if mutate:
            mutate(doc["assessment-results"])
        path = tmp_path / "result.yaml"
        path.write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True), encoding="utf-8")
        return validate.validate_file(path, strict=True)
    return _check


def _result(ar):
    return ar["results"][0]


def _finding(ar):
    return _result(ar)["findings"][0]


def _prop(props, name):
    return next(p for p in props if p["name"] == name)


def _errors(result):
    return result["o4r_pass"]["errors"]


def test_the_example_passes_both_passes_with_the_o4r_schema(check):
    result = check()
    assert result["subtype"] == "assessment-results"
    assert result["o4r_pass"]["schema"] == "oscal4rail-assessment.schema.json"
    assert result["o4r_pass"]["status"] == "pass", _errors(result)
    assert result["nist_pass"]["status"] == "pass"


# --- result rules ---------------------------------------------------------------------

@pytest.mark.parametrize("name,expected", [("assessor-type", "'assessor-type'"),
                                           ("human-release-level", "'human-release-level'")])
def test_a_result_names_assessor_type_and_release_level(check, name, expected):
    def drop(ar):
        _result(ar)["props"] = [p for p in _result(ar)["props"] if p["name"] != name]
    assert any(expected in e for e in _errors(check(drop)))


@pytest.mark.parametrize("name,value", [("assessor-type", "robot"), ("human-release-level", "none")])
def test_values_outside_the_vocabulary_are_rejected(check, name, value):
    assert any(f"'{value}'" in e for e in _errors(check(lambda ar: _prop(_result(ar)["props"], name).update(value=value))))


def test_release_by_attestation_needs_a_sign_off(check):
    def no_sign_off(ar):
        _result(ar)["attestations"][0]["parts"][0]["name"] = "comment"
    assert any("attestations" in e for e in _errors(check(no_sign_off)))


def test_release_by_attestation_needs_the_attestation(check):
    assert any("'attestations' is a required property" in e for e in _errors(check(lambda ar: _result(ar).pop("attestations"))))


@pytest.mark.parametrize("level", ["guardrail", "seed"])
def test_release_at_guardrail_or_seed_needs_a_reference(check, level):
    def set_level(ar):
        _prop(_result(ar)["props"], "human-release-level")["value"] = level
    assert any("'links' is a required property" in e for e in _errors(check(set_level)))

    def with_link(ar):
        set_level(ar)
        _result(ar)["links"] = [{"href": "https://example.org/approved-agent-definition", "rel": "human-release"}]
    assert check(with_link)["o4r_pass"]["status"] == "pass"


# --- finding rules --------------------------------------------------------------------

@pytest.mark.parametrize("name", ["control-id", "compliance-level"])
def test_a_finding_names_its_control_and_verdict(check, name):
    def drop(ar):
        _finding(ar)["props"] = [p for p in _finding(ar)["props"] if p["name"] != name]
    assert any(f"'{name}'" in e for e in _errors(check(drop)))


def test_the_old_spelling_of_the_scale_is_rejected(check):
    assert any("'fully-satisfied'" in e for e in _errors(check(
        lambda ar: _prop(_finding(ar)["props"], "compliance-level").update(value="fully-satisfied"))))


@pytest.mark.parametrize("level,state,reason,ok", [
    ("satisfied", "satisfied", None, True),
    ("satisfied", "not-satisfied", None, False),
    ("partially-satisfied", "not-satisfied", "other", True),
    ("partially-satisfied", "satisfied", None, False),
    ("not-satisfied", "not-satisfied", "fail", True),
    ("not-applicable", "satisfied", "not-applicable", True),
    ("not-applicable", "satisfied", "other", False),
    ("not-applicable", "not-satisfied", "not-applicable", False),
])
def test_compliance_level_and_nist_state_agree(check, level, state, reason, ok):
    def set_verdict(ar):
        _prop(_finding(ar)["props"], "compliance-level")["value"] = level
        status = _finding(ar)["target"]["status"]
        status["state"] = state
        if reason is None:
            status.pop("reason", None)
        else:
            status["reason"] = reason
    result = check(set_verdict)
    assert (result["o4r_pass"]["status"] == "pass") is ok, _errors(result)


def test_an_amc_citation_names_a_recommended_means_of_the_control(check):
    def cite(href):
        def _m(ar):
            _finding(ar)["props"] += [{"name": "means-of-compliance", "ns": O4R, "value": "amc"},
                                      {"name": "recommended-means", "ns": O4R, "value": href}]
        return _m
    assert check(cite("#amc-tls-baseline"))["o4r_pass"]["status"] == "pass"
    assert any("not a recommended-means link" in e for e in _errors(check(cite("#other"))))

    def no_ref(ar):
        _finding(ar)["props"].append({"name": "means-of-compliance", "ns": O4R, "value": "amc"})
    assert any("'recommended-means'" in e for e in _errors(check(no_ref)))


def test_an_alternative_means_needs_a_demonstration(check):
    def alternative(ar):
        _finding(ar)["props"].append({"name": "means-of-compliance", "ns": O4R, "value": "alternative"})
        _finding(ar).pop("related-observations")
    assert any("'related-observations' is a required property" in e for e in _errors(check(alternative)))


def test_a_finding_for_an_unknown_or_unreviewed_control_is_reported(check):
    def unknown(ar):
        _prop(_finding(ar)["props"], "control-id")["value"] = "ex-9.9"
    errors = _errors(check(unknown))
    assert any("control-id 'ex-9.9' is not a control" in e for e in errors)
    assert any("not in the result's reviewed-controls" in e for e in errors)


def test_the_validator_does_not_judge_the_verdict(check):
    # an implausible but well-formed verdict passes: adequacy is not a validation question
    def implausible(ar):
        _prop(_finding(ar)["props"], "compliance-level")["value"] = "satisfied"
        _finding(ar)["target"]["status"] = {"state": "satisfied"}
    assert check(implausible)["o4r_pass"]["status"] == "pass"


def test_an_import_ap_that_is_not_a_catalog_or_profile_is_reported_as_not_checked(check, tmp_path):
    (tmp_path / "plan.yaml").write_text("assessment-plan: {}\n", encoding="utf-8")
    result = check(lambda ar: ar["import-ap"].update(href="plan.yaml"))
    assert any("not checked against the catalog" in r for r in result["o4r_pass"]["skipped_constraints"])
