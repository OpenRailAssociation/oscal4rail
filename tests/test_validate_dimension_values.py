# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""The allowed values of a declared dimension are declared and enforced (CAT-08, CAT-09, #118)."""
import validate

NS = "https://oscal4rail.openrailassociation.org/ns"


def _value(dimension, value):
    return {"name": "applicability-value", "ns": NS, "class": dimension, "value": value}


def _declare(catalog, *values):
    catalog["catalog"]["metadata"]["props"].extend(values)


def _control(catalog, cid):
    return next(c for c in catalog["catalog"]["groups"][0]["controls"] if c["id"] == cid)


def _errors(catalog, write_yaml):
    result = validate.validate_file(write_yaml("c.yaml", catalog), strict=True)
    assert result["nist_pass"]["status"] == "pass", result["nist_pass"]["errors"]
    return result["o4r_pass"]["errors"]


FULL = (_value("location", "stop"), _value("location", "vehicle-interior"),
        _value("transport", "rail"), _value("transport", "bus"))


def test_a_catalog_without_declared_values_is_not_restricted(example_catalog, write_yaml):
    assert _errors(example_catalog, write_yaml) == []


def test_classes_within_the_declared_values_pass(example_catalog, write_yaml):
    _declare(example_catalog, *FULL)
    assert _errors(example_catalog, write_yaml) == []


def test_a_typo_in_a_class_is_an_error(example_catalog, write_yaml):
    _declare(example_catalog, *FULL)
    _control(example_catalog, "ex-1.1")["props"].append(
        {"name": "applicability", "value": "binding", "class": "haltstelle.rail"})
    assert _errors(example_catalog, write_yaml) == [
        "[control ex-1.1] applicability class 'haltstelle.rail': 'haltstelle' is not a declared "
        "applicability-value of dimension 'location' (allowed: stop, vehicle-interior) (catalog-format.md 6.3)"]


def test_a_dimension_without_declared_values_is_not_restricted(example_catalog, write_yaml):
    _declare(example_catalog, _value("location", "stop"), _value("location", "vehicle-interior"))
    _control(example_catalog, "ex-1.1")["props"].append(
        {"name": "applicability", "value": "binding", "class": "stop.ferry"})
    assert _errors(example_catalog, write_yaml) == []


def test_a_value_for_an_undeclared_dimension_is_an_error(example_catalog, write_yaml):
    _declare(example_catalog, _value("locaton", "stop"))
    errors = _errors(example_catalog, write_yaml)
    assert len(errors) == 1 and "names the dimension 'locaton', which the catalog does not declare" in errors[0]


def test_a_value_must_be_one_segment(example_catalog, write_yaml):
    # an empty value is already rejected by the NIST schema
    _declare(example_catalog, _value("location", "stop.rail"))
    errors = _errors(example_catalog, write_yaml)
    assert any("is not one non-empty path segment without a dot" in e for e in errors), errors


def test_a_value_declared_twice_is_an_error(example_catalog, write_yaml):
    _declare(example_catalog, _value("location", "stop"), _value("location", "stop"))
    errors = _errors(example_catalog, write_yaml)
    assert any("'stop' of dimension 'location' is declared more than once" in e for e in errors), errors


def test_a_prop_without_the_framework_namespace_is_not_a_declaration(example_catalog, write_yaml):
    foreign = _value("location", "stop")
    del foreign["ns"]
    _declare(example_catalog, foreign)
    _control(example_catalog, "ex-1.1")["props"].append(
        {"name": "applicability", "value": "binding", "class": "haltstelle.rail"})
    assert _errors(example_catalog, write_yaml) == []


# --- CAT-08: a catalog that uses classes declares its dimensions -------------------

def _drop_dimensions(catalog):
    props = catalog["catalog"]["metadata"]["props"]
    props[:] = [p for p in props if p["name"] != "applicability-dimension"]


def test_classes_without_a_declared_dimension_are_an_error(example_catalog, write_yaml):
    _drop_dimensions(example_catalog)
    assert _errors(example_catalog, write_yaml) == [
        "[catalog.metadata.props] the catalog uses applicability classes but declares no "
        "applicability-dimension (catalog-format.md 6.3)"]


def test_class_paths_of_unequal_length_are_not_required_to_declare(example_catalog, write_yaml):
    # known limit (#118): positional dimensions cannot describe them
    _drop_dimensions(example_catalog)
    _control(example_catalog, "ex-1.1")["props"].append(
        {"name": "applicability", "value": "binding", "class": "data.delivery.batch"})
    assert _errors(example_catalog, write_yaml) == []


def test_a_catalog_without_classes_needs_no_declaration(example_catalog, write_yaml):
    _drop_dimensions(example_catalog)
    for control in example_catalog["catalog"]["groups"][0]["controls"]:
        control["props"] = [p for p in control["props"] if p["name"] != "applicability"]
    assert _errors(example_catalog, write_yaml) == []
