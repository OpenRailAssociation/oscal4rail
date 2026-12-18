# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""Reference evaluator: which rules apply, and what is open (#105)."""
import copy
import hashlib
import subprocess
import sys

import pytest
import yaml

import evaluate

PROJECTION = "examples/profiles/projection"


def _rule_set(expression, **extra):
    return {"metadata": {"version": "1.0"},
            "vocabularies": {"status": {"pilot": {"lifecycle": "experimental"},
                                        "legacy": {"lifecycle": "deprecated"}},
                             "ordinal-scales": {"protection": ["normal", "high", "very-high"]}},
            "parameters": [{"id": "threshold", "values": [{"from": "2024-01-01", "value": 50},
                                                          {"from": "2026-01-01", "value": 30}]},
                           {"id": "start", "value": "2026-06-01"}],
            "rules": [{"rule-id": "ex-1.1", "control-id": "ex-1.1",
                       "applies-when": {"expression": expression}, **extra}]}


def _one(expression, dims, date="2026-12-02", **extra):
    return evaluate.applies(_rule_set(expression, **extra), dims, date)[0]["applies"]


# --- each construct of the subset, both outcomes ----------------------------------------

@pytest.mark.parametrize("expression,dims,expected", [
    ("context('a') = 'x'", {"a": "x"}, True),
    ("context('a') = 'x'", {"a": "y"}, False),
    ("context('a') != 'x'", {"a": "y"}, True),
    ("context('a') = 'x' and context('b') = 'y'", {"a": "x", "b": "z"}, False),
    ("context('a') = 'x' or context('b') = 'y'", {"a": "q", "b": "y"}, True),
    ("not(context('a') = 'x')", {"a": "x"}, False),
    ("(context('a') = 'x' or context('a') = 'y') and not(context('b') = 'z')", {"a": "y", "b": "w"}, True),
    ("context('a') = ('x', 'y')", {"a": "y"}, True),
    ("context('a') != ('x', 'y')", {"a": "y"}, False),
    ("context('n') >= 3", {"n": 3}, True),
    ("context('n') < 2.5", {"n": 3}, False),
    ("context('flag') = true()", {"flag": True}, True),
    ("context('protection') >= 'high'", {"protection": "very-high"}, True),
    ("context('protection') >= 'high'", {"protection": "normal"}, False),
    ("context('day') >= '2026-01-01'", {"day": "2026-03-01"}, True),
    ("param('start') <= '2026-12-01'", {}, True),
])
def test_each_construct(expression, dims, expected):
    assert _one(expression, dims) is expected


def test_dated_parameters_take_the_value_valid_at_the_evaluation_date():
    expression = "param('threshold') <= 30"
    assert _one(expression, {}, date="2025-06-01") is False   # 50
    assert _one(expression, {}, date="2026-06-01") is True    # 30


def test_a_parameter_without_a_value_at_the_date_is_a_technical_error():
    with pytest.raises(evaluate.EvaluationError, match="no value at the evaluation date 2023-01-01"):
        _one("param('threshold') <= 30", {}, date="2023-01-01")


@pytest.mark.parametrize("expression,dims,message", [
    ("context('a') < 'x'", {"a": "b"}, "cannot order the strings"),
    ("context('protection') >= 'extreme'", {"protection": "high"}, "not a value of the ordinal scale"),
    ("context('n') = 'x'", {"n": 1}, "different types"),
    ("param('undeclared') = 1", {}, "not declared"),
])
def test_a_comparison_that_cannot_work_stops_with_a_technical_error(expression, dims, message):
    with pytest.raises(evaluate.EvaluationError, match=message):
        _one(expression, dims)


# --- complete context, lifecycle ------------------------------------------------------

def test_an_incomplete_context_is_rejected_with_the_missing_dimensions():
    with pytest.raises(evaluate.IncompleteContext) as exc:
        _one("context('a') = 'x' and context('b') = 'y' and context('c') = 'z'", {"b": "y"})
    assert exc.value.missing == ["a", "c"]


@pytest.mark.parametrize("status,lifecycle,expected", [(None, "current", True), ("legacy", "deprecated", True),
                                                       ("pilot", "experimental", False)])
