from pathlib import Path

import pytest

from art_history.cards import Card, generate
from art_history.catalog import Catalog, load, year
from art_history.deck import deck_key, fields, guid, subdeck_name, tags
from art_history.locales import EDITIONS, SCULPTURE_MODULES
from art_history.media import reduce
from art_history.selection import Level, load_levels

ROOT = Path(__file__).resolve().parents[1]

MOVEMENT = {
    "id": "renaissance",
    "name": {"fr": "Renaissance", "en": "Renaissance"},
    "period": [1400, 1600],
    "place": {"fr": "Italie", "en": "Italy"},
}
WORK = {
    "id": "Q1",
    "title": {"fr": "Tableau", "en": "Painting"},
    "date": "1500-1505",
    "circa": True,
    "movement": "renaissance",
    "place": {"fr": "Musée, Paris", "en": "Museum, Paris"},
    "note": {"fr": "À retenir.", "en": "Worth knowing."},
}
RICH_MOVEMENTS = [
    {
        **MOVEMENT,
        "id": m,
        "name": {"fr": m.capitalize(), "en": m.capitalize()},
        "period": [1400 + 100 * i, 1500 + 100 * i],
    }
    for i, m in enumerate(["avant", "milieu", "apres"])
]
LEVEL = {
    "level": 1,
    "movements": [MOVEMENT],
    "key_painters": {"Q2": {"name": "Peintre", "movement": "renaissance"}},
    "works": [WORK],
}
CATALOG = {
    "works": {
        "Q1": {
            "title": {"fr": "Le Tableau", "en": "Painting"},
            "painters": ["Q2"],
            "source": "commons.wikimedia.org/Painting.jpg",
            "file": "art-abc.jpg",
        }
    },
    "painters": {"Q2": {"name": {"fr": "Peintre", "en": "Painter"}, "born": 1450}},
}


def cards(language="fr", level=LEVEL, catalog=CATALOG):
    built = generate(
        [Level.model_validate(level)], Catalog.model_validate(catalog), EDITIONS[language]
    )
    return {c.id: c for c in built}


@pytest.mark.parametrize("language", EDITIONS)
def test_versioned_data_is_consistent(language):
    levels = load_levels(ROOT)
    catalog = load(ROOT / "data/catalog.yml")
    assert {w.id for level in levels for w in level.works} <= catalog.works.keys()
    built = generate(levels, catalog, EDITIONS[language])
    assert len({c.id for c in built}) == len(built)
    assert all(c.image for c in built if c.kind == "painting-painter")


def test_each_work_has_a_painter_card_and_a_title_card():
    built = cards()
    painter = built["painting-painter::Q1"]
    assert painter.question == "Qui a peint cette œuvre ?"
    assert painter.answer == "Peintre"
    assert painter.details == ["« Tableau »", "v. 1500–1505", "Mouvement : Renaissance"]
    assert (
        painter.image == "https://nayanchauveau.github.io/anki-deck-art-history-media/art-abc.jpg"
    )
    assert painter.sources[-1] == "https://commons.wikimedia.org/wiki/File:Painting.jpg"
    assert "movement::renaissance" in painter.tags
    title = built["painting-title::Q1"]
    assert title.question == "Quel est le titre de cette œuvre ?"
    assert title.answer == "« Tableau »"
    assert title.details == ["Peintre", "Conservé à : Musée, Paris", "À retenir."]
    assert title.image == painter.image


def test_english_edition():
    built = cards("en")
    assert built["painting-painter::Q1"].question == "Who painted this work?"
    assert built["painting-title::Q1"].answer == "“Painting”"
    assert built["painting-title::Q1"].details[-1] == "Worth knowing."
    assert built["work-date::Q1"].answer == "c. 1500–1505"


def test_painter_cards_come_before_title_cards():
    kinds = [c.kind for c in cards().values() if c.module == "works"]
    assert kinds == ["painting-painter", "painting-title"]


def test_painter_name_corrections():
    level = {**LEVEL, "painter_names": {"Q2": {"fr": "Le Peintre", "en": "The Painter"}}}
    built = cards(level=level)
    assert built["painting-painter::Q1"].answer == "Le Peintre"
    assert built["painter-movement::Q2"].question == "À quel mouvement rattache-t-on Le Peintre ?"


def test_painter_name_override():
    level = {**LEVEL, "works": [{**WORK, "painter_name": {"fr": "Atelier", "en": "Workshop"}}]}
    assert cards(level=level)["painting-painter::Q1"].answer == "Atelier"


def test_painter_and_movement_cards():
    built = cards()
    painter = built["painter-movement::Q2"]
    assert painter.answer == "Renaissance"
    assert painter.details == ["né en 1450", "Œuvres : Tableau"]
    movement = built["movement-period::renaissance"]
    assert movement.question == "Renaissance : quand et où ?"
    assert movement.answer == "1400–1600 · Italie"
    assert movement.details == ["Peintres : Peintre", "Œuvres : Tableau (Peintre)"]


