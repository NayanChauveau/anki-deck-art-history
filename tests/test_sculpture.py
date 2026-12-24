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


# --- cards ---------------------------------------------------------------------------------

CATALOG = {
    "works": {
        "Q1": {"title": L("Athéna"), "painters": ["Q10"], "file": "sc-1.jpg"},
        "Q2": {"title": L("Scribe"), "painters": [], "file": "sc-2.jpg"},
        "Q3": {"title": L("Frise"), "painters": ["Q10"], "file": "sc-3.jpg"},
        "Q4": {"title": L("Torse"), "painters": ["Q11"], "file": "sc-4.jpg"},
        "Q5": {"title": L("Zeus"), "painters": ["Q10"], "file": "sc-5.jpg"},
        "Q6": {"title": L("Hermès"), "painters": ["Q11"], "file": "sc-6.jpg"},
        "Q7": {"title": L("Aphrodite"), "painters": ["Q11"], "file": "sc-7.jpg"},
        "Q8": {"title": L("Nike"), "painters": [], "file": "sc-8.jpg"},
    },
    "painters": {
        "Q10": {"name": L("Phidias"), "born": -480, "died": -430},
        "Q11": {"name": L("Praxitèle"), "born": -400, "died": -330},
    },
}

PAINTING = {
    "level": 1,
    "movements": [
        {
            "id": "renaissance",
            "name": L("Renaissance"),
            "period": [1400, 1600],
            "place": L("Italie"),
        }
    ],
    "key_painters": {"Q11": {"name": "Praxitèle", "movement": "renaissance"}},
    "works": [],
}


def card_branch():
    data = build()
    data["sculptors"]["Q10"].update(country=L("Grèce", "Greece"), anecdote=L("Il fit l'Athéna"))
    data["sculptors"]["Q11"].update(country=L("Grèce", "Greece"), anecdote=L("Il fit l'Hermès"))
    data["sculptures"] += [
        {
            "id": "Q5",
            "title": L("Zeus d'Olympie"),
            "year": -435,
            "movement": "grece-classique",
            "region": "west",
            "place": L("Olympie"),
            "note": L("Une merveille"),
            "attributed": True,
        },
        {
            "id": "Q6",
            "title": L("Hermès portant Dionysos"),
            "year": -340,
            "circa": True,
            "movement": "grece-classique",
            "region": "west",
            "place": L("Olympie"),
            "note": L("n"),
        },
        {
            "id": "Q7",
            "title": L("Aphrodite de Cnide"),
            "year": -350,
            "movement": "grece-classique",
            "region": "west",
            "copy_of": L("copie romaine", "Roman copy"),
            "place": L("Rome"),
            "note": L("n"),
            "title_on_image": True,
        },
        {
            "id": "Q8",
            "title": L("Victoire de Samothrace"),
            "year": -190,
            "circa": True,
            "movement": "egypte",
            "region": "west",
            "origin": L("Grèce hellénistique"),
            "anonymous": True,
            "place": L("Paris"),
            "note": L("n"),
        },
    ]
    return data


def sculpture_cards_of(data=None, lang="fr", painting=True):
    from art_history.catalog import Catalog
    from art_history.locales import EDITIONS
    from art_history.sculpture import sculpture_cards
    from art_history.selection import Level

    levels = [Level.model_validate(PAINTING)] if painting else []
    branch = validate(data or card_branch())
    return sculpture_cards(branch, Catalog.model_validate(CATALOG), EDITIONS[lang], levels, None)


def by_id(data=None, lang="fr", painting=True):
    return {c.id: c for c in sculpture_cards_of(data, lang, painting)}


def test_known_author_gets_who_card_only():
    c = by_id()
    assert c["sculpture-sculptor::Q1"].answer == "Phidias"
    assert "sculpture-origin::Q1" not in c
    assert c["sculpture-sculptor::Q1"].branch == "sculpture"
    assert c["sculpture-sculptor::Q1"].module == "sculptures"


