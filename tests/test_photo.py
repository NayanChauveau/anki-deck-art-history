import copy
from pathlib import Path

import pytest
from pydantic import ValidationError

from art_history import catalog as catalog_module
from art_history.cards import generate
from art_history.catalog import Catalog, load
from art_history.locales import EDITIONS
from art_history.photo import (
    PhotoBranch,
    check_distinct_works,
    check_shared_creators,
    load_photo,
    photo_cards,
)
from art_history.selection import Level, load_levels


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


# --- cards ---------------------------------------------------------------------------------

CATALOG = Catalog.model_validate(
    {
        "works": {
            "Q1": {"title": L("Baiser"), "painters": ["Q10"], "file": "art-1.jpg"},
            "Q2": {"title": L("Milicien"), "painters": ["Q12"], "file": "art-2.jpg"},
            "Q20": {"title": L("t20"), "painters": ["Q10"], "file": "art-20.jpg"},
            "Q21": {"title": L("t21"), "painters": ["Q11"], "file": "art-21.jpg"},
        },
        "painters": {
            "Q10": {"name": L("Robert Doisneau"), "born": 1912, "died": 1994},
            "Q11": {"name": L("Man Ray"), "born": 1890, "died": 1976},
            "Q12": {"name": L("Robert Capa"), "born": 1913, "died": 1954},
        },
    }
)


SURREALISM = Level.model_validate(
    {
        "level": 1,
        "movements": [
            {
                "id": "surrealisme",
                "name": L("Surréalisme", "Surrealism"),
                "period": [1924, 1966],
                "place": L("France"),
            }
        ],
        "key_painters": {},
        "works": [],
    }
)


def cards(lang="fr"):
    data = copy.deepcopy(PHOTO_BRANCH)
    data["photographers"]["Q10"].update(
        country=L("France", "France"), anecdote=L("Il photographiait Paris")
    )
    data["photos"].append(
        {
            "id": "Q3",
            "title": L("Troisième"),
            "date": "1955",
            "movement": "humaniste",
            "kind": "art",
            "context": L("Ailleurs"),
            "note": L("n"),
            "photographer_name": L("Doisneau"),
            "image": "commons.wikimedia.org/x.jpg",
        }
    )
    data["photos"][0]["circa"] = True
    cat = copy.deepcopy(CATALOG.model_dump())
    cat["works"]["Q3"] = {"title": L("Troisième"), "painters": ["Q10"], "file": "art-3.jpg"}
    return photo_cards(validate(data), Catalog.model_validate(cat), EDITIONS[lang], [SURREALISM])


def by_id(lang="fr"):
    return {c.id: c for c in cards(lang)}


def test_each_photo_has_four_cards():
    c = by_id()
    for kind in ("photo-photographer", "photo-title", "photo-date", "photo-recall"):
        assert f"{kind}::Q1" in c
        assert c[f"{kind}::Q1"].branch == "photo"
        assert c[f"{kind}::Q1"].module == "photos"
    recall = c["photo-recall::Q1"]
    assert recall.image is None and recall.answer_image
    assert c["photo-photographer::Q1"].answer == "Robert Doisneau"
    assert c["photo-date::Q1"].answer == "v. 1950"


def test_photo_card_and_its_reverse_are_not_neighbours():
    ids = [c.id for c in cards()]
    for i, cid in enumerate(ids[:-1]):
        if cid.startswith("photo-title::"):
            assert ids[i + 1] != "photo-recall::" + cid.split("::")[1]
    titles = [i for i, c in enumerate(ids) if c.startswith("photo-title::")]
    recalls = [i for i, c in enumerate(ids) if c.startswith("photo-recall::")]
    assert max(titles) < min(recalls)
    modules = [c.module for c in cards()]
    assert modules.index("photographers") > max(i for i, m in enumerate(modules) if m == "photos")


def test_photographer_cards():
    c = by_id()
    assert "France" in c["photographer-origin::Q10"].answer
    assert "1912–1994" in c["photographer-origin::Q10"].answer
    assert 2 <= len(c["photographer-works::Q10"].back_images) <= 3
    assert "photographer-origin::Q11" not in c  # no country
    assert "photographer-anecdote::Q11" not in c
    assert "photographer-works::Q11" not in c  # fewer than two photos
    assert c["photographer-anecdote::Q10"].answer == "Robert Doisneau"


def test_style_and_pair_cards():
    c = by_id()
    assert c["photo-style::Q20"].answer == "Robert Doisneau"
    assert "Scènes de rue" in c["photo-style::Q20"].details
    pair = c["photo-pair::p1"]
    assert pair.image and pair.second_image and pair.module == "photographers"