def test_independents_have_no_movement_card():
    outside = {**MOVEMENT, "id": "independants", "outside": True}
    level = {**LEVEL, "movements": [MOVEMENT, outside]}
    assert "movement-period::independants" not in cards(level=level)


def test_unknown_movement_is_rejected():
    with pytest.raises(ValueError, match="unknown movement"):
        Level.model_validate({**LEVEL, "works": [{**WORK, "movement": "baroque"}]})


def test_label_needs_both_languages():
    broken = {**LEVEL, "works": [{**WORK, "note": {"fr": "Seulement en français."}}]}
    with pytest.raises(ValueError, match="label needs"):
        Level.model_validate(broken)


def test_catalog_rejects_unknown_painter():
    broken = {**CATALOG, "painters": {}}
    with pytest.raises(ValueError, match="unknown painters"):
        Catalog.model_validate(broken)


def test_editions_have_distinct_identities():
    identities = [i for e in EDITIONS.values() for i in (e.model_id, *e.deck_ids.values())]
    assert len(identities) == len(set(identities))
    assert len({e.namespace for e in EDITIONS.values()}) == len(EDITIONS)
    assert all(e.text.keys() == EDITIONS["fr"].text.keys() for e in EDITIONS.values())
    assert all(e.deck_ids.keys() == EDITIONS["fr"].deck_ids.keys() for e in EDITIONS.values())


LEVELS = ["1 · Incontournables", "2 · Amateur", "3 · Amateur éclairé"]
MODULES = [
    "Chefs-d'œuvre",
    "Peintres",
    "Mouvements",
    "Chronologie",
    "Style",
    "Lire un tableau",
    "Vocabulaire",
    "Musées",
]
INSTALLED = {f"Histoire de l'art::Peinture::{lvl}::{m}" for lvl in LEVELS for m in MODULES}


def test_painting_decks_match_nayans_anki():
    fr = EDITIONS["fr"]
    names = {
        "Histoire de l'art::" + subdeck_name(key, fr)
        for key in fr.deck_ids
        if not key.startswith(("photo-", "sculpture-"))
    }
    assert names == INSTALLED
    assert subdeck_name("1/movements", EDITIONS["en"]) == "Painting::1 · Essentials::Movements"


def test_photo_subdecks():
    fr, en = EDITIONS["fr"], EDITIONS["en"]
    assert subdeck_name("photo-1/photos", fr) == (
        "Photographie::1 · Incontournables::Photos célèbres"
    )
    assert subdeck_name("photo-1/photographers", fr) == (
        "Photographie::1 · Incontournables::Photographes"
    )
    assert subdeck_name("photo-1/movements", fr) == "Photographie::1 · Incontournables::Mouvements"
    assert subdeck_name("photo-1/chronology", fr) == (
        "Photographie::1 · Incontournables::Chronologie"
    )
    assert subdeck_name("photo-1/photos", en) == "Photography::1 · Essentials::Famous photographs"


def test_sculpture_deck_names():
    fr, en = EDITIONS["fr"], EDITIONS["en"]
    for module, name_fr, name_en in (
        ("sculptures", "Sculptures célèbres", "Famous sculptures"),
        ("sculptors", "Sculpteurs", "Sculptors"),
        ("civilisations", "Courants et civilisations", "Movements and civilisations"),
        ("chronology", "Chronologie", "Chronology"),
    ):
        assert subdeck_name(f"sculpture-1/{module}", fr) == (
            f"Sculpture::1 · Incontournables::{name_fr}"
        )
        assert subdeck_name(f"sculpture-1/{module}", en) == (
            f"Sculpture::1 · Essentials::{name_en}"
        )
    assert subdeck_name("photo-1/movements", fr).endswith("::Mouvements")


def test_sculpture_modules_have_deck_ids():
    for edition in EDITIONS.values():
        keys = {k for k in edition.deck_ids if k.startswith("sculpture-1/")}
        assert keys == {f"sculpture-1/{m}" for m in SCULPTURE_MODULES}


def test_all_deck_ids_distinct():
    ids = [i for e in EDITIONS.values() for i in e.deck_ids.values()]
    assert len(ids) == len(set(ids))
    assert len(ids) == 2 * (24 + 4 + 4)


def _card(**changes):
    fields = dict(
        id="x",
        level=1,
        module="photos",
        kind="photo-photographer",
        question="q",
        answer="a",
        details=[],
        image=None,
        sources=[],
    )
    return Card(**{**fields, **changes})


def test_photo_tags():
    card = _card(branch="photo")
    result = tags(card, EDITIONS["fr"])
    assert deck_key(card) == "photo-1/photos"
    assert "level::photo-1" in result
    assert "branch::photo" in result
    assert "level::1" not in result
    assert result.index("branch::photo") == result.index("level::photo-1") + 1


