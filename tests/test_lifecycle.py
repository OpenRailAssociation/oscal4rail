# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""Lifecycle with the NIST control status values; no deletion (ADR-022, #104)."""
import copy
import subprocess
import sys

import pytest

import change
import validate

NIST_NS = "http://csrc.nist.gov/ns/oscal"


def _control(catalog, cid):
    return next(c for c in catalog["catalog"]["groups"][0]["controls"] if c["id"] == cid)


def _set_status(catalog, cid, value, **extra):
    control = _control(catalog, cid)
    control["props"].append({"name": "status", "value": value, **extra})
    return control


def _o4r(result):
    return result["o4r_pass"]


# --- catalog: closed set of four status values --------------------------------------

@pytest.mark.parametrize("value", ["experimental", "deprecated", "withdrawn"])
def test_the_four_status_values_are_accepted(example_catalog, write_yaml, value):
    _set_status(example_catalog, "ex-1.3", value)
    result = validate.validate_file(write_yaml("c.yaml", example_catalog), strict=True)
    assert _o4r(result)["status"] == "pass", _o4r(result)["errors"]


def test_superseded_is_accepted_with_a_successor_link(example_catalog, write_yaml):
    control = _set_status(example_catalog, "ex-1.3", "superseded")
    control["links"] = [{"href": "#ex-1.1", "rel": "superseded-by"}]
    result = validate.validate_file(write_yaml("c.yaml", example_catalog), strict=True)
    assert _o4r(result)["status"] == "pass", _o4r(result)["errors"]


def test_superseded_without_a_successor_link_is_rejected(example_catalog, write_yaml):
    _set_status(example_catalog, "ex-1.3", "superseded")
    result = validate.validate_file(write_yaml("c.yaml", example_catalog), strict=True)
    assert _o4r(result)["status"] == "fail"
    assert any("links" in e for e in _o4r(result)["errors"])


@pytest.mark.parametrize("value", ["reserved", "conditional", "modified", "retired", "Withdrawn"])
def test_any_other_status_value_is_rejected(example_catalog, write_yaml, value):
    _set_status(example_catalog, "ex-1.3", value)
    result = validate.validate_file(write_yaml("c.yaml", example_catalog), strict=True)
    assert _o4r(result)["status"] == "fail"
    assert any(repr(value) in e for e in _o4r(result)["errors"]), _o4r(result)["errors"]


def test_the_explicit_nist_namespace_is_the_same_prop(example_catalog, write_yaml):
    _set_status(example_catalog, "ex-1.3", "reserved", ns=NIST_NS)
    result = validate.validate_file(write_yaml("c.yaml", example_catalog), strict=True)
    assert _o4r(result)["status"] == "fail"


def test_a_status_prop_in_a_foreign_namespace_is_not_constrained(example_catalog, write_yaml):
    _set_status(example_catalog, "ex-1.3", "anything", ns="https://example.org/ns")
    result = validate.validate_file(write_yaml("c.yaml", example_catalog), strict=True)
    assert _o4r(result)["status"] == "pass", _o4r(result)["errors"]


def test_more_than_one_status_prop_is_rejected(example_catalog, write_yaml):
    _set_status(example_catalog, "ex-1.3", "deprecated")
    _set_status(example_catalog, "ex-1.3", "withdrawn")
    result = validate.validate_file(write_yaml("c.yaml", example_catalog), strict=True)
    assert any("more than one status prop" in e for e in _o4r(result)["errors"])


# --- publication: no id of the previous version disappears ---------------------------

def test_publication_check_passes_when_every_previous_id_is_present(example_catalog, write_yaml):
    previous = write_yaml("previous.yaml", example_catalog)
    new = copy.deepcopy(example_catalog)
    _set_status(new, "ex-1.3", "withdrawn")
    result = validate.validate_file(write_yaml("c.yaml", new), strict=True, previous=previous)
    assert _o4r(result)["status"] == "pass", _o4r(result)["errors"]
    assert result["previous"] == str(previous)


def test_publication_check_fails_when_a_previous_id_is_missing(example_catalog, write_yaml):
    previous = write_yaml("previous.yaml", example_catalog)
    new = copy.deepcopy(example_catalog)
    new["catalog"]["groups"][0]["controls"].pop()  # ex-1.3 deleted
    result = validate.validate_file(write_yaml("c.yaml", new), strict=True, previous=previous)
    assert _o4r(result)["status"] == "fail"
    assert any("[control ex-1.3]" in e and "never deleted" in e for e in _o4r(result)["errors"])


def test_previous_that_is_not_a_catalog_is_an_error(example_catalog, example_rules, write_yaml):
    previous = write_yaml("previous.yaml", example_rules)
    result = validate.validate_file(write_yaml("c.yaml", example_catalog), strict=True, previous=previous)
    assert any("is not a catalog" in e for e in _o4r(result)["errors"])


