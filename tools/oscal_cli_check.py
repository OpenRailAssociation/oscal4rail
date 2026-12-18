# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""Check the NIST OSCAL models of the repository with the NIST `oscal-cli` (ADR-027).

The JSON schemas of NIST do not encode the metaschema constraints (allowed values,
cardinality, index checks). `oscal-cli validate` checks them. This tool runs it over the
artifacts that are NIST OSCAL models and adds two things the CLI does not provide:

1. **Known upstream findings.** A finding that is a defect of the NIST metaschema itself is
   registered in `docs/upstream-findings.yaml` (constraint id, models, upstream issue, reason).
   A registered finding is reported as `known` and does not fail the check. Everything else
   fails. A registered entry that no longer matches any finding fails as `unused`, so an exception is
   removed as soon as upstream is fixed or the pinned version changes.
2. **YAML, JSON, XML roundtrip.** `roundtrip` converts every model YAML -> JSON -> XML -> YAML
   with `oscal-cli convert` and compares the result with the source structurally (ADR-012),
   after the documented normalizations (see NORMALIZATIONS). Any other difference fails.

A finding of level WARNING is printed and counted but does not fail the check (ADR-027 D4).
ERROR and FATAL always fail.

Artifacts that are not NIST OSCAL models (rule-set, change report, mapping collection, ...)
are not known to `oscal-cli`. They are listed as `not checked` and are covered by the
OSCAL4Rail schemas (`tools/validate.py`), never silently dropped.

Usage:
    python3 tools/oscal_cli_check.py [--oscal-cli PATH] [--registry PATH] validate FILE...
    python3 tools/oscal_cli_check.py [--oscal-cli PATH] roundtrip FILE...

`--oscal-cli` defaults to the environment variable OSCAL_CLI, then to `oscal-cli` on PATH.
Exit code 0 = no unknown finding; 1 = at least one unknown finding, unused registry entry or roundtrip
difference; 2 = the CLI or the registry cannot be used.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_REGISTRY = REPO_ROOT / "docs" / "upstream-findings.yaml"

# Root elements of the NIST OSCAL models that `oscal-cli` validates and converts.
NIST_MODELS = frozenset({
    "catalog", "profile", "component-definition", "system-security-plan",
    "assessment-plan", "assessment-results", "plan-of-action-and-milestones",
})

ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")
# A finding line: `[LEVEL] [location] <constraint-id>: <message>`. A constraint without an id prints
# `[LEVEL] [location] <message>`; such a finding has no constraint and can never be registered.
FINDING_RE = re.compile(r"^\[(?P<level>[A-Z]+)\]\s+\[(?P<location>[^\]]*)\]\s+(?P<rest>.*)$")
CONSTRAINT_RE = re.compile(r"^(?P<constraint>[A-Za-z0-9._-]+):\s*(?P<message>.*)$")
REGISTRY_FIELDS = ("constraint", "models", "upstream", "registered", "oscal-cli", "reason")


class SetupError(Exception):
    """The CLI or the registry cannot be used (exit code 2)."""


@dataclass(frozen=True)
class Finding:
    level: str
    location: str
    constraint: str | None   # None: not a metaschema constraint (schema or format error)
    message: str


# --- registry --------------------------------------------------------------------------

def load_registry(path: Path) -> list[dict]:
    """Read the known upstream findings. Every entry names all required fields."""
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError) as exc:
        raise SetupError(f"cannot read the registry {path}: {exc}") from exc
    entries = data.get("findings") or []
    seen: set[tuple[str, str]] = set()
    for i, entry in enumerate(entries):
        missing = [f for f in REGISTRY_FIELDS if not entry.get(f)]
        if missing:
            raise SetupError(f"registry entry {i} lacks: {', '.join(missing)}")
        if not isinstance(entry["models"], list) or not set(entry["models"]) <= NIST_MODELS:
            raise SetupError(f"registry entry {entry['constraint']}: 'models' must list NIST models "
                             f"({', '.join(sorted(NIST_MODELS))})")
        for model in entry["models"]:
            key = (entry["constraint"], model)
            if key in seen:
                raise SetupError(f"registry entry {entry['constraint']} for {model} is listed twice")
            seen.add(key)
    return entries