def test_painting_tags_unchanged():
    card = _card(module="works", kind="painting-painter", tags=("movement::x",))
    assert tags(card, EDITIONS["fr"]) == [
        "art-history",
        "language::fr",
        "level::1",
        "kind::painting-painter",
        "movement::x",
        "id::x",
    ]
    assert deck_key(card) == "1/works"


def test_sculpture_tags():
    card = _card(branch="sculpture", module="sculptures")
    result = tags(card, EDITIONS["fr"])
    assert deck_key(card) == "sculpture-1/sculptures"
    assert "level::sculpture-1" in result
    assert "branch::sculpture" in result
    assert "level::1" not in result
    assert "branch::photo" not in result
    assert result.index("branch::sculpture") == result.index("level::sculpture-1") + 1


def test_painting_and_photo_tags_unchanged():
    photo = _card(branch="photo", kind="photo-who", tags=("movement::x",))
    assert tags(photo, EDITIONS["en"]) == [
        "art-history",
        "language::en",
        "level::photo-1",
        "branch::photo",
        "kind::photo-who",
        "movement::x",
        "id::x",
    ]
    assert deck_key(_card()) == "1/photos"


def test_guids_differ_between_editions():
    card = cards()["painting-painter::Q1"]
    assert guid(card, EDITIONS["fr"]) != guid(card, EDITIONS["en"])


@pytest.mark.parametrize(
    ("value", "expected"),
    [("1503-01-01T00:00:00Z", 1503), ("-0450-01-01T00:00:00Z", -450), ("inconnu", None)],
)
def test_year(value, expected):
    assert year(value) == expected


def test_card_links_to_hosted_image():
    image = fields(cards()["painting-painter::Q1"])[2]
    assert image.startswith(
        '<img src="https://nayanchauveau.github.io/anki-deck-art-history-media/'
    )


def test_reduce_fits_size_and_returns_jpeg():
    import io

    from PIL import Image

    source = io.BytesIO()
    Image.new("RGBA", (3000, 1500), (200, 100, 50, 255)).save(source, "PNG")
    out = Image.open(io.BytesIO(reduce(source.getvalue())))
    assert out.format == "JPEG"
    assert max(out.size) == 1000


STEP_12 = {
    **LEVEL,
    "movements": [
        {
            **MOVEMENT,
            "traits": {"fr": ["a", "b", "c"], "en": ["x", "y", "z"]},
            "reaction": {"fr": "Contre le gothique.", "en": "Against Gothic."},
            "leaders": [{"fr": "Peintre", "en": "Painter"}],
            "emblem": "Q1",
        },
        *RICH_MOVEMENTS,
    ],
    "timeline": ["avant", "milieu", "apres"],
    "events": [
        {
            "id": "tube",
            "year": 1841,
            "place": {"fr": "Londres", "en": "London"},
            "name": {"fr": "Le tube de peinture", "en": "The paint tube"},
            "impact": {"fr": "Le plein air.", "en": "Painting outdoors."},
        }
    ],
}


def test_movement_cards_of_step_12():
    built = cards(level=STEP_12)
    assert built["movement-traits::renaissance"].answer == "a · b · c"
    assert built["trait-movement::renaissance"].question == "Quel mouvement ? a · b · c"
    assert built["trait-movement::renaissance"].answer == "Renaissance"
    assert built["movement-reaction::renaissance"].answer == "Contre le gothique."
    assert built["movement-leaders::renaissance"].answer == "Peintre"
    emblem = built["movement-emblem::renaissance"]
    assert emblem.image and emblem.answer == "Renaissance"
    assert emblem.details[0] == "« Tableau » — Peintre"


def test_a_card_and_its_reverse_are_not_introduced_together():
    kinds = [c.kind for c in cards(level=STEP_12).values() if c.module == "movements"]
    assert kinds.index("trait-movement") > kinds.index("movement-emblem")


def test_chronology_cards():
    built = cards(level=STEP_12)
    gap = built["timeline-gap::milieu"]
    assert gap.question == "Frise : Avant → … → Apres"
    assert gap.answer == "Milieu"
    assert "timeline-gap::avant" not in built and "timeline-gap::apres" not in built
    assert built["event-year::tube"].answer == "1841"
    assert built["year-event::tube"].question.startswith("Londres, 1841")
    date = built["work-date::Q1"]
    assert date.answer == "v. 1500–1505"
    assert date.details[1] == "XVe siècle"
    assert cards("en", level=STEP_12)["work-date::Q1"].details[1] == "15th century"
    assert date.module == "chronology"


def test_emblem_must_belong_to_its_movement():
    broken = {**STEP_12, "movements": [{**STEP_12["movements"][1], "emblem": "Q1"}, MOVEMENT]}
    with pytest.raises(ValueError, match="another movement"):
        Level.model_validate(broken)


def test_timeline_and_events_are_checked():
    with pytest.raises(ValueError, match="unknown timeline"):
        Level.model_validate({**STEP_12, "timeline": ["baroque"]})
    twice = {**STEP_12, "events": STEP_12["events"] * 2}
    with pytest.raises(ValueError, match="distinct"):
        Level.model_validate(twice)


