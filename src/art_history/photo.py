"""The editorial selection of the photography branch (`data/photo-1.yml`), written by hand.

It mirrors a painting level: movements, photographers, photos and training photos. A photo is
either an art photo or a photo that made history.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Literal

import yaml
from pydantic import ValidationInfo, model_validator

from art_history.selection import QID, Event, Label, Labels, Pair, Strict, TrainingWork


class PhotoMovement(Strict):
    id: str
    name: Label
    period: tuple[int, int]
    place: Label
    traits: Labels | None = None  # Three visual hallmarks.
    figures: list[Label] = []  # Its leading figures, at most three.
    emblem: QID | None = None  # One photo of this movement.
    painting: str | None = None  # The painting movement it echoes.


class Photographer(Strict):
    name: str  # Editorial reminder only; the displayed name comes from Wikidata.
    movement: str
    country: Label | None = None
    anecdote: Label | None = None


class Photo(Strict):
    id: QID
    title: Label
    date: str  # As displayed: "1950", "1936-1937".
    circa: bool = False
    movement: str
    kind: Literal["art", "history"]
    context: Label
    note: Label
    photographer_name: Label | None = None  # Overrides Wikidata's photographer(s).
    image: str | None = None  # "<wiki host>/<file name>": overrides the image found by make fetch.

    @property
    def start(self) -> int:
        return int(re.match(r"\d+", self.date).group())


class PhotoBranch(Strict):
    level: int
    movements: list[PhotoMovement]
    events: list[Event] = []
    photographers: dict[QID, Photographer]
    creator_names: dict[QID, Label] = {}
    styles: dict[QID, Label] = {}
    photos: list[Photo]
    training: list[TrainingWork] = []  # `painter` designates the photographer.
    pairs: list[Pair] = []

    @model_validator(mode="after")
    def references_resolve(self, info: ValidationInfo):
        painting = ((info.context or {}) if info else {}).get("painting_movements", set())
        ids = [m.id for m in self.movements]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate movement ids")
        own = set(ids)
        if clash := own & painting:
            raise ValueError(f"movements reuse painting movement ids: {sorted(clash)}")
        for m in self.movements:
            if m.painting is not None and m.painting not in painting:
                raise ValueError(f"{m.id}: unknown painting movement {m.painting}")
        for key, photographer in self.photographers.items():
            if photographer.movement not in own:
                raise ValueError(f"{key}: unknown movement {photographer.movement}")
        photo_ids = [p.id for p in self.photos]
        if len(photo_ids) != len(set(photo_ids)):
            raise ValueError("duplicate photo ids")
        photos = {p.id: p for p in self.photos}
        for p in self.photos:
            if p.movement not in own:
                raise ValueError(f"{p.id}: unknown movement {p.movement}")
        for m in self.movements:
            if m.emblem:
                if m.emblem not in photos:
                    raise ValueError(f"{m.id}: emblem {m.emblem} is not a photo")
                if photos[m.emblem].movement != m.id:
                    raise ValueError(f"{m.id}: emblem {m.emblem} is in another movement")
            if m.traits and len(m.traits["fr"]) != 3:
                raise ValueError(f"{m.id}: three traits expected")
            if len(m.figures) > 3:
                raise ValueError(f"{m.id}: at most three figures")
        training = {t.id: t for t in self.training}
        if len(training) != len(self.training) or training.keys() & photos.keys():
            raise ValueError("a training photo appears twice, or is also a photo")
        for t in self.training:
            if t.movement not in own:
                raise ValueError(f"{t.id}: unknown movement {t.movement}")
            if t.painter not in self.styles:
                raise ValueError(f"{t.id}: no style hint for photographer {t.painter}")
        for pair in self.pairs:
            if not all(w in training for w in pair.works):
                raise ValueError(f"{pair.id}: pairs show training photos")
            if training[pair.works[0]].painter == training[pair.works[1]].painter:
                raise ValueError(f"{pair.id}: a pair needs two photographers")
        years = [e.year for e in self.events]
        if len(set(years)) != len(years) or len({e.id for e in self.events}) != len(years):
            raise ValueError("events need distinct ids and years")
        return self

    @property
    def all_works(self) -> list:
        """Every photo whose facts and image come from Wikidata."""
        return [*self.photos, *self.training]

    @property
    def key_painters(self) -> dict[str, Photographer]:
        return self.photographers


def load_photo(root: Path, painting_movements: set[str]) -> PhotoBranch | None:
    path = root / "data" / "photo-1.yml"
    if not path.exists():
        return None
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return PhotoBranch.model_validate(data, context={"painting_movements": set(painting_movements)})
