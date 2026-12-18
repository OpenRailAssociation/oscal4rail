#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""OSCAL4Rail Change Impact — reference CLI (MVP).

Compares two states of the same rule catalog and emits an OSCAL `mapping-collection`
(the change report, ADR-019) that validates both against the NIST OSCAL Mapping schema
and the OSCAL4Rail change constraints.

This is the executable reference / MVP proof that the method is deterministic. It
INTERPRETS (classifies per the documented method) and SELF-VALIDATES the format. It does
NOT act: no notification, no downstream write, no agent trigger (ADR-019 D4/D6). The
systemic meaning of a change ("what does it mean for MY system") is the consumer's, not
the framework's.

Input (ADR-019 D2, Git core + file fallback):
  tools/change <base-ref> <head-ref> <catalog-path>      # Git-native (git show)
  tools/change --from <file> --to <file>                 # file fallback (VCS-less)
Optional L2 (enables the rule lifecycle and strength):
  --rules-from <file|ref:path> --rules-to <file|ref:path>

Method: docs/reference/change-format.md section 4. The compared fields (4.1), the
categories and their precedence (4.2) and the derivation (4.3 to 4.5) are implemented
here and nowhere else. A control id that disappears is an error (ADR-022); every control
present in both states is one map, `unchanged` if no compared field changed (ADR-019 D7).

Output is reproducible: the same inputs give byte-identical reports. UUIDs are derived
from the inputs (UUID v5), and `last-modified` is taken from the new catalog state.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import uuid as _uuid
from dataclasses import dataclass, field
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML required: pip install pyyaml")

from o4r_common import O4R_CHANGE_NS, O4R_NS, AmbiguousScalarError, iter_controls, load_document, load_text, pinned_oscal_version


# The default OSCAL namespace of a prop without `ns`.
NIST_OSCAL_NS = "http://csrc.nist.gov/ns/oscal"

# Namespace for the UUID v5 of report elements (derived from the change namespace).
_UUID_NS = _uuid.uuid5(_uuid.NAMESPACE_URL, O4R_CHANGE_NS)


# --- errors (helpers raise; only main() exits) ----------------------------------------

class ChangeError(ValueError):
    """An input the change report cannot represent; no report is written."""


class InputError(ChangeError):
    """An input cannot be read (file, Git ref, YAML)."""


class DuplicateControlId(ChangeError):
    """A catalog state declares the same control id more than once."""


class MissingControl(ChangeError):
    """A control id of the old state is missing from the new state (ADR-022, Decision point 6)."""


class EmptySource(ChangeError):
    """The old state has no control, so no complete version mapping can be built (ADR-019 D7)."""


class InvalidReport(ChangeError):
    """The report the CLI built fails its own validation; it is not written."""


# --- loading: git ref or file ---------------------------------------------------------

def _load_file(path: str) -> dict:
    try:
        return load_document(Path(path))
    except (OSError, ValueError, yaml.YAMLError) as exc:
        raise InputError(f"cannot read {path}: {exc}") from None


def _load_git(ref: str, path: str) -> dict:
    raw = subprocess.run(["git", "show", f"{ref}:{path}"], capture_output=True, text=True)
    if raw.returncode != 0:
        raise InputError(f"git show {ref}:{path} failed: {raw.stderr.strip()}")
    try:
        return load_text(raw.stdout, source=f"{ref}:{path}")
    except (ValueError, yaml.YAMLError) as exc:
        raise InputError(f"cannot read {ref}:{path}: {exc}") from None


# --- the compared fields (change-format.md section 4.1) -------------------------------

def _controls(catalog_doc: dict, label: str = "the catalog") -> dict[str, dict]:
    """Index every control of the catalog by id, at any depth (shared traversal).

    The index is keyed by the stable control id, not by position: a control that
    moves to another group keeps its id and is therefore not an existence change.
    """
    out: dict[str, dict] = {}
    for c in iter_controls(catalog_doc):
        cid = c["id"]
        if cid in out:
            raise DuplicateControlId(f"duplicate control id '{cid}' in {label}")
        out[cid] = c
    return out


def _control_status(control: dict) -> str | None:
    """The NIST control prop `status` (default OSCAL namespace), or None if the control is current."""
    for p in control.get("props") or []:
        if p.get("name") == "status" and p.get("ns", NIST_OSCAL_NS) == NIST_OSCAL_NS:
            return p.get("value")
    return None


