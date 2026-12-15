# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""Complete change detection per change-format.md section 4 (#74)."""
import copy
import subprocess
import sys

import pytest

from pathlib import Path

import change
import o4r_common

REPO = Path(__file__).resolve().parent.parent
CATALOGS = sorted(
    path.relative_to(REPO).as_posix()
    for top in ("catalogs", "examples") for path in (REPO / top).rglob("*.yaml")
    if not any(part in ("_fetched", "_rendered") for part in path.parts)
    and ".validation." not in path.name and "catalog" in (o4r_common.load_document(path) or {}))


def _build(old, new, old_rules=None, new_rules=None):
    return change.build_mapping(old, new, old_rules, new_rules, "old", "new", "1.0", "1.1")


def _changed(report):
    maps = report["mapping-collection"]["mappings"][0]["maps"]
    return [m for m in maps if m["relationship"] != "unchanged"]


def _props(m, name):
    return [p["value"] for p in m.get("props", []) if p["name"] == name]


def _one(report):
    changed = _changed(report)
    assert len(changed) == 1, [(m["relationship"], m["targets"][0]["id-ref"]) for m in changed]
    return changed[0]


def _ctrl(catalog, cid):
    return next(c for c in o4r_common.iter_controls(catalog) if c["id"] == cid)


def _rule(rules, rid):
    return next(r for r in rules["rule-set"]["rules"] if r["rule-id"] == rid)


# --- L1 fields, without a rule-set ----------------------------------------------------

def test_every_statement_part_is_compared(example_catalog):
    # reproduced gap: an edit to a second statement part was not reported
    old = copy.deepcopy(example_catalog)
    _ctrl(old, "ex-1.1")["parts"].append({"name": "statement", "prose": "second statement"})
    new = copy.deepcopy(old)
    second = [p for p in _ctrl(new, "ex-1.1")["parts"] if p["name"] == "statement"][1]
    second["prose"] += " (changed)"
    m = _one(_build(old, new))
    assert (m["relationship"], _props(m, "changed-field")) == ("content-changed", ["control.statement"])


def test_a_sub_part_of_the_statement_is_compared(example_catalog):
    old = copy.deepcopy(example_catalog)
    statement = _ctrl(old, "ex-1.1")["parts"][0]
    statement["parts"] = [{"name": "item", "prose": "first item"}]
    new = copy.deepcopy(old)
    _ctrl(new, "ex-1.1")["parts"][0]["parts"][0]["prose"] = "first item, changed"
    assert _props(_one(_build(old, new)), "changed-field") == ["control.statement"]


def test_a_title_change_is_reported(example_catalog):
    new = copy.deepcopy(example_catalog)
    _ctrl(new, "ex-1.2")["title"] += " (renamed)"
    assert _props(_one(_build(example_catalog, new)), "changed-field") == ["control.title"]


def test_an_applicability_change_without_rules_names_the_contexts(example_catalog):
    new = copy.deepcopy(example_catalog)
    _ctrl(new, "ex-1.1")["props"].append({"name": "applicability", "value": "binding", "class": "stop.bus"})
    m = _one(_build(example_catalog, new))
    assert (m["relationship"], _props(m, "changed-field")) == ("content-changed", ["control.applicability"])
    assert _props(m, "affected-context") == ["stop.bus"]


def test_an_obligation_change_in_a_context_is_reported(example_catalog):
    new = copy.deepcopy(example_catalog)
    next(p for p in _ctrl(new, "ex-1.1")["props"] if p["name"] == "applicability")["value"] = "recommended"
    assert _props(_one(_build(example_catalog, new)), "affected-context") == ["stop.rail"]


@pytest.mark.parametrize("old_status,new_status,category", [
    ("experimental", None, "activated"),
    (None, "experimental", "experimental"),
    ("deprecated", None, "activated"),
])
def test_control_lifecycle_categories(example_catalog, old_status, new_status, category):
    old, new = copy.deepcopy(example_catalog), copy.deepcopy(example_catalog)
    for doc, status in ((old, old_status), (new, new_status)):
        if status:
            _ctrl(doc, "ex-1.3")["props"].append({"name": "status", "value": status})
    m = _one(_build(old, new))
    assert (m["relationship"], _props(m, "changed-field")) == (category, ["control.status"])
    assert _props(m, "new-lifecycle") == [new_status or "current"]


# --- L2 fields ------------------------------------------------------------------------