def test_photo_tags():
    c = by_id()
    assert "photo-kind::history" in c["photo-title::Q2"].tags
    assert "photo-kind::art" in c["photo-title::Q1"].tags
    assert "movement::humaniste" in c["photo-date::Q2"].tags
    assert c["photo-title::Q2"].answer == "« Le Milicien mourant »"
    assert c["photo-photographer::Q2"].answer == "Robert Capa"


def test_photo_texts_in_both_languages():
    keys = (
        "who_photographed what_photo photo_date photo_recall photographer_origin "
        "photographer_works photographer_anecdote photo_style photo_pair context"
    ).split()
    for edition in EDITIONS.values():
        assert all(k in edition.text for k in keys)
    assert [c.id for c in cards("fr")] == [c.id for c in cards("en")]


def test_recall_card_answers_with_the_picture():
    from art_history.deck import fields

    recall = by_id()["photo-recall::Q1"]
    assert "« Le Baiser de l'Hôtel de Ville »" in recall.question
    assert recall.answer == "" and recall.answer_image.endswith("art-1.jpg")
    assert recall.details[0] == "v. 1950"
    assert recall.back_images == ()
    answer = fields(recall)[3]
    assert answer.startswith('<div class="artwork"><img src="') and "art-1.jpg" in answer


def test_photographer_name_does_not_hide_the_catalog_creator():
    c = by_id()
    # Q3 has photographer_name set but catalog creator Q10: it still counts for Q10.
    assert len(c["photographer-works::Q10"].back_images) == 2
    assert "« Troisième »" in c["photographer-works::Q10"].answer
    assert c["photo-photographer::Q3"].answer == "Doisneau"
    sources = c["photographer-works::Q10"].sources
    assert len(sources) == len(set(sources))


def test_the_branch_has_one_level():
    assert {c.level for c in cards()} == {1}
    with pytest.raises(ValidationError):
        validate(branch(level=2))


def test_photo_titles_are_unique_per_language():
    data = copy.deepcopy(PHOTO_BRANCH)
    data["photos"][1]["title"] = {"fr": "Autre titre", "en": "Le Baiser de l'Hôtel de Ville"}
    with pytest.raises(ValidationError, match="title"):
        validate(data)


def test_training_photo_is_by_its_photographer():
    cat = copy.deepcopy(CATALOG.model_dump())
    cat["works"]["Q20"]["painters"] = ["Q12"]
    with pytest.raises(ValueError, match="Q20"):
        check_shared_creators([SURREALISM], validate(PHOTO_BRANCH), Catalog.model_validate(cat))


def test_three_works_fit_side_by_side():
    from art_history.cards import Card
    from art_history.deck import fields

    def works(n):
        return Card(
            id="x",
            level=1,
            module="photographers",
            kind="photographer-works",
            question="q",
            answer="a",
            details=[],
            image=None,
            sources=[],
            back_images=("a.jpg",) * n,
        )

    assert 'style="max-width:calc(33% - 8px)"' in fields(works(3))[4]
    assert "33%" not in fields(works(2))[4]


def movement_cards(lang="fr", movements=None, events=None):
    data = copy.deepcopy(PHOTO_BRANCH)
    data["movements"][0]["figures"] = [L("Doisneau"), L("Cartier-Bresson")]
    if movements:
        movements(data["movements"])
    data["events"] = events or [
        {
            "id": "daguerreotype",
            "year": 1839,
            "place": L("Paris"),
            "name": L("Invention du daguerréotype", "Invention of the daguerreotype"),
            "impact": L("La photographie naît", "Photography is born"),
        },
        {
            "id": "kodak",
            "year": 1888,
            "place": L("Rochester"),
            "name": L("Le Kodak", "The Kodak"),
            "impact": L("Photo grand public", "Photography for all"),
        },
    ]
    cat = Catalog.model_validate(CATALOG.model_dump())
    return photo_cards(validate(data), cat, EDITIONS[lang], [SURREALISM])


def test_photo_movement_cards():
    c = {x.id: x for x in movement_cards()}
    assert c["photo-movement-period::humaniste"].answer == "1930–1960 · France"
    assert c["photo-movement-traits::humaniste"].answer == "a · b · c"
    assert c["photo-movement-figures::humaniste"].answer == "Doisneau, Cartier-Bresson"
    emblem = c["photo-movement-emblem::humaniste"]
    assert emblem.answer == "Photographie humaniste" and emblem.image
    period = c["photo-movement-period::surrealisme-photo"]
    assert "Peinture : Surréalisme" in period.details
    assert all(
        x.module == "movements" and x.branch == "photo" for x in c.values() if "movement" in x.kind
    )
    en = {x.id: x for x in movement_cards("en")}
    assert "Painting: Surrealism" in en["photo-movement-period::surrealisme-photo"].details