def test_only_rules_in_force_apply(status, lifecycle, expected):
    """A rule without status is in force and reported as current (ADR-025 D3, D7)."""
    rule_set = _rule_set("context('a') = 'x'")
    if status is not None:
        rule_set["rules"][0]["status"] = status
    entry = evaluate.applies(rule_set, {"a": "x"}, "2026-12-02")[0]
    assert entry["applies"] is expected and entry["lifecycle"] == lifecycle
    assert entry["decided-by"] == ("applies-when" if expected else "lifecycle")


def test_a_rule_not_in_force_needs_no_context():
    rule_set = _rule_set("context('a') = 'x'")
    rule_set["rules"][0]["status"] = "pilot"
    assert evaluate.applies(rule_set, {}, "2026-12-02")[0]["applies"] is False


def test_a_rule_without_applies_when_applies_when_in_force():
    rule_set = _rule_set("context('a') = 'x'")
    del rule_set["rules"][0]["applies-when"]
    assert evaluate.applies(rule_set, {}, "2026-12-02")[0]["applies"] is True


def test_contradicting_rules_are_evaluated_not_reported():
    # the evaluator reports nothing about the quality of the rule-set
    rule_set = _rule_set("context('a') = 'x' and context('a') != 'x'")
    entry = evaluate.applies(rule_set, {"a": "x"}, "2026-12-02")[0]
    assert entry["applies"] is False and set(entry) == {"rule-id", "control-id", "lifecycle", "applies",
                                                        "decided-by", "expression"}


# --- status from an assessment result ---------------------------------------------------

def _finding(cid, level):
    ns = evaluate.O4R_NS
    return {"props": [{"name": "control-id", "ns": ns, "value": cid}, {"name": "compliance-level", "ns": ns, "value": level}]}


def test_status_reads_the_verdicts_and_marks_the_rest_open():
    evaluated = [{"rule-id": "r1", "control-id": "c1", "applies": True},
                 {"rule-id": "r2", "control-id": "c2", "applies": True},
                 {"rule-id": "r3", "control-id": "c3", "applies": False},
                 {"rule-id": "r4", "control-id": "c4", "applies": True}]
    result = {"results": [{"findings": [_finding("c1", "satisfied"), _finding("c2", "partially-satisfied"),
                                        _finding("c3", "not-satisfied")]}]}
    report = evaluate.status(evaluated, result)
    assert [(r["rule-id"], r["status"]) for r in report["rules"]] == [
        ("r1", "satisfied"), ("r2", "partially-satisfied"), ("r4", "open")]
    assert report["summary"]["applicable"] == 3 and report["summary"]["open"] == 1
    assert report["summary"]["all-satisfied"] is False


# --- CLI, reproducibility, no side effects ---------------------------------------------

def _cli(repo, *args):
    return subprocess.run([sys.executable, str(repo / "tools" / "evaluate.py"), *args],
                          capture_output=True, text=True, cwd=repo)


def test_cli_output_is_reproducible(repo):
    args = ("applies", "--rules", f"{PROJECTION}/rules.yaml", "--context", f"{PROJECTION}/context-elevated.yaml")
    first, second = _cli(repo, *args), _cli(repo, *args)
    assert first.returncode == 0, first.stderr
    assert first.stdout == second.stdout
    assert [r["applies"] for r in yaml.safe_load(first.stdout)["applies"]["rules"]] == [True, True, True]


def test_cli_rejects_an_incomplete_context_and_writes_nothing(repo, tmp_path):
    ctx = tmp_path / "ctx.yaml"
    ctx.write_text("context:\n  evaluation-date: '2026-12-02'\n  dimensions:\n    location: stop\n", encoding="utf-8")
    out = tmp_path / "out.yaml"
    result = _cli(repo, "applies", "--rules", f"{PROJECTION}/rules.yaml", "--context", str(ctx), "-o", str(out))
    assert result.returncode == 2
    assert "protection, transport" in result.stderr
    assert not out.exists()