def _control_successor(control: dict) -> str | None:
    """The successor named by a `superseded-by` link on the control (catalog-format.md 7.1)."""
    for link in control.get("links") or []:
        if link.get("rel") == "superseded-by":
            return str(link.get("href", "")).lstrip("#") or None
    return None


def _part_form(part: dict):
    """A comparable form of a part: name, language props, prose, sub-parts (recursive)."""
    languages = tuple(sorted(str(p.get("value")) for p in part.get("props") or []
                             if p.get("name") == "language"))
    return (part.get("name"), languages, part.get("prose"),
            tuple(_part_form(sub) for sub in part.get("parts") or []))


def _statement(control: dict):
    """Every statement part with its sub-parts and languages, in document order."""
    return tuple(_part_form(p) for p in control.get("parts") or [] if p.get("name") == "statement")


def _applicability(control: dict) -> dict[str, tuple[str, ...]]:
    """The applicability matrix: context class -> obligation value(s)."""
    matrix: dict[str, list[str]] = {}
    for p in control.get("props") or []:
        if p.get("name") == "applicability":
            matrix.setdefault(str(p.get("class")), []).append(str(p.get("value")))
    return {cls: tuple(sorted(values)) for cls, values in matrix.items()}


@dataclass(frozen=True)
class RuleSet:
    """The parts of a rule-set the change layer reads: rules and the declared semantics axes."""

    rules_by_control: dict[str, dict[str, dict]]
    modality: dict
    status: dict

    @classmethod
    def from_document(cls, doc: dict | None) -> "RuleSet | None":
        if not doc:
            return None
        rs = doc.get("rule-set") or {}
        by_control: dict[str, dict[str, dict]] = {}
        for rule in rs.get("rules") or []:
            by_control.setdefault(rule.get("control-id"), {})[rule.get("rule-id")] = rule
        vocab = rs.get("vocabularies") or {}
        return cls(by_control, vocab.get("modality") or {}, vocab.get("status") or {})

    def rules_of(self, cid: str) -> dict[str, dict]:
        return self.rules_by_control.get(cid, {})

    def lifecycle(self, rule: dict) -> dict:
        """The lifecycle binding of a rule; a rule without status is current (ADR-025 D3, D7)."""
        if rule.get("status") is None:
            return {"lifecycle": CURRENT}
        return self.status.get(rule.get("status"), {})

    def strength(self, rule: dict) -> dict:
        return self.modality.get(rule.get("modality"), {}) if rule.get("modality") is not None else {}


@dataclass
class Classification:
    """The result for one control present in both states."""

    category: str
    dimension: str | None = None
    props: list[dict] = field(default_factory=list)


# --- classification (change-format.md sections 4.2 to 4.5) ----------------------------

# A missing status is recorded as `current` on every level: catalog, control, rule (ADR-025 D7).
CURRENT = "current"
_LIFECYCLE_CATEGORY = {
    CURRENT: "activated", "experimental": "experimental",
    "deprecated": "deprecated", "superseded": "superseded", "withdrawn": "withdrawn",
}


def _p(name: str, value, ns: str = O4R_CHANGE_NS) -> dict:
    """A prop of the change report. The change vocabulary lives under the change namespace, the
    core props (`o4r-artifact`, `catalog-version`) under the base namespace (ADR-024 D2): NIST
    allows only `marking` without an ns on a prop of a mapping (ADR-023)."""
    return {"name": name, "ns": ns, "value": str(value)}


def _catalog_lifecycle(cat: dict) -> str:
    """The catalog's `lifecycle-status` (OSCAL4Rail ns), `current` without it (ADR-025 D2, D7)."""
    for p in ((cat.get("catalog") or {}).get("metadata") or {}).get("props") or []:
        if isinstance(p, dict) and p.get("name") == "lifecycle-status" and p.get("ns") in (None, O4R_NS):
            return str(p.get("value"))
    return CURRENT