def test_anonymous_gets_origin_card_only():
    c = by_id()
    assert "sculpture-sculptor::Q2" not in c
    assert c["sculpture-origin::Q2"].answer == "Égypte antique · v. 2600 av. J.-C."
    for cid in c:
        kind, key = cid.split("::")
        if kind == "sculpture-sculptor":
            assert f"sculpture-origin::{key}" not in c


def test_attributed_shows_attribue_a():
    assert by_id()["sculpture-sculptor::Q5"].answer == "attribué à Phidias"
    assert by_id(lang="en")["sculpture-sculptor::Q5"].answer == "attributed to Phidias"


def test_bc_date_on_card():
    data = card_branch()
    data["sculptures"][3].update(year=-190, circa=True)  # Q6
    assert by_id(data)["sculpture-date::Q6"].answer == "v. 190 av. J.-C."
    assert by_id(data, "en")["sculpture-date::Q6"].answer == "c. 190 BC"


def test_copy_on_date_card():
    assert by_id()["sculpture-date::Q7"].answer == "original 350 av. J.-C., copie romaine"
    assert by_id(lang="en")["sculpture-date::Q7"].answer == "original 350 BC, Roman copy"


def test_painter_sculptor_has_no_origin_or_anecdote():
    c = by_id()
    assert "sculptor-origin::Q11" not in c
    assert "sculptor-anecdote::Q11" not in c
    assert "sculptor-works::Q11" in c
    assert c["sculptor-origin::Q10"].answer == "Grèce · 480–430 av. J.-C. · Grèce classique"
    assert c["sculptor-anecdote::Q10"].answer == "Phidias"
    # Without the painting level, Q11 is a sculptor like any other.
    assert "sculptor-origin::Q11" in by_id(painting=False)


def test_painting_work_creator_is_a_painting_creator():
    from art_history.catalog import Catalog
    from art_history.locales import EDITIONS
    from art_history.sculpture import sculpture_cards
    from art_history.selection import Level

    painting = copy.deepcopy(PAINTING)
    painting["key_painters"] = {"Q12": {"name": "X", "movement": "renaissance"}}
    painting["works"] = [
        {
            "id": "Q60",
            "title": L("Un tableau"),
            "date": "1500",
            "movement": "renaissance",
            "place": L("Florence"),
            "note": L("n"),
        }
    ]
    cat = copy.deepcopy(CATALOG)
    cat["works"]["Q60"] = {"title": L("t"), "painters": ["Q11"], "file": "p.jpg"}
    cat["painters"]["Q12"] = {"name": L("X")}
    built = sculpture_cards(
        validate(card_branch()),
        Catalog.model_validate(cat),
        EDITIONS["fr"],
        [Level.model_validate(painting)],
        None,
    )
    ids = {c.id for c in built}
    assert "sculptor-origin::Q11" not in ids and "sculptor-origin::Q10" in ids


def test_sculptor_works_highlights_first():
    c = by_id()
    works = c["sculptor-works::Q10"]
    assert works.answer.startswith("« Athéna Parthénos »")
    assert 2 <= len(works.back_images) <= 3
    assert works.back_images[0].endswith("sc-1.jpg")
    assert works.question == "Phidias : quelles sculptures phares ?"
    assert len(works.sources) == len(set(works.sources))


def test_feminine_sculptor():
    data = card_branch()
    data["sculptors"]["Q10"].update(feminine=True, living=True, born=1954)
    c = by_id(data)
    assert c["sculptor-origin::Q10"].answer.startswith("Grèce · née en 1954")
    assert c["sculptor-anecdote::Q10"].question.startswith("Quelle sculptrice ?")


