# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""Check the names of props and parts against the closed NIST name lists (ADR-023 D4).

The lists are generated from the pinned NIST metaschema (`tools/extract_nist_names.py`,
`schemas/nist/name-lists.json`); nothing is typed in here. A prop or part whose `ns` is absent
or the NIST namespace must carry a name that an applicable NIST list allows.

Scope, stated in every report: only these closed name lists are checked. The other metaschema
constraints, and the name constraints with a complex target, are not evaluated here.

Combination rule: where several lists apply to the same props (the list of the assembly, the list
a parent states for it, and the generic list of the property assembly), a name is allowed if any
of them allows it. A prop without a list of its own is held to the generic list. Checked once
against `oscal-cli` (ADR-023 D6, result); the combination itself is not verified further, and it can
only miss a violation, never invent one.

Dependencies: Python 3.10+ standard library only.
"""
from __future__ import annotations

import json
from pathlib import Path

NIST_NS = "http://csrc.nist.gov/ns/oscal"
TABLE_PATH = Path(__file__).resolve().parent.parent / "schemas" / "nist" / "name-lists.json"

# JSON key of the container -> XML element name used in the target of a constraint
_KIND_KEY = {"prop": "props", "part": "parts"}


def load_table(path: Path = TABLE_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def scope_statement(table: dict) -> str:
    """What the check covers and what it does not (shown in the report)."""
    c = table["constraints"]
    total = sum(c["in-modules"].values())
    return (f"checked: {c['name-lists-enforced']} closed name lists of the NIST metaschema "
            f"(OSCAL {table['oscal_version']}); not checked: the other {total - c['name-lists-enforced']} "
            f"of {total} metaschema constraints and {len(table['not-covered'])} name constraints with a "
            f"complex target")


def _allowed(table: dict, definitions: set[str], kind: str, extra: dict) -> set[str] | None:
    """The union of the names allowed for `kind` of an object of these definitions. For a prop
    without a list of its own this is the generic list of the property assembly (`marking`), as
    `oscal-cli` applies it (ADR-023, result of the cross-check). For a part without a list it is
    None: NIST states no generic list for parts, so nothing is checked."""
    names: set[str] = set()
    found = False
    for entry in table["lists"]:
        if entry["kind"] == kind and not entry["path"] and entry["definition"] in definitions:
            names.update(entry["names"])
            found = True
    names.update(extra.get(kind, ()))
    found = found or bool(extra.get(kind))
    if kind == "prop":
        for entry in table["generic"]:
            names.update(entry["names"])
        return names
    return names if found else None


def _child_by_path(obj: dict, path: list[str]):
    """Follow `metadata/prop`-style path segments (all but the last) to the child object."""
    current = obj
    for segment in path:
        current = current.get(segment) if isinstance(current, dict) else None
        if current is None:
            return None
    return current


def check(data: dict, table: dict) -> list[str]:
    """Return one finding per prop or part whose name no applicable NIST list allows."""
    findings: list[str] = []
    keys = {k: set(v) for k, v in table["keys"].items()}
    roots = table["roots"]
    by_definition_path = [e for e in table["lists"] if e["path"]]

    def visit(obj: dict, definitions: set[str], where: str, extra: dict) -> None:
        for kind in ("prop", "part"):
            allowed = _allowed(table, definitions, kind, extra)
            items = obj.get(_KIND_KEY[kind])
            if allowed is None or not isinstance(items, list):
                continue
            for index, item in enumerate(items):
                if not isinstance(item, dict):
                    continue
                if item.get("ns") not in (None, NIST_NS):
                    continue
                name = item.get("name")
                if name not in allowed:
                    findings.append(
                        f"{where}.{_KIND_KEY[kind]}[{index}]: {kind} name '{name}' is not allowed without an ns "
                        f"for {'/'.join(sorted(definitions))} (NIST allows: {', '.join(sorted(allowed))}); "
                        f"use a name NIST defines or put the {kind} under an ns")
        # names a parent states for a child path (catalog: metadata/prop)
        child_extra: dict[int, dict] = {}
        for entry in by_definition_path:
            if entry["definition"] in definitions:
                child = _child_by_path(obj, entry["path"])
                if isinstance(child, dict):
                    child_extra.setdefault(id(child), {}).setdefault(entry["kind"], set()).update(entry["names"])
        for key, value in obj.items():
            child_definitions = keys.get(key)
            if not child_definitions:
                continue
            children = value if isinstance(value, list) else [value]
            for index, child in enumerate(children):
                if isinstance(child, dict):
                    suffix = f"[{index}]" if isinstance(value, list) else ""
                    visit(child, child_definitions, f"{where}.{key}{suffix}", child_extra.get(id(child), {}))

    for root_key, root_definition in roots.items():
        body = data.get(root_key)
        if isinstance(body, dict):
            visit(body, {root_definition}, root_key, {})
    return findings
