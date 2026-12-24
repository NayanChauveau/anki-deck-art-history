import copy

import pytest
from pydantic import ValidationError

from art_history.sculpture import SculptureBranch, format_date, load_sculpture


def L(fr: str, en: str | None = None) -> dict[str, str]:
    return {"fr": fr, "en": en or fr}


def LS(*items: str) -> dict[str, list[str]]:
    return {"fr": list(items), "en": list(items)}


SCULPTURE_BRANCH = {
    "level": 1,
    "movements": [
        {
            "id": "grece-classique",
            "kind": "movement",
            "name": L("Grèce classique"),
            "period": [-480, -323],
            "place": L("Grèce"),
            "traits": LS("a", "b", "c"),
            "figures": [L("Phidias")],
            "emblem": "Q1",
            "painting": "renaissance",
        },
        {
            "id": "egypte",
            "kind": "civilisation",
            "name": L("Égypte antique"),
            "period": [-3000, -30],
            "place": L("Égypte"),
        },
    ],
    "events": [
        {
            "id": "e1",
            "year": 1500,
            "place": L("Rome"),
            "name": L("Un événement"),
            "impact": L("Un impact"),
        },
    ],
    "sculptors": {
        "Q10": {"name": "Phidias", "movement": "grece-classique", "highlights": ["Q1"]},
        "Q11": {"name": "Praxitèle", "movement": "grece-classique"},
    },
    "styles": {"Q10": L("Majesté"), "Q11": L("Grâce")},
    "sculptures": [
        {
            "id": "Q1",
            "title": L("Athéna Parthénos"),
            "year": -438,
            "movement": "grece-classique",
            "region": "west",
            "place": L("Athènes"),
            "note": L("Une note"),
        },
        {
            "id": "Q2",
            "title": L("Le Scribe accroupi"),
            "year": -2600,
            "circa": True,
            "movement": "egypte",
            "region": "africa",
            "origin": L("Égypte antique"),
            "anonymous": True,
            "place": L("Paris"),
            "note": L("Une note"),
        },
    ],
    "training": [
        {"id": "Q3", "painter": "Q10", "movement": "grece-classique", "title": L("Une frise")},
        {"id": "Q4", "painter": "Q11", "movement": "grece-classique", "title": L("Un torse")},
    ],
    "pairs": [{"id": "p1", "works": ["Q3", "Q4"], "clue": L("Un indice")}],
}

OTHER = {"renaissance", "humaniste"}


def build(**changes):
    data = copy.deepcopy(SCULPTURE_BRANCH)
    data.update(changes)
    return data


def validate(data):
    return SculptureBranch.model_validate(data, context={"other_movements": set(OTHER)})


def test_format_date():
    assert format_date(1504, None, False, False, "fr") == "1504"
    assert format_date(-190, None, True, False, "fr") == "v. 190 av. J.-C."
    assert format_date(-190, None, True, False, "en") == "c. 190 BC"
    assert format_date(1100, 1499, False, True, "fr") == "XIIe–XVe s."
    assert format_date(1100, 1499, False, True, "en") == "12th–15th c."
    assert format_date(-450, -440, True, False, "fr") == "v. 450–440 av. J.-C."
    assert format_date(-30, 14, False, False, "fr") == "30 av. J.-C.–14 apr. J.-C."
    assert format_date(-30, 14, False, False, "en") == "30 BC–14 AD"
    assert format_date(1504, 1510, False, False, "en") == "1504–1510"
    assert format_date(1100, None, False, True, "en") == "12th c."
    assert format_date(-190, None, False, True, "fr") == "IIe s. av. J.-C."
    assert format_date(-190, None, False, True, "en") == "2nd c. BC"
    assert format_date(-150, 50, False, True, "fr") == "IIe s. av. J.-C.–Ier s. apr. J.-C."
    assert format_date(-150, 50, False, True, "en") == "2nd c. BC–1st c. AD"
    assert format_date(-600, -401, False, True, "fr") == "VIe–Ve s. av. J.-C."
    assert format_date(-600, -401, False, True, "en") == "6th–5th c. BC"
    assert format_date(1, 99, False, True, "fr") == "Ier s."
    assert format_date(-50, None, False, True, "fr") == "Ier s. av. J.-C."


