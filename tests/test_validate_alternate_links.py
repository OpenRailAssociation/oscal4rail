# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""Multilingual model: one catalog per language, referencing each other (catalog-format.md §8)."""
import copy
from pathlib import Path

import pytest
import yaml

import validate

REPO = Path(__file__).resolve().parent.parent
MULTILINGUAL = REPO / "examples" / "multilingual"


def _language(catalog: dict, code: str | None) -> dict:
    """Set (or, with None, remove) the `language` prop of the catalog's metadata."""
    props = catalog["catalog"]["metadata"]["props"]
    props[:] = [p for p in props if p.get("name") != "language"]
    if code is not None:
        props.append({"name": "language", "ns": validate.O4R_NS, "value": code})
    return catalog


def _link(catalog: dict, href: str) -> dict:
    catalog["catalog"]["metadata"].setdefault("links", []).append({"rel": "alternate", "href": href, "text": "x"})
    return catalog


def _write(directory: Path, name: str, doc: dict) -> Path:
    path = directory / name
    path.write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True), encoding="utf-8")
    return path


def _o4r(path: Path) -> dict:
    return validate.validate_file(path, strict=True)["o4r_pass"]


@pytest.fixture
def pair(example_catalog, tmp_path):
    """A German and a French catalog of the same regulation, linking to each other."""
    de = _link(_language(copy.deepcopy(example_catalog), "de"), "./fr.yaml")
    fr = _link(_language(copy.deepcopy(example_catalog), "fr"), "./de.yaml")
    return de, fr, tmp_path


def test_the_worked_examples_pass_without_a_note():
    for name in ("example-de.yaml", "example-fr.yaml"):
        o4r = _o4r(MULTILINGUAL / name)
        assert o4r["status"] == "pass", o4r["errors"]
        assert o4r["notes"] == []


def test_a_monolingual_catalog_has_nothing_to_check(example_catalog, tmp_path):
    o4r = _o4r(_write(tmp_path, "c.yaml", _language(copy.deepcopy(example_catalog), "de")))
    assert o4r["status"] == "pass" and o4r["notes"] == []


def test_two_catalogs_that_link_each_other_pass(pair):
    de, fr, directory = pair
    _write(directory, "fr.yaml", fr)
    o4r = _o4r(_write(directory, "de.yaml", de))
    assert o4r["status"] == "pass", o4r["errors"]
    assert o4r["notes"] == []


def test_a_link_without_a_back_link_is_a_note_not_a_finding(pair):
    de, fr, directory = pair
    fr["catalog"]["metadata"]["links"] = []
    _write(directory, "fr.yaml", fr)
    o4r = _o4r(_write(directory, "de.yaml", de))
    assert o4r["status"] == "pass", o4r["errors"]
    assert any("does not link back" in n for n in o4r["notes"])


def test_a_link_to_a_missing_file_is_a_finding(pair):
    de, _, directory = pair
    o4r = _o4r(_write(directory, "de.yaml", de))
    assert o4r["status"] == "fail"
    assert any("does not point to an existing file" in e for e in o4r["errors"])


def test_a_link_to_a_catalog_in_the_same_language_is_a_finding(pair):
    de, fr, directory = pair
    _language(fr, "de")
    _write(directory, "fr.yaml", fr)
    o4r = _o4r(_write(directory, "de.yaml", de))
    assert o4r["status"] == "fail"
    assert any("declares the same language (de)" in e for e in o4r["errors"])


def test_a_link_to_the_catalog_itself_is_a_finding(example_catalog, tmp_path):
    catalog = _link(_language(copy.deepcopy(example_catalog), "de"), "./de.yaml")
    o4r = _o4r(_write(tmp_path, "de.yaml", catalog))
    assert o4r["status"] == "fail"
    assert any("points to the catalog itself" in e for e in o4r["errors"])


def test_a_target_without_a_language_is_a_finding(pair):
    de, fr, directory = pair
    _language(fr, None)
    _write(directory, "fr.yaml", fr)
    o4r = _o4r(_write(directory, "de.yaml", de))
    assert any("declares no language" in e for e in o4r["errors"])


def test_a_target_that_is_not_a_catalog_is_a_finding(pair, example_rules):
    de, _, directory = pair
    _write(directory, "fr.yaml", example_rules)
    o4r = _o4r(_write(directory, "de.yaml", de))
    assert any("does not point to a catalog" in e for e in o4r["errors"])


def test_a_link_to_a_url_is_noted_and_not_followed(example_catalog, tmp_path):
    catalog = _link(_language(copy.deepcopy(example_catalog), "de"), "https://example.org/fr.yaml")
    o4r = _o4r(_write(tmp_path, "de.yaml", catalog))
    assert o4r["status"] == "pass", o4r["errors"]
    assert any("is a URL, not a local file" in n for n in o4r["notes"])


def test_other_link_relations_are_not_followed(example_catalog, tmp_path):
    catalog = _language(copy.deepcopy(example_catalog), "de")
    catalog["catalog"]["metadata"]["links"] = [{"rel": "canonical", "href": "./does-not-exist.yaml"}]
    o4r = _o4r(_write(tmp_path, "de.yaml", catalog))
    assert o4r["status"] == "pass", o4r["errors"]
