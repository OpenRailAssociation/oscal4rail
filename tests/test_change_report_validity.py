# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""Every emitted change report is valid OSCAL, also without a two-sided change (#72)."""
import copy
import subprocess
import sys

import pytest

import change


def _report(old, new, old_rules=None, new_rules=None):
    return change.build_mapping(old, new, old_rules, new_rules, "old", "new", "1.0", "1.1")


def _mapping(report):
    return report["mapping-collection"]["mappings"][0]


def test_no_change_is_a_valid_complete_mapping(example_catalog):
    report = _report(example_catalog, example_catalog)
    mapping = _mapping(report)
    assert [(m["relationship"], m["sources"][0]["id-ref"]) for m in mapping["maps"]] == [
        ("unchanged", "ex-1.1"), ("unchanged", "ex-1.2"), ("unchanged", "ex-1.3")]
    assert "target-gap-summary" not in mapping
    assert change.self_validate(report) == []


def test_additions_only_is_valid(example_catalog):
    new = copy.deepcopy(example_catalog)
    new["catalog"]["groups"][0]["controls"].append(
        {"id": "ex-1.4", "title": "New", "props": [{"name": "source-chapter", "value": "1.4"}],
         "parts": [{"name": "statement", "prose": "New."}]})
    report = _report(example_catalog, new)
    assert _mapping(report)["target-gap-summary"]["unmapped-controls"] == [{"with-ids": ["ex-1.4"]}]
    assert {m["relationship"] for m in _mapping(report)["maps"]} == {"unchanged"}
    assert change.self_validate(report) == []


def test_an_old_state_without_controls_is_an_input_error(example_catalog):
    empty = copy.deepcopy(example_catalog)
    empty["catalog"]["groups"][0]["controls"] = []
    with pytest.raises(change.EmptySource):
        _report(empty, example_catalog)


def test_self_validation_reports_an_invalid_report(example_catalog):
    report = _report(example_catalog, example_catalog)
    _mapping(report)["maps"][0]["relationship"] = "not-a-category"
    problems = change.self_validate(report)
    assert any(p.startswith("OSCAL4Rail pass:") for p in problems)


def _cli(repo, *args):
    return subprocess.run([sys.executable, str(repo / "tools" / "change.py"), *args],
                          capture_output=True, text=True)


def test_cli_writes_a_valid_report_and_exits_zero_without_changes(repo, example_catalog, write_yaml, tmp_path):
    cat = write_yaml("c.yaml", example_catalog)
    out = tmp_path / "report.yaml"
    result = _cli(repo, "--from", str(cat), "--to", str(cat), "-o", str(out))
    assert result.returncode == 0, result.stderr
    assert out.exists()


def test_cli_never_exits_zero_after_an_invalid_report(repo, example_catalog, write_yaml, tmp_path):
    # simulate a defect in the classification: the CLI must refuse to write the report
    cat = write_yaml("c.yaml", example_catalog)
    out = tmp_path / "report.yaml"
    script = (
        "import sys, change\n"
        "orig = change.build_mapping\n"
        "def broken(*a, **k):\n"
        "    r = orig(*a, **k)\n"
        "    r['mapping-collection']['mappings'][0]['maps'][0]['relationship'] = 'bogus'\n"
        "    return r\n"
        "change.build_mapping = broken\n"
        f"sys.argv = ['change.py', '--from', {str(cat)!r}, '--to', {str(cat)!r}, '-o', {str(out)!r}]\n"
        "raise SystemExit(change.main())\n"
    )
    result = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True,
                            cwd=repo / "tools")
    assert result.returncode != 0
    assert "fails its own validation" in result.stderr
    assert not out.exists()


def test_cli_rejects_a_deleted_control(repo, example_catalog, write_yaml, tmp_path):
    old = write_yaml("old.yaml", example_catalog)
    new_doc = copy.deepcopy(example_catalog)
    new_doc["catalog"]["groups"][0]["controls"].pop()
    new = write_yaml("new.yaml", new_doc)
    out = tmp_path / "report.yaml"
    result = _cli(repo, "--from", str(old), "--to", str(new), "-o", str(out))
    assert result.returncode != 0 and "ex-1.3" in result.stderr
    assert not out.exists()
