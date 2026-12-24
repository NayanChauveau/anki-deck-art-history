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
from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    PrivateAttr,
    ValidationInfo,
    model_validator,
)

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
    highlights: list[QID] = []  # Works of the level shown first among its examples, in order.


class Event(Strict):
    id: str
    year: int
    place: Label
    name: Label
    impact: Label  # What it changes for painting.


class Person(Strict):
    """Editorial corrections of a painter's or photographer's facts from Wikidata."""

    born: int | None = None  # Overrides the catalog's birth year.
    died: int | None = None  # Overrides the catalog's death year.
    circa_born: bool = False  # Shown « v. 1465 » / "c. 1465".
    circa_died: bool = False
    living: bool = False  # Drops the catalog's death year: « né en 1937 ».
    feminine: bool = False  # « née en 1954 ».

    @model_validator(mode="after")
    def living_has_no_death(self):
        if self.living and self.died is not None:
            raise ValueError("a living person has no died year")
        return self


class KeyPainter(Person):
    name: str  # Editorial reminder only; the displayed name comes from Wikidata.
    movement: str
    country: Label | None = None  # Where they worked (step 1.4).
    anecdote: Label | None = None  # One memorable fact (step 1.4).
    highlights: list[QID] = []  # Their works of the level named first among the major works.
    highlights_only: bool = False  # The major works are the highlights alone (near-twin titles).

    @model_validator(mode="after")
    def only_with_highlights(self):
        if self.highlights_only and len(self.highlights) < 2:
            raise ValueError("highlights_only needs at least two highlights")
        return self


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
    anonymous: bool = False  # No painter one can learn (a master known by a work): no
    # painting-painter card.
    painter_on_image: bool = False  # The painter's name is painted on it: no painting-painter.
    title_on_image: bool = False  # The title is painted on it: no painting-title card.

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


class SceneWork(Strict):
    """A version of a scene that no level lists among its works: only its scene card shows it,
    so the card does not repeat a painting-title card."""

    id: QID
    title: Label
    painter_name: Label | None = None  # Overrides Wikidata's painter(s).
    image: str | None = None  # "<wiki host>/<file name>": overrides the image found by make fetch.


class Scene(Strict):
    """A biblical or mythological scene (step 1.5), shown through a work of any level or one of
    the `scene_works`; when the level already shows that work, the scene is only asked through
    its clues."""

    id: str
    kind: str  # "bible" or "myth".
    name: Label
    work: QID
    clues: Label  # How to recognise it.


class Saint(Strict):
    id: str
    name: Label
    attribute: Label
    feminine: bool = False  # « Sainte Agathe : à quel attribut la reconnaît-on ? »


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
    plural: bool = False  # « Que symbolisent « des fleurs fanées »… »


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
    scene_works: list[SceneWork] = []  # Versions shown only by a scene card.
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

    # Set by load_levels: every level's movements and museums, so a level can refer to those of
    # the levels before it (a level-2 work can belong to a level-1 movement, hang in the Louvre).
    _movements: dict[str, Movement] = PrivateAttr(default_factory=dict)
    _museums: list[Museum] = PrivateAttr(default_factory=list)

    @model_validator(mode="after")
    def references_resolve(self, info: ValidationInfo):
        earlier = (info.context or {}) if info else {}
        own = {m.id for m in self.movements}
        if len(own) != len(self.movements):
            raise ValueError("duplicate movement ids")
        if clash := own & earlier.get("movements", set()):
            raise ValueError(f"movements already defined by an earlier level: {sorted(clash)}")
        movements = own | earlier.get("movements", set())
        styles = self.styles.keys() | earlier.get("styles", set())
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
        for key, painter in self.key_painters.items():
            if not set(painter.highlights) <= works.keys():
                raise ValueError(f"{key}: highlights must be works of the level")
        for movement in self.movements:
            if any(
                works.get(h) is None or works[h].movement != movement.id
                for h in movement.highlights
            ):
                raise ValueError(f"{movement.id}: highlights must be its works of the level")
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
            if t.painter not in styles:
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
            if scene.kind not in ("bible", "myth"):
                raise ValueError(f"{scene.id}: kind is bible or myth")
        if {x.id for x in self.scene_works} - {scene.work for scene in self.scenes}:
            raise ValueError("a scene work is shown by no scene of its level")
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
        return [*self.works, *self.training, *self.self_portraits, *self.scene_works]

    def museum_of(self, work: Work) -> Museum | None:
        museums = self._museums or self.museums
        return next((m for m in museums if m.place == work.place["fr"]), None)

    def movement(self, key: str) -> Movement:
        if self._movements:
            return self._movements[key]
        return next(m for m in self.movements if m.id == key)

    def style(self, painter: str) -> Label:
        return self.styles.get(painter) or self._styles[painter]

    _styles: dict[str, Label] = PrivateAttr(default_factory=dict)
    _ranks: dict[str, int] = PrivateAttr(default_factory=dict)
    _known_museums: list[Museum] = PrivateAttr(default_factory=list)
    _scene_works: dict = PrivateAttr(default_factory=dict)  # Works, training, scene works.

    def scene_work(self, key: str) -> Work | TrainingWork | SceneWork:
        works = self._scene_works or {
            x.id: x for x in [*self.works, *self.training, *self.scene_works]
        }
        return works[key]

    def known_museums(self) -> list[Museum]:
        """The museums of this level and of the levels before it."""
        return self._known_museums or self.museums

    def rank(self, movement: str) -> int:
        """The movement's place in the chronological order of all levels."""
        if self._ranks:
            return self._ranks[movement]
        return [m.id for m in self.movements].index(movement)


def load_levels(root: Path) -> list[Level]:
    """Every level, in order; each is validated against the movements and styles before it."""
    paths = sorted((root / "data").glob("level-*.yml"), key=lambda p: int(p.stem.split("-")[1]))
    levels: list[Level] = []
    context: dict[str, set[str]] = {"movements": set(), "styles": set()}
    for path in paths:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        level = Level.model_validate(data, context={k: set(v) for k, v in context.items()})
        context["movements"] |= {m.id for m in level.movements}
        context["styles"] |= level.styles.keys()
        levels.append(level)
    movements = {m.id: m for level in levels for m in level.movements}
    # One order for all movements: the editorial order of the first level, with each later
    # movement inserted after the last one that starts no later than it does.
    order: list[Movement] = list(levels[0].movements) if levels else []
    for level in levels[1:]:
        for m in level.movements:
            at = max(
                (
                    i + 1
                    for i, o in enumerate(order)
                    if o.period[0] <= m.period[0] and not o.outside
                ),
                default=0,
            )
            order.insert(at, m)
    ranks = {m.id: i for i, m in enumerate(order)}
    museums = [m for level in levels for m in level.museums]
    styles = {k: v for level in levels for k, v in level.styles.items()}
    for i, level in enumerate(levels):
        level._known_museums = [m for earlier in levels[: i + 1] for m in earlier.museums]
        level._movements = movements
        level._museums = museums
        level._styles = styles
        level._ranks = ranks
    works = [w.id for level in levels for w in level.all_works]
    if len(works) != len(set(works)):
        raise ValueError("a work appears in two levels")
    scene_works = {
        x.id: x for level in levels for x in [*level.works, *level.training, *level.scene_works]
    }
    for level in levels:
        level._scene_works = scene_works
        for scene in level.scenes:
            if scene.work not in scene_works:
                raise ValueError(f"{scene.id}: scene work {scene.work} is not a work of any level")
    if len({m.id for m in museums}) != len(museums):
        raise ValueError("a museum appears in two levels")
    return levels