def test_activation_of_a_rule_is_reported(example_catalog, example_rules):
    old = copy.deepcopy(example_rules)
    old["rule-set"]["vocabularies"]["status"]["pilot"] = {"lifecycle": "experimental"}
    _rule(old, "ex-1.1")["status"] = "pilot"
    new = copy.deepcopy(old)
    del _rule(new, "ex-1.1")["status"]  # a rule without status is in force (ADR-025 D3)
    m = _one(_build(example_catalog, example_catalog, old, new))
    assert (m["relationship"], _props(m, "changed-field")) == ("activated", ["rule.status.lifecycle"])
    assert _props(m, "rule-id") == ["ex-1.1"]
    assert (_props(m, "old-lifecycle"), _props(m, "new-lifecycle")) == (["experimental"], ["current"])


def test_a_widened_applies_when_is_reported(example_catalog, example_rules):
    new = copy.deepcopy(example_rules)
    rule = _rule(new, "ex-1.1")
    rule["applies-when"] = dict(rule["applies-when"], expression=rule["applies-when"]["expression"] + " or context('location') = 'depot'")
    m = _one(_build(example_catalog, example_catalog, example_rules, new))
    assert (m["relationship"], _props(m, "changed-field")) == ("content-changed", ["rule.applies-when"])


def test_a_polarity_flip_is_inverted(example_catalog, example_rules):
    new = copy.deepcopy(example_rules)
    new["rule-set"]["vocabularies"]["modality"]["forbidden"] = {"binding": True, "rank": 1, "polarity": "forbidden"}
    _rule(new, "ex-1.1")["modality"] = "forbidden"
    m = _one(_build(example_catalog, example_catalog, example_rules, new))
    assert (m["relationship"], _props(m, "changed-field")) == ("inverted", ["rule.modality.polarity"])


def test_a_new_rule_for_a_control_is_reported(example_catalog, example_rules):
    new = copy.deepcopy(example_rules)
    new["rule-set"]["rules"].append(dict(_rule(new, "ex-1.1"), **{"rule-id": "ex-1.1-extra"}))
    m = _one(_build(example_catalog, example_catalog, example_rules, new))
    assert _props(m, "changed-field") == ["rule.existence"]
    assert _props(m, "new-rule-id") == ["ex-1.1-extra"]


def test_further_changed_fields_are_listed(example_catalog, example_rules):
    new_cat, new_rules = copy.deepcopy(example_catalog), copy.deepcopy(example_rules)
    _rule(new_rules, "ex-1.2")["modality"] = "binding"        # tightened
    _ctrl(new_cat, "ex-1.2")["parts"][0]["prose"] += " (edited)"  # and the statement
    m = _one(_build(example_catalog, new_cat, example_rules, new_rules))
    assert m["relationship"] == "tightened"
    assert _props(m, "also-changed") == ["control.statement"]


def test_without_rules_the_l2_fields_are_not_compared(example_catalog):
    # honest degradation: the same catalog with no rule-set has no change
    assert _changed(_build(example_catalog, example_catalog)) == []


# --- properties ------------------------------------------------------------------------

@pytest.mark.parametrize("relpath", CATALOGS)
def test_change_of_a_state_with_itself_is_valid_and_empty(repo, relpath):
    doc = o4r_common.load_document(repo / relpath)
    report = _build(doc, doc)
    assert _changed(report) == []
    assert "target-gap-summary" not in report["mapping-collection"]["mappings"][0]
    assert change.self_validate(report) == []


def test_a_changed_statement_of_any_control_is_reported_for_that_control(repo):
    doc = o4r_common.load_document(repo / "catalogs/bs-ki/de/bs-ki-de.yaml")
    for control in list(o4r_common.iter_controls(doc)):
        new = copy.deepcopy(doc)
        target = _ctrl(new, control["id"])
        next(p for p in target["parts"] if p["name"] == "statement")["prose"] += " x"
        report = _build(doc, new)
        assert [m["targets"][0]["id-ref"] for m in _changed(report)] == [control["id"]]
        assert change.self_validate(report) == []


# --- reproducibility and interface -----------------------------------------------------

def test_the_same_inputs_give_the_same_report(example_catalog, example_rules):
    new = copy.deepcopy(example_rules)
    _rule(new, "ex-1.2")["modality"] = "binding"
    assert _build(example_catalog, example_catalog, example_rules, new) == \
        _build(example_catalog, example_catalog, example_rules, new)


def test_different_inputs_give_a_different_report_uuid(example_catalog):
    new = copy.deepcopy(example_catalog)
    _ctrl(new, "ex-1.1")["title"] += "!"
    assert _build(example_catalog, example_catalog)["mapping-collection"]["uuid"] != \
        _build(example_catalog, new)["mapping-collection"]["uuid"]


