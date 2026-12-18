#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""Consolidated OSCAL4Rail validator (ADR-013).

Two-pass validation of an OSCAL4Rail artifact:

  Pass 1 (always)   NIST OSCAL base schema, selected by detected model.
  Pass 2 (--strict) additive OSCAL4Rail constraints, auto-mapped by artifact
                    subtype (catalog -> catalog constraints, profile -> cascade
                    constraints, rule-set -> rules, change report -> change
                    constraints). A mapping-collection is a change report only
                    if it carries the `o4r-artifact: change-report` marker;
                    an ordinary control mapping has no O4R schema. Subtypes
                    without an O4R schema are SKIPPED and the skip is recorded
                    in the report (no silent drift). --foreign declares OSCAL
                    that is not an OSCAL4Rail artifact (e.g. an upstream
                    catalog): NIST pass only, O4R skip reported.

Both passes evaluate patterns with Unicode property classes (the OSCAL token
datatype: ids, prop names) and the formats uri, uri-reference, date-time, date
and email. This needs the declared dependencies (pyproject.toml). A constraint
that cannot be evaluated because a module is missing is counted and shown in
the summary and the report; it is never skipped silently.

Additionally compares the artifact's `oscal-version` against the pinned tag
(schemas/nist/manifest.json, ADR-008). Per ADR-013 this is REPORTED, not
enforced: a mismatch is a report finding and does not fail the run.

A full run report is written beside the validated file in both Markdown
(human-readable) and YAML (machine-/agent-readable, ADR-012):
  <file>.validation.md  and  <file>.validation.yaml

