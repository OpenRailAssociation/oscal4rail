#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""Extract the closed name lists of the NIST metaschema (ADR-023 D3).

NIST restricts the names of props and parts without an `ns` (or with the NIST namespace) by
`allowed-values` constraints that carry no `allow-other`. A JSON schema cannot express them, so
`tools/validate.py` would not see them. This script reads the resolved metaschema modules pinned in
`schemas/nist/manifest.json` (ADR-008, ADR-023 D2) and writes the lists to
`schemas/nist/name-lists.json`, together with the JSON key of each assembly, the root elements,
the SHA-256 of every source and what it could not cover.

It never types a NIST name: a new pinned OSCAL version changes the table by regeneration.

Usage:
    python3 tools/extract_nist_names.py           # write schemas/nist/name-lists.json
    python3 tools/extract_nist_names.py --check   # fail if the checked-in table differs (CI)

Dependencies: Python 3.10+ standard library only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET  # the modules are hash-pinned release assets, not untrusted input
from pathlib import Path

NIST_DIR = Path(__file__).resolve().parent.parent / "schemas" / "nist"
MANIFEST = NIST_DIR / "manifest.json"
MODULES_DIR = NIST_DIR / "metaschema"
TABLE = NIST_DIR / "name-lists.json"

M = "{http://csrc.nist.gov/ns/oscal/metaschema/1.0}"
NIST_NS_TEST = "has-oscal-namespace('http://csrc.nist.gov/ns/oscal')"
# `prop[...]/@name`, `part[...]/@name`, `metadata/prop[...]/@name`: a direct list of the
# defining assembly or of one named child path. Anything else is reported as not covered.
TARGET_RE = re.compile(
    r"^(?P<path>(?:[A-Za-z][A-Za-z0-9-]*/)*)(?P<kind>prop|part)\["
    + re.escape(NIST_NS_TEST) + r"\]/@name$")
GENERIC_PROP_TARGET = f".[{NIST_NS_TEST}]/@name"
# `.//part[...]/@name`: a list for every descendant. Its names also hold for the direct children,
# so they are added to the direct list; the deeper levels stay not covered (ADR-023 D6, result).
DESCENDANT_RE = re.compile(r"^\.//(?P<kind>prop|part)\[" + re.escape(NIST_NS_TEST) + r"\]/@name$")
CONSTRAINT_TAGS = ("allowed-values", "matches", "expect", "has-cardinality", "is-unique", "index", "index-has-key")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _local(tag: str) -> str:
    return tag.replace(M, "")


def _children_with_json_keys(root: ET.Element) -> list[tuple[str, str]]:
    """(JSON key, assembly name) of every assembly occurrence in the module."""
    out: list[tuple[str, str]] = []
    for el in root.iter():
        tag = _local(el.tag)
        if tag == "assembly":
            name = el.get("ref")
        elif tag == "define-assembly" and el in _NESTED:
            name = el.get("name")
        else:
            continue
        if not name:
            continue
        group = el.find(M + "group-as")
        key = group.get("name") if group is not None else (el.get("use-name") or name)
        out.append((key, name))
    return out


_NESTED: set[ET.Element] = set()


def _mark_nested(root: ET.Element) -> None:
    """The define-assembly elements below the top level (they occur as a child with a JSON key)."""
    _NESTED.clear()
    top = set(root.findall(M + "define-assembly"))
    for el in root.iter(M + "define-assembly"):
        if el not in top:
            _NESTED.add(el)