def is_known(finding: Finding, model: str, registry: list[dict]) -> dict | None:
    """The registry entry that covers the finding, or None. Only an exact constraint id of a
    metaschema constraint can be registered; schema errors never can."""
    if finding.constraint is None:
        return None
    for entry in registry:
        if entry["constraint"] == finding.constraint and model in entry["models"]:
            return entry
    return None


# --- CLI output ------------------------------------------------------------------------

def parse_output(text: str) -> list[Finding]:
    """The findings of one `oscal-cli validate` run. An invalid file without any parsable
    finding yields one finding without a constraint, so that it can never pass."""
    findings: list[Finding] = []
    lines = [ANSI_RE.sub("", line).strip() for line in text.splitlines()]
    for line in lines:
        m = FINDING_RE.match(line)
        if m:
            c = CONSTRAINT_RE.match(m["rest"])
            findings.append(Finding(m["level"], m["location"], c["constraint"], c["message"]) if c
                            else Finding(m["level"], m["location"], None, m["rest"]))
        elif line.startswith("FATAL:"):
            findings.append(Finding("FATAL", "", None, line[len("FATAL:"):].strip()))
    valid = any(line.endswith(" is valid.") for line in lines)
    if not findings and not valid:
        detail = next((line for line in reversed(lines) if line), "no output")
        findings.append(Finding("ERROR", "", None, detail))
    return findings


def run_cli(cli: str, args: list[str]) -> subprocess.CompletedProcess:
    try:
        return subprocess.run([cli, *args], capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise SetupError(f"cannot run {cli}: {exc}") from exc


def resolve_cli(explicit: str | None) -> str:
    cli = explicit or os.environ.get("OSCAL_CLI") or "oscal-cli"
    if shutil.which(cli) is None and not Path(cli).is_file():
        raise SetupError(f"oscal-cli not found ({cli}); set --oscal-cli or OSCAL_CLI")
    return cli


# --- models ----------------------------------------------------------------------------

def model_of(path: Path) -> str | None:
    """The root element of the artifact if it is a NIST OSCAL model, else None."""
    text = path.read_text(encoding="utf-8")
    try:
        data = json.loads(text) if path.suffix == ".json" else yaml.load(text, Loader=yaml.BaseLoader)
    except (json.JSONDecodeError, yaml.YAMLError):
        return None
    if isinstance(data, dict) and len(data) == 1:
        root = next(iter(data))
        return root if root in NIST_MODELS else None
    return None


# The conversion of `oscal-cli` drops default values and changes markup text in the XML export.
# These are the only differences the roundtrip accepts (ADR-027 D5); everything else fails. The
# converted files are therefore not a verbatim source: the YAML is (ADR-012).
NORMALIZATIONS = (
    "typographic quotes: straight ' and \" in markup come back as the curly characters",
    "markup escape: a `>` in markup comes back as `\\>` (for example `->` as `-\\>`)",
    "default values: `position: ending` of an alter's `adds` is omitted (default of the metaschema)",
)
_QUOTES = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"'})


def normalize(value, parent: str = ""):
    """Both sides of the roundtrip comparison are reduced by NORMALIZATIONS."""
    if isinstance(value, dict):
        return {k: normalize(v, k) for k, v in value.items()
                if not (parent == "adds" and k == "position" and v == "ending")}
    if isinstance(value, list):
        return [normalize(v, parent) for v in value]
    if isinstance(value, str):
        return value.translate(_QUOTES).replace("\\>", ">")
    return value


def first_difference(a, b, path: str = "") -> str | None:
    """The first structural difference of two parsed documents, or None if they are equal."""
    if type(a) is not type(b):
        return f"{path or '/'}: type {type(a).__name__} against {type(b).__name__}"
    if isinstance(a, dict):
        for key in sorted(set(a) | set(b)):
            if key not in a:
                return f"{path}/{key}: only in the roundtrip result"
            if key not in b:
                return f"{path}/{key}: lost in the roundtrip"
            diff = first_difference(a[key], b[key], f"{path}/{key}")
            if diff:
                return diff
        return None
    if isinstance(a, list):
        if len(a) != len(b):
            return f"{path}: {len(a)} items against {len(b)}"
        for i, (x, y) in enumerate(zip(a, b)):
            diff = first_difference(x, y, f"{path}[{i}]")
            if diff:
                return diff
        return None
    return None if a == b else f"{path}: {a!r} against {b!r}"


def load_plain(path: Path):
    """Parse YAML without type resolution, so that a timestamp stays the string it was written as."""
    return yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)