def test_recall_answer_is_the_image():
    from art_history.deck import fields

    recall = by_id()["sculpture-recall::Q1"]
    assert recall.question == "« Athéna Parthénos » — Phidias : à quoi ressemble cette œuvre ?"
    assert recall.image is None and recall.answer == ""
    assert recall.answer_image.endswith("sc-1.jpg")
    assert "sc-1.jpg" in fields(recall)[3]
    origin = by_id()["sculpture-recall::Q2"]
    assert "— Égypte antique :" in origin.question
    assert "Civilisation : Égypte antique" in origin.details
    assert "Mouvement : Grèce classique" in recall.details


def test_title_on_image_skips_title_card():
    c = by_id()
    assert "sculpture-title::Q7" not in c
    assert "sculpture-title::Q1" in c
    assert c["sculpture-title::Q1"].answer == "« Athéna Parthénos »"
    assert c["sculpture-title::Q1"].details == ["Une note"]


def test_no_card_and_reverse_adjacent():
    ids = [c.id for c in sculpture_cards_of()]
    for i, cid in enumerate(ids[:-1]):
        if cid.startswith("sculpture-title::"):
            assert ids[i + 1] != "sculpture-recall::" + cid.split("::")[1]
    titles = [i for i, c in enumerate(ids) if c.startswith("sculpture-title::")]
    recalls = [i for i, c in enumerate(ids) if c.startswith("sculpture-recall::")]
    assert max(titles) < min(recalls)
    modules = [c.module for c in sculpture_cards_of()]
    assert modules == sorted(
        modules, key=["sculptures", "sculptors", "civilisations", "chronology"].index
    )
    kinds = [c.kind for c in sculpture_cards_of()]
    events = [i for i, k in enumerate(kinds) if k == "sculpture-event-year"]
    reverses = [i for i, k in enumerate(kinds) if k == "sculpture-year-event"]
    assert max(events) < min(reverses)


def test_no_image_twice_with_same_answer():
    for lang in ("fr", "en"):
        data = card_branch()
        data["movements"][0]["emblem"] = "Q5"  # Another image than the origin card's.
        shown = [c for c in sculpture_cards_of(data, lang) if c.image and not c.second_image]
        assert any(c.kind == "sculpture-movement-emblem" for c in shown)
        for i, a in enumerate(shown):
            for b in shown[i + 1 :]:
                if a.image == b.image:
                    assert a.answer not in b.answer and b.answer not in a.answer, (a.id, b.id)


def test_anonymous_has_no_separate_date_card():
    # Its origin card already asks « de quand ».
    assert "sculpture-date::Q2" not in by_id()


def test_style_and_pair_cards():
    c = by_id()
    style = c["sculpture-style::Q3"]
    assert style.question == "Autre œuvre : qui l'a sculptée ?"
    assert style.answer == "Phidias" and "Majesté" in style.details
    assert style.module == "sculptors"
    pair = c["sculpture-pair::p1"]
    assert pair.image and pair.second_image and pair.module == "sculptors"
    assert pair.answer == "À gauche : Phidias · À droite : Praxitèle"
    assert "Un indice" in pair.details


def test_sculpture_tags_and_languages():
    c = by_id()
    assert "movement::grece-classique" in c["sculpture-title::Q1"].tags
    assert "sculpture-region::africa" in c["sculpture-origin::Q2"].tags
    assert [x.id for x in sculpture_cards_of(lang="fr")] == [
        x.id for x in sculpture_cards_of(lang="en")
    ]
    en = by_id(lang="en")
    assert en["sculpture-sculptor::Q1"].question == "Who sculpted this work?"
    assert en["sculpture-origin::Q2"].answer == "Égypte antique · c. 2600 BC"