def extract(manifest: dict, modules_dir: Path) -> dict:
    """Build the table from the modules of the manifest; raises on a missing or changed module."""
    expected = manifest["oscal_version"]
    sources: dict[str, str] = {}
    lists: list[dict] = []
    generic: list[dict] = []
    not_covered: list[dict] = []
    keys: dict[str, set[str]] = {}
    roots: dict[str, str] = {}
    totals = {tag: 0 for tag in CONSTRAINT_TAGS}
    name_lists_read = 0

    for name, entry in sorted(manifest["metaschema"].items()):
        path = modules_dir / entry["asset"]
        if not path.is_file():
            raise FileNotFoundError(f"{path} is not fetched (python3 tools/fetch_oscal_schemas.py)")
        digest = _sha256(path)
        if digest != entry["sha256"]:
            raise ValueError(f"{path.name}: checksum differs from the manifest")
        sources[entry["asset"]] = digest
        root = ET.parse(path).getroot()
        version = root.findtext(M + "schema-version")
        if version != expected:
            raise ValueError(f"{path.name}: schema-version {version!r}, pinned {expected!r}")
        _mark_nested(root)
        for constraint in root.iter(M + "constraint"):
            for el in constraint:
                if _local(el.tag) in totals:
                    totals[_local(el.tag)] += 1

        for key, assembly in _children_with_json_keys(root):
            keys.setdefault(key, set()).add(assembly)
        for definition in root.findall(M + "define-assembly"):
            root_name = definition.find(M + "root-name")
            if root_name is not None and root_name.text:
                roots[root_name.text] = definition.get("name")

        for definition in root.iter(M + "define-assembly"):
            for constraint in definition.findall(M + "constraint"):
                for el in constraint:
                    tag = _local(el.tag)
                    if tag != "allowed-values":
                        continue
                    target = el.get("target", "")
                    cid = el.get("id") or f"{definition.get('name')}:{target}"
                    if NIST_NS_TEST not in target or not target.rstrip().endswith("/@name"):
                        continue
                    base = {"id": cid, "module": entry["asset"], "definition": definition.get("name")}
                    names = sorted({e.get("value") for e in el.findall(M + "enum") if e.get("value")})
                    if el.get("allow-other") == "yes":
                        not_covered.append({**base, "target": target, "reason": "open list (allow-other)"})
                        continue
                    if target == GENERIC_PROP_TARGET:
                        generic.append({**base, "kind": "prop", "names": names})
                        name_lists_read += 1
                        continue
                    descendant = DESCENDANT_RE.match(target)
                    if descendant is not None:
                        lists.append({**base, "kind": descendant.group("kind"), "path": [], "names": names})
                        name_lists_read += 1
                        not_covered.append({**base, "target": target,
                                            "reason": "descendant path: applied to the direct children only; "
                                                      "deeper levels are not checked"})
                        continue
                    match = TARGET_RE.match(target)
                    if match is None:
                        not_covered.append({**base, "target": target,
                                            "reason": "target is not a direct prop or part list (predicate or descendant path)"})
                        continue
                    path_keys = [seg for seg in match.group("path").split("/") if seg]
                    lists.append({**base, "kind": match.group("kind"), "path": path_keys, "names": names})
                    name_lists_read += 1

    return {
        "_comment": ("GENERATED by tools/extract_nist_names.py from the resolved NIST metaschema modules pinned in "
                     "manifest.json (ADR-023). Do not edit; a version bump regenerates it."),
        "oscal_version": expected,
        "sources": dict(sorted(sources.items())),
        "roots": dict(sorted(roots.items())),
        "keys": {k: sorted(v) for k, v in sorted(keys.items())},
        "lists": sorted(lists, key=lambda e: (e["definition"], e["kind"], e["path"], e["id"])),
        "generic": sorted(generic, key=lambda e: e["id"]),
        "not-covered": sorted(not_covered, key=lambda e: e["id"]),
        "constraints": {"in-modules": dict(sorted(totals.items())), "name-lists-enforced": name_lists_read},
    }


def render(table: dict) -> str:
    return json.dumps(table, indent=2, ensure_ascii=False) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract the closed NIST name lists (ADR-023).")
    parser.add_argument("--check", action="store_true", help="fail if the checked-in table differs (CI)")
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    try:
        text = render(extract(manifest, MODULES_DIR))
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    if args.check:
        if not TABLE.is_file() or TABLE.read_text(encoding="utf-8") != text:
            print(f"FAIL: {TABLE.relative_to(NIST_DIR.parent.parent)} is not up to date; "
                  "run python3 tools/extract_nist_names.py and review the diff", file=sys.stderr)
            return 1
        print(f"OK: {TABLE.name} matches the pinned metaschema modules (oscal {manifest['oscal_version']}).")
        return 0
    TABLE.write_text(text, encoding="utf-8")
    print(f"Wrote {TABLE.relative_to(NIST_DIR.parent.parent)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
