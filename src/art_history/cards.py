"""Cards are generated from the selection and the catalog, never written by hand.

Level 1, step 1.1 (see docs/ROADMAP.md):
- `painting-painter`: the work is shown; give its title and painter. Back: date, movement,
  place and the « à retenir ».
- `painter-movement`: a key painter is named; give their main movement.
- `movement-period`: a movement is named; give its period and place.
"""

from __future__ import annotations

from dataclasses import dataclass

from art_history import media
from art_history.catalog import Catalog
from art_history.locales import Edition
from art_history.selection import Level, Work

WIKIDATA = "https://www.wikidata.org/wiki/"


@dataclass(frozen=True)
class Card:
    id: str  # Permanent: the note GUID derives from it. Never rename or reuse one.
    level: int
    module: str  # Subdeck inside the level, see locales.MODULES.
    kind: str
    question: str
    answer: str
    details: list[str]
    image: str | None  # URL of the image on our image site, see media.py.
    sources: list[str]
    tags: tuple[str, ...] = ()


class Writer:
    """Texts in one edition's language."""

    def __init__(self, catalog: Catalog, edition: Edition, levels: list[Level] = ()):
        self.catalog = catalog
        self.lang = edition.language
        self.text = edition.text
        self.names = {key: name for level in levels for key, name in level.painter_names.items()}

    def title(self, work: Work) -> str:
        return work.title[self.lang]

    def name(self, painter: str) -> str:
        """The painter's name: the selection's correction, else Wikidata's."""
        return (self.names.get(painter) or self.catalog.painters[painter].name)[self.lang]

    def painter(self, work: Work) -> str:
        if work.painter_name:
            return work.painter_name[self.lang]
        painters = self.catalog.works[work.id].painters
        return self.text["and"].join(self.name(p) for p in painters)

    def line(self, key: str, values: list[str]) -> list[str]:
        """`[« Œuvres : a, b »]`, or nothing when there are no values."""
        return [self.text[key].format(value=", ".join(values))] if values else []

    def date(self, work: Work) -> str:
        date = work.date.replace("-", "–")
        return self.text["circa"].format(date=date) if work.circa else date

    def lifespan(self, key: str) -> str:
        painter = self.catalog.painters[key]
        if painter.born is not None and painter.died is not None:
            return f"{painter.born}–{painter.died}"
        if painter.born is not None:
            return self.text["born"].format(year=painter.born)
        if painter.died is not None:
            return self.text["died"].format(year=painter.died)
        return ""


def generate(levels: list[Level], catalog: Catalog, edition: Edition) -> list[Card]:
    w = Writer(catalog, edition, levels)
    lang = edition.language
    cards = []
    for level in levels:
        order = {m.id: i for i, m in enumerate(level.movements)}
        works = sorted(level.works, key=lambda x: (order[x.movement], x.start))
        for work in works:
            movement = level.movement(work.movement)
            facts = catalog.works[work.id]
            image = media.url(facts.file) if facts.file else None
            details = [
                w.date(work),
                edition.text["movement"].format(value=movement.name[lang]),
                edition.text["place"].format(value=work.place[lang]),
                work.note[lang],
            ]
            cards.append(
                Card(
                    id=f"painting-painter::{work.id}",
                    level=level.level,
                    module="works",
                    kind="painting-painter",
                    question=edition.text["what_work"],
                    answer=edition.text["work_answer"].format(
                        title=edition.text["title"].format(title=w.title(work)),
                        painter=w.painter(work),
                    ),
                    details=details,
                    image=image,
                    sources=[WIKIDATA + work.id]
                    + ([media.page_url(facts.source)] if facts.source else []),
                    tags=(f"movement::{work.movement}",),
                )
            )
        painters = sorted(
            level.key_painters.items(),
            key=lambda item: (order[item[1].movement], catalog.painters[item[0]].born or 0),
        )
        for key, painter in painters:
            name = w.name(key)
            movement = level.movement(painter.movement)
            titles = [w.title(x) for x in works if key in catalog.works[x.id].painters]
            life = w.lifespan(key)
            cards.append(
                Card(
                    id=f"painter-movement::{key}",
                    level=level.level,
                    module="painters",
                    kind="painter-movement",
                    question=edition.text["painter_movement"].format(name=name),
                    answer=movement.name[lang],
                    details=([life] if life else []) + w.line("works_list", titles),
                    image=None,
                    sources=[WIKIDATA + key],
                    tags=(f"movement::{painter.movement}",),
                )
            )
        for movement in level.movements:
            if movement.outside:
                continue
            start, end = movement.period
            leaders = [w.name(key) for key, p in painters if p.movement == movement.id]
            examples = [
                f"{w.title(x)} ({w.painter(x)})" for x in works if x.movement == movement.id
            ][:3]
            cards.append(
                Card(
                    id=f"movement-period::{movement.id}",
                    level=level.level,
                    module="movements",
                    kind="movement-period",
                    question=edition.text["movement_period"].format(name=movement.name[lang]),
                    answer=f"{start}–{end} · {movement.place[lang]}",
                    details=w.line("painters_list", leaders) + w.line("works_list", examples),
                    image=None,
                    sources=[],
                    tags=(f"movement::{movement.id}",),
                )
            )
    return cards
