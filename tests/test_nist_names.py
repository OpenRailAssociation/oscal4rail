# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""NIST name lists: extracted from the pinned metaschema, enforced on request (ADR-023)."""
import hashlib
import json
from pathlib import Path

import pytest

import extract_nist_names as extract
import nist_names
import validate

REPO = Path(__file__).resolve().parent.parent
NS = "http://csrc.nist.gov/ns/oscal/metaschema/1.0"
NIST = "has-oscal-namespace('http://csrc.nist.gov/ns/oscal')"

MODULE = f"""<?xml version="1.0"?>
<METASCHEMA xmlns="{NS}">
  <schema-name>Fixture</schema-name><schema-version>1.2.3</schema-version>
  <define-assembly name="thing">
    <root-name>thing</root-name>
    <model>
      <assembly ref="widget"><group-as name="widgets" in-json="ARRAY"/></assembly>
    </model>
    <constraint>
      <allowed-values id="thing-prop-name" target="prop[{NIST}]/@name"><enum value="label"/><enum value="label"/></allowed-values>
      <allowed-values id="thing-part-name" target="part[{NIST}]/@name"><enum value="overview"/></allowed-values>
      <allowed-values id="thing-meta-prop" target="metadata/prop[{NIST}]/@name"><enum value="keywords"/></allowed-values>
      <allowed-values id="thing-open" target="prop[{NIST}]/@name" allow-other="yes"><enum value="x"/></allowed-values>
      <allowed-values id="thing-complex" target=".//part[{NIST}]/@name"><enum value="y"/></allowed-values>
      <expect id="thing-expect" target="." test="true()"/>
    </constraint>
  </define-assembly>
  <define-assembly name="widget">
    <constraint>
      <allowed-values id="widget-prop-name" target="prop[{NIST}]/@name"><enum value="size"/></allowed-values>
    </constraint>
  </define-assembly>
  <define-assembly name="property">
    <constraint>
      <allowed-values id="generic" target=".[{NIST}]/@name"><enum value="marking"/></allowed-values>
    </constraint>
  </define-assembly>
</METASCHEMA>
"""


def _manifest(tmp_path: Path, text: str = MODULE) -> tuple[dict, Path]:
    modules = tmp_path / "metaschema"
    modules.mkdir()
    (modules / "fixture.xml").write_text(text, encoding="utf-8")
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return {"oscal_version": "1.2.3", "metaschema": {"fixture": {"asset": "fixture.xml", "sha256": digest}}}, modules


def test_the_extractor_reads_lists_keys_roots_and_reports_what_it_could_not_cover(tmp_path):
    manifest, modules = _manifest(tmp_path)
    table = extract.extract(manifest, modules)
    by_id = {e["id"]: e for e in table["lists"]}
    assert by_id["thing-prop-name"]["names"] == ["label"]            # duplicates collapse
    assert by_id["thing-part-name"]["kind"] == "part"
    assert by_id["thing-meta-prop"]["path"] == ["metadata"]
    assert table["generic"][0]["names"] == ["marking"]
    assert table["roots"] == {"thing": "thing"}
    assert table["keys"]["widgets"] == ["widget"]
    reasons = {e["id"]: e["reason"] for e in table["not-covered"]}
    assert "open list" in reasons["thing-open"] and "complex target" in reasons["thing-complex"] or "descendant" in reasons["thing-complex"]
    assert table["constraints"]["in-modules"]["expect"] == 1


def test_the_extractor_is_deterministic(tmp_path):
    manifest, modules = _manifest(tmp_path)
    assert extract.render(extract.extract(manifest, modules)) == extract.render(extract.extract(manifest, modules))


def test_the_extractor_refuses_a_module_that_differs_from_the_manifest(tmp_path):
    manifest, modules = _manifest(tmp_path)
    (modules / "fixture.xml").write_text(MODULE + " ", encoding="utf-8")
    with pytest.raises(ValueError, match="checksum"):
        extract.extract(manifest, modules)


def test_the_extractor_refuses_a_module_of_another_oscal_version(tmp_path):
    manifest, modules = _manifest(tmp_path, MODULE.replace("<schema-version>1.2.3", "<schema-version>1.2.1"))
    with pytest.raises(ValueError, match="schema-version"):
        extract.extract(manifest, modules)


def test_the_checked_in_table_is_generated_from_the_pinned_modules():
    manifest = json.loads((REPO / "schemas" / "nist" / "manifest.json").read_text(encoding="utf-8"))
    expected = extract.render(extract.extract(manifest, extract.MODULES_DIR))
    assert (REPO / "schemas" / "nist" / "name-lists.json").read_text(encoding="utf-8") == expected


@pytest.fixture(scope="module")
def table():
    return nist_names.load_table()


def _catalog(**overrides) -> dict:
    body = {"uuid": "11111111-1111-4111-8111-111111111111", "metadata": {"title": "t", "props": []},
            "groups": [{"id": "g", "title": "G", "controls": [{"id": "c", "title": "C"}]}]}
    body.update(overrides)
    return {"catalog": body}