def test_last_modified_is_taken_from_the_new_state(example_catalog):
    new = copy.deepcopy(example_catalog)
    new["catalog"]["metadata"]["last-modified"] = "2027-01-01T00:00:00Z"
    assert _build(example_catalog, new)["mapping-collection"]["metadata"]["last-modified"] == "2027-01-01T00:00:00Z"


def test_cli_output_is_byte_identical_across_runs(repo, example_catalog, write_yaml):
    cat = write_yaml("c.yaml", example_catalog)
    run = [sys.executable, str(repo / "tools" / "change.py"), "--from", str(cat), "--to", str(cat)]
    first, second = subprocess.run(run, capture_output=True, text=True), subprocess.run(run, capture_output=True, text=True)
    assert first.returncode == 0, first.stderr
    assert first.stdout == second.stdout


def test_classify_takes_keyword_arguments_only(example_catalog):
    control = _ctrl(example_catalog, "ex-1.1")
    with pytest.raises(TypeError):
        change.classify("ex-1.1", control, control)  # noqa
    assert change.classify(cid="ex-1.1", old_control=control, new_control=control).category == "unchanged"


def test_helpers_raise_instead_of_exiting(tmp_path):
    with pytest.raises(change.InputError):
        change._load_file(str(tmp_path / "missing.yaml"))
    with pytest.raises(change.InputError):
        change._load_git("no-such-ref", "missing.yaml")


def test_the_versioned_example_report_is_reproduced_from_its_inputs(repo):
    """examples/change/example-change.yaml is the CLI output for the two example versions."""
    args = ["--from", "examples/rules/example-catalog.yaml", "--to", "examples/change/v1.1/example-catalog.yaml",
            "--rules-from", "examples/rules/example-rules.yaml", "--rules-to", "examples/change/v1.1/example-rules.yaml"]
    result = subprocess.run([sys.executable, "tools/change.py", *args], capture_output=True, text=True, cwd=repo)
    assert result.returncode == 0, result.stderr
    assert result.stdout == (repo / "examples/change/example-change.yaml").read_text(encoding="utf-8")


def test_the_new_example_version_passes_the_publication_check(repo):
    import validate
    result = validate.validate_file(repo / "examples/change/v1.1/example-catalog.yaml", strict=True,
                                    previous=repo / "examples/rules/example-catalog.yaml")
    assert result["ok"], result["o4r_pass"]["errors"]


# --- the catalog's own lifecycle (ADR-025 D7) -------------------------------------------

def _with_catalog_status(catalog, value):
    doc = copy.deepcopy(catalog)
    doc["catalog"]["metadata"]["props"].append(
        {"name": "lifecycle-status", "ns": o4r_common.O4R_NS, "value": value})
    return doc


def _mapping(report):
    return report["mapping-collection"]["mappings"][0]


def _resource_lifecycle(mapping, side):
    return _props(mapping[side], "lifecycle")


def test_a_catalog_without_status_is_recorded_as_current(example_catalog):
    mapping = _mapping(_build(example_catalog, example_catalog))
    assert _resource_lifecycle(mapping, "source-resource") == ["current"]
    assert _resource_lifecycle(mapping, "target-resource") == ["current"]
    assert _props(mapping, "catalog-change") == []


@pytest.mark.parametrize("old,new,category", [
    (None, "withdrawn", "withdrawn"),
    (None, "deprecated", "deprecated"),
    ("experimental", None, "activated"),
    ("deprecated", "superseded", "superseded"),
])
def test_a_change_of_the_catalog_status_uses_the_lifecycle_categories(example_catalog, old, new, category):
    before = _with_catalog_status(example_catalog, old) if old else example_catalog
    after = _with_catalog_status(example_catalog, new) if new else example_catalog
    report = _build(before, after)
    mapping = _mapping(report)
    assert _props(mapping, "catalog-change") == [category]
    assert _resource_lifecycle(mapping, "source-resource") == [old or "current"]
    assert _resource_lifecycle(mapping, "target-resource") == [new or "current"]
    # not derived to the controls (ADR-025 D5)
    assert _changed(report) == []


def test_the_change_report_with_a_catalog_change_validates(example_catalog, write_yaml):
    import validate
    report = _build(example_catalog, _with_catalog_status(example_catalog, "withdrawn"))
    result = validate.validate_file(write_yaml("r.yaml", report), strict=True)
    assert result["ok"], (result["nist_pass"]["errors"], result["o4r_pass"]["errors"])