def test_every_movement_of_level_1_is_complete():
    level = load_levels(ROOT)[0]
    for movement in level.movements:
        if movement.outside:
            continue
        assert movement.traits and movement.reaction and movement.leaders and movement.emblem


STYLE_CATALOG = {
    "works": {
        **CATALOG["works"],
        **{
            f"Q{n}": {
                "title": {"fr": f"T{n}", "en": f"T{n}"},
                "painters": [painter],
                "source": f"commons.wikimedia.org/{n}.jpg",
                "file": f"art-{n}.jpg",
            }
            for n, painter in [(11, "Q2"), (12, "Q2"), (21, "Q3")]
        },
    },
    "painters": {
        **CATALOG["painters"],
        "Q3": {"name": {"fr": "Autre", "en": "Other"}},
    },
}
STYLE_LEVEL = {
    **LEVEL,
    "styles": {
        "Q2": {"fr": "Touche douce.", "en": "Soft touch."},
        "Q3": {"fr": "Touche dure.", "en": "Hard touch."},
    },
    "training": [
        {
            "id": f"Q{n}",
            "painter": p,
            "movement": "renaissance",
            "title": {"fr": f"T{n}", "en": f"T{n}"},
        }
        for n, p in [(11, "Q2"), (12, "Q2"), (21, "Q3")]
    ],
    "pairs": [
        {"id": "peintre-autre", "works": ["Q11", "Q21"], "clue": {"fr": "Indice.", "en": "Clue."}}
    ],
}


def test_style_cards():
    built = cards(level=STYLE_LEVEL, catalog=STYLE_CATALOG)
    style = built["style-painter::Q11"]
    assert style.module == "style"
    assert style.question == "Autre œuvre : qui l'a peinte ?"
    assert (
        cards("en", level=STYLE_LEVEL, catalog=STYLE_CATALOG)["style-painter::Q11"].question
        == "Another work: who painted it?"
    )
    assert style.answer == "Peintre"
    assert style.details == ["« T11 »", "Mouvement : Renaissance", "Touche douce."]
    pair = built["style-pair::peintre-autre"]
    assert pair.question == "Autre ou Peintre : qui a peint chacune ?"
    assert pair.answer == "À gauche : Peintre · À droite : Autre"
    assert pair.image.endswith("art-11.jpg") and pair.second_image.endswith("art-21.jpg")
    assert '<div class="two">' in fields(pair)[2]


def test_same_painter_never_twice_in_a_row():
    built = cards(level=STYLE_LEVEL, catalog=STYLE_CATALOG)
    painters = [c.answer for c in built.values() if c.kind == "style-painter"]
    assert painters == ["Peintre", "Autre", "Peintre"]


def test_pairs_need_two_painters_and_training_works():
    same = {**STYLE_LEVEL, "pairs": [{**STYLE_LEVEL["pairs"][0], "works": ["Q11", "Q12"]}]}
    with pytest.raises(ValueError, match="two painters"):
        Level.model_validate(same)
    unknown = {**STYLE_LEVEL, "pairs": [{**STYLE_LEVEL["pairs"][0], "works": ["Q1", "Q21"]}]}
    with pytest.raises(ValueError, match="training works"):
        Level.model_validate(unknown)
    no_hint = {**STYLE_LEVEL, "styles": {"Q2": STYLE_LEVEL["styles"]["Q2"]}}
    with pytest.raises(ValueError, match="style hint"):
        Level.model_validate(no_hint)


PAINTER_LEVEL = {
    **STYLE_LEVEL,
    "key_painters": {
        "Q2": {
            "name": "Peintre",
            "movement": "renaissance",
            "country": {"fr": "Italie", "en": "Italy"},
            "anecdote": {"fr": "Il peignait la nuit.", "en": "He painted at night."},
        }
    },
    "works": [WORK, {**WORK, "id": "Q5", "title": {"fr": "Second", "en": "Second"}}],
    "self_portraits": [
        {"id": "Q31", "painter": "Q2", "title": {"fr": "Autoportrait", "en": "Self-Portrait"}}
    ],
    "relations": [
        {
            "id": "maitre-peintre",
            "question": {"fr": "Qui fut le maître du Peintre ?", "en": "Who taught the Painter?"},
            "answer": {"fr": "Le Maître", "en": "The Master"},
            "detail": {"fr": "Détail.", "en": "Detail."},
        }
    ],
}
PAINTER_CATALOG = {
    **STYLE_CATALOG,
    "works": {
        **STYLE_CATALOG["works"],
        **{
            q: {
                "title": {"fr": q, "en": q},
                "painters": ["Q2"],
                "source": f"commons.wikimedia.org/{q}.jpg",
                "file": f"art-{q}.jpg",
            }
            for q in ("Q5", "Q31")
        },
    },
}


