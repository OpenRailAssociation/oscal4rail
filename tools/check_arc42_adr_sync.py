# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""Check that docs/arc42.md and the ADR files under docs/adr/ agree.

Keeps the arc42 architecture documentation in sync with the ADR set
(Single Source of Truth: the ADR files; arc42 §9 is the master index).

For every ADR file it checks the conventions of docs/adr/README.md:

- the ADR has a row in the master table of arc42 §9 (a mention elsewhere in the
  text does not count), and the row links the ADR file;
- the `**Status:**` line of the file is exactly one word of the status vocabulary
  (Proposed, Accepted, Superseded, Deprecated), and the status cell of the row is
  the same word;
- the status is not `Proposed`: merging an ADR accepts it, so `Proposed` exists only
  in an open pull request and fails the check there;
- every relation in the `**Relations:**` line (amends, supersedes, refines and
  their inverses) names an existing ADR, and that ADR states the inverse relation.

Usage:
    python3 tools/check_arc42_adr_sync.py

Exit code 0 = in sync; 1 = at least one finding; 2 = files not found.
No external dependencies (tech-stack principle: minimal, portable, inspectable).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ADR_DIR = REPO_ROOT / "docs" / "adr"
ARC42 = REPO_ROOT / "docs" / "arc42.md"

ADR_FILE_RE = re.compile(r"^ADR-(\d+)-.*\.md$")


def adr_number(filename: str) -> str | None:
    m = ADR_FILE_RE.match(filename)
    return m.group(1) if m else None


# A row of the master table: "| ADR-007 | Title | Status | Date |", the first cell
# optionally a Markdown link.
TABLE_ROW_RE = re.compile(r"^\|\s*\[?ADR-(\d+)\]?(?:\(([^)]*)\))?\s*\|[^|]*\|\s*([^|]*?)\s*\|")
STATUS_LINE_RE = re.compile(r"^\*\*Status:\*\*\s*(.+?)\s*$", re.MULTILINE)
RELATIONS_LINE_RE = re.compile(r"^\*\*Relations:\*\*\s*(.+?)\s*$", re.MULTILINE)
RELATION_RE = re.compile(r"^(amends|amended-by|supersedes|superseded-by|refines|refined-by)\s+\[ADR-(\d+)\]\(([^)]*)\)$")
# An ADR may carry its header as a table ("| **Status** | Proposed |"); the two machine-checked
# fields are read from such a row exactly as from a "**Status:** Proposed" line.
HEADER_ROW_RE = re.compile(r"^\|\s*\*\*(Status|Relations)\*\*\s*\|\s*(.+?)\s*\|\s*$", re.MULTILINE)


def normalise_header(text: str) -> str:
    """Rewrite table header rows for Status and Relations into the "**Key:** value" form."""
    return HEADER_ROW_RE.sub(lambda m: f"**{m.group(1)}:** {m.group(2)}", text)

STATUS_VOCABULARY = {"Proposed", "Accepted", "Superseded", "Deprecated"}
INVERSE = {"amends": "amended-by", "amended-by": "amends", "supersedes": "superseded-by",
           "superseded-by": "supersedes", "refines": "refined-by", "refined-by": "refines"}


def status_keyword(status: str) -> str:
    """The leading word of a status ("Accepted (amended ...)" -> "accepted")."""
    match = re.match(r"[A-Za-z]+", status.strip())
    return match.group(0).lower() if match else ""


def table_rows(arc42_text: str) -> dict[str, tuple[str | None, str]]:
    """ADR number -> (link target or None, status cell), from the master table rows."""
    rows: dict[str, tuple[str | None, str]] = {}
    for line in arc42_text.splitlines():
        match = TABLE_ROW_RE.match(line)
        if match:
            rows.setdefault(match.group(1), (match.group(2), match.group(3)))
    return rows


def table_statuses(arc42_text: str) -> dict[str, str]:
    """ADR number -> status cell, from the master table rows."""
    return {num: status for num, (_, status) in table_rows(arc42_text).items()}


def relations(text: str) -> list[tuple[str, str] | str]:
    """The relations of an ADR: (relation, ADR number), or the raw item if malformed."""
    line = RELATIONS_LINE_RE.search(text)
    if line is None:
        return []
    out: list[tuple[str, str] | str] = []
    for item in (i.strip() for i in line.group(1).split(";")):
        match = RELATION_RE.match(item)
        out.append((match.group(1), match.group(2)) if match else item)
    return out


def find_problems(adr_dir: Path, arc42_text: str) -> tuple[list[str], list[str]]:
    """Return (checked ADR file names, findings)."""
    rows = table_rows(arc42_text)
    checked: list[str] = []
    problems: list[str] = []
    texts: dict[str, tuple[str, str]] = {}
    for path in sorted(adr_dir.glob("ADR-*.md")):
        num = adr_number(path.name)
        if num is not None:
            texts[num] = (path.name, normalise_header(path.read_text(encoding="utf-8")))
    for num, (name, text) in texts.items():
        checked.append(name)
        declared = STATUS_LINE_RE.search(text)
        if declared is None:
            problems.append(f"{name}: no '**Status:**' line in the ADR file")
        elif declared.group(1) not in STATUS_VOCABULARY:
            problems.append(
                f"{name}: status '{declared.group(1)}' is not one word of "
                f"{sorted(STATUS_VOCABULARY)}; put explanations into a '**Status note:**' line")
        elif declared.group(1) == "Proposed":
            problems.append(
                f"{name}: status 'Proposed'; merging an ADR accepts it, so an ADR on main is "
                f"'Accepted' (see docs/adr/README.md)")
        for rel in relations(text):
            if isinstance(rel, str):
                problems.append(f"{name}: malformed relation '{rel}' (see docs/adr/README.md)")
                continue
            kind, other = rel
            if other not in texts:
                problems.append(f"{name}: relation '{kind} ADR-{other}' names no ADR file")
            elif (INVERSE[kind], num) not in relations(texts[other][1]):
                problems.append(f"{name}: '{kind} ADR-{other}' has no inverse "
                                f"'{INVERSE[kind]} ADR-{num}' in {texts[other][0]}")
        if num not in rows:
            problems.append(f"{name}: no row in the master table of arc42.md §9")
            continue
        link, cell = rows[num]
        if link is None or Path(link).name != name:
            problems.append(f"{name}: the master table row does not link the ADR file")
        if declared is not None and status_keyword(declared.group(1)) != status_keyword(cell):
            problems.append(
                f"{name}: status differs: ADR file says '{declared.group(1)}', "
                f"arc42.md table says '{cell}'")
    return checked, problems


def main() -> int:
    if not ADR_DIR.is_dir():
        print(f"ERROR: ADR directory not found: {ADR_DIR}", file=sys.stderr)
        return 2
    if not ARC42.is_file():
        print(f"ERROR: arc42 not found: {ARC42}", file=sys.stderr)
        return 2

    checked, problems = find_problems(ADR_DIR, ARC42.read_text(encoding="utf-8"))

    print(f"Checked {len(checked)} ADR file(s) against {ARC42.relative_to(REPO_ROOT)}")
    if problems:
        print("FAIL: arc42.md and the ADR files disagree:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        print(
            "\nThe ADR files are the source of truth: update the master table in "
            "arc42.md §9 (Architecture Decisions).",
            file=sys.stderr,
        )
        return 1

    print("OK: every ADR has a row in the arc42.md master table with a matching status.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