def _findings(*, old_control: dict, new_control: dict,
              old_rules: RuleSet | None, new_rules: RuleSet | None, cid: str) -> list[tuple]:
    """Every changed field of one control, in the precedence of change-format.md 4.2.

    Each finding is (changed-field, category, dimension, props).
    """
    found: list[tuple] = []
    have_l2 = old_rules is not None and new_rules is not None
    rules_o = old_rules.rules_of(cid) if have_l2 else {}
    rules_n = new_rules.rules_of(cid) if have_l2 else {}
    common = sorted(set(rules_o) & set(rules_n))

    # 1. rule lifecycle (validity is stated in the rules layer, ADR-022)
    for rid in common:
        lo = old_rules.lifecycle(rules_o[rid]).get("lifecycle")
        binding_n = new_rules.lifecycle(rules_n[rid])
        ln = binding_n.get("lifecycle")
        if lo != ln and ln is not None:
            props = [_p("rule-id", rid), _p("old-lifecycle", lo), _p("new-lifecycle", ln)]
            if ln == "superseded" and binding_n.get("superseded-by"):
                props.append(_p("superseded-by", binding_n["superseded-by"]))
            found.append(("rule.status.lifecycle", _LIFECYCLE_CATEGORY[ln], "lifecycle", props))

    # 2. control lifecycle (L1, NIST prop `status`, no rule-set needed)
    co, cn = _control_status(old_control) or CURRENT, _control_status(new_control) or CURRENT
    if co != cn and cn in _LIFECYCLE_CATEGORY:
        props = [_p("old-lifecycle", co), _p("new-lifecycle", cn)]
        if cn == "superseded" and _control_successor(new_control):
            props.append(_p("superseded-by", _control_successor(new_control)))
        found.append(("control.status", _LIFECYCLE_CATEGORY[cn], "lifecycle", props))

    # 3. strength (L2 modality): polarity first, then rank
    for rid in common:
        ao, an = old_rules.strength(rules_o[rid]), new_rules.strength(rules_n[rid])
        if ao and an and ao.get("polarity") != an.get("polarity"):
            found.append(("rule.modality.polarity", "inverted", "strength",
                          [_p("rule-id", rid), _p("old-polarity", ao.get("polarity")),
                           _p("new-polarity", an.get("polarity"))]))
    for rid in common:
        ao, an = old_rules.strength(rules_o[rid]), new_rules.strength(rules_n[rid])
        ro, rn = ao.get("rank"), an.get("rank")
        if ao and an and ao.get("polarity") == an.get("polarity") and None not in (ro, rn) and ro != rn:
            found.append(("rule.modality.rank", "tightened" if rn < ro else "relaxed", "strength",
                          [_p("rule-id", rid), _p("old-rank", ro), _p("new-rank", rn)]))

    # 4. content: statement, title, applicability, applies-when, rule existence
    if _statement(old_control) != _statement(new_control):
        found.append(("control.statement", "content-changed", "content", []))
    if old_control.get("title") != new_control.get("title"):
        found.append(("control.title", "content-changed", "content", []))
    mo, mn = _applicability(old_control), _applicability(new_control)
    if mo != mn:
        contexts = sorted(cls for cls in set(mo) | set(mn) if mo.get(cls) != mn.get(cls))
        found.append(("control.applicability", "content-changed", "content",
                      [_p("affected-context", cls) for cls in contexts]))
    for rid in common:
        eo = (rules_o[rid].get("applies-when") or {}).get("expression")
        en = (rules_n[rid].get("applies-when") or {}).get("expression")
        if eo != en:
            found.append(("rule.applies-when", "content-changed", "content", [_p("rule-id", rid)]))
    if have_l2 and set(rules_o) != set(rules_n):
        props = [_p("old-rule-id", r) for r in sorted(set(rules_o) - set(rules_n))]
        props += [_p("new-rule-id", r) for r in sorted(set(rules_n) - set(rules_o))]
        found.append(("rule.existence", "content-changed", "content", props))
    return found


def classify(*, cid: str, old_control: dict, new_control: dict,
             old_rules: RuleSet | None = None, new_rules: RuleSet | None = None) -> Classification:
    """Classify one control present in both states (change-format.md 4.2 to 4.6).

    The first changed field in the precedence of 4.2 decides the category; every
    further changed field is listed in an `also-changed` prop. Without both
    rule-sets, the L2 fields are not compared (honest degradation).
    """
    found = _findings(old_control=old_control, new_control=new_control,
                      old_rules=old_rules, new_rules=new_rules, cid=cid)
    if not found:
        return Classification("unchanged")
    changed_field, category, dimension, props = found[0]
    also = [_p("also-changed", f) for f in dict.fromkeys(f[0] for f in found[1:]) if f != changed_field]
    return Classification(category, dimension,
                          [_p("dimension", dimension), _p("changed-field", changed_field)] + props + also)


# --- build the OSCAL mapping-collection -----------------------------------------------