def test_movement_without_traits_has_no_traits_card():
    c = {x.id for x in movement_cards()}
    assert "photo-movement-traits::surrealisme-photo" not in c
    assert "photo-movement-figures::surrealisme-photo" not in c
    assert "photo-movement-emblem::surrealisme-photo" not in c


def test_photo_event_cards_reverse_last():
    ids = [x.id for x in movement_cards()]
    chrono = [i for i in ids if "event" in i]
    assert chrono == [
        "photo-event-year::daguerreotype",
        "photo-event-year::kodak",
        "photo-year-event::daguerreotype",
        "photo-year-event::kodak",
    ]
    c = {x.id: x for x in movement_cards()}
    assert c["photo-event-year::kodak"].answer == "1888"
    assert c["photo-year-event::kodak"].answer == "Le Kodak"
    assert c["photo-event-year::kodak"].module == "chronology"
    modules = [x.module for x in movement_cards()]
    assert modules.index("movements") > max(
        i for i, m in enumerate(modules) if m == "photographers"
    )


def test_painting_cards_untouched_by_painting_link():
    root = Path(__file__).resolve().parents[1]
    levels = load_levels(root)
    base = load(root / "data" / "catalog.yml")
    before = generate(levels, base, EDITIONS["fr"])
    movement_cards(movements=None)  # photo cards built with a painting link in between
    after = generate(levels, base, EDITIONS["fr"])
    assert before == after


# --- wiring: fetch, validate, build --------------------------------------------------------


def painting_level(works):
    return Level.model_validate(
        {
            "level": 1,
            "movements": [
                {
                    "id": "surrealisme",
                    "name": L("Surréalisme", "Surrealism"),
                    "period": [1924, 1966],
                    "place": L("France"),
                }
            ],
            "key_painters": {},
            "works": works,
        }
    )


def painting_work(qid):
    return {
        "id": qid,
        "title": L("Une peinture"),
        "date": "1930",
        "movement": "surrealisme",
        "place": L("Paris"),
        "note": L("n"),
    }


def test_fetch_keeps_photos_and_existing_entries(monkeypatch, tmp_path):
    previous = Catalog.model_validate(
        {
            "works": {"Q50": {"title": L("Rêve"), "painters": ["Q2"], "file": "art-50.jpg"}},
            "painters": {"Q2": {"name": L("Peintre"), "born": 1900, "died": 1980}},
        }
    )
    level = painting_level([painting_work("Q50")])
    asked = []

    def claims(ids, props):
        asked.extend(ids)
        return {"Q1": {"creator": ["Q10"]}}

    monkeypatch.setattr(catalog_module.wikidata, "claims", claims)
    monkeypatch.setattr(catalog_module.wikidata, "best_claims", lambda ids, props: {})
    monkeypatch.setattr(catalog_module.wikidata, "labels", lambda ids: {i: L(i) for i in ids})
    monkeypatch.setattr(catalog_module, "articles", lambda ids: {})
    monkeypatch.setattr(catalog_module.media, "usable_image", lambda *a: "commons/x.jpg")
    monkeypatch.setattr(catalog_module.media, "host_file", lambda *a: "art-1.jpg")
    result = catalog_module.fetch(
        [level, validate(PHOTO_BRANCH)],
        tmp_path,
        tmp_path,
        previous=previous,
        report=lambda m: None,
    )
    assert result.works["Q50"] == previous.works["Q50"]
    assert result.painters["Q2"] == previous.painters["Q2"]
    assert {"Q1", "Q2", "Q20", "Q21"} <= result.works.keys()
    assert "Q50" not in asked
    assert {"Q10", "Q11"} <= result.painters.keys()


def test_photo_cannot_rename_a_painting_creator():
    level = painting_level([painting_work("Q50")])
    cat = copy.deepcopy(CATALOG.model_dump())
    cat["works"]["Q50"] = {"title": L("Rêve"), "painters": ["Q12"], "file": "art-50.jpg"}
    data = branch(creator_names={"Q12": L("Autre nom")})
    with pytest.raises(ValueError, match="Q12"):
        check_shared_creators([level], validate(data), Catalog.model_validate(cat))
    check_shared_creators([level], validate(PHOTO_BRANCH), Catalog.model_validate(cat))