def test_painter_cards_of_step_14():
    built = cards(level=PAINTER_LEVEL, catalog=PAINTER_CATALOG)
    assert built["painter-origin::Q2"].answer == "Italie · né en 1450"
    assert built["painter-anecdote::Q2"].question == "Quel peintre ? Il peignait la nuit."
    assert built["painter-anecdote::Q2"].answer == "Peintre"
    works = built["painter-works::Q2"]
    assert works.answer == "« Tableau » · « Second »"
    assert works.image is None and len(works.back_images) == 2
    back = fields(works)[4]
    assert back.startswith('<div class="artwork"><div class="two"><img')
    portrait = built["painter-self-portrait::Q2"]
    assert portrait.image.endswith("art-Q31.jpg") and portrait.answer == "Peintre"
    relation = built["painter-relation::maitre-peintre"]
    assert (relation.question, relation.answer) == ("Qui fut le maître du Peintre ?", "Le Maître")


def test_self_portraits_are_of_key_painters():
    broken = {
        **PAINTER_LEVEL,
        "self_portraits": [{**PAINTER_LEVEL["self_portraits"][0], "painter": "Q3"}],
    }
    with pytest.raises(ValueError, match="key painters"):
        Level.model_validate(broken)


def test_every_key_painter_of_level_1_is_complete():
    level = load_levels(ROOT)[0]
    assert all(p.country and p.anecdote for p in level.key_painters.values())


READING_LEVEL = {
    **STYLE_LEVEL,
    "scenes": [
        {
            "id": "annonciation",
            "kind": "bible",
            "name": {"fr": "L'Annonciation", "en": "The Annunciation"},
            "work": "Q1",
            "clues": {"fr": "Un ange et Marie.", "en": "An angel and Mary."},
        }
    ],
    "saints": [
        {
            "id": "pierre",
            "name": {"fr": "Saint Pierre", "en": "Saint Peter"},
            "attribute": {"fr": "Les clés", "en": "The keys"},
        }
    ],
    "genres": [
        {
            "id": "portrait",
            "name": {"fr": "Portrait", "en": "Portrait"},
            "definition": {"fr": "Une personne.", "en": "A person."},
            "example": "Q11",
        },
        {
            "id": "paysage",
            "name": {"fr": "Paysage", "en": "Landscape"},
            "definition": {"fr": "La nature.", "en": "Nature."},
            "example": "Q1",
        },
    ],
    "genre_hierarchy": {"fr": "Pourquoi.", "en": "Why."},
    "symbols": [
        {
            "id": "crane",
            "symbol": {"fr": "Un crâne", "en": "A skull"},
            "meaning": {"fr": "La mort", "en": "Death"},
        }
    ],
}


def test_reading_cards():
    built = cards(level=READING_LEVEL, catalog=STYLE_CATALOG)
    assert built["scene-clues::annonciation"].answer == "Un ange et Marie."
    assert built["saint-attribute::pierre"].answer == "Les clés"
    assert built["attribute-saint::pierre"].question == "Quel saint ? Les clés"
    assert built["genre-image::portrait"].details[1] == "« T11 » — Peintre"
    assert built["genre-hierarchy::academie"].answer == "Portrait › Paysage"
    assert built["symbol-meaning::crane"].question == "Que symbolise « un crâne » dans un tableau ?"
    english = cards("en", level=READING_LEVEL, catalog=STYLE_CATALOG)
    assert english["symbol-meaning::crane"].question == "What does a skull symbolise in a painting?"


def test_reverse_reading_cards_come_last():
    kinds = [c.kind for c in cards(level=READING_LEVEL, catalog=STYLE_CATALOG).values()]
    assert kinds.index("attribute-saint") > kinds.index("symbol-meaning")


VOCABULARY_LEVEL = {
    **STYLE_LEVEL,
    "terms": [
        {
            "id": "sfumato",
            "term": {"fr": "Sfumato", "en": "Sfumato"},
            "definition": {"fr": "Un modelé vaporeux.", "en": "Smoky modelling."},
            "example": "Q1",
        },
        {
            "id": "vanite",
            "term": {"fr": "Vanité", "en": "Vanitas"},
            "definition": {"fr": "Une nature morte.", "en": "A still life."},
        },
    ],
}


def test_vocabulary_cards():
    built = cards(level=VOCABULARY_LEVEL, catalog=STYLE_CATALOG)
    forward = built["term-definition::sfumato"]
    assert forward.module == "vocabulary"
    assert forward.question == "Que désigne le terme « Sfumato » ?"
    assert forward.answer == "Un modelé vaporeux."
    assert forward.details == ["Exemple : « Tableau » — Peintre"]
    assert forward.image is None and len(forward.back_images) == 1
    assert fields(forward)[4].startswith('<div class="artwork"><img')
    assert built["definition-term::sfumato"].answer == "Sfumato"
    assert built["term-definition::vanite"].back_images == ()
    kinds = [c.kind for c in built.values() if c.module == "vocabulary"]
    assert kinds == ["term-definition", "term-definition", "definition-term", "definition-term"]


