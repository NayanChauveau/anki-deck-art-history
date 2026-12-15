"""The editorial selection of each level (`data/level-<n>.yml`), written by hand.

It decides what the deck teaches: the movements and their periods, the key painters and their
main movement, and the works with their French title, date, movement, place and « à retenir ».
Wikidata only supplies facts about the works it lists (see catalog.py).
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Annotated

import yaml
from pydantic import AfterValidator, BaseModel, ConfigDict, model_validator

from art_history.locales import LANGUAGES


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


def complete(label: dict[str, str]) -> dict[str, str]:
    if set(label) != set(LANGUAGES) or not all(v.strip() for v in label.values()):
        raise ValueError(f"a label needs exactly {LANGUAGES}: {label}")
    return label


Label = Annotated[dict[str, str], AfterValidator(complete)]
QID = Annotated[str, AfterValidator(lambda v: v if re.fullmatch(r"Q\d+", v) else _bad(v))]


def _bad(value: str) -> str:
    raise ValueError(f"not a Wikidata id: {value}")


class Movement(Strict):
    id: str
    name: Label
    period: tuple[int, int]
    place: Label
    outside: bool = False  # A grouping of independents, not a movement: no movement cards.


class KeyPainter(Strict):
    name: str  # Editorial reminder only; the displayed name comes from Wikidata.
    movement: str


class Work(Strict):
    id: QID
    title: Label
    date: str  # As displayed: "1503-1519", "1889".
    circa: bool = False
    movement: str
    place: Label
    note: Label
    painter_name: Label | None = None  # Overrides Wikidata's painter(s).
    image: str | None = None  # "<wiki host>/<file name>": overrides the image found by make fetch.

    @property
    def start(self) -> int:
        return int(re.match(r"\d+", self.date).group())


class Level(Strict):
    level: int
    movements: list[Movement]
    key_painters: dict[QID, KeyPainter]
    painter_names: dict[QID, Label] = {}  # Corrections of Wikidata's painter names.
    works: list[Work]

    @model_validator(mode="after")
    def references_resolve(self):
        movements = {m.id for m in self.movements}
        if len(movements) != len(self.movements):
            raise ValueError("duplicate movement ids")
        for work in self.works:
            if work.movement not in movements:
                raise ValueError(f"{work.id}: unknown movement {work.movement}")
        for key, painter in self.key_painters.items():
            if painter.movement not in movements:
                raise ValueError(f"{key}: unknown movement {painter.movement}")
        ids = [w.id for w in self.works]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate work ids")
        return self

    def movement(self, key: str) -> Movement:
        return next(m for m in self.movements if m.id == key)


def load_levels(root: Path) -> list[Level]:
    paths = sorted((root / "data").glob("level-*.yml"))
    levels = [Level.model_validate(yaml.safe_load(p.read_text(encoding="utf-8"))) for p in paths]
    works = [w.id for level in levels for w in level.works]
    if len(works) != len(set(works)):
        raise ValueError("a work appears in two levels")
    return levels