def test_cli_requires_strict_and_one_file_for_previous(example_catalog, write_yaml, repo):
    cat = write_yaml("c.yaml", example_catalog)
    tool = str(repo / "tools" / "validate.py")
    no_strict = subprocess.run([sys.executable, tool, "--previous", str(cat), str(cat)],
                               capture_output=True, text=True)
    two_files = subprocess.run([sys.executable, tool, "--strict", "--previous", str(cat), str(cat), str(cat)],
                               capture_output=True, text=True)
    assert no_strict.returncode == 2 and "--strict" in no_strict.stderr
    assert two_files.returncode == 2 and "exactly one file" in two_files.stderr


# --- rules: the lifecycle axis uses the aligned words --------------------------------

def _ruleset_result(example_catalog, example_rules, write_yaml):
    write_yaml("example-catalog.yaml", example_catalog)
    return validate.validate_file(write_yaml("example-rules.yaml", example_rules), strict=True)


def test_rule_lifecycle_experimental_is_accepted(example_catalog, example_rules, write_yaml):
    example_rules["rule-set"]["vocabularies"]["status"]["pilot"] = {"lifecycle": "experimental"}
    result = _ruleset_result(example_catalog, example_rules, write_yaml)
    assert _o4r(result)["status"] == "pass", _o4r(result)["errors"]


def test_rule_lifecycle_draft_is_rejected(example_catalog, example_rules, write_yaml):
    example_rules["rule-set"]["vocabularies"]["status"]["pilot"] = {"lifecycle": "draft"}
    result = _ruleset_result(example_catalog, example_rules, write_yaml)
    assert _o4r(result)["status"] == "fail"
    assert any("'draft'" in e for e in _o4r(result)["errors"])


def test_rule_lifecycle_active_is_rejected(example_catalog, example_rules, write_yaml):
    """There is no word for in force: a rule without status is in force (ADR-025 D3)."""
    example_rules["rule-set"]["vocabularies"]["status"]["in-force"] = {"lifecycle": "active"}
    result = _ruleset_result(example_catalog, example_rules, write_yaml)
    assert _o4r(result)["status"] == "fail"
    assert any("'active'" in e for e in _o4r(result)["errors"]), _o4r(result)["errors"]


def test_the_active_bool_axis_is_rejected(example_catalog, example_rules, write_yaml):
    example_rules["rule-set"]["vocabularies"]["status"]["pilot"] = {"active": False, "lifecycle": "experimental"}
    result = _ruleset_result(example_catalog, example_rules, write_yaml)
    assert _o4r(result)["status"] == "fail"


def test_a_rule_without_status_is_valid(example_catalog, example_rules, write_yaml):
    for rule in example_rules["rule-set"]["rules"]:
        rule.pop("status", None)
    result = _ruleset_result(example_catalog, example_rules, write_yaml)
    assert _o4r(result)["status"] == "pass", _o4r(result)["errors"]


def test_rule_superseded_needs_superseded_by(example_catalog, example_rules, write_yaml):
    example_rules["rule-set"]["vocabularies"]["status"]["replaced"] = {"lifecycle": "superseded"}
    result = _ruleset_result(example_catalog, example_rules, write_yaml)
    assert any("superseded-by" in e for e in _o4r(result)["errors"])


def test_no_cross_layer_check_between_control_and_rule_status(example_catalog, example_rules, write_yaml):
    # an active rule on a withdrawn control is content, not form (ADR-022 point 4, ADR-019 D8)
    _set_status(example_catalog, "ex-1.1", "withdrawn")
    result = _ruleset_result(example_catalog, example_rules, write_yaml)
    assert _o4r(result)["status"] == "pass", _o4r(result)["errors"]


# --- change: a control status transition is detected without a rule-set --------------

def _maps(old, new, old_rules=None, new_rules=None):
    report = change.build_mapping(old, new, old_rules, new_rules, "old", "new", "1.0", "1.1")
    maps = report["mapping-collection"]["mappings"][0]["maps"]
    return report, [m for m in maps if m["relationship"] != "unchanged"]


def _prop(m, name):
    return next((p["value"] for p in m["props"] if p["name"] == name), None)


def test_control_status_transition_is_detected_without_rules(example_catalog):
    new = copy.deepcopy(example_catalog)
    _set_status(new, "ex-1.3", "withdrawn")
    _, maps = _maps(example_catalog, new)
    assert [(m["relationship"], m["targets"][0]["id-ref"]) for m in maps] == [("withdrawn", "ex-1.3")]
    assert _prop(maps[0], "changed-field") == "control.status"
    assert (_prop(maps[0], "old-lifecycle"), _prop(maps[0], "new-lifecycle")) == ("current", "withdrawn")


def test_superseded_control_carries_its_successor_and_validates(example_catalog, write_yaml):
    new = copy.deepcopy(example_catalog)
    control = _set_status(new, "ex-1.3", "superseded")
    control["links"] = [{"href": "#ex-1.1", "rel": "superseded-by"}]
    report, maps = _maps(example_catalog, new)
    assert _prop(maps[0], "superseded-by") == "ex-1.1"
    result = validate.validate_file(write_yaml("change.yaml", report), strict=True)
    assert result["ok"], (result["nist_pass"]["errors"], result["o4r_pass"]["errors"])