Exit code: 0 if every file passes; non-zero if any NIST pass fails, or any
O4R pass fails while --strict is set. Skips and oscal-version mismatches do
NOT fail the run (see ADR-013; --require-o4r is deferred, issue #42).
"""

from __future__ import annotations

import argparse
import datetime as _dt
import json
import re
import sys
from pathlib import Path

import jsonschema
import yaml
from jsonschema import Draft7Validator

import metapath_subset
import nist_names

from o4r_common import NIST_DIR, O4R_NS, REPO_ROOT, iter_controls, pinned_oscal_version
from o4r_common import load_document as load_data

O4R_DIR = REPO_ROOT / "schemas" / "oscal4rail"

# OSCAL root element -> NIST schema file
NIST_SCHEMA_MAP = {
    "catalog": "oscal-catalog.json",
    "profile": "oscal-profile.json",
    "assessment-results": "oscal-assessment-results.json",
    "component-definition": "oscal-component-definition.json",
    "mapping-collection": "oscal-mapping.json",
}

# Artifact subtype -> additive OSCAL4Rail constraint schema (two-pass, ADR-013).
# The subtype is the detected model, refined where one NIST model carries more
# than one kind of OSCAL4Rail artifact (see `detect_subtype`). Subtypes absent
# from this map have no O4R schema yet -> skip + report.
O4R_SCHEMA_MAP = {
    "catalog": "oscal4rail-catalog-constraints.schema.json",
    "profile": "oscal4rail-profile-cascade-constraints.schema.json",
    "projection-profile": "oscal4rail-profile-projection-constraints.schema.json",
    "rule-set": "oscal4rail-rules.schema.json",
    "change-report": "oscal4rail-change.schema.json",
    "profile-basis": "oscal4rail-profile-basis.schema.json",
    "assessment-results": "oscal4rail-assessment.schema.json",
    "context": "oscal4rail-context.schema.json",
}

# O4R-native roots whose `metadata` is the NIST metadata assembly: their NIST pass
# checks that metadata against the pinned NIST definition (ADR-021 D5).
NIST_METADATA_ROOTS = {
    "profile-basis": ("oscal-profile.json", "oscal-profile-oscal-metadata:metadata"),
    # the rule-set has NIST-style metadata, which carries the owner's approval action (ADR-026 D2)
    "rule-set": ("oscal-catalog.json", "oscal-catalog-oscal-metadata:metadata"),
}

# A NIST mapping-collection is an OSCAL4Rail change report (ADR-019) if one of its
# mappings carries this marker prop; otherwise it is an ordinary control mapping.
CHANGE_REPORT_MARKER = {"name": "o4r-artifact", "value": "change-report"}

# The default OSCAL namespace of a prop without `ns`.
NIST_OSCAL_NS = "http://csrc.nist.gov/ns/oscal"

# The OSCAL4Rail extension namespace (catalog-format.md section 5, ADR-024): o4r_common.O4R_NS.

# OSCAL4Rail-native roots that have NO NIST base schema (NIST pass 1 is skipped
# for them; they are validated by the O4R schema alone). ADR-014/ADR-018.
O4R_NATIVE_ROOTS = {"rule-set", "profile-basis", "context"}


# Patterns with Unicode property classes (\p{L}, \p{N}) are not supported by the
# standard `re` module. In the pinned NIST schemas that is the OSCAL token
# datatype, i.e. every id, prop name and token. They are evaluated with the
# third-party `regex` module. If it is missing, the constraint cannot be checked:
# it is counted and reported, never skipped silently (ADR-013).
try:
    import regex as _regex
except ImportError:  # pragma: no cover - exercised via monkeypatch in the tests
    _regex = None


def _make_validator(skipped: dict[str, int]):
    """Build the validator class for one schema run.

    `skipped` collects every constraint that could not be evaluated, keyed by a
    readable reason, with the number of values it would have applied to.
    """
    def _skip(reason: str) -> None:
        skipped[reason] = skipped.get(reason, 0) + 1

    def _pattern(validator, patrn, instance, schema):
        if not validator.is_type(instance, "string"):
            return
        if r"\p{" in patrn:
            if _regex is None:
                _skip("Unicode-class pattern not evaluated (Python module 'regex' is not installed)")
                return
            matched = _regex.search(patrn, instance)
        else:
            matched = re.search(patrn, instance)
        if not matched:
            yield jsonschema.ValidationError(f"{instance!r} does not match {patrn!r}")

    def _format(validator, fmt, instance, schema):
        checker = validator.format_checker
        if fmt not in checker.checkers:
            _skip(f"format '{fmt}' not checked (no checker installed)")
            return
        try:
            checker.check(instance, fmt)
        except jsonschema.exceptions.FormatError as exc:
            yield jsonschema.ValidationError(exc.message, cause=exc.cause)

    return jsonschema.validators.extend(Draft7Validator, {"pattern": _pattern, "format": _format})


def detect_model(data: dict) -> str | None:
    for key in NIST_SCHEMA_MAP:
        if key in data:
            return key
    for key in O4R_NATIVE_ROOTS:
        if key in data:
            return key
    return None


def detect_subtype(data: dict, model: str) -> str:
    """Refine the model to the artifact subtype that selects the O4R constraints.

    mapping-collection: `change-report` if any mapping carries the marker prop
    (`o4r-artifact: change-report`), else `control-mapping`.
    profile: `projection-profile` if its metadata carries the O4R prop
    `profile-kind` (ADR-021 D12), else `profile` (a cascade profile).
    Every other model is its own subtype.
    """
    if model == "profile":
        return "projection-profile" if _o4r_prop(_metadata_props(data, model), "profile-kind") else "profile"
    if model != "mapping-collection":
        return model
    root = data.get(model)
    mappings = root.get("mappings") if isinstance(root, dict) else None
    for mapping in mappings if isinstance(mappings, list) else []:
        props = mapping.get("props") if isinstance(mapping, dict) else None
        for prop in props if isinstance(props, list) else []:
            if isinstance(prop, dict) and all(prop.get(k) == v for k, v in CHANGE_REPORT_MARKER.items()):
                return "change-report"
    return "control-mapping"


def _metadata_props(data: dict, model: str) -> list:
    root = data.get(model)
    meta = root.get("metadata") if isinstance(root, dict) else None
    props = meta.get("props") if isinstance(meta, dict) else None
    return props if isinstance(props, list) else []


def _o4r_prop(props: list, name: str) -> str | None:
    """The value of the first prop with this name in the O4R namespace, or None."""
    for prop in props or []:
        if isinstance(prop, dict) and prop.get("name") == name and prop.get("ns") == O4R_NS:
            return prop.get("value")
    return None


def _o4r_props(props: list, name: str) -> list[dict]:
    return [p for p in props or [] if isinstance(p, dict) and p.get("name") == name and p.get("ns") == O4R_NS]


# The NIST system of the action type `approval` (NIST OSCAL metadata, `oscal-metadata-action-type-values`).
NIST_OSCAL_NS = "http://csrc.nist.gov/ns/oscal"


def approval_violations(metadata: dict, version_prop: str, draft: bool = False) -> tuple[list[str], list[str]]:
    """The owner's approval of this version: a NIST approval action in the metadata (ADR-026 D2, D5).

    Every approval action names a declared role and declared parties, a date, and the version it
    approves, which is `metadata.version`. Without such an action the version is not approved: an
    error, or with `draft` a note; with `draft` an approval of another version (the previous one,
    before the new approval) is a note too. The form of every approval is checked in any case. Who may approve is the organisation's process (ADR-026 D8).
    Returns (errors, notes).
    """
    errors: list[str] = []
    notes: list[str] = []
    roles = {r.get("id") for r in metadata.get("roles") or [] if isinstance(r, dict)}
    parties = {p.get("uuid") for p in metadata.get("parties") or [] if isinstance(p, dict)}
    version = str(metadata.get("version"))
    approved = False
    for action in metadata.get("actions") or []:
        if not isinstance(action, dict) or action.get("type") != "approval" or action.get("system") != NIST_OSCAL_NS:
            continue
        where = f"[approval {action.get('uuid')}]"
        if not action.get("date"):
            errors.append(f"{where} has no date (ADR-026 D2)")
        responsible = action.get("responsible-parties") or []
        if not responsible:
            errors.append(f"{where} names no responsible party (ADR-026 D2)")
        for rp in responsible:
            if rp.get("role-id") not in roles:
                errors.append(f"{where} role '{rp.get('role-id')}' is not declared in metadata.roles")
            for party in rp.get("party-uuids") or []:
                if party not in parties:
                    errors.append(f"{where} party '{party}' is not declared in metadata.parties")
        approves = _o4r_prop(action.get("props"), version_prop)
        if approves is None:
            errors.append(f"{where} names no {version_prop}; an approval approves one version (ADR-026 D2)")
        elif str(approves) != version:
            stale = (f"{where} approves version '{approves}', the document is version '{version}'; "
                     "an approval applies to the version that carries it (ADR-026 D2)")
            if draft:
                notes.append(stale + "; the new version needs its approval (reported as a note with --draft)")
            else:
                errors.append(stale)
        else:
            approved = True
    missing = (f"version '{version}' is not approved: no metadata.actions entry of type 'approval' with "
               f"{version_prop} '{version}' (ADR-026 D5)")
    if approved:
        return errors, notes
    if draft:
        return errors, notes + [missing + "; reported as a note with --draft"]
    return errors + [missing], notes


# The cascade-level vocabulary, most significant first (cascade-as-profiles.md §4).
CASCADE_LEVELS = ("international", "eu", "national", "agency", "industry", "company", "system")


def separation_violation(data: dict) -> str | None:
    """ADR-018 §10: a document must not mix a catalog/profile and a rule-set."""
    nist_roots = [k for k in NIST_SCHEMA_MAP if k in data]
    native_roots = [k for k in O4R_NATIVE_ROOTS if k in data]
    if nist_roots and native_roots:
        return (
            f"document mixes NIST root(s) {nist_roots} with O4R-native root(s) "
            f"{native_roots}; catalog and rule-set MUST be separate files (ADR-018 §10)"
        )
    return None


def artifact_oscal_version(data: dict, model: str) -> str | None:
    root = data.get(model)
    if isinstance(root, dict):
        meta = root.get("metadata")
        if isinstance(meta, dict):
            v = meta.get("oscal-version")
            return str(v) if v is not None else None
    return None


def _load_catalog_controls(catalog_path: Path) -> tuple[set[str], str | None, str | None]:
    """Return (set of control ids, catalog version, catalog uuid) for referential checks."""
    data = load_data(catalog_path)
    cat = data.get("catalog", {})
    version = (cat.get("metadata") or {}).get("version")
    cat_uuid = cat.get("uuid")
    ids = {c["id"] for c in iter_controls(data) if "id" in c}
    return ids, (str(version) if version is not None else None), (str(cat_uuid) if cat_uuid is not None else None)


def catalog_consistency(data: dict) -> list[str]:
    """Catalog invariants that JSON Schema cannot express (catalog-format.md section 2).

    - Control ids are unique across the whole catalog, at any depth. The id is
      the stable identity every diff, rule and mapping refers to.
    - The chapter encoded in a control id equals the `source-chapter` prop of the
      same control: `<regulation>-<source-chapter>[-<context>]`. This is the
      cross-check that ids were derived from chapters, not from pages or by hand.
    """
    errors: list[str] = []
    seen: set[str] = set()
    reported: set[str] = set()
    for control in iter_controls(data):
        cid = control.get("id")
        if not isinstance(cid, str):
            continue  # missing/invalid id is a schema error
        if cid in seen and cid not in reported:
            errors.append(f"[control {cid}] duplicate control id; ids MUST be unique within a catalog")
            reported.add(cid)
        seen.add(cid)
        props = control.get("props")
        status_props = [p for p in props if isinstance(p, dict) and p.get("name") == "status"
                        and p.get("ns", NIST_OSCAL_NS) == NIST_OSCAL_NS] if isinstance(props, list) else []
        if len(status_props) > 1:
            errors.append(f"[control {cid}] more than one status prop; a control states one lifecycle "
                          "(catalog-format.md section 7.1, ADR-022)")
        for prop in props if isinstance(props, list) else []:
            if not isinstance(prop, dict) or prop.get("name") != "source-chapter":
                continue
            chapter = str(prop.get("value", ""))
            encoded = re.fullmatch(
                rf"[a-z0-9]+(?:-[a-z0-9]+)*-{re.escape(chapter)}(?:-[a-z0-9-]+)?", cid)
            if not chapter or not encoded:
                errors.append(
                    f"[control {cid}] id does not encode source-chapter '{chapter}'; expected "
                    f"'<regulation>-{chapter}[-<context>]' (catalog-format.md section 2)")
    return errors


# A well-formed ISO 639 language code: two letters (639-1) or three (639-2/-3).
_ISO_639_SHAPE = re.compile(r"[a-z]{2,3}")


def publication_violations(data: dict, previous: dict) -> list[str]:
    """No control id of the previous published version disappears (ADR-022, Decision point 6).

    A control is retired with the NIST `status` prop, never deleted. Which version
    counts as "previous published" is the caller's input, not decided here.
    """
    current = {c.get("id") for c in iter_controls(data)}
    missing = sorted(c.get("id") for c in iter_controls(previous)
                     if isinstance(c.get("id"), str) and c.get("id") not in current)
    return [f"[control {cid}] present in the previous published version but missing; a control is "
            "retired with the status prop, never deleted (catalog-format.md section 7.1, ADR-022)"
            for cid in missing]


def rule_publication_violations(data: dict, previous: dict) -> list[str]:
    """No rule-id of the previous published rule-set disappears or moves to another control
    (rules-layer.md section 3, ADR-018: a rule-id is "never reused").

    A rule is retired with its lifecycle `status`, never deleted, as a control is (ADR-022).
    That an id keeps its *meaning* is the owner's judgement; a tool can only see that the id
    still exists and still governs the same control. Which version counts as "previous
    published" is the caller's input, not decided here.
    """
    current = {r.get("rule-id"): r for r in ((data.get("rule-set") or {}).get("rules") or []) if isinstance(r, dict)}
    errors = []
    for old in ((previous.get("rule-set") or {}).get("rules") or []):
        rid = old.get("rule-id") if isinstance(old, dict) else None
        if not isinstance(rid, str):
            continue
        new = current.get(rid)
        if new is None:
            errors.append(
                f"[rule {rid}] present in the previous published version but missing; a rule is retired "
                "with its lifecycle status, never deleted, and its id is never reused (rules-layer.md, ADR-018)")
        elif new.get("control-id") != old.get("control-id"):
            errors.append(
                f"[rule {rid}] governed control '{old.get('control-id')}' in the previous published version and "
                f"now governs '{new.get('control-id')}'; a rule-id is never reused for another control "
                "(rules-layer.md, ADR-018)")
    return errors


_URL_SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")


def _declared_languages(metadata: dict) -> list[str]:
    """The values of the `language` props of a catalog's metadata (by name, with or without ns)."""
    props = metadata.get("props") if isinstance(metadata, dict) else None
    return [p.get("value") for p in props or []
            if isinstance(p, dict) and p.get("name") == "language" and isinstance(p.get("value"), str)]


def _alternate_targets(metadata: dict, base: Path) -> list[tuple[int, str, Path | None]]:
    """(index, href, local path or None for a URL) of every `alternate` link of the metadata."""
    out = []
    for index, link in enumerate(metadata.get("links") or []):
        if isinstance(link, dict) and link.get("rel") == "alternate":
            href = link.get("href")
            if isinstance(href, str) and href and not _URL_SCHEME.match(href):
                out.append((index, href, (base / href.split("#")[0]).resolve()))
            else:
                out.append((index, href if isinstance(href, str) else "", None))
    return out


def alternate_link_violations(data: dict, path: Path) -> tuple[list[str], list[str]]:
    """Follow the local `alternate` links of a catalog (catalog-format.md section 8.5).

    A multilingual regulation is one catalog per language, the files referencing each other. An
    `alternate` link must point to an existing catalog that declares a language other than the
    language of the catalog carrying the link. A target that does not link back, and a link to a
    URL (not followed here), are notes, not findings. A catalog without such links is monolingual
    and is not checked. Whether two language versions mean the same stays the owner's judgement.
    """
    errors: list[str] = []
    notes: list[str] = []
    catalog = data.get("catalog")
    meta = catalog.get("metadata") if isinstance(catalog, dict) else None
    if not isinstance(meta, dict):
        return errors, notes
    own = _declared_languages(meta)
    me = path.resolve()
    for index, href, target_path in _alternate_targets(meta, path.parent):
        where = f"[catalog.metadata.links[{index}]]"
        if not href:
            errors.append(f"{where} alternate link without an href (catalog-format.md section 8.5)")
        elif target_path is None:
            notes.append(f"{where} alternate link '{href}' is a URL, not a local file; not followed")
        elif target_path == me:
            errors.append(f"{where} alternate link '{href}' points to the catalog itself; it names a catalog "
                          "in another language (catalog-format.md section 8.5)")
        elif not target_path.is_file():
            errors.append(f"{where} alternate link '{href}' does not point to an existing file "
                          "(catalog-format.md section 8.5)")
        else:
            try:
                target = load_data(target_path)
            except (OSError, ValueError, yaml.YAMLError) as exc:
                errors.append(f"{where} alternate link '{href}': cannot read the target: {exc}")
                continue
            if not isinstance(target, dict) or "catalog" not in target:
                errors.append(f"{where} alternate link '{href}' does not point to a catalog")
                continue
            target_meta = (target.get("catalog") or {}).get("metadata") or {}
            theirs = _declared_languages(target_meta)
            if not theirs:
                errors.append(f"{where} alternate link '{href}': the target declares no language")
            elif set(theirs) & set(own):
                errors.append(f"{where} alternate link '{href}' declares the same language "
                              f"({', '.join(sorted(set(theirs) & set(own)))}) as this catalog; an alternate link "
                              "names a catalog in another language (catalog-format.md section 8.5)")
            links_back = any(t == me for _, _, t in _alternate_targets(target_meta, target_path.parent))
            if not links_back:
                notes.append(f"{where} the target '{href}' does not link back to this catalog; "
                             "a link in both directions is expected")
    return errors, notes


def reference_language_violations(data: dict) -> list[str]:
    """Value range of the optional `reference-language` metadata prop (ADR-017, points 3 and 4).

    Each value is a well-formed ISO 639 code or the sentinel `all`; `all` is not
    mixed with codes. The check is on the form of the code: whether a well-formed
    code is assigned, and whether the regulation exists in that language, is the
    owner's declaration and is not decided here.
    """
    catalog = data.get("catalog")
    meta = catalog.get("metadata") if isinstance(catalog, dict) else None
    props = meta.get("props") if isinstance(meta, dict) else None
    values = [p.get("value") for p in props if isinstance(p, dict) and p.get("name") == "reference-language"] \
        if isinstance(props, list) else []
    errors = []
    for value in values:
        if value != "all" and not (isinstance(value, str) and _ISO_639_SHAPE.fullmatch(value)):
            errors.append(
                f"[catalog.metadata.props] reference-language '{value}' is neither a well-formed "
                "ISO 639 code (two or three lowercase letters) nor 'all' (ADR-017)")
    if "all" in values and len(values) > 1:
        errors.append(
            "[catalog.metadata.props] reference-language 'all' MUST NOT be combined with other "
            f"reference-language values (found: {', '.join(repr(v) for v in values)}) (ADR-017)")
    return errors


def catalog_dimensions(catalog_doc: dict) -> list[str]:
    """The declared context dimensions of a catalog, in class-path order (catalog-format.md 6.3)."""
    props = ((catalog_doc.get("catalog") or {}).get("metadata") or {}).get("props") or []
    return [p.get("value") for p in _o4r_props(props, "applicability-dimension")]


def dimension_declaration_violations(data: dict) -> list[str]:
    """The declaration of dimensions and of their allowed values (CAT-08, CAT-09, catalog-format.md 6.3).

    A catalog whose `applicability` classes all have the same number of segments declares its
    dimensions. A catalog whose class paths differ in length cannot declare positional dimensions
    (known limit, #118); it is not checked for a declaration. A catalog MAY declare the allowed values of a dimension with the prop `applicability-value`
    (`class` = the dimension, `value` = one allowed value). For a dimension with declared values,
    every `applicability` class must carry one of them at that dimension's position; anything else
    is a typo. A dimension without declared values is not restricted. Which values are allowed is
    the owner's declaration; the check only compares the catalog with its own declaration. The
    number of segments per class is CAT-07 and is not checked here.
    """
    catalog = data.get("catalog")
    if not isinstance(catalog, dict):
        return []
    dims = catalog_dimensions(data)
    props = (catalog.get("metadata") or {}).get("props") or []
    errors: list[str] = []
    classes = {prop["class"] for control in iter_controls(data) for prop in control.get("props") or []
               if isinstance(prop, dict) and prop.get("name") == "applicability" and isinstance(prop.get("class"), str)}
    if classes and not dims and len({len(c.split(".")) for c in classes}) == 1:
        errors.append("[catalog.metadata.props] the catalog uses applicability classes but declares no "
                      "applicability-dimension (catalog-format.md 6.3)")
    allowed: dict[str, set] = {}
    for prop in _o4r_props(props, "applicability-value"):
        dim, value = prop.get("class"), prop.get("value")
        if dim not in dims:
            errors.append(f"[catalog.metadata.props] applicability-value '{value}' names the dimension '{dim}', "
                          "which the catalog does not declare with applicability-dimension (catalog-format.md 6.3)")
        elif not isinstance(value, str) or not value or "." in value:
            errors.append(f"[catalog.metadata.props] applicability-value '{value}' of dimension '{dim}' is not one "
                          "non-empty path segment without a dot (catalog-format.md 6.3)")
        elif value in allowed.get(dim, set()):
            errors.append(f"[catalog.metadata.props] applicability-value '{value}' of dimension '{dim}' "
                          "is declared more than once")
        else:
            allowed.setdefault(dim, set()).add(value)
    if not allowed:
        return errors
    for control in iter_controls(data):
        for prop in control.get("props") or []:
            if not (isinstance(prop, dict) and prop.get("name") == "applicability"
                    and isinstance(prop.get("class"), str)):
                continue
            for dim, segment in zip(dims, prop["class"].split(".")):
                if dim in allowed and segment not in allowed[dim]:
                    errors.append(f"[control {control.get('id', '?')}] applicability class '{prop['class']}': "
                                  f"'{segment}' is not a declared applicability-value of dimension '{dim}' "
                                  f"(allowed: {', '.join(sorted(allowed[dim]))}) (catalog-format.md 6.3)")
    return errors


def applicability_agreement(rule_set: dict, catalog_doc: dict) -> tuple[list[str], list[str]]:
    """L1 applicability and L2 applies-when must not disagree (#114).

    The rule-set governs the evaluation (ADR-021 D1); stating the same fact twice
    differently is an error, so that the two cannot drift apart unnoticed. Compared are
    the contexts only, over the finite space of the catalog's declared dimensions and
    the values its classes use. A rule that also reads a parameter or another dimension
    states a condition L1 cannot express; it is outside the comparison, and the report
    says so in a note. The check says that the declarations disagree, not which side is
    right. Returns (errors, notes).
    """
    import itertools

    import evaluate

    errs: list[str] = []
    notes: list[str] = []
    dims = catalog_dimensions(catalog_doc)
    if not dims:
        if any((r.get("applies-when") or {}).get("expression") for r in rule_set.get("rules") or []):
            notes.append("L1/L2 applicability agreement not compared: the catalog declares no "
                         "applicability-dimension (catalog-format.md section 6.3)")
        return errs, notes
    scales = set(((rule_set.get("vocabularies") or {}).get("ordinal-scales") or {}))
    controls = {c.get("id"): c for c in iter_controls(catalog_doc)}
    values: dict[str, set] = {d: set() for d in dims}
    classes: dict[str, set] = {}
    for cid, control in controls.items():
        for prop in control.get("props") or []:
            if prop.get("name") != "applicability" or not isinstance(prop.get("class"), str):
                continue
            parts = prop["class"].split(".")
            if len(parts) != len(dims):
                errs.append(f"[control {cid}] applicability class '{prop['class']}' has {len(parts)} segment(s); "
                            f"the catalog declares {len(dims)} dimension(s) ({', '.join(dims)})")
                continue
            classes.setdefault(cid, set()).add(tuple(parts))
            for d, v in zip(dims, parts):
                values[d].add(v)
    by_control: dict[str, list[dict]] = {}
    for rule in rule_set.get("rules") or []:
        expression = (rule.get("applies-when") or {}).get("expression")
        if not isinstance(expression, str):
            continue
        lint = metapath_subset.lint(expression)
        if lint.errors:
            continue  # reported by the Subset v1 check
        for name in dict.fromkeys(lint.context_refs):
            if name not in dims and name not in scales:
                errs.append(f"rule {rule.get('rule-id')}: context('{name}') is neither an applicability-dimension "
                            "of the catalog nor an ordinal scale of the rule-set")
        if set(lint.context_refs) <= set(dims) and not lint.param_refs:
            by_control.setdefault(rule.get("control-id"), []).append(rule)
        elif rule.get("control-id") in classes:
            notes.append(f"rule {rule.get('rule-id')}: outside the L1/L2 applicability comparison "
                         "(it reads a parameter or a dimension the catalog does not declare)")
    in_force = {label for label, b in ((rule_set.get("vocabularies") or {}).get("status") or {}).items()
                if (b or {}).get("lifecycle") in evaluate.IN_FORCE}
    space = list(itertools.product(*(sorted(values[d]) for d in dims)))
    for cid in sorted(set(classes) & set(by_control)):
        rules = [r for r in by_control[cid] if r.get("status") is None or r.get("status") in in_force]
        if not rules:
            continue
        for point in space:
            context = dict(zip(dims, point))
            try:
                l2 = any(evaluate._Evaluator(rule_set, context, "9999-12-31").eval(
                    metapath_subset.parse(r["applies-when"]["expression"])) for r in rules)
            except evaluate.EvaluationError as exc:
                errs.append(f"[control {cid}] applies-when cannot be evaluated for the comparison: {exc}")
                break
            l1 = point in classes[cid]
            if l1 != l2:
                where = ".".join(point)
                errs.append(f"[control {cid}] L1 and L2 disagree for context {where}: "
                            + ("the catalog's applicability names it, the rules do not apply there"
                               if l1 else "the rules apply there, the catalog's applicability does not name it"))
    return errs, notes


def ruleset_consistency(data: dict, rule_set_path: Path) -> list[str]:
    """ADR-018 §10 cross-artifact contract, enforced as errors."""
    errs: list[str] = []
    rs = data.get("rule-set", {})
    meta = rs.get("metadata", {}) or {}
    voc = rs.get("vocabularies", {}) or {}
    mod, st = set(voc.get("modality", {})), set(voc.get("status", {}))
    enf = set(voc.get("enforcement", {}))
    rule_ids = {r.get("rule-id") for r in rs.get("rules", []) or []}

    # rule-id is the identity of a rule: unique within the rule-set
    seen_rule_ids: set = set()
    for r in rs.get("rules", []) or []:
        rid = r.get("rule-id")
        if rid in seen_rule_ids:
            errs.append(f"rule {rid}: duplicate rule-id; rule-ids MUST be unique within a rule-set")
        seen_rule_ids.add(rid)

    # decision logic: every expression is inside Metapath Subset v1 (ADR-018 point 2),
    # and every param() it reads is declared in rule-set.parameters
    declared_params = {p.get("id") for p in rs.get("parameters", []) or [] if isinstance(p, dict)}
    for r in rs.get("rules", []) or []:
        applies_when = r.get("applies-when")
        if not isinstance(applies_when, dict) or "expression" not in applies_when:
            continue
        rid = r.get("rule-id", "?")
        lint = metapath_subset.lint(applies_when["expression"])
        for message in lint.errors:
            errs.append(f"rule {rid}: applies-when.expression is not valid Metapath Subset v1: {message}")
        for name in dict.fromkeys(lint.param_refs):
            if name not in declared_params:
                errs.append(f"rule {rid}: applies-when.expression reads param('{name}'), "
                            "which is not declared in rule-set.parameters")

    # vocab + group-member referential integrity (within the rule-set)
    for r in rs.get("rules", []) or []:
        rid = r.get("rule-id", "?")
        if r.get("modality") not in mod:
            errs.append(f"rule {rid}: modality '{r.get('modality')}' not declared in vocabularies.modality")
        if r.get("status") is not None and r.get("status") not in st:
            errs.append(f"rule {rid}: status '{r.get('status')}' not declared in vocabularies.status")
        for e in r.get("enforcement", []) or []:
            if e not in enf:
                errs.append(f"rule {rid}: enforcement '{e}' not declared in vocabularies.enforcement")
    for g in rs.get("rule-groups", []) or []:
        for m in g.get("members", []) or []:
            if m not in rule_ids:
                errs.append(f"rule-group {g.get('id','?')}: member '{m}' is not a rule-id")

    # cross-artifact: resolve catalog-ref, identity, control-id integrity, version equality
    cref = rs.get("catalog-ref", {}) or {}
    href = cref.get("href")
    if not href:
        errs.append("catalog-ref.href missing; cannot verify control-id integrity or version equality")
        return errs
    cat_path = (rule_set_path.parent / href).resolve()
    if not cat_path.exists():
        errs.append(f"catalog-ref.href does not resolve to a file: {href}")
        return errs
    try:
        control_ids, cat_version, cat_uuid = _load_catalog_controls(cat_path)
    except Exception as exc:  # noqa: BLE001 - report, do not crash
        errs.append(f"cannot read catalog '{href}': {exc}")
        return errs
    # identity: catalog-ref.catalog-uuid must match the catalog's own uuid
    ref_uuid = cref.get("catalog-uuid")
    if ref_uuid and cat_uuid and str(ref_uuid) != str(cat_uuid):
        errs.append(
            f"catalog-ref.catalog-uuid '{ref_uuid}' != catalog uuid '{cat_uuid}' "
            "(identity mismatch — the rule-set points at a different catalog than it resolves)"
        )
    for r in rs.get("rules", []) or []:
        cid = r.get("control-id")
        if cid not in control_ids:
            errs.append(f"rule {r.get('rule-id','?')}: control-id '{cid}' not found in catalog '{href}'")
    rs_version = meta.get("version")
    if cat_version is not None and str(rs_version) != str(cat_version):
        errs.append(
            f"version mismatch: rule-set {rs_version} != catalog {cat_version} "
            "(must be equal — ADR-014/ADR-018 §10)"
        )
    return errs


def _run_schema(schema_path: Path, data: dict) -> tuple[list[str], dict[str, int]]:
    """Validate `data` against one schema.

    Returns (error messages, constraints that could not be evaluated). The second
    value maps a reason to the number of values the constraint applied to.
    """
    with open(schema_path, encoding="utf-8") as f:
        schema = json.load(f)
    skipped: dict[str, int] = {}
    validator = _make_validator(skipped)(schema, format_checker=Draft7Validator.FORMAT_CHECKER)
    errors = sorted(validator.iter_errors(data), key=lambda e: [str(p) for p in e.absolute_path])
    out = []
    for e in errors:
        # An anyOf/oneOf failure only says "not valid under any of the given
        # schemas" about a whole subtree. Report the most relevant underlying
        # error instead, so the message names the offending value.
        cause = jsonschema.exceptions.best_match([e]) if e.context else e
        loc = ".".join(str(p) for p in cause.absolute_path) or "(root)"
        message = cause.message
        # A failed `contains` only lists the items; name the item that was expected.
        if cause.validator == "contains" and isinstance(cause.validator_value, dict):
            ref = cause.validator_value.get("$ref", "")
            if ref:
                message = f"no item matches the required '{ref.rsplit('/', 1)[-1]}'; {message}"
        out.append(f"[{loc}] {message}")
    return out, skipped


def _run_nist_definition(schema_path: Path, definition: str, instance, location: str
                         ) -> tuple[list[str], dict[str, int]]:
    """Validate `instance` against one definition of a pinned NIST schema."""
    if instance is None:
        return [f"[{location}] missing"], {}
    with open(schema_path, encoding="utf-8") as f:
        nist = json.load(f)
    wrapper = {"$schema": nist.get("$schema"), "definitions": nist["definitions"],
               "$ref": f"#/definitions/{definition}"}
    skipped: dict[str, int] = {}
    validator = _make_validator(skipped)(wrapper, format_checker=Draft7Validator.FORMAT_CHECKER)
    out = []
    for e in sorted(validator.iter_errors(instance), key=lambda e: [str(p) for p in e.absolute_path]):
        cause = jsonschema.exceptions.best_match([e]) if e.context else e
        loc = ".".join([location] + [str(p) for p in cause.absolute_path])
        out.append(f"[{loc}] {cause.message}")
    return out, skipped


def profile_basis_consistency(data: dict, path: Path) -> list[str]:
    """Cross-checks of a profile basis (ADR-021 D5, D7) that JSON Schema cannot express."""
    errs: list[str] = []
    basis = data.get("profile-basis") or {}
    meta = basis.get("metadata") or {}
    roles = {r.get("id") for r in meta.get("roles") or [] if isinstance(r, dict)}
    parties = {p.get("uuid") for p in meta.get("parties") or [] if isinstance(p, dict)}
    for rp in meta.get("responsible-parties") or []:
        if rp.get("role-id") not in roles:
            errs.append(f"responsible-party: role-id '{rp.get('role-id')}' is not a role of the profile basis")
        for uuid in rp.get("party-uuids") or []:
            if uuid not in parties:
                errs.append(f"responsible-party {rp.get('role-id')}: party '{uuid}' is not a party of the profile basis")
    for role in meta.get("roles") or []:
        values: dict[str, list[str]] = {}
        for prop in role.get("props") or []:
            if prop.get("ns") == O4R_NS:
                values.setdefault(prop.get("name"), []).append(str(prop.get("value")))
        for single in ("authority-basis", "authority-level", "valid-from", "valid-until"):
            if len(values.get(single, [])) > 1:
                errs.append(f"role {role.get('id')}: more than one '{single}' prop")
        start, end = values.get("valid-from", [None])[0], values.get("valid-until", [None])[0]
        if start and end and end < start:
            errs.append(f"role {role.get('id')}: valid-until {end} is before valid-from {start}")
        if "*" in values.get("authority-scope", []) and len(values["authority-scope"]) > 1:
            errs.append(f"role {role.get('id')}: authority-scope '*' MUST NOT be combined with control ids")
    classes = (basis.get("risk-classes") or {})
    if not classes:
        return errs
    if classes.get("defined-by-role") not in roles:
        errs.append(f"risk-classes.defined-by-role '{classes.get('defined-by-role')}' is not a role of the profile basis")
    seen: set = set()
    for cls in classes.get("classes") or []:
        if cls.get("id") in seen:
            errs.append(f"risk class '{cls.get('id')}': duplicate id")
        seen.add(cls.get("id"))
    ref = basis.get("rule-set-ref") or {}
    rs_path = (path.parent / ref.get("href", "")).resolve()
    if not ref.get("href") or not rs_path.is_file():
        errs.append(f"rule-set-ref.href does not resolve to a file: {ref.get('href')}")
        return errs
    try:
        rule_set = (load_data(rs_path) or {}).get("rule-set") or {}
    except (OSError, ValueError, yaml.YAMLError) as exc:
        errs.append(f"cannot read the rule-set '{ref.get('href')}': {exc}")
        return errs
    rs_version = (rule_set.get("metadata") or {}).get("version")
    if str(rs_version) != str(ref.get("version")):
        errs.append(f"rule-set-ref.version '{ref.get('version')}' != rule-set version '{rs_version}'")
    scales = (rule_set.get("vocabularies") or {}).get("ordinal-scales") or {}
    for cls in classes.get("classes") or []:
        binding = cls.get("binds-to") or {}
        scale, value = binding.get("scale"), binding.get("value")
        if scale not in scales:
            errs.append(f"risk class '{cls.get('id')}': scale '{scale}' is not declared in the rule-set's "
                        "vocabularies.ordinal-scales (ADR-021 D7)")
        elif value not in scales[scale]:
            errs.append(f"risk class '{cls.get('id')}': value '{value}' is not in the scale '{scale}' "
                        f"({', '.join(scales[scale])}) (ADR-021 D7)")
    return errs


def _load_linked(base: Path, href: str | None, root: str, what: str, errs: list[str]) -> tuple[dict | None, Path | None]:
    """Resolve a relative href from `base` and return (root object, path), or record an error."""
    if not href:
        errs.append(f"{what}: no href")
        return None, None
    target = (base.parent / href).resolve()
    if not target.is_file():
        errs.append(f"{what}: '{href}' does not resolve to a file")
        return None, None
    try:
        doc = load_data(target)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        errs.append(f"{what}: cannot read '{href}': {exc}")
        return None, None
    if not isinstance(doc, dict) or root not in doc:
        errs.append(f"{what}: '{href}' is not a {root}")
        return None, None
    return doc[root], target


def _rules_by_control(rule_set: dict) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for rule in rule_set.get("rules") or []:
        out.setdefault(rule.get("control-id"), []).append(rule)
    return out


def _generated_profile_consistency(profile: dict, path: Path) -> list[str]:
    """A generated profile A matches its source rule-set (ADR-021 D2)."""
    errs: list[str] = []
    props = (profile.get("metadata") or {}).get("props") or []
    rule_set, _ = _load_linked(path, _o4r_prop(props, "rule-set-href"), "rule-set", "rule-set-href", errs)
    if rule_set is None:
        return errs
    rs_version = (rule_set.get("metadata") or {}).get("version")
    if str(_o4r_prop(props, "rule-set-version")) != str(rs_version):
        errs.append(f"rule-set-version '{_o4r_prop(props, 'rule-set-version')}' != rule-set version '{rs_version}'")
    # complete context: every dimension the rule-set reads is supplied (#105, ADR-021 D2)
    supplied = {p.get("class") for p in _o4r_props(props, "context")}
    read: set[str] = set()
    for rule in rule_set.get("rules") or []:
        expression = (rule.get("applies-when") or {}).get("expression")
        if isinstance(expression, str):
            read |= set(metapath_subset.lint(expression).context_refs)
    for dimension in sorted(read - supplied):
        errs.append(f"context is incomplete: the rule-set reads context('{dimension}'), the profile supplies no value")
    # the classification copies the rule and its declared axes
    vocab = rule_set.get("vocabularies") or {}
    rules = _rules_by_control(rule_set)
    for alter in ((profile.get("modify") or {}).get("alters") or []):
        cid = alter.get("control-id")
        added = [pp for add in alter.get("adds") or [] for pp in add.get("props") or []]
        rid = _o4r_prop(added, "rule-id")
        rule = next((r for r in rules.get(cid, []) if r.get("rule-id") == rid), None)
        if rule is None:
            errs.append(f"control {cid}: rule-id '{rid}' is not a rule of this control in the rule-set")
            continue
        axes = (vocab.get("modality") or {}).get(rule.get("modality")) or {}
        expected = {"modality": rule.get("modality"), "binding": str(axes.get("binding")).lower(),
                    "rank": str(axes.get("rank")), "polarity": axes.get("polarity"),
                    "tailorable": str(bool(rule.get("tailorable", False))).lower()}
        for name, value in expected.items():
            got = _o4r_prop(added, name)
            if got is not None and str(got) != str(value):
                errs.append(f"control {cid}: classification '{name}' is '{got}', the rule says '{value}'")
        # lifecycle: present exactly when the rule is deprecated (profile-projection.md 3.3)
        import evaluate

        deprecated = evaluate._lifecycle(rule_set, rule) == "deprecated"
        got = _o4r_prop(added, "lifecycle")
        if deprecated and got != "deprecated":
            errs.append(f"control {cid}: the rule is deprecated, the profile must state lifecycle 'deprecated'")
        elif not deprecated and got is not None:
            errs.append(f"control {cid}: lifecycle '{got}' is stated, the rule is not deprecated")
    return errs


def _organisational_profile_consistency(profile: dict, path: Path) -> list[str]:
    """An organisational profile B: the imported A, the records and their basis (ADR-021 D4 to D6)."""
    errs: list[str] = []
    meta = profile.get("metadata") or {}
    props = meta.get("props") or []
    imports = profile.get("imports") or []
    generated, a_path = (_load_linked(path, imports[0].get("href"), "profile", "imports[0].href", errs)
                         if imports else (None, None))
    if generated is not None:
        if _o4r_prop((generated.get("metadata") or {}).get("props"), "profile-kind") != "generated":
            errs.append("imports[0]: the imported profile is not a generated profile (profile-kind: generated)")
        if generated.get("uuid") != _o4r_prop(props, "generated-profile-uuid"):
            errs.append(f"generated-profile-uuid '{_o4r_prop(props, 'generated-profile-uuid')}' != uuid "
                        f"'{generated.get('uuid')}' of the imported profile")
    excluded = sorted({cid for imp in imports for sel in imp.get("exclude-controls") or []
                       for cid in sel.get("with-ids") or []})
    records = [r for r in (profile.get("back-matter") or {}).get("resources") or []
               if _o4r_prop(r.get("props"), "o4r-artifact") == "tailoring-decision"]
    recorded = {_o4r_prop(r.get("props"), "control-id") for r in records}
    for cid in excluded:
        if cid not in recorded:
            errs.append(f"control {cid}: excluded without a decision record (ADR-021 D4)")
    for cid in sorted(c for c in recorded if c not in excluded):
        errs.append(f"decision record for control {cid}: the control is not excluded")
    if not records:
        return errs
    link = next((lk.get("href") for lk in meta.get("links") or [] if lk.get("rel") == "profile-basis"), None)
    basis, _ = _load_linked(path, link, "profile-basis", "metadata.links[rel=profile-basis]", errs)
    if basis is None:
        return errs
    bmeta = basis.get("metadata") or {}
    roles = {r.get("id"): r for r in bmeta.get("roles") or []}
    parties = {p.get("uuid") for p in bmeta.get("parties") or []}
    classes = {c.get("id") for c in (basis.get("risk-classes") or {}).get("classes") or []}
    rule_set = None
    catalog = None
    if generated is not None and a_path is not None:
        rule_set, _ = _load_linked(a_path, _o4r_prop((generated.get("metadata") or {}).get("props"), "rule-set-href"),
                                   "rule-set", "rule-set of the imported profile", errs)
        a_imports = generated.get("imports") or []
        if a_imports:
            catalog, _ = _load_linked(a_path, a_imports[0].get("href"), "catalog",
                                      "catalog of the imported profile", errs)
    rules = _rules_by_control(rule_set) if rule_set else {}
    catalog_version = str((catalog.get("metadata") or {}).get("version")) if catalog is not None else None
    # the authority floor (profile-projection.md §7.2): the cascade level of the norm, the catalog's core prop
    norm_level = (_o4r_prop((catalog.get("metadata") or {}).get("props"), "cascade-level")
                  if catalog is not None else None)
    version = str(meta.get("version"))
    for record in records:
        rp = record.get("props") or []
        cid = _o4r_prop(rp, "control-id")
        where = f"decision record for control {cid}"
        recorded_version = _o4r_prop(rp, "catalog-version")
        if catalog_version is not None and recorded_version is not None and str(recorded_version) != catalog_version:
            errs.append(f"{where}: catalog-version '{recorded_version}' != version '{catalog_version}' of the "
                        f"catalog the imported profile selects from (ADR-021 D6)")
        for field in ("responsible-role", "authority-role"):
            role_id = _o4r_prop(rp, field)
            if role_id is not None and role_id not in roles:
                errs.append(f"{where}: {field} '{role_id}' is not a role of the profile basis")
        for field in ("responsible-party", "signed-off-by"):
            party = _o4r_prop(rp, field)
            if party is not None and party not in parties:
                errs.append(f"{where}: {field} '{party}' is not a party of the profile basis")
        if _o4r_prop(rp, "profile-version") not in (None, version):
            errs.append(f"{where}: profile-version '{_o4r_prop(rp, 'profile-version')}' != profile version '{version}'")
        basis_kind = _o4r_prop(rp, "basis")
        if basis_kind == "risk":
            if _o4r_prop(rp, "risk-class") not in classes:
                errs.append(f"{where}: risk-class '{_o4r_prop(rp, 'risk-class')}' is not a class of the profile basis")
            if rule_set is not None and not any(r.get("tailorable") is True for r in rules.get(cid, [])):
                errs.append(f"{where}: risk basis, but no rule of the control is declared tailorable (ADR-021 D8)")
        if basis_kind == "authority" and _o4r_prop(rp, "authority-role") in roles:
            role = roles[_o4r_prop(rp, "authority-role")]
            rprops = role.get("props") or []
            if _o4r_prop(rprops, "authority-basis") is None:
                errs.append(f"{where}: the authority role '{role.get('id')}' cites no authority-basis")
            scope = [p.get("value") for p in _o4r_props(rprops, "authority-scope")]
            if "*" not in scope and cid not in scope:
                errs.append(f"{where}: the control is not in the authority-scope of '{role.get('id')}'")
            day = _o4r_prop(rp, "decision-date")
            start, end = _o4r_prop(rprops, "valid-from"), _o4r_prop(rprops, "valid-until")
            if day and ((start and day < start) or (end and day > end)):
                errs.append(f"{where}: decision-date {day} is outside the validity of '{role.get('id')}'")
            # the control was selected by profile A, so its rule applies in the context (§7.2)
            role_level = _o4r_prop(rprops, "authority-level")
            if norm_level in CASCADE_LEVELS and role_level in CASCADE_LEVELS \
                    and CASCADE_LEVELS.index(norm_level) < CASCADE_LEVELS.index(role_level):
                errs.append(f"{where}: authority floor: the norm is at cascade level '{norm_level}', above the "
                            f"authority-level '{role_level}' of '{role.get('id')}'; the exclusion is invalid "
                            "(profile-projection.md §7.2)")
    return errs


# compliance-level -> (NIST finding state, required NIST reason or None) (ADR-020 as amended, #26)
COMPLIANCE_TO_NIST = {
    "satisfied": ("satisfied", None),
    "partially-satisfied": ("not-satisfied", None),
    "not-satisfied": ("not-satisfied", None),
    "not-applicable": ("satisfied", "not-applicable"),
}


def _catalog_behind(path: Path, href: str | None, errs: list[str], skipped: dict[str, int],
                    depth: int = 0) -> dict | None:
    """Follow import-ap / profile imports to the catalog that holds the controls."""
    if not href or depth > 10:
        errs.append("import-ap: no catalog reachable")
        return None
    target = (path.parent / href).resolve()
    if not target.is_file():
        errs.append(f"import-ap: '{href}' does not resolve to a file")
        return None
    try:
        doc = load_data(target)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        errs.append(f"import-ap: cannot read '{href}': {exc}")
        return None
    if isinstance(doc, dict) and "catalog" in doc:
        return doc
    if isinstance(doc, dict) and "profile" in doc:
        imports = doc["profile"].get("imports") or []
        return _catalog_behind(target, imports[0].get("href") if imports else None, errs, skipped, depth + 1)
    reason = f"control ids not checked against the catalog: import-ap '{href}' is neither a catalog nor a profile"
    skipped[reason] = skipped.get(reason, 0) + 1
    return None


def assessment_consistency(data: dict, path: Path) -> tuple[list[str], dict[str, int]]:
    """Cross-checks of an assessment result (ADR-020 as amended for #26); form only.

    The verdict is never judged: only that its two encodings agree and that it names
    controls and recommended means that exist.
    """
    errs: list[str] = []
    skipped: dict[str, int] = {}
    root = data.get("assessment-results") or {}
    catalog = _catalog_behind(path, (root.get("import-ap") or {}).get("href"), errs, skipped)
    controls = {c.get("id"): c for c in iter_controls(catalog)} if catalog else None
    # version coupling (ADR-014): the assessment carries the version of the assessed catalog
    if catalog is not None:
        cat_version = ((catalog.get("catalog") or {}).get("metadata") or {}).get("version")
        own_version = (root.get("metadata") or {}).get("version")
        if str(own_version) != str(cat_version):
            errs.append(f"version mismatch: assessment {own_version} != catalog {cat_version} "
                        "(must be equal, ADR-014)")
    for r_index, result in enumerate(root.get("results") or []):
        reviewed = set()
        include_all = False
        for selection in ((result.get("reviewed-controls") or {}).get("control-selections") or []):
            include_all = include_all or "include-all" in selection
            reviewed |= {c.get("control-id") for c in selection.get("include-controls") or []}
        for f_index, finding in enumerate(result.get("findings") or []):
            fprops = finding.get("props") or []
            cid, level = _o4r_prop(fprops, "control-id"), _o4r_prop(fprops, "compliance-level")
            where = f"results.{r_index}.findings.{f_index} (control {cid})"
            status = (finding.get("target") or {}).get("status") or {}
            if level in COMPLIANCE_TO_NIST:
                state, reason = COMPLIANCE_TO_NIST[level]
                if status.get("state") != state:
                    errs.append(f"{where}: compliance-level '{level}' requires the NIST state '{state}', "
                                f"found '{status.get('state')}' (ADR-020 Decision point 2)")
                if reason and status.get("reason") != reason:
                    errs.append(f"{where}: compliance-level '{level}' requires the NIST status reason '{reason}'")
            if cid is not None and not include_all and cid not in reviewed:
                errs.append(f"{where}: the control is not in the result's reviewed-controls")
            if controls is not None and cid is not None:
                if cid not in controls:
                    errs.append(f"{where}: control-id '{cid}' is not a control of the assessed catalog")
                elif _o4r_prop(fprops, "means-of-compliance") == "amc":
                    cited = _o4r_prop(fprops, "recommended-means")
                    offered = {lk.get("href") for lk in controls[cid].get("links") or []
                               if lk.get("rel") == "recommended-means"}
                    if cited not in offered:
                        errs.append(f"{where}: recommended-means '{cited}' is not a recommended-means link "
                                    "of the control")
    return errs, skipped


def projection_profile_consistency(data: dict, path: Path) -> list[str]:
    """Cross-artifact checks of a projection profile (ADR-021); form only, never content."""
    profile = data.get("profile") or {}
    kind = _o4r_prop((profile.get("metadata") or {}).get("props"), "profile-kind")
    if kind == "generated":
        return _generated_profile_consistency(profile, path)
    if kind == "organisational":
        return _organisational_profile_consistency(profile, path)
    return []


def validate_file(path: Path, strict: bool, foreign: bool = False, previous: Path | None = None,
                  names: bool = False, draft: bool = False) -> dict:
    """Validate one file, return a structured result (the report record).

    `foreign` declares the artifact as OSCAL that is not an OSCAL4Rail artifact
    (e.g. an upstream catalog the cascade references). It is then validated
    against the NIST schema only; the O4R pass is skipped and the skip reported.
    It has no effect on OSCAL4Rail-native roots (rule-set).

    `previous` is the previous published version of a catalog or a rule-set. With `strict`, the
    O4R pass then also fails if a control id (catalog, ADR-022) or a rule-id (rule-set) of that
    version is missing, or if a rule-id now governs another control.

    `names` also checks the names of props and parts without an `ns` against the closed name lists
    of the NIST metaschema (ADR-023). Only these lists are checked, and the report says so.

    `draft` checks a catalog or rule-set before the owner's approval: with `strict`, a missing
    approval of its version is a note instead of an error (ADR-026 D5).
    """
    result: dict = {
        "file": str(path),
        "previous": str(previous) if previous is not None else None,
        "draft": draft,
        "model": None,
        "subtype": None,
        "nist_pass": {"status": "error", "schema": None, "errors": [], "skipped_constraints": {}},
        "o4r_pass": {"status": "skipped", "schema": None, "errors": [], "reason": None,
                     "skipped_constraints": {}, "notes": []},
        "oscal_version": {"artifact": None, "pinned": pinned_oscal_version(), "match": None, "note": None},
        "nist_names": {"status": "not-run", "errors": [], "scope": None, "reason": None},
        "ok": False,
    }

    try:
        data = load_data(path)
    except (OSError, ValueError, yaml.YAMLError) as exc:  # JSONDecodeError is a ValueError
        result["nist_pass"]["errors"] = [f"cannot read document: {exc}"]
        return result
    if not isinstance(data, dict):
        found = "empty document" if data is None else f"top-level {type(data).__name__}"
        result["nist_pass"]["errors"] = [f"not an OSCAL document: expected a mapping at the top level, found {found}"]
        return result

    # ADR-018 §10: a document must not mix a catalog/profile and a rule-set.
    sep = separation_violation(data)
    if sep is not None:
        result["nist_pass"]["status"] = "error"
        result["nist_pass"]["errors"] = [sep]
        return result

    model = detect_model(data)
    result["model"] = model
    subtype = detect_subtype(data, model) if model is not None else None
    result["subtype"] = subtype

    if model is None:
        result["nist_pass"]["status"] = "error"
        result["nist_pass"]["errors"] = [f"cannot detect OSCAL model (root keys: {list(data.keys())[:5]})"]
        return result

    # --- Pass 1: NIST (skipped for O4R-native roots that have no NIST schema) ---
    if model in NIST_METADATA_ROOTS:
        schema_file, definition = NIST_METADATA_ROOTS[model]
        result["nist_pass"]["schema"] = f"{schema_file}#/definitions/{definition}"
        nist_errors, result["nist_pass"]["skipped_constraints"] = _run_nist_definition(
            NIST_DIR / schema_file, definition, (data.get(model) or {}).get("metadata"), f"{model}.metadata")
        result["nist_pass"]["status"] = "pass" if not nist_errors else "fail"
        result["nist_pass"]["errors"] = nist_errors
    elif model in O4R_NATIVE_ROOTS:
        result["nist_pass"]["status"] = "skipped"
        result["nist_pass"]["schema"] = None
        result["nist_pass"]["reason"] = f"'{model}' is OSCAL4Rail-native; no NIST base schema (ADR-018)"
    else:
        nist_schema = NIST_DIR / NIST_SCHEMA_MAP[model]
        result["nist_pass"]["schema"] = NIST_SCHEMA_MAP[model]
        if not nist_schema.exists():
            result["nist_pass"]["status"] = "error"
            result["nist_pass"]["errors"] = [f"NIST schema not found: {nist_schema}"]
            return result
        nist_errors, result["nist_pass"]["skipped_constraints"] = _run_schema(nist_schema, data)
        result["nist_pass"]["status"] = "pass" if not nist_errors else "fail"
        result["nist_pass"]["errors"] = nist_errors

    # --- NIST name lists (only with names=True, ADR-023) ---
    if names:
        if model in O4R_NATIVE_ROOTS:
            result["nist_names"]["status"] = "skipped"
            result["nist_names"]["reason"] = f"'{model}' is OSCAL4Rail-native; no NIST metaschema (ADR-018)"
        else:
            table = nist_names.load_table()
            findings = nist_names.check(data, table)
            result["nist_names"]["status"] = "pass" if not findings else "fail"
            result["nist_names"]["errors"] = findings
            result["nist_names"]["scope"] = nist_names.scope_statement(table)

    # --- oscal-version (report-only, ADR-013) ---
    av = artifact_oscal_version(data, model)
    pv = result["oscal_version"]["pinned"]
    result["oscal_version"]["artifact"] = av
    if av is None:
        result["oscal_version"]["match"] = None
        result["oscal_version"]["note"] = "artifact declares no oscal-version"
    else:
        match = (pv is not None and av == pv)
        result["oscal_version"]["match"] = match
        if not match:
            result["oscal_version"]["note"] = (
                f"oscal-version mismatch: artifact {av} != pinned {pv} "
                "(reported, not enforced — ADR-013)"
            )

    # --- Pass 2: O4R (only with --strict) ---
    if not strict:
        result["o4r_pass"]["status"] = "not-run"
        result["o4r_pass"]["reason"] = "O4R pass runs only with --strict"
    elif foreign and model not in O4R_NATIVE_ROOTS:
        result["o4r_pass"]["status"] = "skipped"
        result["o4r_pass"]["reason"] = (
            "declared as foreign (non-OSCAL4Rail) OSCAL with --foreign; "
            "only the NIST base schema was applied")
    elif subtype not in O4R_SCHEMA_MAP:
        result["o4r_pass"]["status"] = "skipped"
        result["o4r_pass"]["reason"] = f"no O4R constraint schema for subtype '{subtype}'"
    else:
        o4r_schema = O4R_DIR / O4R_SCHEMA_MAP[subtype]
        result["o4r_pass"]["schema"] = O4R_SCHEMA_MAP[subtype]
        if not o4r_schema.exists():
            result["o4r_pass"]["status"] = "skipped"
            result["o4r_pass"]["reason"] = f"O4R schema file missing: {o4r_schema}"
        else:
            o4r_errors, result["o4r_pass"]["skipped_constraints"] = _run_schema(o4r_schema, data)
            # catalog: invariants JSON Schema cannot express (catalog-format.md §2)
            if subtype == "catalog" or model == "rule-set":
                approval_errors, approval_notes = approval_violations(
                    (data.get(model) or {}).get("metadata") or {},
                    "catalog-version" if subtype == "catalog" else "rule-set-version", draft)
                o4r_errors = o4r_errors + approval_errors
                result["o4r_pass"]["notes"] = result["o4r_pass"]["notes"] + approval_notes
            if subtype == "catalog":
                o4r_errors = o4r_errors + catalog_consistency(data)
                o4r_errors = o4r_errors + reference_language_violations(data)
                o4r_errors = o4r_errors + dimension_declaration_violations(data)
                link_errors, link_notes = alternate_link_violations(data, path)
                o4r_errors = o4r_errors + link_errors
                result["o4r_pass"]["notes"] = result["o4r_pass"]["notes"] + link_notes
                if previous is not None:
                    try:
                        previous_data = load_data(previous)
                    except (OSError, ValueError, yaml.YAMLError) as exc:
                        o4r_errors.append(f"cannot read the previous published version '{previous}': {exc}")
                    else:
                        if not isinstance(previous_data, dict) or "catalog" not in previous_data:
                            o4r_errors.append(f"the previous published version '{previous}' is not a catalog")
                        else:
                            o4r_errors = o4r_errors + publication_violations(data, previous_data)
            # rule-set: add the ADR-018 §10 cross-artifact consistency checks
            if model == "rule-set":
                o4r_errors = o4r_errors + ruleset_consistency(data, path)
                if previous is not None:
                    try:
                        previous_data = load_data(previous)
                    except (OSError, ValueError, yaml.YAMLError) as exc:
                        o4r_errors.append(f"cannot read the previous published version '{previous}': {exc}")
                    else:
                        if not isinstance(previous_data, dict) or "rule-set" not in previous_data:
                            o4r_errors.append(f"the previous published version '{previous}' is not a rule-set")
                        else:
                            o4r_errors = o4r_errors + rule_publication_violations(data, previous_data)
                href = ((data.get("rule-set") or {}).get("catalog-ref") or {}).get("href")
                cat_path = (path.parent / href).resolve() if href else None
                if cat_path is not None and cat_path.is_file():
                    try:
                        catalog_doc = load_data(cat_path)
                    except (OSError, ValueError, yaml.YAMLError):
                        catalog_doc = None  # reported by ruleset_consistency
                    if isinstance(catalog_doc, dict) and "catalog" in catalog_doc:
                        agreement_errors, agreement_notes = applicability_agreement(
                            data.get("rule-set") or {}, catalog_doc)
                        o4r_errors = o4r_errors + agreement_errors
                        result["o4r_pass"]["notes"] = result["o4r_pass"]["notes"] + agreement_notes
            if model == "profile-basis":
                o4r_errors = o4r_errors + profile_basis_consistency(data, path)
            if subtype == "assessment-results":
                assessment_errors, assessment_skipped = assessment_consistency(data, path)
                o4r_errors = o4r_errors + assessment_errors
                for reason, count in assessment_skipped.items():
                    skipped_now = result["o4r_pass"]["skipped_constraints"]
                    skipped_now[reason] = skipped_now.get(reason, 0) + count
            if subtype == "projection-profile":
                o4r_errors = o4r_errors + projection_profile_consistency(data, path)
                # a projection profile that is also a cascade level carries the cascade props (ADR-021 D12)
                if _o4r_prop(_metadata_props(data, model), "cascade-level") is not None:
                    cascade_errors, _ = _run_schema(O4R_DIR / O4R_SCHEMA_MAP["profile"], data)
                    o4r_errors = o4r_errors + cascade_errors
            result["o4r_pass"]["status"] = "pass" if not o4r_errors else "fail"
            result["o4r_pass"]["errors"] = o4r_errors

    # --- overall pass/fail ---
    # NIST must pass when it ran; "skipped" (O4R-native root) is not a failure.
    ok = result["nist_pass"]["status"] in ("pass", "skipped")
    if strict and result["o4r_pass"]["status"] == "fail":
        ok = False
    if result["nist_names"]["status"] == "fail":
        ok = False
    # An O4R-native root that was NOT validated against its O4R schema (no --strict)
    # is inconclusive, not a pass: require --strict to assert a rule-set is valid.
    if model in O4R_NATIVE_ROOTS and result["o4r_pass"]["status"] != "pass":
        ok = False
    result["ok"] = ok
    return result


# --------------------------------------------------------------------------- #
# Reporting
# --------------------------------------------------------------------------- #

def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def build_report(result: dict, strict: bool, foreign: bool = False) -> dict:
    return {
        "generated": _now(),
        "validator": "tools/validate.py",
        "mode": {"strict": strict, "foreign": foreign, "require_o4r": False},
        "result": result,
    }


def render_markdown(report: dict) -> str:
    r = report["result"]
    nist = r["nist_pass"]
    o4r = r["o4r_pass"]
    ov = r["oscal_version"]

    def _status(s: str) -> str:
        return {"pass": "✅ pass", "fail": "❌ fail", "skipped": "⏭️ skipped",
                "not-run": "— not run", "error": "⚠️ error"}.get(s, s)

    def _skipped(pass_result: dict) -> list[str]:
        skipped = pass_result.get("skipped_constraints") or {}
        if not skipped:
            return []
        out = ["- Constraints NOT evaluated (a pass here does not cover them):"]
        return out + [f"  - {reason}: {count} value(s)" for reason, count in sorted(skipped.items())]

    lines = [
        f"# Validation report — `{Path(r['file']).name}`",
        "",
        f"- **Generated:** {report['generated']}",
        f"- **Mode:** strict={report['mode']['strict']} · foreign={report['mode'].get('foreign', False)} "
        f"· require-o4r={report['mode']['require_o4r']} (deferred, #42)",
        f"- **Model:** `{r['model']}`",
        f"- **Subtype:** `{r.get('subtype')}`",
        *([f"- **Previous published version:** `{r['previous']}`"] if r.get("previous") else []),
        *(["- **Draft:** checked before the owner's approval (`--draft`, ADR-026 D5)"] if r.get("draft") else []),
        f"- **Overall:** {'✅ PASS' if r['ok'] else '❌ FAIL'}",
        "",
        "## NIST base schema (pass 1)",
        f"- Schema: `{nist['schema']}`",
        f"- Status: {_status(nist['status'])}",
    ]
    if nist["errors"]:
        lines.append("- Errors:")
        lines += [f"  - `{e}`" for e in nist["errors"][:50]]
    lines += _skipped(nist)

    names = r.get("nist_names") or {}
    if names.get("status", "not-run") != "not-run":
        lines += ["", "## NIST name lists (ADR-023)", f"- Status: {_status(names['status'])}"]
        if names.get("scope"):
            lines.append(f"- Scope: {names['scope']}")
        if names.get("reason"):
            lines.append(f"- Reason: {names['reason']}")
        if names.get("errors"):
            lines.append("- Errors:")
            lines += [f"  - `{e}`" for e in names["errors"][:50]]

    lines += [
        "",
        "## OSCAL4Rail constraints (pass 2)",
        f"- Schema: `{o4r['schema']}`" if o4r["schema"] else "- Schema: —",
        f"- Status: {_status(o4r['status'])}",
    ]
    if o4r.get("reason"):
        lines.append(f"- Reason: {o4r['reason']}")
    if o4r["errors"]:
        lines.append("- Errors:")
        lines += [f"  - `{e}`" for e in o4r["errors"][:50]]
    if o4r.get("notes"):
        lines.append("- Notes (outside a check by definition, not a failure):")
        lines += [f"  - {n}" for n in o4r["notes"]]
    lines += _skipped(o4r)

    lines += [
        "",
        "## oscal-version (reported, not enforced — ADR-013)",
        f"- Artifact: `{ov['artifact']}`",
        f"- Pinned: `{ov['pinned']}`",
        f"- Match: {ov['match']}",
    ]
    if ov.get("note"):
        lines.append(f"- Note: {ov['note']}")
    lines.append("")
    return "\n".join(lines)


def write_reports(result: dict, strict: bool, foreign: bool = False) -> tuple[Path, Path]:
    report = build_report(result, strict, foreign)
    src = Path(result["file"])
    # Canonical serialization (ADR-012): the machine-readable report is YAML, the
    # one leading format for OSCAL4Rail; Markdown is the human-readable rendering.
    yaml_path = src.parent / f"{src.stem}.validation.yaml"
    md_path = src.parent / f"{src.stem}.validation.md"
    yaml_path.write_text(
        yaml.safe_dump(report, sort_keys=False, allow_unicode=True, default_flow_style=False)
    )
    md_path.write_text(render_markdown(report))
    return md_path, yaml_path


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #

def _print_summary(result: dict, quiet: bool) -> None:
    if quiet:
        return
    f = result["file"]
    nist = result["nist_pass"]["status"]
    o4r = result["o4r_pass"]["status"]
    tag = "✅" if result["ok"] else "❌"
    extra = []
    if nist == "error" and result["nist_pass"]["errors"]:
        extra.append(result["nist_pass"]["errors"][0])
    if result["oscal_version"]["match"] is False:
        extra.append("oscal-version mismatch (reported)")
    if o4r == "skipped":
        extra.append(f"O4R skipped: {result['o4r_pass']['reason']}")
    if result["nist_names"]["status"] == "fail":
        extra.append(f"{len(result['nist_names']['errors'])} name(s) outside the NIST lists (see report)")
    if result.get("draft") and any("is not approved" in n or "approves version" in n
                                   for n in result["o4r_pass"].get("notes") or []):
        extra.append("draft: this version is not approved yet (ADR-026)")
    not_evaluated = sum(
        sum((result[p].get("skipped_constraints") or {}).values()) for p in ("nist_pass", "o4r_pass"))
    if not_evaluated:
        extra.append(f"{not_evaluated} constraint check(s) NOT evaluated (see report)")
    suffix = f"  [{'; '.join(extra)}]" if extra else ""
    print(f"{tag} {f}  (nist={nist}, o4r={o4r}){suffix}")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(
        description="Consolidated OSCAL4Rail validator (two-pass; NIST + O4R constraints). See ADR-013.",
    )
    ap.add_argument("files", nargs="+", help="OSCAL artifact(s) (YAML or JSON)")
    ap.add_argument("--foreign", action="store_true",
                    help="the file(s) are OSCAL but not OSCAL4Rail artifacts (e.g. an upstream "
                         "catalog): NIST pass only; the O4R pass is skipped and the skip reported")
    ap.add_argument("--strict", action="store_true",
                    help="also run the additive OSCAL4Rail constraint pass (auto-mapped by model)")
    ap.add_argument("--nist-names", action="store_true",
                    help="also check the names of props and parts without an ns against the closed "
                         "NIST name lists (ADR-023); only these lists are checked")
    ap.add_argument("--report", choices=["none", "file"], default="file",
                    help="write a per-file report (Markdown + YAML) beside the artifact (default: file)")
    ap.add_argument("--quiet", action="store_true", help="suppress per-file stdout summary")
    ap.add_argument("--draft", action="store_true",
                    help="with --strict: check a catalog or rule-set before the owner's approval; a missing "
                         "approval of its version is a note instead of an error (ADR-026 D5)")
    ap.add_argument("--previous", metavar="FILE",
                    help="previous published version of the catalog or rule-set (one file only); with "
                         "--strict, a control id (catalog, ADR-022) or rule-id (rule-set) of that version "
                         "that is missing is an error, and so is a rule-id that now governs another control")
    args = ap.parse_args(argv)
    if args.previous and len(args.files) != 1:
        ap.error("--previous compares one catalog or rule-set with its previous version; give exactly one file")
    if args.draft and not args.strict:
        ap.error("--draft relaxes a check of the OSCAL4Rail pass; use it together with --strict")
    if args.previous and not args.strict:
        ap.error("--previous is part of the OSCAL4Rail pass; use it together with --strict")
    previous = Path(args.previous) if args.previous else None
    if previous is not None and not previous.exists():
        ap.error(f"--previous: file not found: {previous}")

    all_ok = True
    for fp in args.files:
        path = Path(fp)
        if not path.exists():
            print(f"⚠️  {fp}: file not found", file=sys.stderr)
            all_ok = False
            continue
        result = validate_file(path, strict=args.strict, foreign=args.foreign, previous=previous,
                               names=args.nist_names, draft=args.draft)
        if args.report == "file":
            md, js = write_reports(result, strict=args.strict, foreign=args.foreign)
            if not args.quiet:
                print(f"   report: {md}  |  {js}")
        _print_summary(result, args.quiet)
        all_ok = all_ok and result["ok"]

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
