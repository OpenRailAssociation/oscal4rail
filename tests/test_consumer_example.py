# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""Consumer example: every id of a gap-summary entry is routed and counted (#64)."""
import subprocess
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "examples" / "change" / "consumer-example" / "react_to_change.py"


def _report(target_ids, maps=()):
    mapping = {"source-resource": {"href": "old"}, "target-resource": {"href": "new"}, "maps": list(maps)}
    if target_ids:
        mapping["target-gap-summary"] = {"unmapped-controls": [{"with-ids": target_ids}]}
    return {"mapping-collection": {"mappings": [mapping]}}


def _run(tmp_path, report):
    path = tmp_path / "report.yaml"
    path.write_text(yaml.safe_dump(report), encoding="utf-8")
    return subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True)


def test_every_id_of_a_gap_entry_is_routed_and_counted(tmp_path):
    result = _run(tmp_path, _report(["b-1", "b-2", "b-3"]))
    for cid in ("b-1", "b-2", "b-3"):
        assert f"{cid}:" in result.stdout
    assert "3 change(s)." in result.stdout
    assert result.returncode == 2  # "added" gates in the example policy


def test_unchanged_maps_are_not_counted(tmp_path):
    unchanged = {"relationship": "unchanged", "targets": [{"id-ref": "a-1"}]}
    result = _run(tmp_path, _report([], [unchanged]))
    assert "a-1" not in result.stdout
    assert "0 change(s). Gating: no." in result.stdout


def test_a_control_lifecycle_change_does_not_gate(tmp_path):
    retired = {"relationship": "withdrawn", "targets": [{"id-ref": "a-1"}],
               "props": [{"name": "changed-field", "value": "control.status"},
                         {"name": "old-lifecycle", "value": "current"},
                         {"name": "new-lifecycle", "value": "withdrawn"}]}
    result = _run(tmp_path, _report([], [retired]))
    assert "a-1: withdrawn on control.status (current -> withdrawn)" in result.stdout
    assert "1 change(s). Gating: no." in result.stdout
    assert result.returncode == 0
