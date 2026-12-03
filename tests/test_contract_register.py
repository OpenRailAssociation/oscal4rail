# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""The contract register traces every MUST clause to enforcement and test (#78)."""
import check_contract_register as register_check
import o4r_common


def _world(tmp_path, spec_text, entries):
    (tmp_path / "docs" / "reference").mkdir(parents=True)
    (tmp_path / "docs" / "adr").mkdir(parents=True)
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_x.py").write_text("def test_real():\n    pass\n", encoding="utf-8")
    (tmp_path / "docs" / "reference" / "spec.md").write_text(spec_text, encoding="utf-8")
    return register_check.find_problems(tmp_path, {"contract-register": {"clauses": entries}})


def _entry(**overrides):
    entry = {"id": "X-01", "source": "docs/reference/spec.md", "clause": "A rule MUST hold",
             "enforced-by": "a tool", "status": "enforced", "tests": ["tests/test_x.py::test_real"]}
    entry.update(overrides)
    return {k: v for k, v in entry.items() if v is not None}


def test_the_repository_register_is_consistent(repo):
    assert register_check.find_problems(repo, o4r_common.load_document(register_check.REGISTER)) == []


def test_a_consistent_register_passes(tmp_path):
    assert _world(tmp_path, "Intro.\n\nA rule MUST hold. Other text.\n", [_entry()]) == []


def test_a_must_clause_without_entry_is_reported(tmp_path):
    problems = _world(tmp_path, "A rule MUST hold.\n\nAnother rule MUST NOT break.\n", [_entry()])
    assert any("MUST clause without a register entry" in p and "Another rule" in p for p in problems)


def test_a_stale_entry_is_reported(tmp_path):
    problems = _world(tmp_path, "Nothing normative here.\n", [_entry()])
    assert any("clause not found" in p for p in problems)


def test_a_missing_test_is_reported(tmp_path):
    problems = _world(tmp_path, "A rule MUST hold.\n", [_entry(tests=["tests/test_x.py::test_missing"])])
    assert any("does not exist" in p for p in problems)


def test_an_enforced_clause_needs_a_test(tmp_path):
    problems = _world(tmp_path, "A rule MUST hold.\n", [_entry(tests=None)])
    assert any("needs at least one test" in p for p in problems)


def test_a_not_enforced_clause_must_be_marked_in_its_source_and_have_an_issue(tmp_path):
    entry = _entry(status="not-enforced", tests=None)
    problems = _world(tmp_path, "A rule MUST hold.\n", [entry])
    assert any("needs an issue" in p for p in problems)
    assert any("does not mark the clause" in p for p in problems)
    marked = _world(tmp_path / "b", "A rule MUST hold (*not yet enforced*, entry X-01).\n",
                    [_entry(status="not-enforced", tests=None, issue="#1")])
    assert marked == []


def test_an_unknown_status_is_reported(tmp_path):
    problems = _world(tmp_path, "A rule MUST hold.\n", [_entry(status="done")])
    assert any("status 'done'" in p for p in problems)
