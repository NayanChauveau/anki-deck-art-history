"""The editorial selection of the sculpture branch (`data/sculpture-1.yml`), written by hand.

It mirrors a painting level: movements (or civilisations, for anonymous works), sculptors,
sculptures and training sculptures.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import ValidationInfo, model_validator

from art_history.selection import (
    QID,
    Event,
    Label,
    Labels,
    Pair,
    Person,
    Strict,
    TrainingWork,
)


class SculptureMovement(Strict):
    id: str
    kind: Literal["movement", "civilisation"]
    name: Label
    period: tuple[int, int]  # Years, negative before the Common Era.
    place: Label
    traits: Labels | None = None  # Three visual hallmarks.
    figures: list[Label] = []  # Its leading figures, at most three; none for a civilisation.
    emblem: QID | None = None  # One sculpture of this movement.
    painting: str | None = None  # The painting movement it echoes.


class Sculptor(Person):
    name: str  # Editorial reminder only; the displayed name comes from Wikidata.
    movement: str
    country: Label | None = None
    anecdote: Label | None = None
    highlights: list[QID] = []


class Sculpture(Strict):
    id: QID
    title: Label
    year: int
    year_end: int | None = None
    circa: bool = False
    century: bool = False  # Shown in centuries.
    copy: Label | None = None  # « copie romaine »
    movement: str
    region: Literal["west", "africa", "asia", "americas"]
    origin: Label | None = None  # Civilisation and region shown; required when anonymous.
    anonymous: bool = False
    attributed: bool = False  # « attribué à »
    sculptor_name: Label | None = None  # Overrides Wikidata's sculptor(s).
    place: Label  # Where it is kept, or its site.
    note: Label
    image: str | None = None  # "<wiki host>/<file name>": overrides the image found by make fetch.
    title_on_image: bool = False

    @property
    def last_year(self) -> int:
        return self.year if self.year_end is None else self.year_end


class SculptureBranch(Strict):
    level: Literal[1]
    movements: list[SculptureMovement]
    events: list[Event] = []
    sculptors: dict[QID, Sculptor]
    creator_names: dict[QID, Label] = {}
    styles: dict[QID, Label] = {}
    sculptures: list[Sculpture]
    training: list[TrainingWork] = []  # `painter` designates the sculptor.
    pairs: list[Pair] = []

    @model_validator(mode="after")
    def references_resolve(self, info: ValidationInfo):
        others = ((info.context or {}) if info else {}).get("other_movements", set())
        ids = [m.id for m in self.movements]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate movement ids")
        own = set(ids)
        kinds = {m.id: m.kind for m in self.movements}
        if clash := own & others:
            raise ValueError(f"movements reuse other branches' movement ids: {sorted(clash)}")
        for m in self.movements:
            if m.painting is not None and m.painting not in others:
                raise ValueError(f"{m.id}: unknown painting movement {m.painting}")
            if m.kind == "civilisation" and m.figures:
                raise ValueError(f"{m.id}: a civilisation has no figures")
            if m.traits and len(m.traits["fr"]) != 3:
                raise ValueError(f"{m.id}: three traits expected")
            if len(m.figures) > 3:
                raise ValueError(f"{m.id}: at most three figures")
        for key, sculptor in self.sculptors.items():
            if sculptor.movement not in own:
                raise ValueError(f"{key}: unknown movement {sculptor.movement}")
        ids = [s.id for s in self.sculptures]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate sculpture ids")
        works = {s.id: s for s in self.sculptures}
        for lang in ("fr", "en"):
            titles = [s.title[lang] for s in [*self.sculptures, *self.training]]
            if twice := sorted({t for t in titles if titles.count(t) > 1}):
                raise ValueError(f"sculpture titles appear twice ({lang}): {twice}")
        for s in self.sculptures:
            if s.movement not in own:
                raise ValueError(f"{s.id}: unknown movement {s.movement}")
            if s.anonymous:
                if s.origin is None:
                    raise ValueError(f"{s.id}: an anonymous work needs an origin")
                if kinds[s.movement] != "civilisation":
                    raise ValueError(f"{s.id}: an anonymous work belongs to a civilisation")
                if s.sculptor_name is not None or s.attributed:
                    raise ValueError(f"{s.id}: an anonymous work names no sculptor")
        for m in self.movements:
            if m.emblem:
                if m.emblem not in works:
                    raise ValueError(f"{m.id}: emblem {m.emblem} is not a sculpture")
                emblem = works[m.emblem]
                if emblem.movement != m.id:
                    raise ValueError(f"{m.id}: emblem {m.emblem} is in another movement")
                if emblem.year < m.period[0] or emblem.last_year > m.period[1]:
                    raise ValueError(f"{m.id}: emblem {m.emblem} is dated outside the period")
        for key, sculptor in self.sculptors.items():
            if missing := [h for h in sculptor.highlights if h not in works]:
                raise ValueError(f"{key}: highlights are not sculptures: {missing}")
        training = {t.id: t for t in self.training}
        if len(training) != len(self.training) or training.keys() & works.keys():
            raise ValueError("a training sculpture appears twice, or is also a sculpture")
        for t in self.training:
            if t.movement not in own:
                raise ValueError(f"{t.id}: unknown movement {t.movement}")
            if t.painter not in self.styles:
                raise ValueError(f"{t.id}: no style hint for sculptor {t.painter}")
        for pair in self.pairs:
            if not all(w in training for w in pair.works):
                raise ValueError(f"{pair.id}: pairs show training sculptures")
            if training[pair.works[0]].painter == training[pair.works[1]].painter:
                raise ValueError(f"{pair.id}: a pair needs two sculptors")
        years = [e.year for e in self.events]
        if len(set(years)) != len(years) or len({e.id for e in self.events}) != len(years):
            raise ValueError("events need distinct ids and years")
        return self

    @property
    def all_works(self) -> list:
        """Every sculpture whose facts and image come from Wikidata."""
        return [*self.sculptures, *self.training]

    @property
    def key_painters(self) -> dict[str, Sculptor]:
        return self.sculptors


def load_sculpture(root: Path, other_movements: set[str]) -> SculptureBranch | None:
    path = root / "data" / "sculpture-1.yml"
    if not path.exists():
        return None
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return SculptureBranch.model_validate(data, context={"other_movements": set(other_movements)})


def _roman(n: int) -> str:
    out = ""
    for value, sign in ((10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= value:
            out += sign
            n -= value
    return out


def _ordinal(n: int) -> str:
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def _century(year: int) -> int:
    return year // 100 + 1  # Hundreds digit: 1100 opens the 12th century, 1499 ends the 15th.


def format_date(year: int, end: int | None, circa: bool, century: bool, lang: str) -> str:
    fr = lang == "fr"
    if century:
        first = _century(year)
        last = _century(end) if end is not None else first
        if fr:
            a, b = _roman(first), _roman(last)
            return f"{a}e s." if first == last else f"{a}e–{b}e s."
        a, b = _ordinal(first), _ordinal(last)
        return f"{a} c." if first == last else f"{a}–{b} c."
    bc, ad = ("av. J.-C.", "apr. J.-C.") if fr else ("BC", "AD")
    prefix = ("v. " if fr else "c. ") if circa else ""
    if end is None or end == year:
        return f"{prefix}{abs(year)} {bc}" if year < 0 else f"{prefix}{year}"
    if year < 0 and end < 0:
        return f"{prefix}{abs(year)}–{abs(end)} {bc}"
    if year < 0:
        return f"{prefix}{abs(year)} {bc}–{end} {ad}"
    return f"{prefix}{year}–{end}"
