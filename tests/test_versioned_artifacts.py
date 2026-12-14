# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""Every versioned catalog and example passes `validate.py --strict` (#68), except the
artifacts that are explicitly not conformance subjects of the framework.

There are no negative examples in the repository. If one is ever added, list it
in NEGATIVE_EXAMPLES with the reason, so the exclusion is explicit.

NOT_CONFORMANCE_SUBJECTS lists artifacts that stay versioned but are not held to the
OSCAL4Rail constraints: the project does not own their content and does not maintain
them. Every entry needs a reason; the CI step in .github/workflows/ci.yml excludes the
same paths.
"""
from pathlib import Path

import pytest

import validate

REPO = Path(__file__).resolve().parent.parent
NEGATIVE_EXAMPLES: dict[str, str] = {}
NOT_CONFORMANCE_SUBJECTS: dict[str, str] = {
    "catalogs/bs-ki/de/bs-ki-de.yaml": (
        "historical proof of concept of the Hack4Rail challenge; owner content, not "
        "maintained here (catalogs/bs-ki/README.md)"
    ),
}


def _versioned_artifacts(include_not_subjects: bool = False) -> list[str]:
    found = []
    for top in ("catalogs", "examples"):
        for path in sorted((REPO / top).rglob("*.yaml")):
            rel = path.relative_to(REPO).as_posix()
            # generated or fetched, git-ignored: not versioned
            if any(part in ("_fetched", "_rendered") for part in path.parts) or ".validation." in path.name:
                continue
            if rel in NEGATIVE_EXAMPLES:
                continue
            if rel in NOT_CONFORMANCE_SUBJECTS and not include_not_subjects:
                continue
            found.append(rel)
    return found


def test_artifacts_are_discovered():
    artifacts = _versioned_artifacts()
    assert len(artifacts) >= 10


def test_not_conformance_subjects_stay_versioned_and_are_excluded():
    all_artifacts = _versioned_artifacts(include_not_subjects=True)
    strict_subjects = _versioned_artifacts()
    for rel, reason in NOT_CONFORMANCE_SUBJECTS.items():
        assert reason.strip(), f"{rel}: a reason is required"
        assert rel in all_artifacts, f"{rel} is listed but no longer versioned: remove the entry"
        assert rel not in strict_subjects


@pytest.mark.parametrize("relpath", _versioned_artifacts())
def test_versioned_artifact_passes_strict(relpath):
    result = validate.validate_file(REPO / relpath, strict=True, names=True)
    assert result["nist_pass"]["status"] in ("pass", "skipped"), result["nist_pass"]["errors"]
    assert result["o4r_pass"]["status"] in ("pass", "skipped"), result["o4r_pass"]["errors"]
    # the names of props and parts follow the closed NIST name lists (ADR-023, #122)
    assert result["nist_names"]["status"] in ("pass", "skipped"), result["nist_names"]["errors"]
    assert result["ok"] is True
    assert result["nist_pass"]["skipped_constraints"] == {}
    assert result["o4r_pass"]["skipped_constraints"] == {}
