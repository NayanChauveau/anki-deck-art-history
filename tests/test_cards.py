from pathlib import Path

import pytest

from art_history.cards import generate
from art_history.catalog import Catalog, load, year
from art_history.deck import guid, subdeck_name
from art_history.locales import EDITIONS
from art_history.media import extension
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
            "image": "commons.wikimedia.org/Painting.jpg",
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


def test_work_card_uses_editorial_title_and_wikidata_painter():
    card = cards()["painting-painter::Q1"]
    assert card.question == "Quelle est cette œuvre ?"
    assert card.answer == "« Tableau » — Peintre"
    assert card.details == [
        "v. 1500–1505",
        "Mouvement : Renaissance",
        "Conservé à : Musée, Paris",
        "À retenir.",
    ]
    assert card.image == "commons.wikimedia.org/Painting.jpg"
    assert "movement::renaissance" in card.tags


def test_english_edition():
    card = cards("en")["painting-painter::Q1"]
    assert card.answer == "“Painting” — Painter"
    assert card.details[0] == "c. 1500–1505"
    assert card.details[-1] == "Worth knowing."


def test_painter_name_corrections():
    level = {**LEVEL, "painter_names": {"Q2": {"fr": "Le Peintre", "en": "The Painter"}}}
    built = cards(level=level)
    assert built["painting-painter::Q1"].answer == "« Tableau » — Le Peintre"
    assert built["painter-movement::Q2"].question == "À quel mouvement rattache-t-on Le Peintre ?"


def test_painter_name_override():
    level = {**LEVEL, "works": [{**WORK, "painter_name": {"fr": "Atelier", "en": "Workshop"}}]}
    assert cards(level=level)["painting-painter::Q1"].answer == "« Tableau » — Atelier"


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


def test_subdecks_nest_module_in_level():
    assert subdeck_name("1/works", EDITIONS["fr"]) == "1 · Incontournables::Chefs-d'œuvre"
    assert subdeck_name("1/movements", EDITIONS["en"]) == "1 · Essentials::Movements"


def test_guids_differ_between_editions():
    card = cards()["painting-painter::Q1"]
    assert guid(card, EDITIONS["fr"]) != guid(card, EDITIONS["en"])


@pytest.mark.parametrize(
    ("value", "expected"),
    [("1503-01-01T00:00:00Z", 1503), ("-0450-01-01T00:00:00Z", -450), ("inconnu", None)],
)
def test_year(value, expected):
    assert year(value) == expected


def test_image_extension_from_bytes():
    assert extension(b"\xff\xd8\xff\xe0") == ".jpg"
    assert extension(b"\x89PNG\r\n") == ".png"
    assert extension(b"RIFF\x00\x00\x00\x00WEBPVP8") == ".webp"
