from pathlib import Path

import pytest

from art_history.cards import generate
from art_history.catalog import Catalog, load, year
from art_history.deck import guid
from art_history.locales import EDITIONS
from art_history.media import extension

ROOT = Path(__file__).resolve().parents[1]

BASE = {
    "paintings": [
        {
            "id": "Q1",
            "title": {"fr": "Tableau", "en": "Painting"},
            "painter": "Q2",
            "year": 1500,
            "movements": ["Q3"],
            "collections": ["Q4"],
            "image": "Tableau.jpg",
            "fame": 10,
        }
    ],
    "painters": {
        "Q2": {"name": {"fr": "Peintre", "en": "Painter"}, "born": 1450, "movements": ["Q3"]}
    },
    "movements": {"Q3": {"name": {"fr": "renaissance", "en": "renaissance"}}},
    "collections": {"Q4": {"name": {"fr": "Musée", "en": "Museum"}}},
}


@pytest.mark.parametrize("language", EDITIONS)
def test_versioned_catalog_is_valid_and_ids_are_unique(language):
    cards = generate(load(ROOT / "data/catalog.yml"), EDITIONS[language])
    assert cards
    assert len({c.id for c in cards}) == len(cards)


def test_painting_and_painter_cards():
    cards = {c.id: c for c in generate(Catalog.model_validate(BASE), EDITIONS["fr"])}
    painting = cards["painting-painter::Q1"]
    assert painting.answer == "Peintre (né en 1450)"
    assert painting.image == "Tableau.jpg"
    assert "Mouvement : Renaissance" in painting.details
    assert cards["painter-movement::Q2"].answer == "Renaissance"


def test_english_edition():
    cards = {c.id: c for c in generate(Catalog.model_validate(BASE), EDITIONS["en"])}
    painting = cards["painting-painter::Q1"]
    assert painting.question == "Who painted this?"
    assert painting.answer == "Painter (born 1450)"
    assert painting.details == ["“Painting”, 1500", "Movement: Renaissance", "Held at: Museum"]


def test_label_needs_both_languages():
    broken = {**BASE, "collections": {"Q4": {"name": {"fr": "Musée"}}}}
    with pytest.raises(ValueError, match="label needs"):
        Catalog.model_validate(broken)


def test_editions_have_distinct_identities():
    identities = [i for e in EDITIONS.values() for i in (e.model_id, *e.deck_ids.values())]
    assert len(identities) == len(set(identities))
    assert len({e.namespace for e in EDITIONS.values()}) == len(EDITIONS)
    assert all(e.text.keys() == EDITIONS["fr"].text.keys() for e in EDITIONS.values())


def test_unknown_reference_is_rejected():
    broken = {**BASE, "movements": {}}
    with pytest.raises(ValueError, match="unknown movements"):
        Catalog.model_validate(broken)


def test_guids_differ_between_editions():
    card = generate(Catalog.model_validate(BASE), EDITIONS["fr"])[0]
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
