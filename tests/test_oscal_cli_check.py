# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""tools/oscal_cli_check.py: known upstream findings, warning policy, XML roundtrip (ADR-027).

The tests replace `run_cli`, so they need neither Java nor `oscal-cli`.
"""
import io
import json
import subprocess

import pytest
import yaml

import oscal_cli_check as occ

CONSTRAINT = "oscal-assesment-part-objective-cardinality"
ERROR_LINE = f"[ERROR] [/assessment-results/results/0] {CONSTRAINT}: The cardinality '0' is below the minimum."
WARNING_LINE = "[WARNING] [/profile/back-matter/resources/0] oscal-x-warning: should have an rlink."


def entry(constraint=CONSTRAINT, models=("assessment-results",)):
    return {"constraint": constraint, "models": list(models), "upstream": "https://example.org/issue/1",
            "registered": "2026-12-18", "oscal-cli": "3.2.0", "reason": "defect of the metaschema"}


def proc(stdout="", returncode=0):
    return subprocess.CompletedProcess([], returncode, stdout, "")


def write_model(tmp_path, name="a.yaml", root="assessment-results"):
    path = tmp_path / name
    path.write_text(yaml.safe_dump({root: {"uuid": "1"}}), encoding="utf-8")
    return path


def fake_validate(monkeypatch, *lines, valid=False):
    text = "\n".join(lines) + ("\nThe file 'x' is valid." if valid else "\nThe file 'x' is invalid.")
    monkeypatch.setattr(occ, "run_cli", lambda cli, args: proc(text))


def validate(files, registry):
    out = io.StringIO()
    return occ.cmd_validate("oscal-cli", files, registry, out=out), out.getvalue()


# --- parsing ---------------------------------------------------------------------------

def test_a_constraint_finding_is_parsed_without_colour_codes():
    findings = occ.parse_output("\x1b[1;31m" + ERROR_LINE + "\x1b[m\nThe file 'x' is invalid.")
    assert [(f.level, f.constraint, f.location) for f in findings] == [
        ("ERROR", CONSTRAINT, "/assessment-results/results/0")]


def test_a_schema_error_has_no_constraint_and_can_never_be_registered():
    findings = occ.parse_output("FATAL: [CRITICAL] [#] #: required key [catalog] not found")
    assert findings[0].constraint is None
    assert occ.is_known(findings[0], "catalog", [entry(models=("catalog",))]) is None


def test_a_constraint_without_an_id_is_a_finding_without_constraint():
    line = "[ERROR] [/catalog/groups/0/controls/0/props/0/name] Value 'x' doesn't match one of 'label, sort-id'"
    findings = occ.parse_output(line + "\nThe file 'x' is invalid.")
    assert [(f.level, f.constraint) for f in findings] == [("ERROR", None)]


def test_a_finding_without_an_id_is_not_hidden_by_a_registered_one_in_the_same_file(tmp_path, monkeypatch):
    fake_validate(monkeypatch, ERROR_LINE, "[ERROR] [/assessment-results/x] Value 'y' doesn't match one of 'a, b'")
    code, text = validate([write_model(tmp_path)], [entry()])
    assert code == 1 and "known" in text and "FAIL" in text


def test_an_invalid_file_without_a_parsable_finding_still_fails():
    findings = occ.parse_output("Validating 'x' as YAML.\nUnrecognized JSON field name: rule-set")
    assert len(findings) == 1 and findings[0].constraint is None


def test_a_valid_file_has_no_findings():
    assert occ.parse_output("Validating 'x' as YAML.\nThe file 'file:/x.yaml' is valid.") == []


# --- registry --------------------------------------------------------------------------

def test_the_registry_of_the_repository_is_well_formed(repo):
    entries = occ.load_registry(repo / "docs" / "upstream-findings.yaml")
    assert entries and all(e["upstream"].startswith("https://") for e in entries)


@pytest.mark.parametrize("change,message", [
    ({"reason": ""}, "lacks: reason"),
    ({"models": ["rule-set"]}, "must list NIST models"),
])
def test_a_registry_entry_needs_all_fields_and_a_nist_model(tmp_path, change, message):
    path = tmp_path / "r.yaml"
    path.write_text(yaml.safe_dump({"findings": [{**entry(), **change}]}), encoding="utf-8")
    with pytest.raises(occ.SetupError, match=message):
        occ.load_registry(path)


# --- validate: known, unknown, unused, warning ------------------------------------------

def test_a_registered_finding_is_known_and_does_not_fail(tmp_path, monkeypatch):
    fake_validate(monkeypatch, ERROR_LINE)
    code, text = validate([write_model(tmp_path)], [entry()])
    assert code == 0 and "known" in text and "1 known upstream" in text


def test_an_unregistered_finding_fails(tmp_path, monkeypatch):
    fake_validate(monkeypatch, ERROR_LINE)
    code, text = validate([write_model(tmp_path)], [])
    assert code == 1 and "FAIL" in text


def test_a_registration_covers_only_its_own_model(tmp_path, monkeypatch):
    fake_validate(monkeypatch, ERROR_LINE)
    code, _ = validate([write_model(tmp_path, root="catalog")], [entry(models=("assessment-results",))])
    assert code == 1


def test_a_registration_covers_only_its_own_constraint(tmp_path, monkeypatch):
    fake_validate(monkeypatch, ERROR_LINE.replace(CONSTRAINT, "another-constraint"))
    code, _ = validate([write_model(tmp_path)], [entry()])
    assert code == 1


def test_a_registered_entry_that_no_longer_matches_is_unused_and_fails(tmp_path, monkeypatch):
    fake_validate(monkeypatch, valid=True)
    code, text = validate([write_model(tmp_path)], [entry()])
    assert code == 1 and "UNUSED" in text


def test_a_warning_is_printed_and_counted_but_does_not_fail(tmp_path, monkeypatch):
    fake_validate(monkeypatch, WARNING_LINE, valid=True)
    code, text = validate([write_model(tmp_path, root="profile")], [])
    assert code == 0 and "warning" in text and "1 warning(s)" in text


def test_an_error_next_to_a_warning_still_fails(tmp_path, monkeypatch):
    fake_validate(monkeypatch, WARNING_LINE, ERROR_LINE)
    code, _ = validate([write_model(tmp_path)], [])
    assert code == 1


def test_an_artifact_that_is_no_nist_model_is_listed_and_not_run(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(occ, "run_cli", lambda cli, args: calls.append(args) or proc())
    code, text = validate([write_model(tmp_path, root="rule-set")], [])
    assert code == 0 and calls == [] and "not checked" in text


# --- roundtrip -------------------------------------------------------------------------

def fake_convert(monkeypatch, result):
    """The conversion chain returns `result` (a function of the source document) as final YAML."""
    state = {}

    def run(cli, args):
        fmt = args[1].removeprefix("--to=")
        src, dst = args[3], args[4]
        if fmt == "json":
            state["doc"] = yaml.load(open(src, encoding="utf-8"), Loader=yaml.BaseLoader)
            open(dst, "w", encoding="utf-8").write(json.dumps(state["doc"]))
        elif fmt == "xml":
            open(dst, "w", encoding="utf-8").write("<xml/>")
        else:
            open(dst, "w", encoding="utf-8").write(yaml.safe_dump(result(state["doc"])))
        return proc()

    monkeypatch.setattr(occ, "run_cli", run)


def roundtrip(files):
    out = io.StringIO()
    return occ.cmd_roundtrip("oscal-cli", files, out=out), out.getvalue()


def write_catalog(tmp_path, body):
    path = tmp_path / "c.yaml"
    path.write_text(yaml.safe_dump({"catalog": body}), encoding="utf-8")
    return path


def test_an_identical_roundtrip_passes(tmp_path, monkeypatch):
    fake_convert(monkeypatch, lambda doc: doc)
    code, _ = roundtrip([write_catalog(tmp_path, {"uuid": "1", "title": "A"})])
    assert code == 0


def test_the_documented_normalizations_are_accepted(tmp_path, monkeypatch):
    body = {"uuid": "1", "remarks": "the 'x' -> \"y\"", "modify": {"alters": [{"adds": [{"position": "ending", "title": "t"}]}]}}

    def converted(doc):
        out = json.loads(json.dumps(doc))
        out["catalog"]["remarks"] = "the \u2018x\u2019 -\\> \u201cy\u201d"
        del out["catalog"]["modify"]["alters"][0]["adds"][0]["position"]
        return out

    fake_convert(monkeypatch, converted)
    code, text = roundtrip([write_catalog(tmp_path, body)])
    assert code == 0, text


@pytest.mark.parametrize("change,message", [
    (lambda d: d["catalog"].update(title="B"), "/catalog/title"),                      # changed word
    (lambda d: d["catalog"].pop("title"), "lost in the roundtrip"),                    # lost field
    (lambda d: d["catalog"].update(extra="x"), "only in the roundtrip result"),        # added field
    (lambda d: d["catalog"].update(items=["a"]), "items against"),                     # changed list
])
def test_any_other_difference_fails_on_a_broken_fixture(tmp_path, monkeypatch, change, message):
    def broken(doc):
        out = json.loads(json.dumps(doc))
        change(out)
        return out

    body = {"uuid": "1", "title": "A", "items": ["a", "b"]}
    fake_convert(monkeypatch, broken)
    code, text = roundtrip([write_catalog(tmp_path, body)])
    assert code == 1 and message in text


def test_a_failed_conversion_fails_the_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr(occ, "run_cli", lambda cli, args: proc("boom", returncode=1))
    code, text = roundtrip([write_catalog(tmp_path, {"uuid": "1"})])
    assert code == 1 and "convert to json failed" in text


def test_the_normalization_never_hides_a_changed_word():
    assert occ.first_difference(occ.normalize({"a": "it\u2019s fine"}), occ.normalize({"a": "it's fine"})) is None
    assert occ.first_difference(occ.normalize({"a": "must"}), occ.normalize({"a": "may"})) is not None
