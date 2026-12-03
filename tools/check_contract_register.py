#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""Check the contract register (#78): every MUST clause is traced to enforcement and test.

Reads docs/contract-register.yaml and the normative documents (docs/reference/*.md,
docs/adr/ADR-*.md). Fails if

- a sentence with MUST in a normative document has no register entry (the entry's
  `clause` is a verbatim excerpt of that sentence, whitespace normalised);
- an entry's clause is no longer in its source (stale entry);
- an entry has an unknown status, or `enforced` / `partial` without tests;
- a test an entry names does not exist (file and function);
- a `not-enforced` entry has no `issue`, or its source does not mark the clause with the
  entry id (the spec text says the clause is not yet enforced).

Usage: python3 tools/check_contract_register.py      exit 0 = consistent, 1 = findings
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from o4r_common import REPO_ROOT, load_document

REGISTER = REPO_ROOT / "docs" / "contract-register.yaml"
STATUSES = {"enforced", "partial", "not-enforced", "process", "owner"}
KEYS = {"id", "source", "clause", "enforced-by", "status", "tests", "issue", "remarks"}


def _normalise(text: str) -> str:
    return " ".join(text.split())


def must_sentences(text: str) -> list[str]:
    """The sentences of a Markdown document that carry MUST (outside code blocks)."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    out = []
    for paragraph in re.split(r"\n\s*\n", text):
        for sentence in re.split(r"(?<=[.;:])\s+(?=[A-Z*`(\[>])", _normalise(paragraph)):
            if re.search(r"\bMUST\b", sentence):
                out.append(sentence)
    return out


def normative_documents(root: Path) -> list[Path]:
    return sorted((root / "docs" / "reference").glob("*.md")) + sorted((root / "docs" / "adr").glob("ADR-*.md"))


def _test_exists(root: Path, test: str) -> bool:
    file_part, _, name = test.partition("::")
    path = root / file_part
    return bool(name) and path.is_file() and re.search(rf"^def {re.escape(name)}\(", path.read_text(encoding="utf-8"), re.M) is not None


def find_problems(root: Path, register: dict) -> list[str]:
    problems: list[str] = []
    entries = (register.get("contract-register") or {}).get("clauses") or []
    texts = {doc.relative_to(root).as_posix(): doc.read_text(encoding="utf-8") for doc in normative_documents(root)}
    seen_ids: set = set()
    for entry in entries:
        eid = entry.get("id", "?")
        if eid in seen_ids:
            problems.append(f"{eid}: duplicate entry id")
        seen_ids.add(eid)
        unknown = set(entry) - KEYS
        if unknown:
            problems.append(f"{eid}: unknown key(s) {sorted(unknown)}")
        source, clause, status = entry.get("source"), _normalise(str(entry.get("clause", ""))), entry.get("status")
        if source not in texts:
            problems.append(f"{eid}: source '{source}' is not a normative document")
            continue
        if not clause or clause not in _normalise(texts[source]):
            problems.append(f"{eid}: clause not found in {source} (stale entry?)")
        if status not in STATUSES:
            problems.append(f"{eid}: status '{status}' is not one of {sorted(STATUSES)}")
        if status in ("enforced", "partial") and not entry.get("tests"):
            problems.append(f"{eid}: status '{status}' needs at least one test")
        for test in entry.get("tests") or []:
            if not _test_exists(root, test):
                problems.append(f"{eid}: test '{test}' does not exist")
        if status == "not-enforced":
            if not entry.get("issue"):
                problems.append(f"{eid}: a clause that is not enforced needs an issue")
            if eid not in texts[source]:
                problems.append(f"{eid}: {source} does not mark the clause as not yet enforced (entry id missing)")
    for source, text in texts.items():
        covered = [_normalise(str(e.get("clause", ""))) for e in entries if e.get("source") == source]
        for sentence in must_sentences(text):
            if not any(c and c in sentence for c in covered):
                problems.append(f"{source}: MUST clause without a register entry: \"{sentence[:160]}\"")
    return problems


def main() -> int:
    register = load_document(REGISTER)
    problems = find_problems(REPO_ROOT, register)
    count = len((register.get("contract-register") or {}).get("clauses") or [])
    print(f"Checked {count} register entries against {len(normative_documents(REPO_ROOT))} normative documents")
    if problems:
        print("FAIL: the contract register and the documents disagree:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 1
    print("OK: every MUST clause has a register entry with enforcement status and tests.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
