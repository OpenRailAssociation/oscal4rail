# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""Tests for MUST clauses that were enforced but had no test of their own (#78).

Each test is referenced by an entry of docs/contract-register.yaml.
"""
import copy
import shutil

import yaml

import validate


def _ruleset(example_catalog, example_rules, write_yaml):
    write_yaml("example-catalog.yaml", example_catalog)
    return validate.validate_file(write_yaml("example-rules.yaml", example_rules), strict=True)


def test_rule_set_version_must_equal_the_catalog_version(example_catalog, example_rules, write_yaml):
    example_rules["rule-set"]["metadata"]["version"] = "2.0"
    errors = _ruleset(example_catalog, example_rules, write_yaml)["o4r_pass"]["errors"]
    assert any("version mismatch: rule-set 2.0 != catalog 1.0" in e for e in errors)


def test_catalog_ref_identity_must_match_the_catalog_uuid(example_catalog, example_rules, write_yaml):
    example_rules["rule-set"]["catalog-ref"]["catalog-uuid"] = "00000000-0000-4000-8000-000000000000"
    errors = _ruleset(example_catalog, example_rules, write_yaml)["o4r_pass"]["errors"]
    assert any("identity mismatch" in e for e in errors)


def test_a_rule_needs_rule_id_control_id_and_modality(example_catalog, example_rules, write_yaml):
    # status is optional: a rule without status is in force (ADR-025 D3)
    for field in ("rule-id", "control-id", "modality"):
        rules = copy.deepcopy(example_rules)
        del rules["rule-set"]["rules"][0][field]
        errors = _ruleset(example_catalog, rules, write_yaml)["o4r_pass"]["errors"]
        assert any(f"'{field}' is a required property" in e for e in errors), field


def test_an_empty_applicability_class_fails(example_catalog, write_yaml):
    prop = next(p for p in example_catalog["catalog"]["groups"][0]["controls"][0]["props"] if p["name"] == "applicability")
    prop["class"] = ""
    result = validate.validate_file(write_yaml("c.yaml", example_catalog), strict=True)
    assert result["o4r_pass"]["status"] == "fail"


def test_a_control_without_a_statement_fails(example_catalog, write_yaml):
    control = example_catalog["catalog"]["groups"][0]["controls"][0]
    control["parts"] = [{"name": "guidance", "prose": "Only guidance."}]
    result = validate.validate_file(write_yaml("c.yaml", example_catalog), strict=True)
    assert result["o4r_pass"]["status"] == "fail"


def test_assessment_version_must_equal_the_catalog_version(repo, tmp_path):
    shutil.copy(repo / "examples/assessment/example-catalog.yaml", tmp_path / "example-catalog.yaml")
    doc = yaml.safe_load((repo / "examples/assessment/example-assessment-result.yaml").read_text(encoding="utf-8"))
    doc["assessment-results"]["metadata"]["version"] = "2.0"
    path = tmp_path / "result.yaml"
    path.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")
    errors = validate.validate_file(path, strict=True)["o4r_pass"]["errors"]
    assert any("version mismatch: assessment 2.0 != catalog 1.0" in e for e in errors)


def test_every_o4r_artifact_is_valid_nist_first(example_catalog, write_yaml):
    # a NIST violation fails the artifact even when the O4R pass would pass
    del example_catalog["catalog"]["metadata"]["last-modified"]
    result = validate.validate_file(write_yaml("c.yaml", example_catalog), strict=True)
    assert result["nist_pass"]["status"] == "fail" and result["ok"] is False


def test_a_status_label_must_be_declared(example_catalog, example_rules, write_yaml):
    example_rules["rule-set"]["rules"][0]["status"] = "in-force"
    errors = _ruleset(example_catalog, example_rules, write_yaml)["o4r_pass"]["errors"]
    assert any("status 'in-force' not declared in vocabularies.status" in e for e in errors)
