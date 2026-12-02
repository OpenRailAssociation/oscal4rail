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
Optional L2 (enables tightened/relaxed/inverted/deprecated/superseded/withdrawn):
  --rules-from <file|ref:path> --rules-to <file|ref:path>

Classification (ADR-019 D3, ADR-022): added from control existence; a control id that
disappears is an error at publication, not a change (no report is written). The control
status (L1, NIST prop `status`) is read without a rule-set; strength and the rule lifecycle
from the L2 semantics axis where a rule-set is present; content-changed otherwise. No
guessing without L2 (honest degradation). Precedence: lifecycle (rule, then control) >
strength > content. The `changed-field` prop names the layer: `control.*` or `rule.*`.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import uuid as _uuid
from datetime import datetime, timezone
from pathlib import Path

from o4r_common import AmbiguousScalarError, load_text

try:
    import yaml
except ImportError:
    sys.exit("PyYAML required: pip install pyyaml")

from o4r_common import iter_controls, load_document, pinned_oscal_version

O4R_CHANGE_NS = "https://oscal4rail.openrail.org/ns/change"


# --- loading: git ref or file ---------------------------------------------------------

def _load_source(spec: str, git_ref: str | None, git_path: str | None) -> dict:
    """Load a YAML/JSON OSCAL doc either from a file (spec) or from git (ref:path)."""
    if git_ref is not None:
        raw = subprocess.run(
            ["git", "show", f"{git_ref}:{git_path}"],
            capture_output=True, text=True,
        )
        if raw.returncode != 0:
            sys.exit(f"git show {git_ref}:{git_path} failed: {raw.stderr.strip()}")
        return load_text(raw.stdout, source=f"{git_ref}:{git_path}")
    return load_document(Path(spec))


# --- model access ---------------------------------------------------------------------

class DuplicateControlId(ValueError):
    """A catalog state declares the same control id more than once."""


class EmptySource(ValueError):
    """The old state has no control, so no complete version mapping can be built (ADR-019 D7)."""


class InvalidReport(ValueError):
    """The report the CLI built fails its own validation; it is not written."""


class MissingControl(ValueError):
    """A control id of the old state is missing from the new state (ADR-022, Decision point 6)."""


# The default OSCAL namespace of a prop without `ns`.
NIST_OSCAL_NS = "http://csrc.nist.gov/ns/oscal"


def _controls(catalog_doc: dict) -> dict[str, dict]:
    """Index every control of the catalog by id, at any depth (shared traversal).

    The index is keyed by the stable control id, not by position: a control that
    moves to another group keeps its id and is therefore not an existence change.
    A duplicate id makes the comparison ambiguous and is an error.
    """
    out: dict[str, dict] = {}
    for c in iter_controls(catalog_doc):
        cid = c["id"]
        if cid in out:
            raise DuplicateControlId(f"duplicate control id '{cid}'")
        out[cid] = c
    return out


def _statement(control: dict) -> str | None:
    for p in control.get("parts", []):
        if p.get("name") == "statement":
            return p.get("prose")
    return None


def _control_status(control: dict) -> str | None:
    """The NIST control prop `status` (default OSCAL namespace), or None if the control is current."""
    for p in control.get("props", []) or []:
        if p.get("name") == "status" and p.get("ns", NIST_OSCAL_NS) == NIST_OSCAL_NS:
            return p.get("value")
    return None


def _control_successor(control: dict) -> str | None:
    """The successor named by a `superseded-by` link on the control (catalog-format.md 7.1)."""
    for link in control.get("links", []) or []:
        if link.get("rel") == "superseded-by":
            return str(link.get("href", "")).lstrip("#") or None
    return None


def _rules(ruleset_doc: dict | None):
    """Return (rules_by_control_id, modality_vocab, status_vocab) or (None, None, None)."""
    if not ruleset_doc:
        return None, None, None
    rs = ruleset_doc.get("rule-set", {})
    by_cid = {r["control-id"]: r for r in rs.get("rules", [])}
    vocab = rs.get("vocabularies", {})
    return by_cid, vocab.get("modality", {}), vocab.get("status", {})


def _axis(label, vocab):
    """Resolve an owner label to its fixed semantics axis dict, or {} if unknown."""
    return vocab.get(label, {}) if label is not None else {}


# --- classification (ADR-019 D3) ------------------------------------------------------

