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


def complete_lists(label: dict[str, list[str]]) -> dict[str, list[str]]:
    if set(label) != set(LANGUAGES) or len({len(v) for v in label.values()}) != 1:
        raise ValueError(f"a list needs {LANGUAGES}, with as many items in each: {label}")
    if not all(item.strip() for items in label.values() for item in items):
        raise ValueError(f"empty item: {label}")
    return label


Labels = Annotated[dict[str, list[str]], AfterValidator(complete_lists)]
QID = Annotated[str, AfterValidator(lambda v: v if re.fullmatch(r"Q\d+", v) else _bad(v))]


def _bad(value: str) -> str:
    raise ValueError(f"not a Wikidata id: {value}")


class Movement(Strict):
    id: str
    name: Label
    period: tuple[int, int]
    place: Label
    outside: bool = False  # A grouping of independents, not a movement: no movement cards.
    traits: Labels | None = None  # Three visual hallmarks.
    reaction: Label | None = None  # What it reacts against, what it brings.
    leaders: list[Label] = []  # Its leading figures, at most three.
    emblem: QID | None = None  # One of its works, shown to name the movement.


class Event(Strict):
    id: str
    year: int
    place: Label
    name: Label
    impact: Label  # What it changes for painting.


class KeyPainter(Strict):
    name: str  # Editorial reminder only; the displayed name comes from Wikidata.
    movement: str
    country: Label | None = None  # Where they worked (step 1.4).
    anecdote: Label | None = None  # One memorable fact (step 1.4).


class SelfPortrait(Strict):
    """A key painter's self-portrait (step 1.4)."""

    id: QID
    painter: QID
    title: Label
    image: str | None = None  # "<wiki host>/<file name>": overrides the image found by make fetch.


class Relation(Strict):
    """A master, a pupil or a rival, as a question and its answer (step 1.4)."""

    id: str
    question: Label
    answer: Label
    detail: Label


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


class TrainingWork(Strict):
    """A less famous work, used to learn to recognise a painter's style (step 1.3)."""

    id: QID
    painter: QID
    movement: str
    title: Label
    image: str | None = None  # "<wiki host>/<file name>": overrides the image found by make fetch.


class Pair(Strict):
    """Two painters one confuses, each shown with one of their training works."""

    id: str
    works: tuple[QID, QID]
    clue: Label  # How to tell them apart.


class Scene(Strict):
    """A biblical or mythological scene, shown through a work of the level (step 1.5)."""

    id: str
    kind: str  # "bible" or "myth".
    name: Label
    work: QID
    clues: Label  # How to recognise it.


class Saint(Strict):
    id: str
    name: Label
    attribute: Label


class Genre(Strict):
    """A genre of painting, in the order of the academic hierarchy (step 1.5)."""

    id: str
    name: Label
    definition: Label
    example: QID


class Symbol(Strict):
    id: str
    symbol: Label
    meaning: Label


class Term(Strict):
    """A word of the painter's vocabulary, with a work of the level as example (step 1.6)."""

    id: str
    term: Label
    definition: Label
    example: QID | None = None


class Museum(Strict):
    """A major museum (step 1.7): its works are those whose place reads exactly `place`."""

    id: str
    name: Label
    city: Label
    place: str  # The French place of its works, as written in works.
    highlights: list[QID]  # Three works to see there.