def _digest(*docs) -> str:
    """A stable digest of the inputs, for UUIDs that change exactly when the inputs change."""
    canonical = json.dumps(docs, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _uuid_for(*parts: str) -> str:
    return str(_uuid.uuid5(_UUID_NS, "/".join(parts)))


def build_mapping(old_cat, new_cat, old_rs, new_rs, src_label, tgt_label, src_ver, tgt_ver):
    """Build the change report (an OSCAL mapping-collection) for two catalog states.

    Raises a `ChangeError` for an input the report cannot represent.
    """
    # The report is produced under the pinned OSCAL version (manifest = SSOT, ADR-008).
    oscal_version = pinned_oscal_version()
    if oscal_version is None:
        raise ChangeError("cannot read the pinned OSCAL version from schemas/nist/manifest.json")
    old_ctrls = _controls(old_cat, f"the old catalog state ({src_label})")
    new_ctrls = _controls(new_cat, f"the new catalog state ({tgt_label})")
    if not old_ctrls:
        raise EmptySource(
            f"the old state ({src_label}) has no control; a change report maps every control of the "
            "old state that is still present, and NIST OSCAL requires at least one map (ADR-019 D7)")
    missing = sorted(set(old_ctrls) - set(new_ctrls))
    if missing:
        raise MissingControl(
            f"control id(s) {', '.join(missing)} of the old state ({src_label}) missing from the new "
            f"state ({tgt_label}); a control is retired with the status prop, never deleted (ADR-022)")
    last_modified = (new_cat.get("catalog", {}).get("metadata") or {}).get("last-modified")
    if not last_modified:
        raise ChangeError(f"the new catalog state ({tgt_label}) has no metadata.last-modified")
    old_rules, new_rules = RuleSet.from_document(old_rs), RuleSet.from_document(new_rs)

    digest = _digest(old_cat, new_cat, old_rs, new_rs, src_label, tgt_label)
    maps = []
    for cid in sorted(old_ctrls):
        result = classify(cid=cid, old_control=old_ctrls[cid], new_control=new_ctrls[cid],
                          old_rules=old_rules, new_rules=new_rules)
        entry = {
            "uuid": _uuid_for(digest, "map", cid),
            "ns": O4R_CHANGE_NS,
            "relationship": result.category,
            "sources": [{"type": "control", "id-ref": cid}],
            "targets": [{"type": "control", "id-ref": cid}],
        }
        if result.props:
            entry["props"] = result.props
        maps.append(entry)
    added = sorted(set(new_ctrls) - set(old_ctrls))
    # the catalog's own lifecycle, recorded on both resources; not derived to the controls (ADR-025 D5, D7)
    old_life, new_life = _catalog_lifecycle(old_cat), _catalog_lifecycle(new_cat)
    mapping_props = [_p("o4r-artifact", "change-report", O4R_NS)]
    if old_life != new_life and new_life in _LIFECYCLE_CATEGORY:
        mapping_props.append(_p("catalog-change", _LIFECYCLE_CATEGORY[new_life]))

    mapping = {
        "uuid": _uuid_for(digest, "mapping"),
        "source-resource": {"type": "catalog", "href": src_label,
                            "props": [_p("catalog-version", src_ver or "unknown", O4R_NS), _p("lifecycle", old_life)]},
        "target-resource": {"type": "catalog", "href": tgt_label,
                            "props": [_p("catalog-version", tgt_ver or "unknown", O4R_NS), _p("lifecycle", new_life)]},
        "props": mapping_props,
        "maps": maps,
    }
    if added:
        # an added control is a NIST gap, not a map: a map requires sources AND targets
        mapping["target-gap-summary"] = {
            "uuid": _uuid_for(digest, "target-gap-summary"),
            "unmapped-controls": [{"with-ids": [cid]} for cid in added],
        }
    return {
        "mapping-collection": {
            "uuid": _uuid_for(digest, "mapping-collection"),
            "metadata": {
                "title": f"Change report: {src_label} -> {tgt_label}",
                "last-modified": str(last_modified),
                "version": "1.0.0",
                "oscal-version": oscal_version,
            },
            "provenance": {
                "method": "automation",
                "matching-rationale": "semantic",
                "status": "complete",
                "mapping-description": (
                    "Change report between two versions of the rule catalog, classified "
                    "deterministically from the OSCAL4Rail L2 semantics axis (ADR-019). "
                    "Derived artifact; the catalog is the source of truth."
                ),
            },
            "mappings": [mapping],
        }
    }


def self_validate(report: dict) -> list[str]:
    """Validate a report against the NIST mapping schema and the OSCAL4Rail change schema.

    Returns the error messages of both passes; empty means the report is valid.
    A constraint that could not be evaluated counts as a problem (no silent skip).
    """
    import validate  # local import: validate imports nothing from this module

    nist = validate.NIST_DIR / validate.NIST_SCHEMA_MAP["mapping-collection"]
    o4r = validate.O4R_DIR / validate.O4R_SCHEMA_MAP["change-report"]
    errors = []
    for label, schema in (("NIST", nist), ("OSCAL4Rail", o4r)):
        found, skipped = validate._run_schema(schema, report)
        errors += [f"{label} pass: {e}" for e in found]
        errors += [f"{label} pass: {reason} ({count} value(s))" for reason, count in skipped.items()]
    return errors


def _catalog_version(doc: dict) -> str | None:
    return doc.get("catalog", {}).get("metadata", {}).get("version")


def _summary(report: dict) -> str:
    m0 = report["mapping-collection"]["mappings"][0]
    changed = [m for m in m0.get("maps", []) if m["relationship"] != "unchanged"]
    added = [c["with-ids"][0] for c in m0.get("target-gap-summary", {}).get("unmapped-controls", [])]
    lines = [f"{len(changed) + len(added)} change(s):"]
    for cid in added:
        lines.append(f"  {cid}: added (changed: control-existence)")
    for m in changed:
        cid = m["targets"][0]["id-ref"]
        props = m.get("props", [])
        field_ = next((p["value"] for p in props if p["name"] == "changed-field"), "?")
        also = [p["value"] for p in props if p["name"] == "also-changed"]
        extra = f"; also: {', '.join(also)}" if also else ""
        lines.append(f"  {cid}: {m['relationship']} (changed: {field_}{extra})")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="OSCAL4Rail Change Impact reference CLI (MVP).")
    ap.add_argument("base", nargs="?", help="base git ref (Git-native mode)")
    ap.add_argument("head", nargs="?", help="head git ref (Git-native mode)")
    ap.add_argument("catalog_path", nargs="?", help="catalog path within the repo (Git-native mode)")
    ap.add_argument("--from", dest="from_file", help="old catalog file (file-fallback mode)")
    ap.add_argument("--to", dest="to_file", help="new catalog file (file-fallback mode)")
    ap.add_argument("--rules-from", help="old rule-set (file, or ref:path in Git mode)")
    ap.add_argument("--rules-to", help="new rule-set (file, or ref:path in Git mode)")
    ap.add_argument("-o", "--output", help="write YAML here (default: stdout)")
    ap.add_argument("--summary", action="store_true", help="human-readable summary instead of OSCAL")
    args = ap.parse_args()

    git_mode = bool(args.base and args.head and args.catalog_path)
    file_mode = bool(args.from_file and args.to_file)
    if not (git_mode or file_mode):
        ap.error("provide either '<base> <head> <catalog-path>' (Git) or '--from --to' (file)")
    if bool(args.rules_from) != bool(args.rules_to):
        ap.error("give both --rules-from and --rules-to, or neither")

    try:
        return _run(args, git_mode)
    except (ChangeError, AmbiguousScalarError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


def _run(args, git_mode: bool) -> int:
    if git_mode:
        old_cat = _load_git(args.base, args.catalog_path)
        new_cat = _load_git(args.head, args.catalog_path)
        src_label, tgt_label = f"{args.catalog_path}@{args.base}", f"{args.catalog_path}@{args.head}"
    else:
        old_cat, new_cat = _load_file(args.from_file), _load_file(args.to_file)
        src_label, tgt_label = args.from_file, args.to_file

    def _load_rules(spec):
        if not spec:
            return None
        if git_mode and ":" in spec:
            ref, path = spec.split(":", 1)
            return _load_git(ref, path)
        return _load_file(spec)

    report = build_mapping(
        old_cat, new_cat, _load_rules(args.rules_from), _load_rules(args.rules_to),
        src_label, tgt_label, _catalog_version(old_cat), _catalog_version(new_cat),
    )

    # never emit an invalid report (ADR-019 D5, #72)
    problems = self_validate(report)
    if problems:
        raise InvalidReport("the change report fails its own validation and is not written:\n  "
                            + "\n  ".join(problems))

    if args.summary:
        print(_summary(report))
        return 0

    out = yaml.safe_dump(report, allow_unicode=True, sort_keys=False)
    if args.output:
        Path(args.output).write_text(out, encoding="utf-8")
        print(f"written {args.output}")
    else:
        sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
