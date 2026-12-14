#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""Fetch NIST OSCAL base schemas reproducibly from a pinned release.

Implements OSCAL4Rail ADR-008: the NIST base schemas are never hand-copied.
They are downloaded from a pinned OSCAL release tag and verified against a
committed SHA256 manifest, so the base schema is always reproducible from the
current OSCAL version.

The pinned version lives in schemas/nist/manifest.json (single source of truth).
NIST base schemas are written to schemas/nist/ (this dir), kept separate from the
additive OSCAL4Rail constraints in schemas/oscal4rail/ — we DERIVE from these,
we do not edit them.

Usage:
    python3 tools/fetch_oscal_schemas.py                 # fetch + verify all schemas
    python3 tools/fetch_oscal_schemas.py --verify-only   # verify existing files offline (CI)
    python3 tools/fetch_oscal_schemas.py --update-manifest # re-fetch and rewrite checksums (version bump)

Dependencies: Python 3.10+ standard library only (urllib, hashlib, json).
"""

import argparse
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

NIST_DIR = Path(__file__).resolve().parent.parent / "schemas" / "nist"
MANIFEST = NIST_DIR / "manifest.json"
METASCHEMA_DIR = NIST_DIR / "metaschema"


def load_manifest() -> dict:
    if not MANIFEST.exists():
        sys.exit(f"ERROR: manifest not found: {MANIFEST}")
    return json.loads(MANIFEST.read_text())


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def local_name(model: str) -> str:
    """Normalized local filename, decoupled from NIST asset naming."""
    return f"oscal-{model}.json"


def download(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=60) as resp:  # noqa: S310 (trusted host)
        return resp.read()


def check_oscal_version(data: bytes, expected: str) -> bool:
    """Confirm the schema declares the expected OSCAL version (defensive)."""
    needle = f"/ns/oscal/{expected}/".encode()
    return needle in data


def check_metaschema_version(data: bytes, expected: str) -> bool:
    """Confirm a resolved metaschema module declares the expected OSCAL version (defensive)."""
    return f"<schema-version>{expected}</schema-version>".encode() in data


def sync_entry(label: str, entry: dict, dest: Path, base: str, expected_ver: str, version_check,
               verify_only: bool, update_manifest: bool) -> tuple[int, bool]:
    """Verify or fetch one pinned file. Returns (errors, manifest_changed)."""
    asset = entry["asset"]
    expected_sha = entry.get("sha256", "")
    shown = dest.name

    if verify_only:
        if not dest.exists():
            print(f"❌ {label}: missing {shown} (run without --verify-only)")
            return 1, False
        actual = sha256_bytes(dest.read_bytes())
        if actual == expected_sha:
            print(f"✅ {label}: {shown} verified ({actual[:12]}…)")
            return 0, False
        print(f"❌ {label}: checksum mismatch\n   expected {expected_sha}\n   actual   {actual}")
        return 1, False

    url = f"{base}/{asset}"
    try:
        data = download(url)
    except Exception as e:  # noqa: BLE001
        print(f"❌ {label}: download failed ({url}): {e}")
        return 1, False

    actual_sha = sha256_bytes(data)
    changed = False
    if update_manifest:
        changed = entry.get("sha256") != actual_sha
        entry["sha256"] = actual_sha
    elif actual_sha != expected_sha:
        print(f"❌ {label}: checksum mismatch for {asset}\n   expected {expected_sha}\n   actual   {actual_sha}")
        return 1, False

    if not version_check(data, expected_ver):
        print(f"❌ {label}: file does not declare oscal-version {expected_ver}")
        return 1, False

    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    print(f"✅ {label}: {shown} ({len(data)} B, oscal {expected_ver}, {actual_sha[:12]}…)")
    return 0, changed


def fetch(verify_only: bool, update_manifest: bool) -> int:
    m = load_manifest()
    tag = m["release_tag"]
    base = m["source"]
    expected_ver = m["oscal_version"]
    schemas = m["schemas"]
    # Resolved metaschema modules (ADR-023): the source of the NIST name lists. Optional, so a
    # manifest of an adopting organisation without the block keeps working.
    modules = m.get("metaschema", {})

    NIST_DIR.mkdir(parents=True, exist_ok=True)
    errors = 0
    updated = False

    for model, entry in schemas.items():
        e, changed = sync_entry(model, entry, NIST_DIR / local_name(model), base, expected_ver,
                                check_oscal_version, verify_only, update_manifest)
        errors += e
        updated = updated or changed
    for name, entry in modules.items():
        e, changed = sync_entry(f"metaschema {name}", entry, METASCHEMA_DIR / entry["asset"], base, expected_ver,
                                check_metaschema_version, verify_only, update_manifest)
        errors += e
        updated = updated or changed

    if update_manifest and updated:
        MANIFEST.write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n")
        print(f"\nManifest updated: {MANIFEST}")

    print()
    if errors:
        print(f"FAILED: {errors} error(s). Pinned tag: {tag}")
        return 1
    action = "verified" if verify_only else "fetched"
    print(f"OK: all {len(schemas)} NIST schemas and {len(modules)} metaschema modules {action} for {tag} (oscal {expected_ver}).")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="Fetch/verify NIST OSCAL base schemas (ADR-008).")
    p.add_argument("--verify-only", action="store_true", help="verify existing files against manifest, no download (CI)")
    p.add_argument("--update-manifest", action="store_true", help="re-fetch and rewrite checksums (version bump)")
    args = p.parse_args()
    if args.verify_only and args.update_manifest:
        p.error("--verify-only and --update-manifest are mutually exclusive")
    return fetch(args.verify_only, args.update_manifest)


if __name__ == "__main__":
    raise SystemExit(main())