def test_every_term_of_level_1_has_both_languages():
    level = load_levels(ROOT)[0]
    assert len(level.terms) >= 25


MUSEUM_LEVEL = {
    **LEVEL,
    "works": [
        WORK,
        {**WORK, "id": "Q5", "place": {"fr": "Ailleurs, Rome", "en": "Elsewhere, Rome"}},
    ],
    "museums": [
        {
            "id": "musee",
            "name": {"fr": "Le Musée", "en": "The Museum"},
            "city": {"fr": "Paris", "en": "Paris"},
            "place": "Musée, Paris",
            "highlights": ["Q1"],
        }
    ],
}
MUSEUM_CATALOG = {**CATALOG, "works": {**CATALOG["works"], "Q5": CATALOG["works"]["Q1"]}}


def test_museum_cards_and_tags():
    built = cards(level=MUSEUM_LEVEL, catalog=MUSEUM_CATALOG)
    assert built["museum-city::musee"].answer == "Paris"
    assert built["museum-city::musee"].details == ["1 œuvres du niveau y sont conservées"]
    highlights = built["museum-works::musee"]
    assert len(highlights.back_images) == 1
    assert highlights.answer_list == (("« Tableau »", "Peintre"),)
    assert highlights.answer == "« Tableau » — Peintre"
    shown = fields(highlights)[3]
    assert shown.startswith('<span style="display:block') and ">« Tableau »<span" in shown
    assert ">Peintre</span></span>" in shown
    held = built["work-museum::Q1"]
    assert held.question == "Où peut-on voir cette œuvre ?" and held.answer == "Musée, Paris"
    assert "work-museum::Q5" not in built
    assert "museum::musee" in built["painting-painter::Q1"].tags
    assert "museum::musee" in built["work-date::Q1"].tags
    assert not any(t.startswith("museum::") for t in built["painting-painter::Q5"].tags)


def test_museum_highlights_must_be_held_there():
    broken = {**MUSEUM_LEVEL, "museums": [{**MUSEUM_LEVEL["museums"][0], "highlights": ["Q5"]}]}
    with pytest.raises(ValueError, match="held there"):
        Level.model_validate(broken)


def test_a_later_level_uses_earlier_movements_and_museums(tmp_path):
    import yaml

    from art_history.selection import load_levels as load

    (tmp_path / "data").mkdir()
    level_1 = {**LEVEL, "museums": [{**MUSEUM_LEVEL["museums"][0]}]}
    new_movement = {
        **MOVEMENT,
        "id": "baroque",
        "name": {"fr": "Baroque", "en": "Baroque"},
        "period": [1600, 1700],
    }
    level_2 = {
        "level": 2,
        "movements": [new_movement],
        "key_painters": {},
        "works": [
            {**WORK, "id": "Q7", "movement": "renaissance"},
            {
                **WORK,
                "id": "Q8",
                "movement": "baroque",
                "place": {"fr": "Ailleurs", "en": "Elsewhere"},
            },
        ],
    }
    (tmp_path / "data/level-1.yml").write_text(yaml.safe_dump(level_1, allow_unicode=True))
    (tmp_path / "data/level-2.yml").write_text(yaml.safe_dump(level_2, allow_unicode=True))
    first, second = load(tmp_path)
    assert second.movement("renaissance").name["fr"] == "Renaissance"
    assert second.museum_of(second.works[0]).id == "musee"
    assert second.rank("baroque") > second.rank("renaissance")
    clash = {**level_2, "movements": [MOVEMENT]}
    (tmp_path / "data/level-2.yml").write_text(yaml.safe_dump(clash, allow_unicode=True))
    with pytest.raises(ValueError, match="earlier level"):
        load(tmp_path)


@pytest.mark.parametrize("language", EDITIONS)
def test_no_retired_card_id_comes_back(language):
    from art_history.cli import retired_ids

    built = generate(load_levels(ROOT), load(ROOT / "data/catalog.yml"), EDITIONS[language])
    assert not {c.id for c in built} & retired_ids(ROOT)


def test_painter_dates_can_be_corrected_in_the_selection():
    painter = {
        "name": "Peintre",
        "movement": "renaissance",
        "country": {"fr": "Italie", "en": "Italy"},
    }
    corrected = {**painter, "born": 1399, "circa_born": True, "died": 1464}
    built = cards(level={**LEVEL, "key_painters": {"Q2": corrected}})
    assert built["painter-origin::Q2"].answer == "Italie · v. 1399–1464"
    assert (
        cards("en", level={**LEVEL, "key_painters": {"Q2": corrected}})["painter-origin::Q2"].answer
        == "Italy · c. 1399–1464"
    )
    dead = {**CATALOG, "painters": {"Q2": {**CATALOG["painters"]["Q2"], "died": 2026}}}
    living = {**painter, "living": True, "feminine": True}
    built = cards(level={**LEVEL, "key_painters": {"Q2": living}}, catalog=dead)
    assert built["painter-origin::Q2"].answer == "Italie · née en 1450"
    built = cards("en", level={**LEVEL, "key_painters": {"Q2": living}}, catalog=dead)
    assert built["painter-origin::Q2"].answer == "Italy · born 1450"
    with pytest.raises(ValueError, match="living"):
        Level.model_validate({**LEVEL, "key_painters": {"Q2": {**living, "died": 2000}}})


