"""Cards are generated from the base, never written by hand, once per edition.

Two kinds to start with, in order of priority:
- `painting-painter`: the painting is shown, name its painter.
- `painter-movement`: a painter is named, give their artistic movement(s).
"""

from __future__ import annotations

from dataclasses import dataclass

from art_history.catalog import Catalog, Painting
from art_history.locales import Edition

WIKIDATA = "https://www.wikidata.org/wiki/"
COMMONS = "https://commons.wikimedia.org/wiki/File:"


@dataclass(frozen=True)
class Card:
    id: str  # Permanent: the note GUID derives from it. Never rename or reuse one.
    subdeck: str  # Key of Edition.deck_ids.
    kind: str
    question: str
    answer: str
    details: list[str]
    image: str | None  # Commons file name shown on both sides.
    sources: list[str]


def capitalized(text: str) -> str:
    return text[:1].upper() + text[1:]


class Writer:
    """Catalog values and fixed texts in one edition's language."""

    def __init__(self, catalog: Catalog, edition: Edition):
        self.catalog = catalog
        self.language = edition.language
        self.text = edition.text

    def names(self, keys: list[str], table: str) -> str:
        entries = getattr(self.catalog, table)
        return ", ".join(capitalized(entries[k].name[self.language]) for k in keys)

    def lifespan(self, key: str) -> str:
        painter = self.catalog.painters[key]
        if painter.born is not None and painter.died is not None:
            return f"{painter.born}–{painter.died}"
        if painter.born is not None:
            return self.text["born"].format(year=painter.born)
        if painter.died is not None:
            return self.text["died"].format(year=painter.died)
        return ""

    def painting_details(self, painting: Painting) -> list[str]:
        title = self.text["title"].format(title=painting.title[self.language])
        details = [title + (f", {painting.year}" if painting.year else "")]
        if painting.movements:
            value = self.names(painting.movements, "movements")
            details.append(self.text["movement"].format(value=value))
        if painting.collections:
            value = self.names(painting.collections, "collections")
            details.append(self.text["collection"].format(value=value))
        return details


def generate(catalog: Catalog, edition: Edition) -> list[Card]:
    w = Writer(catalog, edition)
    lang = edition.language
    cards = []
    for painting in catalog.paintings:
        painter = catalog.painters[painting.painter]
        life = w.lifespan(painting.painter)
        cards.append(
            Card(
                id=f"painting-painter::{painting.id}",
                subdeck="works",
                kind="painting-painter",
                question=edition.text["who_painted"],
                answer=painter.name[lang] + (f" ({life})" if life else ""),
                details=w.painting_details(painting),
                image=painting.image,
                sources=[WIKIDATA + painting.id, COMMONS + painting.image.replace(" ", "_")],
            )
        )
    for key, painter in sorted(catalog.painters.items(), key=lambda item: item[1].name[lang]):
        if not painter.movements:
            continue
        works = ", ".join(p.title[lang] for p in catalog.paintings if p.painter == key)
        life = w.lifespan(key)
        cards.append(
            Card(
                id=f"painter-movement::{key}",
                subdeck="painters",
                kind="painter-movement",
                question=edition.text["painter_movement"].format(name=painter.name[lang]),
                answer=w.names(painter.movements, "movements"),
                details=([life] if life else []) + [edition.text["works_list"].format(value=works)],
                image=None,
                sources=[WIKIDATA + key],
            )
        )
    return cards