def test_rule_status_transition_names_the_rule_layer(example_catalog, example_rules):
    new_rules = copy.deepcopy(example_rules)
    next(r for r in new_rules["rule-set"]["rules"] if r["rule-id"] == "ex-1.1")["status"] = "retired"
    _, maps = _maps(example_catalog, example_catalog, example_rules, new_rules)
    assert [(_prop(m, "changed-field"), m["relationship"]) for m in maps] == [("rule.status.lifecycle", "withdrawn")]


def test_a_report_with_a_source_gap_summary_is_rejected(example_catalog, write_yaml):
    new = copy.deepcopy(example_catalog)
    _set_status(new, "ex-1.3", "withdrawn")
    report, _ = _maps(example_catalog, new)
    report["mapping-collection"]["mappings"][0]["source-gap-summary"] = {
        "uuid": "16394723-03ec-4021-af86-c34101d7415a", "unmapped-controls": [{"with-ids": ["ex-1.3"]}]}
    result = validate.validate_file(write_yaml("change.yaml", report), strict=True)
    assert _o4r(result)["status"] == "fail"


# --- tailorability (ADR-021 D8, #110) ---------------------------------------------------

def test_rule_tailorable_is_a_boolean(example_catalog, example_rules, write_yaml):
    example_rules["rule-set"]["rules"][0]["tailorable"] = True
    assert _o4r(_ruleset_result(example_catalog, example_rules, write_yaml))["status"] == "pass"
    example_rules["rule-set"]["rules"][0]["tailorable"] = "yes"
    result = _ruleset_result(example_catalog, example_rules, write_yaml)
    assert _o4r(result)["status"] == "fail"
    assert any("'yes' is not of type 'boolean'" in e for e in _o4r(result)["errors"])


# --- publication of a rule-set: no rule-id disappears or moves (RUL-02, ADR-018) -------

def _rules(rules):
    return rules["rule-set"]["rules"]


def _validate_rules(rules, catalog, write_yaml, previous):
    write_yaml("example-catalog.yaml", catalog)  # the rule-set refers to it by a relative href
    return validate.validate_file(write_yaml("rules.yaml", rules), strict=True, previous=previous)


def test_rule_publication_passes_when_every_previous_rule_id_is_present(example_rules, example_catalog, write_yaml):
    previous = write_yaml("previous-rules.yaml", example_rules)
    new = copy.deepcopy(example_rules)
    _rules(new)[0]["status"] = "retired"  # retired with its lifecycle status, not deleted
    result = _validate_rules(new, example_catalog, write_yaml, previous)
    assert _o4r(result)["status"] == "pass", _o4r(result)["errors"]
    assert result["previous"] == str(previous)


def test_rule_publication_fails_when_a_previous_rule_id_is_missing(example_rules, example_catalog, write_yaml):
    previous = write_yaml("previous-rules.yaml", example_rules)
    new = copy.deepcopy(example_rules)
    gone = _rules(new).pop()["rule-id"]
    result = _validate_rules(new, example_catalog, write_yaml, previous)
    assert _o4r(result)["status"] == "fail"
    assert any(f"[rule {gone}]" in e and "never deleted" in e for e in _o4r(result)["errors"])


def test_rule_publication_fails_when_a_rule_id_moves_to_another_control(example_rules, example_catalog, write_yaml):
    previous = write_yaml("previous-rules.yaml", example_rules)
    new = copy.deepcopy(example_rules)
    moved = _rules(new)[0]
    old_control = moved["control-id"]
    moved["control-id"] = next(r["control-id"] for r in _rules(new) if r["control-id"] != old_control)
    result = _validate_rules(new, example_catalog, write_yaml, previous)
    assert _o4r(result)["status"] == "fail"
    assert any(f"[rule {moved['rule-id']}]" in e and f"'{old_control}'" in e and "never reused for another control" in e
               for e in _o4r(result)["errors"])


def test_a_new_rule_id_is_not_a_finding(example_rules, example_catalog, write_yaml):
    previous = write_yaml("previous-rules.yaml", example_rules)
    new = copy.deepcopy(example_rules)
    added = copy.deepcopy(_rules(new)[0])
    added["rule-id"] = "ex-1.1-extra"
    _rules(new).append(added)
    result = _validate_rules(new, example_catalog, write_yaml, previous)
    assert _o4r(result)["status"] == "pass", _o4r(result)["errors"]


def test_a_previous_that_is_not_a_rule_set_is_an_error(example_rules, example_catalog, write_yaml):
    previous = write_yaml("previous.yaml", example_catalog)
    result = _validate_rules(copy.deepcopy(example_rules), example_catalog, write_yaml, previous)
    assert any("is not a rule-set" in e for e in _o4r(result)["errors"])