def test_lifespan_circa_on_its_own_bound():
    for change, fr, en in (
        ({"circa_born": True}, "v. 480–430 av. J.-C.", "c. 480–430 BC"),
        ({"circa_died": True}, "480–v. 430 av. J.-C.", "480–c. 430 BC"),
        ({"circa_born": True, "circa_died": True}, "v. 480–v. 430 av. J.-C.", "c. 480–c. 430 BC"),
        ({"died": 14, "circa_died": True}, "480 av. J.-C.–v. 14 apr. J.-C.", "480 BC–c. 14 AD"),
    ):
        data = card_branch()
        data["sculptors"]["Q10"].update(change)
        assert by_id(data)["sculptor-origin::Q10"].answer == f"Grèce · {fr} · Grèce classique"
        assert by_id(data, "en")["sculptor-origin::Q10"].answer == (
            f"Greece · {en} · Grèce classique"
        )


def test_style_card_of_a_civilisation_training_work():
    data = card_branch()
    data["training"][0]["movement"] = "egypte"
    style = by_id(data)["sculpture-style::Q3"]
    assert "Civilisation : Égypte antique" in style.details
    assert not any(d.startswith("Mouvement") for d in style.details)
    assert "Mouvement : Grèce classique" in by_id()["sculpture-style::Q3"].details


def test_civilisation_has_no_figures_card():
    c = by_id()
    assert "sculpture-movement-figures::grece-classique" in c
    assert "sculpture-movement-figures::egypte" not in c
    assert "sculpture-movement-traits::egypte" not in c  # No traits filled in.
    assert "sculpture-movement-emblem::egypte" not in c


def test_period_with_bc_years():
    c = by_id()
    assert c["sculpture-movement-period::egypte"].answer == "3000–30 av. J.-C. · Égypte"
    assert by_id(lang="en")["sculpture-movement-period::egypte"].answer == "3000–30 BC · Égypte"
    data = card_branch()
    data["movements"][0].pop("emblem")
    data["sculptures"] = data["sculptures"][1:]
    data["sculptors"]["Q10"]["highlights"] = []
    data["movements"][0]["period"] = [1880, 1917]
    assert by_id(data)["sculpture-movement-period::grece-classique"].answer == "1880–1917 · Grèce"
    data["movements"][0]["period"] = [-480, 14]
    assert by_id(data)["sculpture-movement-period::grece-classique"].answer == (
        "480 av. J.-C.–14 apr. J.-C. · Grèce"
    )


def test_movement_and_emblem_cards():
    c = by_id()
    period = c["sculpture-movement-period::grece-classique"]
    assert period.question == "Grèce classique : quand et où ?"
    assert period.details == ["Peinture : Renaissance"] and period.module == "civilisations"
    assert c["sculpture-movement-period::egypte"].details == []
    assert c["sculpture-movement-traits::grece-classique"].answer == "a · b · c"
    emblem = c["sculpture-movement-emblem::grece-classique"]
    assert emblem.question == "À quel courant ou civilisation appartient cette œuvre ?"
    assert emblem.answer == "Grèce classique" and emblem.image.endswith("sc-1.jpg")
    assert by_id(painting=True)["sculpture-movement-figures::grece-classique"].answer == "Phidias"


def test_emblem_repeating_its_origin_card_is_refused():
    data = card_branch()
    data["movements"][1]["emblem"] = "Q2"
    with pytest.raises(ValidationError, match="repeats its origin card"):
        validate(data)
    data["movements"][1].pop("emblem")
    data["movements"][1]["emblem"] = "Q8"  # Q8 is in egypte but originates in Grèce hellénistique
    validate(data)


def test_chronology_sorted_by_year():
    data = card_branch()
    data["events"] = [
        {**data["events"][0], "id": "late", "year": 1500},
        {**data["events"][0], "id": "bc", "year": -450},
        {**data["events"][0], "id": "mid", "year": 100},
    ]
    ids = [c.id for c in sculpture_cards_of(data) if c.module == "chronology"]
    assert ids == [
        "sculpture-event-year::bc",
        "sculpture-event-year::mid",
        "sculpture-event-year::late",
        "sculpture-year-event::bc",
        "sculpture-year-event::mid",
        "sculpture-year-event::late",
    ]
    c = by_id(data)
    assert c["sculpture-event-year::bc"].answer == "450 av. J.-C."
    assert (
        c["sculpture-year-event::bc"].question
        == "Rome, 450 av. J.-C. : quel événement marque la sculpture ?"
    )
    assert by_id(data, "en")["sculpture-event-year::bc"].answer == "450 BC"


