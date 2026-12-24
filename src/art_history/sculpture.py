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

    @model_validator(mode="after")
    def period_makes_sense(self):
        if 0 in self.period:
            raise ValueError(f"{self.id}: there is no year 0")
        if self.period[0] > self.period[1]:
            raise ValueError(f"{self.id}: the period ends before it starts")
        return self


class Sculptor(Person):
    name: str  # Editorial reminder only; the displayed name comes from Wikidata.
    movement: str
    country: Label | None = None
    anecdote: Label | None = None
    highlights: list[QID] = []


class Sculpture(Strict):
    id: QID
    title: Label
    # Century ranges are entered as x00-x99: 1100-1199 is the XIIe s.; -190 is the IIe s. BC.
    year: int
    year_end: int | None = None
    circa: bool = False
    century: bool = False  # Shown in centuries.
    copy_of: Label | None = None  # « copie romaine »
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

    @model_validator(mode="after")
    def dates_make_sense(self):
        if 0 in (self.year, self.year_end):
            raise ValueError(f"{self.id}: there is no year 0")
        if self.year_end is not None and self.year_end < self.year:
            raise ValueError(f"{self.id}: year_end is before year")
        if self.circa and self.century:
            raise ValueError(f"{self.id}: circa and century cannot go together")
        return self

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
            if m.traits and any(len(m.traits[lang]) != 3 for lang in ("fr", "en")):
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


def _ordinal_fr(n: int) -> str:
    return "Ier" if n == 1 else f"{_roman(n)}e"


def _ordinal_en(n: int) -> str:
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def _century(year: int) -> int:
    """x00-x99 is one century; before our era, -100 to -1 is the 1st."""
    return (-year - 1) // 100 + 1 if year < 0 else year // 100 + 1


def _centuries(year: int, end: int | None, lang: str) -> str:
    fr = lang == "fr"
    end = year if end is None else end
    first, last = _century(year), _century(end)
    bc, ad = ("av. J.-C.", "apr. J.-C.") if fr else ("BC", "AD")
    word = _ordinal_fr if fr else _ordinal_en
    unit = "s." if fr else "c."
    if year < 0 <= end:
        return f"{word(first)} {unit} {bc}–{word(last)} {unit} {ad}"
    era = f" {bc}" if year < 0 else ""
    if first == last:
        return f"{word(first)} {unit}{era}"
    return f"{word(first)}–{word(last)} {unit}{era}"


def format_date(year: int, end: int | None, circa: bool, century: bool, lang: str) -> str:
    fr = lang == "fr"
    if century:
        return _centuries(year, end, lang)
    bc, ad = ("av. J.-C.", "apr. J.-C.") if fr else ("BC", "AD")
    prefix = ("v. " if fr else "c. ") if circa else ""
    if end is None or end == year:
        return f"{prefix}{abs(year)} {bc}" if year < 0 else f"{prefix}{year}"
    if year < 0 and end < 0:
        return f"{prefix}{abs(year)}–{abs(end)} {bc}"
    if year < 0:
        return f"{prefix}{abs(year)} {bc}–{end} {ad}"
    return f"{prefix}{year}–{end}"
