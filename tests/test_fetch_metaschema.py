# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""The resolved NIST metaschema modules are pinned like the JSON schemas (ADR-023 D2)."""
import hashlib
import json
from pathlib import Path

import fetch_oscal_schemas as fetch

REPO = Path(__file__).resolve().parent.parent


def _entry(data: bytes) -> dict:
    return {"asset": "x_metaschema_RESOLVED.xml", "sha256": hashlib.sha256(data).hexdigest()}


def test_verify_accepts_a_file_with_the_pinned_checksum(tmp_path):
    data = b"<METASCHEMA><schema-version>1.2.3</schema-version></METASCHEMA>"
    dest = tmp_path / "x_metaschema_RESOLVED.xml"
    dest.write_bytes(data)
    errors, changed = fetch.sync_entry("m", _entry(data), dest, "https://example.invalid", "1.2.3",
                                       fetch.check_metaschema_version, verify_only=True, update_manifest=False)
    assert (errors, changed) == (0, False)


def test_verify_rejects_a_changed_file(tmp_path):
    dest = tmp_path / "x_metaschema_RESOLVED.xml"
    dest.write_bytes(b"changed")
    errors, _ = fetch.sync_entry("m", _entry(b"original"), dest, "https://example.invalid", "1.2.3",
                                 fetch.check_metaschema_version, verify_only=True, update_manifest=False)
    assert errors == 1


def test_verify_rejects_a_missing_file(tmp_path):
    errors, _ = fetch.sync_entry("m", _entry(b"x"), tmp_path / "absent.xml", "https://example.invalid", "1.2.3",
                                 fetch.check_metaschema_version, verify_only=True, update_manifest=False)
    assert errors == 1


def test_the_version_check_reads_the_declared_schema_version():
    assert fetch.check_metaschema_version(b"<schema-version>1.2.3</schema-version>", "1.2.3")
    assert not fetch.check_metaschema_version(b"<schema-version>1.2.1</schema-version>", "1.2.3")


def test_every_pinned_module_is_present_and_matches_the_manifest():
    manifest = json.loads((REPO / "schemas" / "nist" / "manifest.json").read_text(encoding="utf-8"))
    modules = manifest["metaschema"]
    assert modules, "the manifest pins no metaschema modules"
    for name, entry in modules.items():
        path = fetch.METASCHEMA_DIR / entry["asset"]
        assert path.is_file(), f"{name}: {path.name} is not fetched"
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry["sha256"], name
        assert fetch.check_metaschema_version(path.read_bytes(), manifest["oscal_version"]), name