def test_names_that_nist_defines_pass(table):
    data = _catalog()
    data["catalog"]["metadata"]["props"] = [{"name": "keywords", "value": "x"}, {"name": "resolution-tool", "value": "y"}]
    control = data["catalog"]["groups"][0]["controls"][0]
    control["props"] = [{"name": "label", "value": "1"}, {"name": "status", "value": "withdrawn"}]
    control["parts"] = [{"name": "statement", "prose": "p"}]
    assert nist_names.check(data, table) == []


def test_a_name_outside_the_list_is_found_with_its_location(table):
    data = _catalog()
    data["catalog"]["metadata"]["props"] = [{"name": "country", "value": "XX"}]
    findings = nist_names.check(data, table)
    assert len(findings) == 1
    assert findings[0].startswith("catalog.metadata.props[0]: prop name 'country' is not allowed without an ns")


def test_a_prop_under_a_namespace_is_not_checked(table):
    data = _catalog()
    control = data["catalog"]["groups"][0]["controls"][0]
    control["props"] = [{"name": "applicability", "ns": "https://example.org/ns", "value": "v", "class": "c"}]
    assert nist_names.check(data, table) == []


def test_a_prop_with_the_nist_namespace_is_checked_like_one_without(table):
    data = _catalog()
    control = data["catalog"]["groups"][0]["controls"][0]
    control["props"] = [{"name": "applicability", "ns": nist_names.NIST_NS, "value": "v"}]
    assert len(nist_names.check(data, table)) == 1


def test_a_part_name_outside_the_list_is_found(table):
    data = _catalog()
    control = data["catalog"]["groups"][0]["controls"][0]
    control["parts"] = [{"name": "assessment-criteria", "prose": "p"}]
    findings = nist_names.check(data, table)
    assert len(findings) == 1 and "part name 'assessment-criteria'" in findings[0]


def test_a_prop_without_a_list_of_its_own_is_held_to_the_generic_list(table):
    """A role has no list of its own; `oscal-cli` allows `marking` only (ADR-023, cross-check)."""
    def catalog(name):
        return {"catalog": {"uuid": "u", "metadata": {"title": "t", "roles": [
            {"id": "r", "title": "R", "props": [{"name": name, "value": "v"}]}]}}}
    assert nist_names.check(catalog("marking"), table) == []
    findings = nist_names.check(catalog("anything"), table)
    assert len(findings) == 1 and "prop name 'anything'" in findings[0] and "role" in findings[0]


def test_where_nist_states_no_list_for_a_part_nothing_is_checked(table):
    data = {"mapping-collection": {"uuid": "u", "metadata": {"title": "t"},
                                   "mappings": [{"uuid": "m", "parts": [{"name": "anything", "prose": "p"}]}]}}
    assert nist_names.check(data, table) == []


def test_the_scope_statement_names_what_is_not_checked(table):
    text = nist_names.scope_statement(table)
    assert text.startswith("checked: 29 closed name lists") and "not checked" in text and "340" in text


def _write(tmp_path: Path, data: dict) -> Path:
    import yaml
    path = tmp_path / "a.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return path


def test_the_validator_does_not_run_the_check_unless_asked(tmp_path):
    data = _catalog()
    data["catalog"]["metadata"].update({"version": "1", "last-modified": "2026-01-01T00:00:00Z",
                                        "oscal-version": "1.2.3", "props": [{"name": "country", "value": "XX"}]})
    path = _write(tmp_path, data)
    off = validate.validate_file(path, strict=False)
    on = validate.validate_file(path, strict=False, names=True)
    assert off["nist_names"]["status"] == "not-run" and off["ok"] is True
    assert on["nist_names"]["status"] == "fail" and on["ok"] is False
    assert "closed name lists" in on["nist_names"]["scope"]


def test_the_report_states_the_scope_of_the_check(tmp_path):
    data = _catalog()
    data["catalog"]["metadata"].update({"version": "1", "last-modified": "2026-01-01T00:00:00Z",
                                        "oscal-version": "1.2.3", "props": [{"name": "country", "value": "XX"}]})
    result = validate.validate_file(_write(tmp_path, data), strict=False, names=True)
    text = validate.render_markdown(validate.build_report(result, strict=False))
    assert "## NIST name lists (ADR-023)" in text and "not checked" in text


def test_an_oscal4rail_native_root_is_skipped(tmp_path):
    rule_set = REPO / "examples" / "rules" / "example-rules.yaml"
    result = validate.validate_file(rule_set, strict=True, names=True)
    assert result["nist_names"]["status"] == "skipped"


def test_a_name_of_a_descendant_list_holds_for_the_direct_parts_too(table):
    """`oscal-control-statement-part-name` targets `.//part`; its names hold for the direct parts
    of a control as well, so `assessment-objective` is no finding there (ADR-023 D6, result)."""
    data = {"catalog": {"uuid": "u", "metadata": {"title": "t"}, "controls": [
        {"id": "c-1", "title": "C", "parts": [{"name": "assessment-objective", "prose": "p"}]}]}}
    assert nist_names.check(data, table) == []
