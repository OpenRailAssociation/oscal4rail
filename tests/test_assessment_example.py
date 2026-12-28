# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""The worked assessment example against a synthetic catalog (#27)."""
from collections import Counter
from pathlib import Path

import o4r_common
import validate

REPO = Path(__file__).resolve().parent.parent
EXAMPLE = REPO / "examples" / "assessment" / "stop-information" / "assessment-result.yaml"
O4R = "https://oscal4rail.openrailassociation.org/ns"


def _findings():
    doc = o4r_common.load_document(EXAMPLE)["assessment-results"]
    return [(result, f) for result in doc["results"] for f in result.get("findings") or []]


def _prop(props, name):
    return next((p["value"] for p in props or [] if p["name"] == name and p.get("ns") == O4R), None)


def test_the_example_validates_in_both_passes():
    result = validate.validate_file(EXAMPLE, strict=True)
    assert result["ok"] and result["o4r_pass"]["status"] == "pass", result["o4r_pass"]["errors"]


def test_three_satisfied_one_partial_one_not():
    levels = Counter(_prop(f["props"], "compliance-level") for _, f in _findings())
    assert levels == {"satisfied": 3, "partially-satisfied": 1, "not-satisfied": 1}


def test_every_finding_references_a_control_of_the_catalog():
    catalog = o4r_common.load_document(REPO / "examples" / "assessment" / "stop-information" / "example-catalog.yaml")
    ids = {c["id"] for c in o4r_common.iter_controls(catalog)}
    assert all(_prop(f["props"], "control-id") in ids for _, f in _findings())


def test_every_unsatisfied_finding_records_a_recommended_action():
    for _, finding in _findings():
        if _prop(finding["props"], "compliance-level") != "satisfied":
            assert "Recommended action" in finding.get("remarks", ""), finding["title"]


def test_two_levels_of_human_release_are_shown():
    doc = o4r_common.load_document(EXAMPLE)["assessment-results"]
    levels = {(_prop(r["props"], "assessor-type"), _prop(r["props"], "human-release-level")) for r in doc["results"]}
    assert levels == {("human", "attestation"), ("agent", "guardrail")}