def classify(cid, old_ctrl, new_ctrl, old_rule, new_rule, mod_o, mod_n, st_o, st_n):
    """Return (category, dimension, props) for one control-level change.

    Precedence: lifecycle (rule, then control) > strength > content.
    Honest degradation: without L2, only added, the control lifecycle and content-changed.
    A control missing from the new state is not classified here; it is an error at
    publication (ADR-022), raised by `build_mapping`.
    """
    props: list[dict] = []

    # existence (one-sided; the new state only)
    if old_ctrl is None and new_ctrl is not None:
        props.append({"name": "changed-field", "value": "control-existence"})
        return "added", "existence", props

    have_l2 = old_rule is not None and new_rule is not None

    # lifecycle (highest precedence) — needs L2 status axis
    if have_l2:
        lo = _axis(old_rule.get("status"), st_o).get("lifecycle")
        ln = _axis(new_rule.get("status"), st_n).get("lifecycle")
        if lo != ln and ln is not None:
            props += [{"name": "changed-field", "value": "rule.status.lifecycle"},
                      {"name": "old-lifecycle", "value": str(lo)},
                      {"name": "new-lifecycle", "value": str(ln)}]
            if ln == "deprecated":
                return "deprecated", "lifecycle", props
            if ln == "superseded":
                # `superseded-by` lives on the status binding, not on the rule
                # (rules schema: $defs/status-binding; `rule` forbids extra keys).
                sb = _axis(new_rule.get("status"), st_n).get("superseded-by", "")
                if sb:
                    props.append({"name": "superseded-by", "value": sb})
                return "superseded", "lifecycle", props
            if ln == "withdrawn":
                return "withdrawn", "lifecycle", props

    # control lifecycle (L1) — the NIST control prop `status`, read without a rule-set
    co, cn = _control_status(old_ctrl), _control_status(new_ctrl)
    if co != cn and cn in ("deprecated", "superseded", "withdrawn"):
        props += [{"name": "changed-field", "value": "control.status"},
                  {"name": "old-lifecycle", "value": str(co or "current")},
                  {"name": "new-lifecycle", "value": cn}]
        if cn == "superseded":
            successor = _control_successor(new_ctrl)
            if successor:
                props.append({"name": "superseded-by", "value": successor})
        return cn, "lifecycle", props

    # strength — needs L2 modality axis
    if have_l2:
        ao = _axis(old_rule.get("modality"), mod_o)
        an = _axis(new_rule.get("modality"), mod_n)
        if ao and an:
            if ao.get("polarity") != an.get("polarity"):
                props += [{"name": "changed-field", "value": "rule.modality.polarity"},
                          {"name": "old-polarity", "value": str(ao.get("polarity"))},
                          {"name": "new-polarity", "value": str(an.get("polarity"))}]
                return "inverted", "strength", props
            ro, rn = ao.get("rank"), an.get("rank")
            if ro is not None and rn is not None and ro != rn:
                props += [{"name": "changed-field", "value": "rule.modality.rank"},
                          {"name": "old-rank", "value": str(ro)},
                          {"name": "new-rank", "value": str(rn)}]
                # lower rank = stronger
                return ("tightened" if rn < ro else "relaxed"), "strength", props

    # content fallback (statement changed, or no L2 to decide strength/lifecycle)
    so = _statement(old_ctrl) if old_ctrl else None
    sn = _statement(new_ctrl) if new_ctrl else None
    if so != sn:
        props.append({"name": "changed-field", "value": "control.statement"})
        return "content-changed", "content", props
    # no detectable change
    return None, None, props


# --- build the OSCAL mapping-collection -----------------------------------------------

