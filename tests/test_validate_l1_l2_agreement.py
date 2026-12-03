# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""L1 applicability and L2 applies-when must not disagree (#114, rules-layer.md 7.1)."""
import copy

import pytest

import validate


def _control(catalog, cid):
    return next(c for c in catalog["catalog"]["groups"][0]["controls"] if c["id"] == cid)


def _rule(rules, rid):
    return next(r for r in rules["rule-set"]["rules"] if r["rule-id"] == rid)


@pytest.fixture
def check(example_catalog, example_rules, write_yaml):
    def _check(mutate_catalog=None, mutate_rules=None):
        catalog, rules = copy.deepcopy(example_catalog), copy.deepcopy(example_rules)
        if mutate_catalog:
            mutate_catalog(catalog)
        if mutate_rules:
            mutate_rules(rules)
        write_yaml("example-catalog.yaml", catalog)
        return validate.validate_file(write_yaml("example-rules.yaml", rules), strict=True)
    return _check


def _errors(result):
    return result["o4r_pass"]["errors"]


def test_agreement_passes(check):
    result = check()
    assert result["ok"], _errors(result)


def test_the_catalog_names_a_context_where_the_rules_do_not_apply(check):
    def add_bus(catalog):
        _control(catalog, "ex-1.1")["props"].append({"name": "applicability", "value": "binding", "class": "stop.bus"})
    errors = _errors(check(mutate_catalog=add_bus))
    assert any("[control ex-1.1] L1 and L2 disagree for context stop.bus: the catalog's applicability names it"
               in e for e in errors), errors


def test_the_rules_apply_where_the_catalog_names_no_context(check):
    def widen(rules):
        _rule(rules, "ex-1.1")["applies-when"] = {"expression": "context('transport') = 'rail'"}
    errors = _errors(check(mutate_rules=widen))
    assert any("[control ex-1.1] L1 and L2 disagree for context vehicle-interior.rail: the rules apply there"
               in e for e in errors), errors


def test_a_control_with_l1_only_is_not_compared(check):
    def drop_rule(rules):
        rules["rule-set"]["rules"] = [r for r in rules["rule-set"]["rules"] if r["rule-id"] != "ex-1.3"]
        rules["rule-set"]["rule-groups"] = []
    assert check(mutate_rules=drop_rule)["o4r_pass"]["status"] == "pass"


def test_a_rule_without_l1_classes_is_not_compared(check):
    def drop_classes(catalog):
        control = _control(catalog, "ex-1.3")
        control["props"] = [p for p in control["props"] if p["name"] != "applicability"]
    assert check(mutate_catalog=drop_classes)["o4r_pass"]["status"] == "pass"


def test_a_rule_reading_a_parameter_is_outside_the_comparison_with_a_note(check):
    result = check()
    assert any("rule ex-1.2: outside the L1/L2 applicability comparison" in n for n in result["o4r_pass"]["notes"])
    assert result["o4r_pass"]["skipped_constraints"] == {}


def test_a_dimension_the_catalog_does_not_declare_is_an_error(check):
    def unknown(rules):
        _rule(rules, "ex-1.1")["applies-when"] = {"expression": "context('locaton') = 'stop'"}
    errors = _errors(check(mutate_rules=unknown))
    assert any("context('locaton') is neither an applicability-dimension" in e for e in errors), errors


def test_a_class_with_the_wrong_number_of_segments_is_an_error(check):
    def three(catalog):
        _control(catalog, "ex-1.2")["props"].append({"name": "applicability", "value": "binding", "class": "a.b.c"})
    assert any("has 3 segment(s); the catalog declares 2" in e for e in _errors(check(mutate_catalog=three)))


def test_without_declared_dimensions_there_is_a_note_not_an_error(check):
    def undeclare(catalog):
        meta = catalog["catalog"]["metadata"]
        meta["props"] = [p for p in meta["props"] if p["name"] != "applicability-dimension"]
    result = check(mutate_catalog=undeclare)
    assert result["ok"]
    assert any("declares no applicability-dimension" in n for n in result["o4r_pass"]["notes"])


def test_the_check_does_not_say_which_side_is_right(check):
    def add_bus(catalog):
        _control(catalog, "ex-1.1")["props"].append({"name": "applicability", "value": "binding", "class": "stop.bus"})
    message = next(e for e in _errors(check(mutate_catalog=add_bus)) if "disagree" in e)
    assert "wrong" not in message and "correct" not in message