def test_year_event_not_same_front_as_painting():
    data = build()
    context = {"other_movements": set(OTHER), "painting_events": {(1500, "Rome")}}
    with pytest.raises(ValidationError, match="same year and place"):
        SculptureBranch.model_validate(data, context=context)
    context["painting_events"] = {(1500, "Florence")}
    SculptureBranch.model_validate(data, context=context)


def test_load_sculpture_takes_painting_events(tmp_path):
    import yaml

    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "sculpture-1.yml").write_text(yaml.safe_dump(build()), encoding="utf-8")
    assert load_sculpture(tmp_path, set(OTHER)) is not None
    with pytest.raises(ValidationError, match="same year and place"):
        load_sculpture(tmp_path, set(OTHER), {(1500, "Rome")})


def test_painting_cards_unchanged():
    from art_history.cards import generate
    from art_history.catalog import Catalog
    from art_history.locales import EDITIONS
    from art_history.selection import Level

    catalog = Catalog.model_validate(CATALOG)
    level = Level.model_validate(PAINTING)
    before = generate([level], catalog, EDITIONS["fr"])
    sculpture_cards_of()
    assert generate([level], catalog, EDITIONS["fr"]) == before


# --- wiring: fetch, validate, build --------------------------------------------------------


def _painting_level(works=(), events=()):
    from art_history.selection import Level

    data = copy.deepcopy(PAINTING)
    data["works"] = list(works)
    data["events"] = list(events)
    return Level.model_validate(data)


def _painting_work(qid):
    return {
        "id": qid,
        "title": L("Un tableau"),
        "date": "1500",
        "movement": "renaissance",
        "place": L("Florence"),
        "note": L("n"),
    }


def _photo_branch(qid):
    from art_history.photo import PhotoBranch

    data = {
        "level": 1,
        "movements": [
            {
                "id": "humaniste",
                "name": L("Humaniste"),
                "period": [1930, 1960],
                "place": L("France"),
            }
        ],
        "photographers": {"Q30": {"name": "Cartier-Bresson", "movement": "humaniste"}},
        "photos": [
            {
                "id": qid,
                "title": L("Une photo"),
                "date": "1932",
                "movement": "humaniste",
                "kind": "art",
                "context": L("Paris"),
                "note": L("n"),
            }
        ],
    }
    return PhotoBranch.model_validate(data, context={"other_movements": {"renaissance"}})


def test_work_in_two_branches_is_refused():
    from art_history.sculpture import check_distinct_works_across

    sculpture = validate(build())
    painting = _painting_level([_painting_work("Q1")])
    with pytest.raises(ValueError, match="Q1"):
        check_distinct_works_across([painting, sculpture])
    with pytest.raises(ValueError, match="Q2"):
        check_distinct_works_across([_photo_branch("Q2"), sculpture])
    check_distinct_works_across([_painting_level([_painting_work("Q99")]), sculpture])
    check_distinct_works_across([_painting_level([_painting_work("Q98")]), _photo_branch("Q97")])


def _cat(**changes):
    cat = copy.deepcopy(CATALOG)
    cat["works"].update(changes)
    from art_history.catalog import Catalog

    return Catalog.model_validate(cat)