def test_photo_cannot_be_a_painting_work():
    level = painting_level([painting_work("Q1")])
    with pytest.raises(ValueError, match="painting and photography"):
        check_distinct_works([level], validate(PHOTO_BRANCH))
    check_distinct_works([painting_level([painting_work("Q99")])], validate(PHOTO_BRANCH))


def test_photo_needs_a_known_photographer():
    cat = copy.deepcopy(CATALOG.model_dump())
    cat["works"]["Q1"]["painters"] = []
    cat = Catalog.model_validate(cat)
    with pytest.raises(ValueError, match="Q1"):
        check_shared_creators([SURREALISM], validate(PHOTO_BRANCH), cat)
    data = copy.deepcopy(PHOTO_BRANCH)
    data["photos"][0]["photographer_name"] = L("Anonyme")
    check_shared_creators([SURREALISM], validate(data), cat)


def test_fetch_reads_the_photographer_property(monkeypatch, tmp_path):
    """Wikidata names a photograph's author with P14574 (photographer), not P170 (creator)."""
    asked = {}

    def claims(ids, props):
        asked.update(props)
        return {"Q1": {"creator": ["Q10"]}} if "P18" in props else {}

    monkeypatch.setattr(catalog_module.wikidata, "claims", claims)
    monkeypatch.setattr(catalog_module.wikidata, "best_claims", lambda ids, props: {})
    monkeypatch.setattr(catalog_module.wikidata, "labels", lambda ids: {i: L(i) for i in ids})
    monkeypatch.setattr(catalog_module, "articles", lambda ids: {})
    monkeypatch.setattr(catalog_module.media, "usable_image", lambda *a: "commons/x.jpg")
    monkeypatch.setattr(catalog_module.media, "host_file", lambda *a: "art-1.jpg")
    result = catalog_module.fetch([validate(PHOTO_BRANCH)], tmp_path, tmp_path, report=print)
    assert asked["P14574"] == asked["P170"] == "creator"
    assert result.works["Q1"].painters == ["Q10"]


def test_photo_selection_is_balanced():
    """The real selection (data/photo-1.yml) keeps the volumes and balances of the spec (5.4)."""
    root = Path(__file__).resolve().parents[1]
    levels = load_levels(root)
    photo = load_photo(root, {m.id for level in levels for m in level.movements})
    assert photo is not None
    assert 140 <= len(photo.photos) <= 170
    for kind in ("art", "history"):
        share = sum(p.kind == kind for p in photo.photos) / len(photo.photos)
        assert 0.45 <= share <= 0.55, kind
    assert len(photo.photographers) >= 35
    assert all(p.country for p in photo.photographers.values())
    assert len(photo.training) >= 50
    complete = [m for m in photo.movements if m.traits and m.figures and m.emblem]
    assert len(complete) >= 10
    assert len(photo.events) >= 12
    assert all(p.start >= 1826 for p in photo.photos)


def test_photographer_dates_and_gender_come_from_the_selection():
    data = copy.deepcopy(PHOTO_BRANCH)
    data["photographers"]["Q10"].update(
        country=L("France"), feminine=True, living=True, born=1913, circa_born=True
    )
    built = {c.id: c for c in photo_cards(validate(data), CATALOG, EDITIONS["fr"], [SURREALISM])}
    assert built["photographer-origin::Q10"].answer.startswith("France · née en v. 1913")


def test_dates_prefer_the_preferred_rank(monkeypatch):
    from art_history import wikidata

    rows = [
        {
            "item": wikidata.ENTITY + "Q1",
            "property": "birth",
            "value": "1390-01-01T00:00:00Z",
            "rank": "http://wikiba.se/ontology#NormalRank",
        },
        {
            "item": wikidata.ENTITY + "Q1",
            "property": "birth",
            "value": "1399-01-01T00:00:00Z",
            "rank": "http://wikiba.se/ontology#PreferredRank",
        },
        {
            "item": wikidata.ENTITY + "Q2",
            "property": "birth",
            "value": "1500-01-01T00:00:00Z",
            "rank": "http://wikiba.se/ontology#NormalRank",
        },
        {
            "item": wikidata.ENTITY + "Q2",
            "property": "birth",
            "value": "1480-01-01T00:00:00Z",
            "rank": "http://wikiba.se/ontology#DeprecatedRank",
        },
    ]
    monkeypatch.setattr(wikidata, "query", lambda sparql: rows)
    found = wikidata.best_claims(["Q1", "Q2"], {"P569": "birth"})
    assert found == {
        "Q1": {"birth": ["1399-01-01T00:00:00Z"]},
        "Q2": {"birth": ["1500-01-01T00:00:00Z"]},
    }