def test_reading_templates_follow_gender_and_number():
    agathe = {
        "id": "agathe",
        "name": {"fr": "Sainte Agathe", "en": "Saint Agatha"},
        "attribute": {"fr": "Ses seins", "en": "Her breasts"},
        "feminine": True,
    }
    fleurs = {
        "id": "fleurs",
        "symbol": {"fr": "Des fleurs fanées", "en": "Wilting flowers"},
        "meaning": {"fr": "Le temps", "en": "Time"},
        "plural": True,
    }
    level = {
        **READING_LEVEL,
        "saints": [*READING_LEVEL["saints"], agathe],
        "symbols": [*READING_LEVEL["symbols"], fleurs],
    }
    fr = cards(level=level, catalog=STYLE_CATALOG)
    assert (
        fr["saint-attribute::pierre"].question == "Saint Pierre : à quel attribut le reconnaît-on ?"
    )
    assert (
        fr["saint-attribute::agathe"].question
        == "Sainte Agathe : à quel attribut la reconnaît-on ?"
    )
    assert fr["attribute-saint::agathe"].question == "Quelle sainte ? Ses seins"
    assert fr["symbol-meaning::fleurs"].question == (
        "Que symbolisent « des fleurs fanées » dans un tableau ?"
    )
    en = cards("en", level=level, catalog=STYLE_CATALOG)
    assert en["saint-attribute::pierre"].question == "Saint Peter: which attribute identifies him?"
    assert en["saint-attribute::agathe"].question == "Saint Agatha: which attribute identifies her?"
    assert en["attribute-saint::agathe"].question == "Which saint? Her breasts"
    assert (
        en["symbol-meaning::fleurs"].question == "What do wilting flowers symbolise in a painting?"
    )


def test_reaction_question_fits_a_context():
    assert cards(level=STEP_12)["movement-reaction::renaissance"].question == (
        "Renaissance : en réaction à quoi, dans quel contexte ?"
    )
    assert cards("en", level=STEP_12)["movement-reaction::renaissance"].question == (
        "Renaissance: reacting to what, in what context?"
    )


def test_a_circa_decade_reads_as_the_decade():
    level = {**LEVEL, "works": [{**WORK, "date": "1530-1539"}]}
    assert cards(level=level)["work-date::Q1"].answer == "années 1530"
    assert cards("en", level=level)["work-date::Q1"].answer == "1530s"
    exact = {**LEVEL, "works": [{**WORK, "date": "1530-1539", "circa": False}]}
    assert cards(level=exact)["work-date::Q1"].answer == "1530–1539"
    other = {**LEVEL, "works": [{**WORK, "date": "1530-1540"}]}
    assert cards(level=other)["work-date::Q1"].answer == "v. 1530–1540"


def test_highlights_lead_the_major_works():
    third = {**WORK, "id": "Q6", "title": {"fr": "Troisième", "en": "Third"}, "date": "1510"}
    painter = {**PAINTER_LEVEL["key_painters"]["Q2"], "highlights": ["Q6"]}
    level = {
        **PAINTER_LEVEL,
        "works": [*PAINTER_LEVEL["works"], third],
        "key_painters": {"Q2": painter},
    }
    catalog = {
        **PAINTER_CATALOG,
        "works": {
            **PAINTER_CATALOG["works"],
            "Q6": PAINTER_CATALOG["works"]["Q5"] | {"file": "art-Q6.jpg"},
        },
    }
    works = cards(level=level, catalog=catalog)["painter-works::Q2"]
    assert works.answer == "« Troisième » · « Tableau » · « Second »"
    assert works.back_images[0].endswith("art-Q6.jpg")
    with pytest.raises(ValueError, match="highlights"):
        Level.model_validate({**level, "key_painters": {"Q2": {**painter, "highlights": ["Q99"]}}})
    only = {**painter, "highlights": ["Q6", "Q5"], "highlights_only": True}
    works = cards(level={**level, "key_painters": {"Q2": only}}, catalog=catalog)[
        "painter-works::Q2"
    ]
    assert works.answer == "« Troisième » · « Second »"
    with pytest.raises(ValueError, match="highlights_only"):
        Level.model_validate(
            {**level, "key_painters": {"Q2": {**painter, "highlights_only": True}}}
        )