def test_sculpture_cannot_rename_painting_creator():
    from art_history.catalog import Catalog
    from art_history.sculpture import check_sculpture_creators

    cat = copy.deepcopy(CATALOG)
    cat["works"]["Q60"] = {"title": L("t"), "painters": ["Q12"], "file": "p.jpg"}
    cat["painters"]["Q12"] = {"name": L("X")}
    catalog = Catalog.model_validate(cat)
    level = _painting_level([_painting_work("Q60")])
    data = build(creator_names={"Q12": L("Autre nom")})
    with pytest.raises(ValueError, match="Q12"):
        check_sculpture_creators([level], None, validate(data), catalog)
    check_sculpture_creators([level], None, validate(build()), catalog)
    # A photographer too.
    cat["works"]["Q61"] = {"title": L("t"), "painters": ["Q30"], "file": "ph.jpg"}
    cat["painters"]["Q30"] = {"name": L("Y")}
    data = build(creator_names={"Q30": L("Autre nom")})
    with pytest.raises(ValueError, match="Q30"):
        check_sculpture_creators(
            [level], _photo_branch("Q61"), validate(data), Catalog.model_validate(cat)
        )


def test_anonymous_with_catalog_creator_is_refused():
    from art_history.sculpture import check_sculpture_creators

    catalog = _cat(Q2={"title": L("Scribe"), "painters": ["Q10"], "file": "sc-2.jpg"})
    with pytest.raises(ValueError, match="Q2"):
        check_sculpture_creators([], None, validate(build()), catalog)
    check_sculpture_creators([], None, validate(build()), _cat())


def test_named_work_without_author_is_refused():
    from art_history.sculpture import check_sculpture_creators

    catalog = _cat(Q1={"title": L("Athéna"), "painters": [], "file": "sc-1.jpg"})
    with pytest.raises(ValueError, match="Q1"):
        check_sculpture_creators([], None, validate(build()), catalog)
    data = build()
    data["sculptures"][0]["sculptor_name"] = L("Phidias")
    check_sculpture_creators([], None, validate(data), catalog)


def test_training_work_is_by_the_announced_sculptor():
    from art_history.sculpture import check_sculpture_creators

    catalog = _cat(Q3={"title": L("Frise"), "painters": ["Q11"], "file": "sc-3.jpg"})
    with pytest.raises(ValueError, match="Q3"):
        check_sculpture_creators([], None, validate(build()), catalog)


def test_painting_events_make_the_duplicate_front_check_real():
    from art_history.sculpture import painting_event_keys

    event = {"id": "pe", "year": 1500, "place": L("Rome"), "name": L("n"), "impact": L("i")}
    level = _painting_level(events=[event])
    keys = painting_event_keys([level])
    assert keys == {(1500, "Rome")}
    with pytest.raises(ValidationError, match="same year and place"):
        load_sculpture_from(build(), keys)
    load_sculpture_from(build(), painting_event_keys([_painting_level()]))


def load_sculpture_from(data, events):
    return SculptureBranch.model_validate(
        data, context={"other_movements": set(OTHER), "painting_events": events}
    )


def test_fetch_keeps_sculptures(monkeypatch, tmp_path):
    from art_history import catalog as catalog_module
    from art_history.catalog import Catalog

    previous = Catalog.model_validate(
        {
            "works": {"Q50": {"title": L("Rêve"), "painters": ["Q2"], "file": "art-50.jpg"}},
            "painters": {"Q2": {"name": L("Peintre"), "born": 1900, "died": 1980}},
        }
    )
    level = _painting_level([_painting_work("Q50")])

    monkeypatch.setattr(
        catalog_module.wikidata, "claims", lambda ids, props: {"Q1": {"creator": ["Q10"]}}
    )
    monkeypatch.setattr(catalog_module.wikidata, "best_claims", lambda ids, props: {})
    monkeypatch.setattr(catalog_module.wikidata, "labels", lambda ids: {i: L(i) for i in ids})
    monkeypatch.setattr(catalog_module, "articles", lambda ids: {})
    monkeypatch.setattr(catalog_module.media, "usable_image", lambda *a: "commons/x.jpg")
    monkeypatch.setattr(catalog_module.media, "host_file", lambda *a: "art-1.jpg")
    result = catalog_module.fetch(
        [level, validate(build())], tmp_path, tmp_path, previous=previous, report=lambda m: None
    )
    assert result.works["Q50"] == previous.works["Q50"]
    assert result.painters["Q2"] == previous.painters["Q2"]
    assert {"Q1", "Q2", "Q3", "Q4"} <= result.works.keys()
    assert {"Q10", "Q11"} <= result.painters.keys()