def test_valid_selection_loads():
    branch = validate(build())
    assert [w.id for w in branch.all_works] == ["Q1", "Q2", "Q3", "Q4"]
    assert set(branch.key_painters) == {"Q10", "Q11"}


def test_load_sculpture_without_file(tmp_path):
    assert load_sculpture(tmp_path, set()) is None


def test_movement_ids_must_not_reuse_other_branches():
    data = build()
    data["movements"][0]["id"] = "renaissance"
    data["sculptors"]["Q10"]["movement"] = "renaissance"
    data["sculptures"][0]["movement"] = "renaissance"
    data["training"][0]["movement"] = "renaissance"
    data["training"][1]["movement"] = "renaissance"
    with pytest.raises(ValidationError, match="reuse other branches"):
        validate(data)


def test_civilisation_has_no_figures():
    data = build()
    data["movements"][1]["figures"] = [L("Quelqu'un")]
    with pytest.raises(ValidationError, match="no figures"):
        validate(data)


def test_anonymous_needs_origin_and_civilisation():
    data = build()
    del data["sculptures"][1]["origin"]
    with pytest.raises(ValidationError, match="needs an origin"):
        validate(data)
    data = build()
    data["sculptures"][1]["movement"] = "grece-classique"
    data["sculptures"][1]["origin"] = L("Grèce")
    with pytest.raises(ValidationError, match="belongs to a civilisation"):
        validate(data)


def test_anonymous_cannot_name_a_sculptor():
    for extra in ({"sculptor_name": L("Quelqu'un")}, {"attributed": True}):
        data = build()
        data["sculptures"][1].update(extra)
        with pytest.raises(ValidationError, match="names no sculptor"):
            validate(data)


def test_emblem_inside_period():
    data = build()
    data["movements"][0]["period"] = [-300, -200]
    with pytest.raises(ValidationError, match="outside the period"):
        validate(data)


def test_training_is_not_a_famous_work():
    data = build()
    data["training"][0]["id"] = "Q1"
    data["pairs"] = []
    with pytest.raises(ValidationError, match="also a sculpture"):
        validate(data)


def test_sculptor_highlights_are_his_works():
    data = build()
    data["sculptors"]["Q10"]["highlights"] = ["Q99"]
    with pytest.raises(ValidationError, match="highlights are not sculptures"):
        validate(data)


def test_titles_unique_per_language():
    data = build()
    data["sculptures"][1]["title"] = L("Athéna Parthénos")
    with pytest.raises(ValidationError, match="titles appear twice"):
        validate(data)


def test_pair_needs_two_sculptors():
    data = build()
    data["training"][1]["painter"] = "Q10"
    with pytest.raises(ValidationError, match="needs two sculptors"):
        validate(data)


def test_events_distinct():
    data = build()
    data["events"].append({**data["events"][0], "id": "e2"})
    with pytest.raises(ValidationError, match="distinct ids and years"):
        validate(data)


def test_dates_make_sense():
    cases = [
        ({"year": 0}, "no year 0"),
        ({"year_end": -500}, "year_end is before year"),
        ({"circa": True, "century": True}, "cannot go together"),
    ]
    for change, message in cases:
        data = build()
        data["sculptures"][0].update(change)
        with pytest.raises(ValidationError, match=message):
            validate(data)


def test_period_makes_sense():
    for period, message in (([-300, -400], "ends before"), ([-300, 0], "no year 0")):
        data = build()
        data["movements"][0]["period"] = period
        data["movements"][0]["emblem"] = None
        with pytest.raises(ValidationError, match=message):
            validate(data)


def test_traits_in_both_languages():
    data = build()
    data["movements"][0]["traits"] = {"fr": ["a", "b", "c"], "en": ["a", "b", "c", "d"]}
    with pytest.raises(ValidationError, match="same|three traits|as many"):
        validate(data)
