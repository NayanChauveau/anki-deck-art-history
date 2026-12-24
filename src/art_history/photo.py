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

from art_history.cards import WIKIDATA, Card, Writer, image_of
from art_history.catalog import Catalog
from art_history.locales import Edition
from art_history.selection import (
    QID,
    Event,
    Label,
    Labels,
    Level,
    Pair,
    Person,
    Strict,
    TrainingWork,
)


class PhotoMovement(Strict):
    id: str
    name: Label
    period: tuple[int, int]
    place: Label
    traits: Labels | None = None  # Three visual hallmarks.
    figures: list[Label] = []  # Its leading figures, at most three.
    emblem: QID | None = None  # One photo of this movement.
    painting: str | None = None  # The painting movement it echoes.


class Photographer(Person):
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
    level: Literal[1]  # One level so far; its deck ids are photo-1/<module>.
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
        for lang in ("fr", "en"):
            titles = [p.title[lang] for p in [*self.photos, *self.training]]
            if twice := sorted({t for t in titles if titles.count(t) > 1}):
                raise ValueError(f"photo titles appear twice ({lang}): {twice}")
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


def check_distinct_works(levels: list[Level], photo: PhotoBranch) -> None:
    painted = {w.id for level in levels for w in level.all_works}
    if shared := sorted(painted & {w.id for w in photo.all_works}):
        raise ValueError(f"a work appears in painting and photography: {shared}")


def check_shared_creators(levels: list[Level], photo: PhotoBranch, catalog: Catalog) -> None:
    """The photography branch must not rename a creator the painting branch already shows, and
    every photo needs a known photographer (from Wikidata or `photographer_name`)."""
    creators = {key for level in levels for key in level.key_painters}
    for level in levels:
        for work in level.all_works:
            if work.id in catalog.works:
                creators |= set(catalog.works[work.id].painters)
    if clash := sorted(creators & photo.creator_names.keys()):
        raise ValueError(f"photography creator_names rename painting creators: {clash}")
    for p in photo.photos:
        entry = catalog.works.get(p.id)
        if entry and not entry.painters and not p.photographer_name:
            raise ValueError(f"{p.id}: photo without a known photographer")
    for t in photo.training:
        entry = catalog.works.get(t.id)
        if entry and t.painter not in entry.painters:
            raise ValueError(f"{t.id}: training photo not by {t.painter} in the catalog")


def photo_card(level: int, module: str, kind: str, key: str, **fields) -> Card:
    return Card(
        id=f"{kind}::{key}", level=level, module=module, kind=kind, branch="photo", **fields
    )


def photo_cards(
    branch: PhotoBranch, catalog: Catalog, edition: Edition, painting_levels: list[Level]
) -> list[Card]:
    """The cards of the branch, module by module; a card and its reverse are never neighbours."""
    w = Writer(catalog, edition, painting_levels)
    w.names = {**w.names, **branch.creator_names}
    w.people = {**w.people, **branch.photographers}
    return [
        *photos_cards(branch, w),
        *photographers_cards(branch, w),
        *movements_cards(branch, w, painting_levels),
        *chronology_cards(branch, w),
    ]


def photographer_of(photo: Photo, w: Writer) -> str:
    if photo.photographer_name:
        return photo.photographer_name[w.lang]
    return w.text["and"].join(w.name(p) for p in w.catalog.works[photo.id].painters)


