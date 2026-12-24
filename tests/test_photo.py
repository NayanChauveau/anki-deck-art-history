import copy

import pytest
from pydantic import ValidationError

from art_history.photo import PhotoBranch, load_photo


def L(fr: str, en: str | None = None) -> dict[str, str]:
    return {"fr": fr, "en": en or fr}


def LS(*items: str) -> dict[str, list[str]]:
    return {"fr": list(items), "en": list(items)}


PHOTO_BRANCH = {
    "level": 1,
    "movements": [
        {
            "id": "humaniste",
            "name": L("Photographie humaniste"),
            "period": [1930, 1960],
            "place": L("France"),
            "traits": LS("a", "b", "c"),
            "emblem": "Q1",
        },
        {
            "id": "surrealisme-photo",
            "name": L("Surréalisme photographique"),
            "period": [1920, 1940],
            "place": L("France"),
            "painting": "surrealisme",
        },
    ],
    "photographers": {
        "Q10": {"name": "Doisneau", "movement": "humaniste"},
        "Q11": {"name": "Man Ray", "movement": "surrealisme-photo"},
    },
    "styles": {"Q10": L("Scènes de rue"), "Q11": L("Rayogrammes")},
    "photos": [
        {
            "id": "Q1",
            "title": L("Le Baiser de l'Hôtel de Ville"),
            "date": "1950",
            "movement": "humaniste",
            "kind": "art",
            "context": L("Paris"),
            "note": L("Une scène de rue"),
        },
        {
            "id": "Q2",
            "title": L("Le Milicien mourant"),
            "date": "1936",
            "movement": "humaniste",
            "kind": "history",
            "context": L("Espagne"),
            "note": L("Guerre civile"),
        },
    ],
    "training": [
        {"id": "Q20", "painter": "Q10", "movement": "humaniste", "title": L("Un titre")},
        {"id": "Q21", "painter": "Q11", "movement": "surrealisme-photo", "title": L("Autre")},
    ],
    "pairs": [{"id": "p1", "works": ["Q20", "Q21"], "clue": L("Indice")}],
}


def branch(**changes):
    data = copy.deepcopy(PHOTO_BRANCH)
    data.update(changes)
    return data


def validate(data):
    return PhotoBranch.model_validate(data, context={"painting_movements": {"surrealisme"}})


def test_valid_branch_loads():
    b = validate(PHOTO_BRANCH)
    assert len(b.all_works) == 4
    assert b.key_painters == b.photographers
    assert b.photos[0].start == 1950


def test_validates_without_context():
    data = copy.deepcopy(PHOTO_BRANCH)
    data["movements"][1]["painting"] = None  # no painting movements are known
    PhotoBranch.model_validate(data)


def test_movement_id_must_not_reuse_a_painting_movement():
    data = copy.deepcopy(PHOTO_BRANCH)
    data["movements"][1]["id"] = "surrealisme"
    data["photographers"]["Q11"]["movement"] = "surrealisme"
    data["photos"][0]["movement"] = "humaniste"
    data["training"][1]["movement"] = "surrealisme"
    with pytest.raises(ValidationError):
        validate(data)


def test_painting_link_must_exist():
    data = copy.deepcopy(PHOTO_BRANCH)
    data["movements"][1]["painting"] = "inconnu"
    with pytest.raises(ValidationError):
        validate(data)


def test_photo_needs_a_photo_movement():
    data = copy.deepcopy(PHOTO_BRANCH)
    data["photos"][0]["movement"] = "impressionnisme"
    with pytest.raises(ValidationError):
        validate(data)


def test_kind_is_art_or_history():
    data = copy.deepcopy(PHOTO_BRANCH)
    data["photos"][0]["kind"] = "sport"
    with pytest.raises(ValidationError):
        validate(data)


def test_emblem_traits_figures_pairs_are_checked():
    cases = []
    d = copy.deepcopy(PHOTO_BRANCH)
    d["movements"][0]["emblem"] = "Q404"
    cases.append(d)
    d = copy.deepcopy(PHOTO_BRANCH)
    d["movements"][1]["emblem"] = "Q1"  # a photo of another movement
    cases.append(d)
    d = copy.deepcopy(PHOTO_BRANCH)
    d["movements"][0]["traits"] = LS("a", "b")
    cases.append(d)
    d = copy.deepcopy(PHOTO_BRANCH)
    d["movements"][0]["figures"] = [L("a"), L("b"), L("c"), L("d")]
    cases.append(d)
    d = copy.deepcopy(PHOTO_BRANCH)
    d["pairs"][0]["works"] = ["Q20", "Q1"]  # not a training work
    cases.append(d)
    d = copy.deepcopy(PHOTO_BRANCH)
    d["training"][1]["painter"] = "Q10"  # same photographer twice
    cases.append(d)
    for data in cases:
        with pytest.raises(ValidationError):
            validate(data)


def test_other_references_are_checked():
    d = copy.deepcopy(PHOTO_BRANCH)
    d["photos"][1]["id"] = "Q1"
    with pytest.raises(ValidationError):
        validate(d)
    d = copy.deepcopy(PHOTO_BRANCH)
    d["training"][0]["id"] = "Q1"
    with pytest.raises(ValidationError):
        validate(d)
    d = copy.deepcopy(PHOTO_BRANCH)
    del d["styles"]["Q10"]
    with pytest.raises(ValidationError):
        validate(d)
    d = copy.deepcopy(PHOTO_BRANCH)
    d["photographers"]["Q10"]["movement"] = "nope"
    with pytest.raises(ValidationError):
        validate(d)


def test_load_photo_without_file_returns_none(tmp_path):
    assert load_photo(tmp_path, {"surrealisme"}) is None


def test_load_photo_reads_the_file(tmp_path):
    import yaml

    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "photo-1.yml").write_text(yaml.safe_dump(PHOTO_BRANCH), encoding="utf-8")
    assert load_photo(tmp_path, {"surrealisme"}).level == 1