def test_sculpture_selection_is_balanced():
    """The real selection (data/sculpture-1.yml) keeps the spec's volumes and balances (5.3)."""
    from collections import Counter
    from pathlib import Path

    from art_history.catalog import load
    from art_history.selection import load_levels

    root = Path(__file__).resolve().parents[1]
    levels = load_levels(root)
    branch = load_sculpture(root, {m.id for level in levels for m in level.movements})
    assert branch is not None
    works = branch.sculptures
    assert 140 <= len(works) <= 160
    regions = Counter(s.region for s in works)
    assert 90 <= regions["west"] <= 110
    assert all(regions[r] >= 12 for r in ("africa", "asia", "americas")), regions
    assert 30 <= len(branch.sculptors) <= 40
    assert sum(p.feminine for p in branch.sculptors.values()) >= 4
    catalog = load(root / "data/catalog.yml")
    named = [s for s in works if not s.anonymous and s.id in catalog.works]
    authors = Counter(p for s in named for p in catalog.works[s.id].painters)
    assert max(authors.values()) <= 4, authors.most_common(3)
    assert 35 <= len(branch.training) <= 55
    trained = Counter(t.painter for t in branch.training)
    assert all(3 <= n <= 4 for n in trained.values()), trained
    assert 4 <= len(branch.pairs) <= 6
    assert 15 <= len(branch.movements) <= 25
    assert 12 <= len(branch.events) <= 18
    movements = {s.movement for s in works}
    eras = {
        "Égypte": "egypte-ancienne" in movements,
        "Grèce": bool({"grece-archaique-classique", "grece-hellenistique"} & movements),
        "Rome": "rome-antique" in movements,
        "Moyen Âge": bool({"art-roman", "art-gothique"} & movements),
        "Renaissance": "sculpture-renaissance" in movements,
        "baroque": "sculpture-baroque" in movements,
        "XIXe": any(1800 <= s.year <= 1899 for s in works),
        "XXe": any(1900 <= s.year <= 1999 for s in works),
        "XXIe": any(s.year >= 2000 for s in works),
    }
    assert all(eras.values()), eras


def test_anonymous_ignores_a_creator_that_is_not_a_person():
    """Wikidata sometimes names a people or a place as creator (the Mexica for the Sun Stone)."""
    from art_history.catalog import Catalog
    from art_history.sculpture import check_sculpture_creators

    cat = copy.deepcopy(CATALOG)
    cat["works"]["Q2"] = {"title": L("Scribe"), "painters": ["Q30"], "file": "sc-2.jpg"}
    cat["painters"]["Q30"] = {"name": L("Mexicas"), "group": True}
    check_sculpture_creators([], None, validate(build()), Catalog.model_validate(cat))
    cat["painters"]["Q30"] = {"name": L("Un sculpteur")}
    with pytest.raises(ValueError, match="Q2"):
        check_sculpture_creators([], None, validate(build()), Catalog.model_validate(cat))


def test_fetch_marks_creators_that_are_not_people(monkeypatch, tmp_path):
    from art_history import catalog as catalog_module

    def claims(ids, props):
        if "P31" in props:
            return {"Q10": {"kind": ["Q5"]}, "Q11": {"kind": ["Q41710"]}}
        return {"Q1": {"creator": ["Q10"]}, "Q2": {"creator": ["Q11"]}}

    monkeypatch.setattr(catalog_module.wikidata, "claims", claims)
    monkeypatch.setattr(catalog_module.wikidata, "best_claims", lambda ids, props: {})
    monkeypatch.setattr(catalog_module.wikidata, "labels", lambda ids: {i: L(i) for i in ids})
    monkeypatch.setattr(catalog_module, "articles", lambda ids: {})
    monkeypatch.setattr(catalog_module.media, "usable_image", lambda *a: "commons/x.jpg")
    monkeypatch.setattr(catalog_module.media, "host_file", lambda *a: "art-1.jpg")
    result = catalog_module.fetch([validate(build())], tmp_path, tmp_path, report=lambda m: None)
    assert result.painters["Q11"].group
    assert not result.painters["Q10"].group
    assert "group" not in result.model_dump(exclude_defaults=True)["painters"]["Q10"]