class Level(Strict):
    level: int
    movements: list[Movement]
    timeline: list[str] = []  # The main sequence of movements, in order (step 1.2).
    events: list[Event] = []
    key_painters: dict[QID, KeyPainter]
    painter_names: dict[QID, Label] = {}  # Corrections of Wikidata's painter names.
    relations: list[Relation] = []
    styles: dict[QID, Label] = {}  # Hints that give away each trained painter's style.
    scenes: list[Scene] = []
    saints: list[Saint] = []
    genres: list[Genre] = []  # From the noblest.
    genre_hierarchy: Label | None = None  # Why the genres are ranked this way.
    symbols: list[Symbol] = []
    terms: list[Term] = []
    museums: list[Museum] = []
    works: list[Work]
    training: list[TrainingWork] = []
    self_portraits: list[SelfPortrait] = []
    pairs: list[Pair] = []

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
        works = {w.id: w for w in self.works}
        for movement in self.movements:
            if movement.emblem and works.get(movement.emblem, None) is None:
                raise ValueError(f"{movement.id}: emblem {movement.emblem} is not a work")
            if movement.emblem and works[movement.emblem].movement != movement.id:
                raise ValueError(f"{movement.id}: emblem {movement.emblem} is in another movement")
            if movement.traits and len(movement.traits["fr"]) != 3:
                raise ValueError(f"{movement.id}: three traits expected")
            if len(movement.leaders) > 3:
                raise ValueError(f"{movement.id}: at most three leaders")
        if unknown := set(self.timeline) - movements:
            raise ValueError(f"unknown timeline movements: {sorted(unknown)}")
        if len(set(self.timeline)) != len(self.timeline):
            raise ValueError("a movement appears twice in the timeline")
        training = {t.id: t for t in self.training}
        if len(training) != len(self.training) or training.keys() & works.keys():
            raise ValueError("a training work appears twice, or is also a masterpiece")
        for t in self.training:
            if t.movement not in movements:
                raise ValueError(f"{t.id}: unknown movement {t.movement}")
            if t.painter not in self.styles:
                raise ValueError(f"{t.id}: no style hint for painter {t.painter}")
        for pair in self.pairs:
            if not all(w in training for w in pair.works):
                raise ValueError(f"{pair.id}: pairs show training works")
            if training[pair.works[0]].painter == training[pair.works[1]].painter:
                raise ValueError(f"{pair.id}: a pair needs two painters")
        portraits = [p.id for p in self.self_portraits]
        if len(set(portraits)) != len(portraits) or set(portraits) & (
            works.keys() | training.keys()
        ):
            raise ValueError("a self-portrait appears twice, or is also another kind of work")
        for portrait in self.self_portraits:
            if portrait.painter not in self.key_painters:
                raise ValueError(f"{portrait.id}: self-portraits are of key painters")
        if len({r.id for r in self.relations}) != len(self.relations):
            raise ValueError("duplicate relation ids")
        shown = works.keys() | training.keys()
        for scene in self.scenes:
            if scene.work not in shown:
                raise ValueError(f"{scene.id}: scene work {scene.work} is not in the level")
            if scene.kind not in ("bible", "myth"):
                raise ValueError(f"{scene.id}: kind is bible or myth")
        for genre in self.genres:
            if genre.example not in shown:
                raise ValueError(f"{genre.id}: example {genre.example} is not in the level")
        for museum in self.museums:
            held = {w.id for w in self.works if w.place["fr"] == museum.place}
            if not held:
                raise ValueError(f"{museum.id}: no work of the level is held at {museum.place}")
            if not set(museum.highlights) <= held:
                raise ValueError(f"{museum.id}: highlights must be held there")
        for term in self.terms:
            if term.example and term.example not in shown:
                raise ValueError(f"{term.id}: example {term.example} is not in the level")
        for items in (self.scenes, self.saints, self.genres, self.symbols, self.terms):
            if len({x.id for x in items}) != len(items):
                raise ValueError("duplicate ids in scenes, saints, genres or symbols")
        years = [e.year for e in self.events]
        if len(set(years)) != len(years) or len({e.id for e in self.events}) != len(years):
            raise ValueError("events need distinct ids and years")
        return self

    @property
    def all_works(self) -> list:
        """Every work whose facts and image come from Wikidata."""
        return [*self.works, *self.training, *self.self_portraits]

    def museum_of(self, work: Work) -> Museum | None:
        return next((m for m in self.museums if m.place == work.place["fr"]), None)

    def movement(self, key: str) -> Movement:
        return next(m for m in self.movements if m.id == key)


def load_levels(root: Path) -> list[Level]:
    paths = sorted((root / "data").glob("level-*.yml"))
    levels = [Level.model_validate(yaml.safe_load(p.read_text(encoding="utf-8"))) for p in paths]
    works = [w.id for level in levels for w in level.all_works]
    if len(works) != len(set(works)):
        raise ValueError("a work appears in two levels")
    return levels
