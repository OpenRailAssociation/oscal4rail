# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""The validator enforces the projection-profile constraints and checks across artifacts (#107).

Form only: declared roles and parties, cited basis, scope covers the control, sign-off
present, every exclusion recorded. No check of the legal validity of an authority.
"""
import copy

import pytest
import yaml

import validate

O4R = "https://oscal4rail.openrailassociation.org/ns"
ORG, PERSON_A, PERSON_B = ("f9ec32a9-c0ae-4fac-8712-e9d059780b41", "4698208b-2cc3-4dcc-a94a-f3b31a77c121",
                           "849ca42c-d405-48db-8251-725cbb86d410")
A_UUID = "e9c569a7-4ee7-429f-b1ac-be912565a160"


def _p(name, value, **extra):
    return {"name": name, "ns": O4R, "value": value, **extra}


def _meta(title, *props, links=None):
    meta = {"title": title, "last-modified": "2026-12-02T12:00:00Z", "version": "1.0", "oscal-version": "1.2.3",
            "props": list(props)}
    if links:
        meta["links"] = links
    return meta


def _rules(example_rules):
    rules = copy.deepcopy(example_rules)
    rules["rule-set"]["catalog-ref"]["href"] = "example-catalog.yaml"
    rules["rule-set"]["rules"][1]["tailorable"] = True  # ex-1.2
    return rules


def _basis():
    authority = [_p("authority-basis", "Illustrative citation."), _p("authority-level", "company"),
                 _p("authority-scope", "ex-1.3"), _p("valid-from", "2026-01-01"), _p("valid-until", "2027-12-31")]
    return {"profile-basis": {
        "uuid": "4e9c3856-7ea1-48c4-abae-c73e3ad6b376",
        "metadata": {**_meta("basis"), "props": None,
                     "roles": [{"id": "risk-owner", "title": "Risk owner"},
                               {"id": "board", "title": "Board", "props": authority}],
                     "parties": [{"uuid": ORG, "type": "organization", "name": "Org"},
                                 {"uuid": PERSON_A, "type": "person", "name": "A"},
                                 {"uuid": PERSON_B, "type": "person", "name": "B"}],
                     "responsible-parties": [{"role-id": "risk-owner", "party-uuids": [PERSON_A]},
                                             {"role-id": "board", "party-uuids": [PERSON_B]}]},
        "rule-set-ref": {"href": "rules.yaml", "version": "1.0"},
        "risk-classes": {"defined-by-role": "risk-owner", "classes": [
            {"id": "elevated", "label": "Elevated", "binds-to": {"scale": "protection", "value": "high"}}]},
    }}


def _classification(rid, modality, binding, rank, tailorable):
    return [_p("rule-id", rid), _p("modality", modality), _p("binding", binding), _p("rank", rank),
            _p("polarity", "required"), _p("tailorable", tailorable)]


def _profile_a():
    return {"profile": {
        "uuid": A_UUID,
        "metadata": _meta("A", _p("profile-kind", "generated"), _p("rule-set-href", "rules.yaml"),
                          _p("rule-set-version", "1.0"), _p("evaluation-date", "2026-12-02"),
                          _p("context", "stop", **{"class": "location"}), _p("context", "rail", **{"class": "transport"}),
                          links=[{"href": "basis.yaml", "rel": "profile-basis"}]),
        "imports": [{"href": "example-catalog.yaml", "include-controls": [{"with-ids": ["ex-1.1", "ex-1.2", "ex-1.3"]}]}],
        "merge": {"as-is": True},
        "modify": {"alters": [
            {"control-id": "ex-1.1", "adds": [{"props": _classification("ex-1.1", "binding", "true", "1", "false")}]},
            {"control-id": "ex-1.2", "adds": [{"props": _classification("ex-1.2", "recommended", "false", "2", "true")}]},
            {"control-id": "ex-1.3", "adds": [{"props": _classification("ex-1.3", "binding", "true", "1", "false")
                                                       + [_p("lifecycle", "deprecated")]}]},  # rule legacy-only
        ]},
    }}


def _record(uuid, cid, basis, **fields):
    base = {"control-id": cid, "catalog-version": "1.0", "basis": basis, "decision-date": "2026-12-01",
            "profile-version": "1.0", "signed-off-date": "2026-12-01"}
    base.update(fields)
    return {"uuid": uuid, "title": f"Decision {cid}", "description": "Rationale.",
            "props": [_p("o4r-artifact", "tailoring-decision")] + [_p(k, v) for k, v in base.items()]}


def _profile_b():
    return {"profile": {
        "uuid": "f9b9dbe2-06bf-47e9-b443-02f9f688f8f5",
        "metadata": _meta("B", _p("profile-kind", "organisational"), _p("generated-profile-uuid", A_UUID),
                          links=[{"href": "basis.yaml", "rel": "profile-basis"}]),
        "imports": [{"href": "a.yaml", "include-all": {}, "exclude-controls": [{"with-ids": ["ex-1.2", "ex-1.3"]}]}],
        "merge": {"as-is": True},
        "back-matter": {"resources": [
            _record("e15df4d4-cca5-4af4-85a2-5e41eabc6487", "ex-1.2", "risk", **{
                "risk-class": "elevated", "responsible-role": "risk-owner", "responsible-party": PERSON_A,
                "signed-off-by": PERSON_A}),
            _record("3a7301be-060d-4434-b553-6dbf0b08e3b4", "ex-1.3", "authority", **{
                "authority-role": "board", "responsible-role": "board", "responsible-party": PERSON_B,
                "signed-off-by": PERSON_B}),
        ]},
    }}


@pytest.fixture
def world(tmp_path, example_catalog, example_rules):
    """Write catalog, rule-set, basis, A and B; return a function that validates one of them."""
    def _write(name, doc):
        (tmp_path / name).write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True), encoding="utf-8")

    docs = {"example-catalog.yaml": example_catalog, "rules.yaml": _rules(example_rules), "basis.yaml": _basis(),
            "a.yaml": _profile_a(), "b.yaml": _profile_b()}
    docs["basis.yaml"]["profile-basis"]["metadata"].pop("props")

    def _validate(name, mutate=None):
        current = copy.deepcopy(docs)
        if mutate:
            mutate(current)
        for file_name, doc in current.items():
            _write(file_name, doc)
        return validate.validate_file(tmp_path / name, strict=True)
    return _validate


def _errors(result):
    return result["o4r_pass"]["errors"]


def test_the_subtype_is_dispatched_by_profile_kind(world):
    result = world("a.yaml")
    assert result["subtype"] == "projection-profile"
    assert result["o4r_pass"]["schema"] == "oscal4rail-profile-projection-constraints.schema.json"


@pytest.mark.parametrize("name", ["a.yaml", "b.yaml", "basis.yaml", "rules.yaml"])
def test_the_consistent_world_passes(world, name):
    result = world(name)
    assert result["ok"], (result["nist_pass"]["errors"], _errors(result))


def test_a_cascade_profile_is_still_checked_by_the_cascade_schema(repo):
    result = validate.validate_file(repo / "examples/profiles/company-over-bsi-grundschutz.profile.yaml", strict=True)
    assert result["subtype"] == "profile"


# --- generated profile A --------------------------------------------------------------

def _a(fn):
    return lambda docs: fn(docs["a.yaml"]["profile"])


@pytest.mark.parametrize("mutate,expected", [
    (_a(lambda p: p["metadata"]["props"].pop(4)), "context is incomplete: the rule-set reads context('location')"),
    (_a(lambda p: p["metadata"]["props"][2].update(value="2.0")), "rule-set-version '2.0'"),
    (_a(lambda p: p["metadata"]["props"][1].update(value="missing.yaml")), "rule-set-href: 'missing.yaml' does not resolve"),
    (_a(lambda p: p["modify"]["alters"][0]["adds"][0]["props"][2].update(value="false")),
     "control ex-1.1: classification 'binding' is 'false', the rule says 'true'"),
    (_a(lambda p: p["modify"]["alters"][1]["adds"][0]["props"][5].update(value="false")),
     "control ex-1.2: classification 'tailorable' is 'false', the rule says 'true'"),
    (_a(lambda p: p["modify"]["alters"][0]["adds"][0]["props"][0].update(value="ex-9.9")),
     "control ex-1.1: rule-id 'ex-9.9' is not a rule of this control"),
    (_a(lambda p: p["modify"]["alters"][2]["adds"][0]["props"].pop()),
     "control ex-1.3: the rule is deprecated, the profile must state lifecycle 'deprecated'"),
    (_a(lambda p: p["modify"]["alters"][0]["adds"][0]["props"].append(_p("lifecycle", "deprecated"))),
     "control ex-1.1: lifecycle 'deprecated' is stated, the rule is not deprecated"),
])
def test_a_generated_profile_must_match_its_rule_set(world, mutate, expected):
    errors = _errors(world("a.yaml", mutate))
    assert any(expected in e for e in errors), errors


# --- organisational profile B ---------------------------------------------------------

def _b(fn):
    return lambda docs: fn(docs["b.yaml"]["profile"])


def _record_props(profile, index):
    return profile["back-matter"]["resources"][index]["props"]


def _set(props, name, value):
    next(p for p in props if p["name"] == name)["value"] = value


@pytest.mark.parametrize("mutate,expected", [
    (_b(lambda p: p["back-matter"]["resources"].pop(1)), "control ex-1.3: excluded without a decision record"),
    (_b(lambda p: p["imports"][0]["exclude-controls"][0]["with-ids"].remove("ex-1.3")),
     "decision record for control ex-1.3: the control is not excluded"),
    (_b(lambda p: p["metadata"]["props"][1].update(value="00000000-0000-4000-8000-000000000000")),
     "generated-profile-uuid '00000000-0000-4000-8000-000000000000' != uuid"),
    (_b(lambda p: _set(_record_props(p, 1), "authority-role", "ceo")), "authority-role 'ceo' is not a role"),
    (_b(lambda p: _set(_record_props(p, 0), "responsible-role", "ciso")), "responsible-role 'ciso' is not a role"),
    (_b(lambda p: _set(_record_props(p, 0), "signed-off-by", ORG.replace("f9", "aa", 1))), "signed-off-by"),
    (_b(lambda p: _set(_record_props(p, 0), "risk-class", "critical")), "risk-class 'critical' is not a class"),
    (_b(lambda p: _set(_record_props(p, 0), "profile-version", "0.9")), "profile-version '0.9'"),
    (_b(lambda p: _set(_record_props(p, 0), "catalog-version", "0.9")),
     "decision record for control ex-1.2: catalog-version '0.9' != version '1.0' of the catalog"),
    (_b(lambda p: _set(_record_props(p, 1), "decision-date", "2028-01-01")), "is outside the validity of 'board'"),
    (lambda d: _set(d["basis.yaml"]["profile-basis"]["metadata"]["roles"][1]["props"], "authority-scope", "ex-1.1"),
     "the control is not in the authority-scope of 'board'"),
    (lambda d: d["rules.yaml"]["rule-set"]["rules"][1].pop("tailorable"),
     "risk basis, but no rule of the control is declared tailorable"),
])
def test_an_organisational_profile_is_checked_across_artifacts(world, mutate, expected):
    errors = _errors(world("b.yaml", mutate))
    assert any(expected in e for e in errors), errors


def test_the_imported_profile_must_be_generated(world):
    def make_a_organisational(docs):
        docs["a.yaml"]["profile"]["metadata"]["props"][0]["value"] = "organisational"
    errors = _errors(world("b.yaml", make_a_organisational))
    assert any("not a generated profile" in e for e in errors), errors


def _set_catalog_level(docs, level):
    _set(docs["example-catalog.yaml"]["catalog"]["metadata"]["props"], "cascade-level", level)


def test_the_authority_floor_rejects_an_exclusion_of_a_higher_norm(world):
    """§7.3, first case: a norm at national level, an authority at company level (PP-13)."""
    errors = _errors(world("b.yaml", lambda d: _set_catalog_level(d, "national")))
    assert any("decision record for control ex-1.3: authority floor: the norm is at cascade level 'national'"
               in e for e in errors), errors


def test_the_authority_floor_admits_an_exclusion_at_the_same_level(world):
    """§7.3, second case: an internal guideline at company level, an authority at company level."""
    assert world("b.yaml", lambda d: _set_catalog_level(d, "company"))["ok"]


def test_the_authority_floor_admits_an_authority_above_the_norm(world):
    def higher_authority(docs):
        _set_catalog_level(docs, "national")
        _set(docs["basis.yaml"]["profile-basis"]["metadata"]["roles"][1]["props"], "authority-level", "eu")
    assert world("b.yaml", higher_authority)["ok"]


def test_the_authority_floor_does_not_apply_to_a_risk_basis(world):
    # ex-1.2 is excluded on a risk basis: its admissibility is the tailorable rule, not an authority level
    errors = _errors(world("b.yaml", lambda d: _set_catalog_level(d, "international")))
    assert not any("ex-1.2: authority floor" in e for e in errors), errors


def test_no_check_on_the_legal_validity_of_an_authority(world):
    # any cited text is accepted as the basis: the framework checks that it is cited, not what it says
    def odd_basis(docs):
        _set(docs["basis.yaml"]["profile-basis"]["metadata"]["roles"][1]["props"], "authority-basis", "x")
    assert world("b.yaml", odd_basis)["ok"]