def test_date_on_image_skips_date_card():
    """A date legible in the image (« R. MUTT 1917 ») would give the date card's answer away."""
    data = card_branch()
    data["sculptures"][2]["date_on_image"] = True  # Q5
    c = by_id(data)
    assert "sculpture-date::Q5" not in c
    assert "sculpture-sculptor::Q5" in c and "sculpture-title::Q5" in c
    assert "sculpture-date::Q6" in c


def test_named_work_of_a_civilisation_shows_its_period_not_civilisation():
    data = card_branch()
    data["sculptures"][3]["movement"] = "egypte"  # Q6, by Praxitèle
    fr, en = by_id(data), by_id(data, lang="en")
    assert "Époque : Égypte antique" in fr["sculpture-recall::Q6"].details
    assert "Period: Égypte antique" in en["sculpture-recall::Q6"].details
    assert "Civilisation : Égypte antique" in fr["sculpture-recall::Q8"].details


@pytest.mark.parametrize("lang", ["fr", "en"])
def test_no_front_shared_across_branches(lang):
    """No two branches build the same front (question and image, or no image): a learner studying
    the whole deck would meet one question with two answers (« Néoclassicisme : quand et où ? »)."""
    from collections import defaultdict
    from pathlib import Path

    from art_history.cards import generate
    from art_history.catalog import load
    from art_history.locales import EDITIONS
    from art_history.photo import load_photo, photo_cards
    from art_history.sculpture import painting_event_keys, sculpture_cards
    from art_history.selection import load_levels

    root = Path(__file__).resolve().parents[1]
    levels = load_levels(root)
    catalog = load(root / "data/catalog.yml")
    painting_ids = {m.id for level in levels for m in level.movements}
    photo = load_photo(root, painting_ids)
    branch = load_sculpture(
        root,
        painting_ids | {m.id for m in photo.movements},
        painting_event_keys(levels),
        painting_ids,
    )
    edition = EDITIONS[lang]
    cards = generate(levels, catalog, edition)
    cards += photo_cards(photo, catalog, edition, levels)
    cards += sculpture_cards(branch, catalog, edition, levels, photo)
    fronts = defaultdict(set)
    for card in cards:
        fronts[(card.question, card.image, card.second_image)].add(card.branch)
    shared = sorted(front[0] for front, branches in fronts.items() if len(branches) > 1)
    assert not shared, shared


def test_painting_link_must_name_a_painting_movement():
    """A photo movement id would validate, then give no link on the cards."""
    context = {"other_movements": OTHER | {"pictorialisme"}, "painting_movements": OTHER}
    data = build()
    data["movements"][0]["painting"] = "pictorialisme"
    with pytest.raises(ValidationError, match="unknown painting movement"):
        SculptureBranch.model_validate(data, context=context)
    SculptureBranch.model_validate(build(), context=context)


def test_emblem_named_after_its_own_sculptor_is_refused():
    """« Rodin et le tournant moderne » shown with a Rodin repeats the « Qui ? » card's answer."""
    from art_history.sculpture import check_sculpture_creators

    data = build()
    data["movements"][0]["name"] = L("Phidias et son temps")
    with pytest.raises(ValueError, match="emblem"):
        check_sculpture_creators([], None, validate(data), _cat())
    check_sculpture_creators([], None, validate(build()), _cat())