def test_movement_examples_take_one_work_per_painter_unless_chosen():
    works = [
        {**WORK, "id": "Q1", "date": "1500"},
        {**WORK, "id": "Q5", "title": {"fr": "Second", "en": "Second"}, "date": "1501"},
        {**WORK, "id": "Q7", "title": {"fr": "Autre", "en": "Other"}, "date": "1502"},
    ]
    catalog = {
        "works": {
            "Q1": CATALOG["works"]["Q1"],
            "Q5": CATALOG["works"]["Q1"],
            "Q7": {**CATALOG["works"]["Q1"], "painters": ["Q3"]},
        },
        "painters": {**CATALOG["painters"], "Q3": {"name": {"fr": "Autre", "en": "Other"}}},
    }
    level = {**LEVEL, "works": works}
    period = cards(level=level, catalog=catalog)["movement-period::renaissance"]
    assert period.details[-1] == "Œuvres : Tableau (Peintre) · Autre (Autre)"
    chosen = {**level, "movements": [{**MOVEMENT, "highlights": ["Q5", "Q1"]}]}
    period = cards(level=chosen, catalog=catalog)["movement-period::renaissance"]
    assert period.details[-1] == "Œuvres : Second (Peintre) · Tableau (Peintre) · Autre (Autre)"
    with pytest.raises(ValueError, match="highlights"):
        Level.model_validate({**level, "movements": [{**MOVEMENT, "highlights": ["Q99"]}]})


def test_work_flags_skip_cards_that_give_the_answer_away():
    for flag, gone, kept in [
        ("anonymous", "painting-painter", "painting-title"),
        ("painter_on_image", "painting-painter", "painting-title"),
        ("title_on_image", "painting-title", "painting-painter"),
    ]:
        built = cards(level={**LEVEL, "works": [{**WORK, flag: True}]})
        assert f"{gone}::Q1" not in built and f"{kept}::Q1" in built, flag


def test_scene_image_needs_a_work_from_another_level(tmp_path):
    import yaml

    from art_history.selection import load_levels as load

    assert "scene-image::annonciation" not in cards(level=READING_LEVEL, catalog=STYLE_CATALOG)
    assert "scene-clues::annonciation" in cards(level=READING_LEVEL, catalog=STYLE_CATALOG)
    (tmp_path / "data").mkdir()
    scene = {**READING_LEVEL["scenes"][0], "work": "Q8"}
    level_1 = {**LEVEL, "scenes": [scene]}
    level_2 = {"level": 2, "movements": [], "key_painters": {}, "works": [{**WORK, "id": "Q8"}]}
    (tmp_path / "data/level-1.yml").write_text(yaml.safe_dump(level_1, allow_unicode=True))
    (tmp_path / "data/level-2.yml").write_text(yaml.safe_dump(level_2, allow_unicode=True))
    levels = load(tmp_path)
    catalog = Catalog.model_validate(
        {**CATALOG, "works": {**CATALOG["works"], "Q8": CATALOG["works"]["Q1"]}}
    )
    built = {c.id: c for c in generate(levels, catalog, EDITIONS["fr"])}
    scene_card = built["scene-image::annonciation"]
    assert scene_card.level == 1 and scene_card.module == "reading" and scene_card.image
    assert scene_card.answer == "L'Annonciation"
    assert scene_card.details == ["Un ange et Marie.", "« Tableau » — Peintre"]
    assert [c.kind for c in built.values()].index("scene-clues") > list(built).index(
        "scene-image::annonciation"
    )
    level_1["scenes"] = [{**scene, "work": "Q99"}]
    (tmp_path / "data/level-1.yml").write_text(yaml.safe_dump(level_1, allow_unicode=True))
    with pytest.raises(ValueError, match="Q99"):
        load(tmp_path)


def test_a_scene_work_is_shown_only_by_its_scene():
    scene = {**READING_LEVEL["scenes"][0], "work": "Q8"}
    version = {"id": "Q8", "title": {"fr": "Version", "en": "Version"}}
    level = {**READING_LEVEL, "scenes": [scene], "scene_works": [version]}
    catalog = {**STYLE_CATALOG, "works": {**STYLE_CATALOG["works"], "Q8": CATALOG["works"]["Q1"]}}
    built = cards(level=level, catalog=catalog)
    assert built["scene-image::annonciation"].details == [
        "Un ange et Marie.",
        "« Version » — Peintre",
    ]
    assert not [c for c in built if c.endswith("::Q8") and not c.startswith("scene")]
    with pytest.raises(ValueError, match="no scene"):
        Level.model_validate({**level, "scenes": []})


def test_a_key_painter_without_work_in_the_level_has_no_card():
    painter = {**PAINTER_LEVEL["key_painters"]["Q2"]}
    level = {**LEVEL, "key_painters": {"Q2": painter, "Q3": {**painter, "name": "Autre"}}}
    built = cards(level=level, catalog=STYLE_CATALOG)
    assert "painter-movement::Q2" in built
    assert not [c for c in built if c.endswith("::Q3") and c.startswith("painter-")]