# --- commands --------------------------------------------------------------------------

def cmd_validate(cli: str, files: list[Path], registry: list[dict], out=sys.stdout) -> int:
    failures = 0
    warnings = 0
    used: set[tuple[str, str]] = set()
    checked, skipped = 0, []
    known_count = 0
    for path in files:
        model = model_of(path)
        if model is None:
            skipped.append(path)
            continue
        checked += 1
        proc = run_cli(cli, ["validate", str(path)])
        unknown = []
        for finding in parse_output(proc.stdout + "\n" + proc.stderr):
            entry = is_known(finding, model, registry)
            if entry:
                used.add((entry["constraint"], model))
                known_count += 1
                print(f"known   {path}  {finding.constraint}  ({entry['upstream']})", file=out)
            else:
                unknown.append(finding)
        failing = [f for f in unknown if f.level != "WARNING"]
        for finding in unknown:
            label = "FAIL   " if finding in failing else "warning"
            print(f"{label} {path}  [{finding.level}] {finding.constraint or '-'} "
                  f"{finding.location} {finding.message}"[:400], file=out)
        warnings += len(unknown) - len(failing)
        if failing:
            failures += 1
        else:
            print(f"ok      {path}", file=out)
    unused = [(e["constraint"], m) for e in registry for m in e["models"] if (e["constraint"], m) not in used]
    for constraint, model in unused:
        print(f"UNUSED  registry entry {constraint} for {model} matched no finding; remove it "
              f"(upstream fixed or version changed)", file=out)
    for path in skipped:
        print(f"not checked  {path}  (not a NIST OSCAL model; covered by tools/validate.py)", file=out)
    print(f"summary: {checked} checked, {failures} failed, {warnings} warning(s), "
          f"{known_count} known upstream finding(s), {len(unused)} unused registry entr(y/ies), "
          f"{len(skipped)} not checked", file=out)
    return 1 if failures or unused else 0


def cmd_roundtrip(cli: str, files: list[Path], out=sys.stdout) -> int:
    failures = 0
    checked = 0
    with tempfile.TemporaryDirectory(prefix="o4r-roundtrip-") as tmp:
        for n, path in enumerate(files):
            if model_of(path) is None:
                print(f"not checked  {path}  (not a NIST OSCAL model)", file=out)
                continue
            checked += 1
            work = Path(tmp) / str(n)
            work.mkdir()
            steps = [("json", path, work / "a.json"), ("xml", work / "a.json", work / "b.xml"),
                     ("yaml", work / "b.xml", work / "c.yaml")]
            error = None
            for fmt, src, dst in steps:
                proc = run_cli(cli, ["convert", f"--to={fmt}", "--overwrite", str(src), str(dst)])
                if proc.returncode != 0 or not dst.is_file():
                    error = f"convert to {fmt} failed: {ANSI_RE.sub('', proc.stdout + proc.stderr).strip()[-200:]}"
                    break
            if error is None:
                error = first_difference(normalize(load_plain(path)), normalize(load_plain(work / "c.yaml")))
            if error:
                failures += 1
                print(f"FAIL    {path}  {error}", file=out)
            else:
                print(f"ok      {path}", file=out)
    print(f"summary: {checked} roundtrip(s), {failures} failed", file=out)
    return 1 if failures else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--oscal-cli", help="path of the oscal-cli executable (default: $OSCAL_CLI, then PATH)")
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY, help="known upstream findings")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("validate", "roundtrip"):
        sub.add_parser(name).add_argument("files", nargs="+", type=Path)
    args = parser.parse_args(argv)
    try:
        cli = resolve_cli(args.oscal_cli)
        if args.command == "validate":
            return cmd_validate(cli, args.files, load_registry(args.registry))
        return cmd_roundtrip(cli, args.files)
    except SetupError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