def photos_cards(branch: PhotoBranch, w: Writer) -> list[Card]:
    """Photographer, title, date, then (last) the photo recalled from its title."""
    lang = w.lang
    rank = {m.id: i for i, m in enumerate(branch.movements)}
    movements = {m.id: m for m in branch.movements}
    photos = sorted(branch.photos, key=lambda p: (rank[p.movement], p.start))
    groups: dict[str, list[Card]] = {
        k: [] for k in ("photo-photographer", "photo-title", "photo-date", "photo-recall")
    }
    for photo in photos:
        title = w.quoted(photo.title[lang])
        who = photographer_of(photo, w)
        movement = w.text["movement"].format(value=movements[photo.movement].name[lang])
        image, sources = image_of(w, photo)
        tags = (f"photo-kind::{photo.kind}", f"movement::{photo.movement}")
        common = dict(module="photos", key=photo.id, sources=sources, tags=tags)
        groups["photo-photographer"].append(
            photo_card(
                level=branch.level,
                kind="photo-photographer",
                question=w.text["who_photographed"],
                answer=who,
                details=[title, w.date(photo), movement],
                image=image,
                **common,
            )
        )
        groups["photo-title"].append(
            photo_card(
                level=branch.level,
                kind="photo-title",
                question=w.text["what_photo"],
                answer=title,
                details=[
                    who,
                    w.text["context"].format(value=photo.context[lang]),
                    photo.note[lang],
                ],
                image=image,
                **common,
            )
        )
        groups["photo-date"].append(
            photo_card(
                level=branch.level,
                kind="photo-date",
                question=w.text["photo_date"],
                answer=w.date(photo),
                details=[title, who],
                image=image,
                **common,
            )
        )
        groups["photo-recall"].append(
            photo_card(
                level=branch.level,
                kind="photo-recall",
                question=w.text["photo_recall"].format(title=title, photographer=who),
                answer="",
                answer_image=image,
                details=[
                    w.date(photo),
                    movement,
                    w.text["context"].format(value=photo.context[lang]),
                ],
                image=None,
                **common,
            )
        )
    return [c for group in groups.values() for c in group]


def photographers_cards(branch: PhotoBranch, w: Writer) -> list[Card]:
    """A photo counts for photographer X when X is among its catalog creators; `photographer_name`
    only changes the name displayed on the photo's own cards."""
    lang = w.lang
    rank = {m.id: i for i, m in enumerate(branch.movements)}
    movements = {m.id: m for m in branch.movements}
    people = sorted(
        branch.photographers.items(),
        key=lambda item: (rank[item[1].movement], w.catalog.painters[item[0]].born or 0),
    )
    photos = sorted(branch.photos, key=lambda p: (rank[p.movement], p.start))
    kinds: dict[str, list[Card]] = {
        k: [] for k in ("photographer-origin", "photographer-works", "photographer-anecdote")
    }
    for key, person in people:
        name = w.name(key)
        life = w.lifespan(key)
        movement = movements[person.movement].name[lang]
        own = [p for p in photos if key in w.catalog.works[p.id].painters]
        common = dict(
            module="photographers",
            key=key,
            image=None,
            sources=[WIKIDATA + key],
            tags=(f"movement::{person.movement}",),
        )
        if person.country:
            kinds["photographer-origin"].append(
                photo_card(
                    level=branch.level,
                    kind="photographer-origin",
                    question=w.text["photographer_origin"].format(name=name),
                    answer=" · ".join(x for x in (person.country[lang], life, movement) if x),
                    details=[],
                    **common,
                )
            )
        if len(own) >= 2:
            shown = [(p, image_of(w, p)) for p in own[:3]]
            sources = list(dict.fromkeys(s for _, (_, ss) in shown for s in ss))
            kinds["photographer-works"].append(
                photo_card(
                    level=branch.level,
                    kind="photographer-works",
                    question=w.text["photographer_works"].format(name=name),
                    answer=" · ".join(w.quoted(p.title[lang]) for p, _ in shown),
                    details=[movement],
                    back_images=tuple(i for _, (i, _) in shown),
                    **{k: v for k, v in common.items() if k != "sources"},
                    sources=sources,
                )
            )
        if person.anecdote:
            kinds["photographer-anecdote"].append(
                photo_card(
                    level=branch.level,
                    kind="photographer-anecdote",
                    question=w.text["photographer_anecdote"].format(text=person.anecdote[lang]),
                    answer=name,
                    details=[movement],
                    **common,
                )
            )
    return [c for group in kinds.values() for c in group] + style_photo_cards(branch, w)