@pytest.mark.parametrize("risk_class", ["elevated", "standard"])
def test_the_generated_example_profiles_are_reproduced_byte_for_byte(repo, risk_class):
    target = repo / PROJECTION / f"profile-a-{risk_class}.yaml"
    # write beside the example so the relative hrefs are the same, then compare
    result = _cli(repo, "profile", "--rules", f"{PROJECTION}/rules.yaml",
                  "--context", f"{PROJECTION}/context-{risk_class}.yaml", "-o", str(repo / PROJECTION / "_check.yaml"))
    try:
        assert result.returncode == 0, result.stderr
        assert (repo / PROJECTION / "_check.yaml").read_text(encoding="utf-8") == target.read_text(encoding="utf-8")
    finally:
        (repo / PROJECTION / "_check.yaml").unlink(missing_ok=True)


def test_cli_status(repo, tmp_path):
    result_file = tmp_path / "result.yaml"
    result_file.write_text(yaml.safe_dump({"assessment-results": {"results": [
        {"findings": [_finding("ex-1.1", "partially-satisfied")]}]}}), encoding="utf-8")
    result = _cli(repo, "status", "--rules", f"{PROJECTION}/rules.yaml", "--context",
                  f"{PROJECTION}/context-elevated.yaml", "--result", str(result_file))
    assert result.returncode == 0, result.stderr
    report = yaml.safe_load(result.stdout)["status"]
    assert [(r["control-id"], r["status"]) for r in report["rules"]] == [
        ("ex-1.1", "partially-satisfied"), ("ex-1.2", "open"), ("ex-1.3", "open")]


def test_the_evaluator_changes_no_input(repo):
    inputs = [repo / PROJECTION / n for n in ("rules.yaml", "context-elevated.yaml", "profile-basis.yaml")]
    before = [hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs]
    _cli(repo, "applies", "--rules", f"{PROJECTION}/rules.yaml", "--context", f"{PROJECTION}/context-elevated.yaml")
    assert [hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs] == before


def test_a_risk_class_conflicting_with_a_given_dimension_is_an_error(repo, tmp_path):
    basis = repo / PROJECTION / "profile-basis.yaml"
    ctx = tmp_path / "ctx.yaml"
    ctx.write_text(yaml.safe_dump({"context": {"evaluation-date": "2026-12-02", "risk-class": "elevated",
                                               "profile-basis": str(basis), "dimensions": {"protection": "normal"}}}),
                   encoding="utf-8")
    with pytest.raises(evaluate.EvaluationError, match="'protection' is 'normal' in the context but 'high'"):
        evaluate.load_context(ctx)


def test_a_deprecated_rule_is_stated_in_the_generated_profile(repo, tmp_path):
    """A deprecated rule is in force and will be withdrawn; profile A says so (PP-14)."""
    rule_set = yaml.safe_load((repo / PROJECTION / "rules.yaml").read_text(encoding="utf-8"))
    rule_set["rule-set"]["catalog-ref"]["href"] = str((repo / "examples/rules/example-catalog.yaml").resolve())
    rule_set["rule-set"]["vocabularies"]["status"] = {"legacy": {"lifecycle": "deprecated"}}
    rule_set["rule-set"]["rules"][0]["status"] = "legacy"
    rules_path = tmp_path / "rules.yaml"
    rules_path.write_text(yaml.safe_dump(rule_set, sort_keys=False), encoding="utf-8")
    result = _cli(repo, "profile", "--rules", str(rules_path), "--context",
                  f"{PROJECTION}/context-elevated.yaml", "-o", str(tmp_path / "a.yaml"))
    assert result.returncode == 0, result.stderr
    alters = yaml.safe_load((tmp_path / "a.yaml").read_text(encoding="utf-8"))["profile"]["modify"]["alters"]
    lifecycle = {a["control-id"]: [p["value"] for p in a["adds"][0]["props"] if p["name"] == "lifecycle"]
                 for a in alters}
    deprecated_control = rule_set["rule-set"]["rules"][0]["control-id"]
    assert lifecycle[deprecated_control] == ["deprecated"]
    assert all(v == [] for cid, v in lifecycle.items() if cid != deprecated_control)