def build_mapping(old_cat, new_cat, old_rs, new_rs, src_label, tgt_label,
                  src_ver, tgt_ver):
    # The report is produced under the pinned OSCAL version (manifest = SSOT, ADR-008).
    oscal_version = pinned_oscal_version()
    if oscal_version is None:
        raise RuntimeError("cannot read the pinned OSCAL version from schemas/nist/manifest.json")
    try:
        old_ctrls = _controls(old_cat)
    except DuplicateControlId as exc:
        raise DuplicateControlId(f"{exc} in the old catalog state ({src_label})") from None
    try:
        new_ctrls = _controls(new_cat)
    except DuplicateControlId as exc:
        raise DuplicateControlId(f"{exc} in the new catalog state ({tgt_label})") from None
    if not old_ctrls:
        raise EmptySource(
            f"the old state ({src_label}) has no control; a change report maps every control of the "
            "old state that is still present, and NIST OSCAL requires at least one map (ADR-019 D7)")
    missing = sorted(set(old_ctrls) - set(new_ctrls))
    if missing:
        raise MissingControl(
            f"control id(s) {', '.join(missing)} of the old state ({src_label}) missing from the new "
            f"state ({tgt_label}); a control is retired with the status prop, never deleted (ADR-022)")
    old_rules, mod_o, st_o = _rules(old_rs)
    new_rules, mod_n, st_n = _rules(new_rs)
    old_rules = old_rules or {}
    new_rules = new_rules or {}

    maps = []
    added_ids: list[str] = []     # in target only  -> target-gap-summary
    for cid in sorted(set(old_ctrls) | set(new_ctrls)):
        cat_c, dim, props = classify(
            cid, old_ctrls.get(cid), new_ctrls.get(cid),
            old_rules.get(cid), new_rules.get(cid),
            mod_o or {}, mod_n or {}, st_o or {}, st_n or {},
        )
        if cat_c is None:
            # complete version mapping (ADR-019 D7, #72): an unchanged control is a map too
            maps.append({
                "uuid": str(_uuid.uuid4()),
                "ns": O4R_CHANGE_NS,
                "relationship": "unchanged",
                "sources": [{"type": "control", "id-ref": cid}],
                "targets": [{"type": "control", "id-ref": cid}],
            })
            continue
        # an added control is a NIST gap, not a map: a map requires sources AND targets
        # (both minItems:1), so it goes into the target-gap-summary (OSCAL-native).
        if cat_c == "added":
            added_ids.append(cid)
            continue
        m = {
            "uuid": str(_uuid.uuid4()),
            "ns": O4R_CHANGE_NS,
            "relationship": cat_c,
            "sources": [{"type": "control", "id-ref": cid}],
            "targets": [{"type": "control", "id-ref": cid}],
            "props": [{"name": "dimension", "value": dim}] + props,
        }
        maps.append(m)

    def _gap(ids):
        return {
            "uuid": str(_uuid.uuid4()),
            "unmapped-controls": [{"with-ids": [cid]} for cid in ids],
        }

    return {
        "mapping-collection": {
            "uuid": str(_uuid.uuid4()),
            "metadata": {
                "title": f"Change report: {src_label} -> {tgt_label}",
                "last-modified": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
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
            "mappings": [_build_single_mapping(
                src_label, tgt_label, src_ver, tgt_ver, maps,
                _gap(added_ids) if added_ids else None,
            )],
        }
    }


def _build_single_mapping(src_label, tgt_label, src_ver, tgt_ver, maps, target_gap):
    mapping = {
        "uuid": str(_uuid.uuid4()),
        "source-resource": {
            "type": "catalog", "href": src_label,
            "props": [{"name": "catalog-version", "value": src_ver or "unknown"}],
        },
        "target-resource": {
            "type": "catalog", "href": tgt_label,
            "props": [{"name": "catalog-version", "value": tgt_ver or "unknown"}],
        },
        "props": [{"name": "o4r-artifact", "value": "change-report"}],
        "maps": maps,
    }
    # the NIST target-gap-summary carries added controls (one-sided existence).
    if target_gap is not None:
        mapping["target-gap-summary"] = target_gap
    return mapping


def self_validate(report: dict) -> list[str]:
    """Validate a report against the NIST mapping schema and the OSCAL4Rail change schema.

    Returns the error messages of both passes; empty means the report is valid.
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


def _summary(mapping: dict) -> str:
    m0 = mapping["mapping-collection"]["mappings"][0]
    maps = m0.get("maps", [])
    added = [c["with-ids"][0] for c in m0.get("target-gap-summary", {}).get("unmapped-controls", [])]
    changed = [m for m in maps if m["relationship"] != "unchanged"]
    total = len(changed) + len(added)
    lines = [f"{total} change(s):"]
    for cid in added:
        lines.append(f"  {cid}: added (changed: control-existence)")
    for m in changed:
        cid = (m["targets"] or m["sources"])[0]["id-ref"]
        field = next((p["value"] for p in m.get("props", []) if p["name"] == "changed-field"), "?")
        lines.append(f"  {cid}: {m['relationship']} (changed: {field})")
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

    try:
        return _run(args, git_mode)
    except AmbiguousScalarError as exc:
        sys.exit(f"error: {exc}")


def _run(args, git_mode: bool) -> int:
    if git_mode:
        old_cat = _load_source(None, args.base, args.catalog_path)
        new_cat = _load_source(None, args.head, args.catalog_path)
        src_label, tgt_label = f"{args.catalog_path}@{args.base}", f"{args.catalog_path}@{args.head}"
    else:
        old_cat = _load_source(args.from_file, None, None)
        new_cat = _load_source(args.to_file, None, None)
        src_label, tgt_label = args.from_file, args.to_file

    def _load_rules(spec):
        if not spec:
            return None
        if git_mode and ":" in spec:
            ref, path = spec.split(":", 1)
            return _load_source(None, ref, path)
        return _load_source(spec, None, None)

    old_rs = _load_rules(args.rules_from)
    new_rs = _load_rules(args.rules_to)

    try:
        mapping = build_mapping(
            old_cat, new_cat, old_rs, new_rs, src_label, tgt_label,
            _catalog_version(old_cat), _catalog_version(new_cat),
        )
    except (DuplicateControlId, MissingControl, EmptySource) as exc:
        sys.exit(f"error: {exc}")

    # never emit an invalid report (ADR-019 D5, #72)
    problems = self_validate(mapping)
    if problems:
        sys.exit("error: the change report fails its own validation and is not written:\n  "
                 + "\n  ".join(problems))

    if args.summary:
        print(_summary(mapping))
        return 0

    out = yaml.safe_dump(mapping, allow_unicode=True, sort_keys=False)
    if args.output:
        Path(args.output).write_text(out)
        print(f"written {args.output}")
    else:
        sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
