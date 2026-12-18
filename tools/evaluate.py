#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""OSCAL4Rail reference evaluator (Layer 4): which rules apply, and what is open.

Answers the deterministic questions of the Assessment Layer
(docs/reference/assessment-format.md, sections 1 and 8):

  evaluate.py applies --rules R --context X           which rules apply in this context
  evaluate.py status  --rules R --context X --result A what is satisfied, not satisfied, open
  evaluate.py profile --rules R --context X -o P      the generated profile A (ADR-021 D2)

Two outcomes per rule: it applies or it does not. A rule applies if it is in force
(no status, reported as lifecycle `current`, or lifecycle `deprecated`; ADR-022, ADR-025)
and its `applies-when` evaluates to
true; a rule without `applies-when` applies when in force. The context must be complete:
every dimension an in-force rule reads with context('...') has a value; otherwise the
input is rejected with the names of the missing dimensions and nothing is written.

The evaluator reads and computes; it does not act. It records no verdict of its own,
changes no artifact, and reports nothing about the quality of the rule-set: if a rule
cannot be computed (a parameter without a value at the evaluation date, a comparison that
cannot work), it stops with a technical error. Output is YAML and reproducible: the same
inputs give the same output. Standard library plus PyYAML; the expression grammar is
Metapath Subset v1 (tools/metapath_subset.py).
"""
from __future__ import annotations

import argparse
import json
import hashlib
import os
import re
import sys
import uuid as _uuid
from pathlib import Path

import yaml

import metapath_subset
from o4r_common import O4R_NS, AmbiguousScalarError, iter_controls, load_document, pinned_oscal_version

# A rule without status is in force and reported as `current` (ADR-025 D3, D7); `deprecated` still binds.
CURRENT = "current"
IN_FORCE = (CURRENT, "deprecated")
_ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_UUID_NS = _uuid.uuid5(_uuid.NAMESPACE_URL, O4R_NS + "/evaluate")


class EvaluationError(ValueError):
    """A technical error: the input cannot be evaluated. No result is written."""


class IncompleteContext(EvaluationError):
    """The context does not supply every dimension the rule-set reads (#105)."""

    def __init__(self, missing: list[str]):
        self.missing = missing
        super().__init__("incomplete context: no value for the dimension(s) " + ", ".join(missing)
                         + " (read by the rule-set with context('...'))")


# --- inputs -------------------------------------------------------------------------

def _load(path: Path, root: str) -> dict:
    try:
        doc = load_document(path)
    except (OSError, ValueError, yaml.YAMLError, AmbiguousScalarError) as exc:
        raise EvaluationError(f"cannot read {path}: {exc}") from None
    if not isinstance(doc, dict) or root not in doc:
        raise EvaluationError(f"{path} is not a {root}")
    return doc[root]


def load_context(path: Path) -> tuple[dict, str, dict]:
    """Return (dimensions, evaluation date, context document) of a context file (section 8.1).

    A risk class of a profile basis is expanded into its dimensions and, as a dimension
    named like its scale, the bound value (ADR-021 D7).
    """
    ctx = _load(path, "context")
    dims = dict(ctx.get("dimensions") or {})
    date = str(ctx.get("evaluation-date") or "")
    if not _ISO_DATE.match(date):
        raise EvaluationError(f"{path}: evaluation-date must be an ISO date (YYYY-MM-DD), found '{date}'")
    if ctx.get("risk-class") is not None:
        basis = _load(path.parent / str(ctx.get("profile-basis") or ""), "profile-basis")
        cls = next((c for c in (basis.get("risk-classes") or {}).get("classes") or []
                    if c.get("id") == ctx["risk-class"]), None)
        if cls is None:
            raise EvaluationError(f"risk class '{ctx['risk-class']}' is not a class of the profile basis")
        derived = dict(cls.get("dimensions") or {})
        derived[cls["binds-to"]["scale"]] = cls["binds-to"]["value"]
        for name, value in derived.items():
            if name in dims and dims[name] != value:
                raise EvaluationError(f"dimension '{name}' is '{dims[name]}' in the context but '{value}' "
                                      f"in the risk class '{cls['id']}'")
            dims[name] = value
    return dims, date, ctx


# --- expressions --------------------------------------------------------------------

def _param_value(rule_set: dict, name: str, date: str):
    param = next((p for p in rule_set.get("parameters") or [] if p.get("id") == name), None)
    if param is None:
        raise EvaluationError(f"param('{name}') is not declared in rule-set.parameters")
    if "values" in param:
        dated = sorted((str(v["from"]), v["value"]) for v in param["values"] if str(v["from"]) <= date)
        if not dated:
            raise EvaluationError(f"param('{name}') has no value at the evaluation date {date}")
        return dated[-1][1]
    if "value" in param:
        return param["value"]
    raise EvaluationError(f"param('{name}') has no value")


class _Evaluator:
    def __init__(self, rule_set: dict, dims: dict, date: str):
        self.rule_set = rule_set
        self.dims = dims
        self.date = date
        self.scales = ((rule_set.get("vocabularies") or {}).get("ordinal-scales") or {})

    def operand(self, node):
        kind, value = node
        if kind == "context":
            if value not in self.dims:
                raise IncompleteContext([value])
            return self.dims[value], value
        if kind == "param":
            return _param_value(self.rule_set, value, self.date), value
        return value, None

    def compare(self, op, left, right):
        (a, a_name), (b, b_name) = left, right
        scale_name = next((n for n in (a_name, b_name) if n in self.scales), None)
        if scale_name is not None:
            scale = self.scales[scale_name]
            for v in (a, b):
                if v not in scale:
                    raise EvaluationError(f"'{v}' is not a value of the ordinal scale '{scale_name}' "
                                          f"({', '.join(scale)})")
            a, b = scale.index(a), scale.index(b)
        elif isinstance(a, bool) or isinstance(b, bool):
            if type(a) is not type(b) or op not in ("=", "!="):
                raise EvaluationError(f"cannot compare {a!r} {op} {b!r}")
        elif isinstance(a, (int, float)) and isinstance(b, (int, float)):
            pass
        elif isinstance(a, str) and isinstance(b, str):
            if op not in ("=", "!=") and not (_ISO_DATE.match(a) and _ISO_DATE.match(b)):
                raise EvaluationError(f"cannot order the strings {a!r} {op} {b!r} without a declared "
                                      "ordinal scale or ISO dates")
        else:
            raise EvaluationError(f"cannot compare {a!r} {op} {b!r} (different types)")
        return {"=": a == b, "!=": a != b, "<": a < b, "<=": a <= b, ">": a > b, ">=": a >= b}[op]

    def eval(self, node) -> bool:
        kind = node[0]
        if kind == "or":
            return any(self.eval(n) for n in node[1])
        if kind == "and":
            return all(self.eval(n) for n in node[1])
        if kind == "not":
            return not self.eval(node[1])
        if kind == "cmp":
            return self.compare(node[1], self.operand(node[2]), self.operand(node[3]))
        if kind == "in":
            value, _ = self.operand(node[2])
            member = value in node[3]
            return member if node[1] == "=" else not member
        raise EvaluationError(f"unknown syntax node {kind!r}")  # pragma: no cover - parser guarantees


# --- applies ------------------------------------------------------------------------

def _lifecycle(rule_set: dict, rule: dict) -> str | None:
    """The lifecycle of a rule: `current` without status, else the axis of its status label."""
    if rule.get("status") is None:
        return CURRENT
    binding = ((rule_set.get("vocabularies") or {}).get("status") or {}).get(rule.get("status")) or {}
    return binding.get("lifecycle")


def applies(rule_set: dict, dims: dict, date: str) -> list[dict]:
    """Evaluate every rule: does it apply in this context? (Two outcomes per rule.)"""
    in_force = [r for r in rule_set.get("rules") or [] if _lifecycle(rule_set, r) in IN_FORCE]
    read = set()
    for rule in in_force:
        expression = (rule.get("applies-when") or {}).get("expression")
        if expression is not None:
            lint = metapath_subset.lint(expression)
            if lint.errors:
                raise EvaluationError(f"rule {rule.get('rule-id')}: {lint.errors[0]}")
            read |= set(lint.context_refs)
    missing = sorted(read - set(dims))
    if missing:
        raise IncompleteContext(missing)
    evaluator = _Evaluator(rule_set, dims, date)
    out = []
    for rule in sorted(rule_set.get("rules") or [], key=lambda r: str(r.get("rule-id"))):
        lifecycle = _lifecycle(rule_set, rule)
        entry = {"rule-id": rule.get("rule-id"), "control-id": rule.get("control-id"), "lifecycle": lifecycle}
        expression = (rule.get("applies-when") or {}).get("expression")
        if lifecycle not in IN_FORCE:
            entry.update({"applies": False, "decided-by": "lifecycle"})
        elif expression is None:
            entry.update({"applies": True, "decided-by": "in force, no applies-when"})
        else:
            try:
                value = evaluator.eval(metapath_subset.parse(expression))
            except EvaluationError as exc:
                raise EvaluationError(f"rule {rule.get('rule-id')}: {exc}") from None
            entry.update({"applies": value, "decided-by": "applies-when", "expression": expression})
        out.append(entry)
    return out


# --- status -------------------------------------------------------------------------

STATUS_ORDER = ("satisfied", "partially-satisfied", "not-satisfied", "not-applicable", "open")


def status(evaluated: list[dict], result_doc: dict) -> dict:
    """For each applicable rule: the assessor's verdict from the result, or `open`.

    The verdict is read from the findings (compliance-level, ADR-020); nothing is judged.
    A finding names its control with the O4R prop control-id and, if several rules
    govern one control, the rule with rule-id.
    """
    verdicts: dict[tuple, str] = {}
    for result in result_doc.get("results") or []:
        for finding in result.get("findings") or []:
            props = {p.get("name"): p.get("value") for p in finding.get("props") or [] if p.get("ns") == O4R_NS}
            if props.get("control-id") and props.get("compliance-level"):
                verdicts[(props["control-id"], props.get("rule-id"))] = props["compliance-level"]
    rules = []
    for entry in evaluated:
        if not entry["applies"]:
            continue
        level = verdicts.get((entry["control-id"], entry["rule-id"]),
                             verdicts.get((entry["control-id"], None), "open"))
        rules.append({"rule-id": entry["rule-id"], "control-id": entry["control-id"], "status": level})
    summary = {key: sum(1 for r in rules if r["status"] == key) for key in STATUS_ORDER}
    summary["applicable"] = len(rules)
    summary["all-satisfied"] = all(r["status"] in ("satisfied", "not-applicable") for r in rules)
    return {"rules": rules, "summary": summary}


# --- profile A (ADR-021 D2) ---------------------------------------------------------

def _p(name, value, **extra):
    return {"name": name, "ns": O4R_NS, **extra, "value": str(value)}


def generate_profile(rule_set: dict, rules_path: Path, dims: dict, date: str, ctx: dict,
                     context_path: Path, out_path: Path) -> dict:
    """The generated profile A for one complete context (deterministic)."""
    evaluated = applies(rule_set, dims, date)
    selected = [e for e in evaluated if e["applies"]]
    base = out_path.parent
    rules_href = os.path.relpath(rules_path.resolve(), base.resolve())
    catalog_path = (rules_path.parent / rule_set["catalog-ref"]["href"]).resolve()
    catalog_href = os.path.relpath(catalog_path, base.resolve())
    controls = {c["id"] for c in iter_controls(load_document(catalog_path))}
    for e in selected:
        if e["control-id"] not in controls:
            raise EvaluationError(f"rule {e['rule-id']}: control '{e['control-id']}' is not in the catalog")
    digest = hashlib.sha256(json.dumps([rule_set, dims, date], sort_keys=True, default=str).encode()).hexdigest()
    props = [_p("profile-kind", "generated"), _p("rule-set-href", rules_href),
             _p("rule-set-version", (rule_set.get("metadata") or {}).get("version")),
             _p("evaluation-date", date)]
    if ctx.get("risk-class") is not None:
        props.append(_p("risk-class", ctx["risk-class"]))
    props += [_p("context", dims[d], **{"class": d}) for d in sorted(dims)]
    meta = {
        "title": f"Generated profile A: {(rule_set.get('metadata') or {}).get('title', 'rule-set')}, "
                 f"context {', '.join(f'{d}={dims[d]}' for d in sorted(dims))}",
        "last-modified": (rule_set.get("metadata") or {}).get("last-modified"),
        "version": (rule_set.get("metadata") or {}).get("version"),
        "oscal-version": pinned_oscal_version(),
        "props": props,
    }
    if ctx.get("profile-basis"):
        basis_href = os.path.relpath((context_path.parent / ctx["profile-basis"]).resolve(), base.resolve())
        meta["links"] = [{"href": basis_href, "rel": "profile-basis"}]
    meta["remarks"] = ("Generated by tools/evaluate.py profile (ADR-021 D2); never edited by hand. "
                       "Regenerate it when the rule-set or the context changes.")
    vocab = (rule_set.get("vocabularies") or {}).get("modality") or {}
    by_id = {r["rule-id"]: r for r in rule_set.get("rules") or []}
    alters = []
    for e in sorted(selected, key=lambda x: (x["control-id"], x["rule-id"])):
        rule = by_id[e["rule-id"]]
        axes = vocab.get(rule.get("modality")) or {}
        classification = [
            _p("rule-id", rule["rule-id"]), _p("modality", rule.get("modality")),
            _p("binding", str(axes.get("binding")).lower()), _p("rank", axes.get("rank")),
            _p("polarity", axes.get("polarity")), _p("tailorable", str(bool(rule.get("tailorable", False))).lower()),
        ]
        # a deprecated rule is in force but will be withdrawn: the profile says so (profile-projection.md 3.3)
        if e["lifecycle"] == "deprecated":
            classification.append(_p("lifecycle", "deprecated"))
        alters.append({"control-id": e["control-id"], "adds": [{"position": "ending", "props": classification}]})
    if not selected:
        raise EvaluationError("no rule applies in this context; a NIST profile must select at least one control")
    return {"profile": {
        "uuid": str(_uuid.uuid5(_UUID_NS, digest)),
        "metadata": meta,
        "imports": [{"href": catalog_href, "include-controls": [
            {"with-ids": sorted({e["control-id"] for e in selected})}]}],
        "merge": {"as-is": True},
        "modify": {"alters": alters},
    }}


# --- CLI ----------------------------------------------------------------------------

def _dump(doc: dict) -> str:
    return yaml.safe_dump(doc, sort_keys=False, allow_unicode=True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="OSCAL4Rail reference evaluator (Layer 4).")
    sub = ap.add_subparsers(dest="command", required=True)
    for name, text in (("applies", "which rules apply in the context"),
                       ("status", "satisfied / not satisfied / open per applicable rule"),
                       ("profile", "write the generated profile A for the context (ADR-021)")):
        p = sub.add_parser(name, help=text)
        p.add_argument("--rules", required=True, help="the rule-set (YAML)")
        p.add_argument("--context", required=True, help="the context file (assessment-format.md 8.1)")
        if name == "status":
            p.add_argument("--result", required=True, help="the assessment result (YAML)")
        p.add_argument("-o", "--output", required=(name == "profile"), help="write YAML here (default: stdout)")
    args = ap.parse_args(argv)
    try:
        rules_path, context_path = Path(args.rules), Path(args.context)
        rule_set = _load(rules_path, "rule-set")
        dims, date, ctx = load_context(context_path)
        if args.command == "applies":
            doc = {"applies": {"rule-set": args.rules, "evaluation-date": date,
                               "context": {d: dims[d] for d in sorted(dims)},
                               "rules": applies(rule_set, dims, date)}}
        elif args.command == "status":
            report = status(applies(rule_set, dims, date), _load(Path(args.result), "assessment-results"))
            doc = {"status": {"rule-set": args.rules, "result": args.result, "evaluation-date": date,
                              "context": {d: dims[d] for d in sorted(dims)}, **report}}
        else:
            doc = generate_profile(rule_set, rules_path, dims, date, ctx, context_path, Path(args.output))
    except EvaluationError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    text = _dump(doc)
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