def style_photo_cards(branch: PhotoBranch, w: Writer) -> list[Card]:
    """Training photos in rounds (one per photographer), then the confusable pairs."""
    lang = w.lang
    movements = {m.id: m for m in branch.movements}
    by_person: dict[str, list[TrainingWork]] = {}
    for t in branch.training:
        by_person.setdefault(t.painter, []).append(t)
    rounds = max((len(v) for v in by_person.values()), default=0)
    ordered = [v[i] for i in range(rounds) for v in by_person.values() if i < len(v)]
    cards = []
    for t in ordered:
        image, sources = image_of(w, t)
        cards.append(
            photo_card(
                level=branch.level,
                module="photographers",
                kind="photo-style",
                key=t.id,
                question=w.text["photo_style"],
                answer=w.name(t.painter),
                details=[
                    w.quoted(t.title[lang]),
                    w.text["movement"].format(value=movements[t.movement].name[lang]),
                    branch.styles[t.painter][lang],
                ],
                image=image,
                sources=sources,
                tags=(f"movement::{t.movement}",),
            )
        )
    training = {t.id: t for t in branch.training}
    for pair in branch.pairs:
        left, right = (training[i] for i in pair.works)
        names = sorted([w.name(left.painter), w.name(right.painter)])
        left_image, left_sources = image_of(w, left)
        right_image, right_sources = image_of(w, right)
        cards.append(
            photo_card(
                level=branch.level,
                module="photographers",
                kind="photo-pair",
                key=pair.id,
                question=w.text["photo_pair"].format(a=names[0], b=names[1]),
                answer=w.text["left_right"].format(
                    left=w.name(left.painter), right=w.name(right.painter)
                ),
                details=[
                    w.quoted(left.title[lang]) + " · " + w.quoted(right.title[lang]),
                    pair.clue[lang],
                ],
                image=left_image,
                second_image=right_image,
                sources=left_sources + right_sources,
            )
        )
    return cards


def movements_cards(branch: PhotoBranch, w: Writer, painting_levels: list[Level]) -> list[Card]:
    """Period, traits, figures, then the emblem photo; a kind only when its field is filled."""
    lang = w.lang
    painting = {m.id: m for level in painting_levels for m in level.movements}
    kinds: dict[str, list[Card]] = {
        k: []
        for k in (
            "photo-movement-period",
            "photo-movement-traits",
            "photo-movement-figures",
            "photo-movement-emblem",
        )
    }
    photos = {p.id: p for p in branch.photos}
    for m in branch.movements:
        name = m.name[lang]
        start, end = m.period
        period = w.text["period"].format(start=start, end=end, place=m.place[lang])
        common = dict(
            level=branch.level,
            module="movements",
            key=m.id,
            image=None,
            sources=[],
            tags=(f"movement::{m.id}",),
        )
        link = (
            [w.text["painting_link"].format(value=painting[m.painting].name[lang])]
            if m.painting
            else []
        )
        kinds["photo-movement-period"].append(
            photo_card(
                kind="photo-movement-period",
                question=w.text["movement_period"].format(name=name),
                answer=period,
                details=link,
                **common,
            )
        )
        if m.traits:
            kinds["photo-movement-traits"].append(
                photo_card(
                    kind="photo-movement-traits",
                    question=w.text["movement_traits"].format(name=name),
                    answer=" · ".join(m.traits[lang]),
                    details=[period],
                    **common,
                )
            )
        if m.figures:
            kinds["photo-movement-figures"].append(
                photo_card(
                    kind="photo-movement-figures",
                    question=w.text["photo_movement_figures"].format(name=name),
                    answer=", ".join(f[lang] for f in m.figures),
                    details=[period],
                    **common,
                )
            )
        if m.emblem:
            image, sources = image_of(w, photos[m.emblem])
            kinds["photo-movement-emblem"].append(
                photo_card(
                    kind="photo-movement-emblem",
                    question=w.text["photo_movement_emblem"],
                    answer=name,
                    details=[period],
                    **{**common, "image": image, "sources": sources},
                )
            )
    return [c for group in kinds.values() for c in group]


def chronology_cards(branch: PhotoBranch, w: Writer) -> list[Card]:
    """The event asked for its year, then (last) the year and place asked for the event."""
    lang = w.lang
    cards = []
    for event in branch.events:
        cards.append(
            photo_card(
                level=branch.level,
                module="chronology",
                kind="photo-event-year",
                key=event.id,
                question=w.text["event_year"].format(name=event.name[lang]),
                answer=str(event.year),
                details=[event.place[lang], event.impact[lang]],
                image=None,
                sources=[],
            )
        )
    for event in branch.events:
        cards.append(
            photo_card(
                level=branch.level,
                module="chronology",
                kind="photo-year-event",
                key=event.id,
                question=w.text["photo_year_event"].format(
                    place=event.place[lang], year=event.year
                ),
                answer=event.name[lang],
                details=[event.impact[lang]],
                image=None,
                sources=[],
            )
        )
    return cards
