"""The editorial selection of the sculpture branch (`data/sculpture-1.yml`), written by hand.

It mirrors a painting level: movements (or civilisations, for anonymous works), sculptors,
sculptures and training sculptures.
"""

from __future__ import annotations

from collections.abc import Collection
from pathlib import Path
from typing import TYPE_CHECKING, Literal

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

if TYPE_CHECKING:
    from art_history.photo import PhotoBranch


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
    date_on_image: bool = False  # The date is in the image (« R. MUTT 1917 »): no date card.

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
        context = (info.context or {}) if info else {}
        others = context.get("other_movements", set())
        painting_ids = context.get("painting_movements", others)
        painting_events = context.get("painting_events", set())
        ids = [m.id for m in self.movements]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate movement ids")
        own = set(ids)
        kinds = {m.id: m.kind for m in self.movements}
        if clash := own & others:
            raise ValueError(f"movements reuse other branches' movement ids: {sorted(clash)}")
        for m in self.movements:
            if m.painting is not None and m.painting not in painting_ids:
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
                if emblem.anonymous and emblem.origin is not None:
                    # Its « D'où et de quand ? » card shows the same image and answers with the
                    # origin: the emblem card would repeat it if the answers overlap.
                    for lang in ("fr", "en"):
                        name, origin = m.name[lang].lower(), emblem.origin[lang].lower()
                        if name in origin or origin in name:
                            raise ValueError(
                                f"{m.id}: emblem {m.emblem} repeats its origin card "
                                f"({lang}): choose another emblem"
                            )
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
        for e in self.events:
            if (e.year, e.place["fr"]) in painting_events:
                raise ValueError(f"{e.id}: a painting event has the same year and place")
        return self

    @property
    def all_works(self) -> list:
        """Every sculpture whose facts and image come from Wikidata."""
        return [*self.sculptures, *self.training]

    @property
    def key_painters(self) -> dict[str, Sculptor]:
        return self.sculptors


def load_sculpture(
    root: Path,
    other_movements: set[str],
    painting_events: Collection[tuple[int, str]] = frozenset(),
    painting_movements: Collection[str] | None = None,
) -> SculptureBranch | None:
    """`other_movements`: every painting and photo id (never reused); `painting_movements`: the
    ids a `painting:` link may name (by default, all of them)."""
    path = root / "data" / "sculpture-1.yml"
    if not path.exists():
        return None
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    context = {
        "other_movements": set(other_movements),
        "painting_events": set(painting_events),
        "painting_movements": set(
            other_movements if painting_movements is None else painting_movements
        ),
    }
    return SculptureBranch.model_validate(data, context=context)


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


def painting_event_keys(levels: list[Level]) -> set[tuple[int, str]]:
    """(year, French place) of every painting event: a sculpture event may not repeat one."""
    return {(event.year, event.place["fr"]) for level in levels for event in level.events}


def check_distinct_works_across(branches: list) -> None:
    """No work (QID) may appear in two branches among painting levels, photography, sculpture.
    Each item is a Level or a branch; every one exposes `all_works`."""
    seen: dict[str, int] = {}
    for index, branch in enumerate(branches):
        for work in branch.all_works:
            if seen.setdefault(work.id, index) != index:
                raise ValueError(f"a work appears in two branches: {work.id}")


def check_sculpture_creators(
    levels: list[Level],
    photo: PhotoBranch | None,
    branch: SculptureBranch,
    catalog: Catalog,
) -> None:
    """The sculpture branch must not rename a creator the painting or photography branch shows;
    a named work needs a known author (Wikidata or `sculptor_name`); an anonymous work gets none
    from Wikidata, other than a people or a place; a training work is by the announced sculptor."""
    creators = painting_creators(levels, catalog)
    if photo:
        creators |= set(photo.key_painters)
        creators |= {
            c for p in photo.photos if p.id in catalog.works for c in catalog.works[p.id].painters
        }
    if clash := sorted(creators & branch.creator_names.keys()):
        raise ValueError(f"sculpture creator_names rename other creators: {clash}")
    for s in branch.sculptures:
        entry = catalog.works.get(s.id)
        if entry is None:
            continue
        people = [p for p in entry.painters if not catalog.painters[p].group]
        if s.anonymous and people:
            # A people or a place given as creator (the Mexica) does not make a work authored.
            raise ValueError(f"{s.id}: anonymous work has a creator in the catalog")
        if not s.anonymous and not entry.painters and s.sculptor_name is None:
            raise ValueError(f"{s.id}: sculpture without a known sculptor")
    works = {s.id: s for s in branch.sculptures}
    for m in branch.movements:
        emblem = works.get(m.emblem) if m.emblem else None
        if emblem is None or emblem.anonymous or emblem.id not in catalog.works:
            continue
        # The emblem card shows the image of the work's « Qui ? » card: its answer must not name
        # the same sculptor (« Rodin et le tournant moderne » for a Rodin).
        for key in catalog.works[emblem.id].painters:
            surnames = {
                w for lang in ("fr", "en") for w in catalog.painters[key].name[lang].split()
            }
            if any(
                len(w) > 3 and w.lower() in m.name[lang].lower()
                for w in surnames
                for lang in ("fr", "en")
            ):
                raise ValueError(
                    f"{m.id}: emblem {m.emblem} is by the sculptor the movement is named after"
                )
    for t in branch.training:
        entry = catalog.works.get(t.id)
        if entry and t.painter not in entry.painters:
            raise ValueError(f"{t.id}: training sculpture not by {t.painter} in the catalog")


def sculpture_card(kind: str, key: str, **fields) -> Card:
    return Card(id=f"{kind}::{key}", level=1, kind=kind, branch="sculpture", **fields)


def painting_creators(levels: list[Level], catalog: Catalog) -> set[str]:
    """The key painters of every painting level and the creators of every painting work: their
    country, dates and anecdote are already learnt in the painting branch."""
    creators = {key for level in levels for key in level.key_painters}
    for level in levels:
        for work in level.all_works:
            if work.id in catalog.works:
                creators |= set(catalog.works[work.id].painters)
    return creators


def sculpture_cards(
    branch: SculptureBranch,
    catalog: Catalog,
    edition: Edition,
    painting_levels: list[Level],
    photo: PhotoBranch | None,
) -> list[Card]:
    """The cards of the branch, module by module; a card and its reverse are never neighbours."""
    w = Writer(catalog, edition, painting_levels)
    w.names = {**w.names, **branch.creator_names}
    w.people = {**w.people, **branch.sculptors}
    return [
        *sculptures_cards(branch, w),
        *sculptors_cards(branch, w, painting_creators(painting_levels, catalog)),
        *movements_cards(branch, w, painting_levels),
        *chronology_cards(branch, w),
    ]


def sculptor_of(s: Sculpture, w: Writer) -> str:
    if s.sculptor_name:
        name = s.sculptor_name[w.lang]
    else:
        name = w.text["and"].join(w.name(p) for p in w.catalog.works[s.id].painters)
    return w.text["attributed"].format(name=name) if s.attributed else name


def sculpture_date(s: Sculpture, lang: str, text: dict[str, str]) -> str:
    """« v. 190 av. J.-C. »; a copy reads « original v. 450 av. J.-C., copie romaine »."""
    date = format_date(s.year, s.year_end, s.circa, s.century, lang)
    if s.copy_of:
        return text["copy_date"].format(date=date, copy=s.copy_of[lang])
    return date


def lifespan(w: Writer, key: str) -> str:
    """`Writer.lifespan`, with years before the Common Era: « 480–430 av. J.-C. », and « v. »
    on the uncertain bound only: « v. 480–430 av. J.-C. », « 480–v. 430 av. J.-C. »."""
    facts = w.catalog.painters[key]
    person = w.people.get(key)
    born, died = facts.born, facts.died
    circa_born = circa_died = feminine = False
    if person is not None:
        born = facts.born if person.born is None else person.born
        died = None if person.living else (facts.died if person.died is None else person.died)
        circa_born, circa_died, feminine = person.circa_born, person.circa_died, person.feminine
    if not any(year is not None and year < 0 for year in (born, died)):
        return w.lifespan(key)
    bc, ad = ("av. J.-C.", "apr. J.-C.") if w.lang == "fr" else ("BC", "AD")

    def shown(year: int, circa: bool) -> str:
        return w.text["circa"].format(date=abs(year)) if circa else str(abs(year))

    suffix = "_f" if feminine else ""
    if born is not None and died is not None:
        if died < 0:
            return f"{shown(born, circa_born)}–{shown(died, circa_died)} {bc}"
        return f"{shown(born, circa_born)} {bc}–{shown(died, circa_died)} {ad}"
    if born is not None:
        return w.text["born" + suffix].format(year=f"{shown(born, circa_born)} {bc}")
    return w.text["died" + suffix].format(year=f"{shown(died, circa_died)} {bc}")


def _ordered(branch: SculptureBranch) -> list[Sculpture]:
    rank = {m.id: i for i, m in enumerate(branch.movements)}
    return sorted(branch.sculptures, key=lambda s: (rank[s.movement], s.year))


def sculptures_cards(branch: SculptureBranch, w: Writer) -> list[Card]:
    """Author (or origin), title, date, then (last) the work recalled from its title.

    An anonymous work has no date card: its origin card already asks « de quand », and the same
    image would come back with nearly the same answer."""
    lang = w.lang
    movements = {m.id: m for m in branch.movements}
    groups: dict[str, list[Card]] = {
        k: []
        for k in (
            "sculpture-sculptor",
            "sculpture-origin",
            "sculpture-title",
            "sculpture-date",
            "sculpture-recall",
        )
    }
    for s in _ordered(branch):
        title = w.quoted(s.title[lang])
        date = sculpture_date(s, lang, w.text)
        place = w.text["sculpture_place"].format(value=s.place[lang])
        group = movements[s.movement]
        # A named work of a civilisation (Myron, the Naumburg Master) gives its period.
        label = "sculpture_era" if group.kind == "civilisation" and not s.anonymous else group.kind
        movement = w.text[label].format(value=group.name[lang])
        who = s.origin[lang] if s.anonymous else sculptor_of(s, w)
        image, sources = image_of(w, s)
        tags = (f"sculpture-region::{s.region}", f"movement::{s.movement}")
        common = dict(module="sculptures", key=s.id, sources=sources, tags=tags)
        if s.anonymous:
            groups["sculpture-origin"].append(
                sculpture_card(
                    kind="sculpture-origin",
                    question=w.text["sculpture_origin"],
                    answer=f"{who} · {date}",
                    details=[title, place],
                    image=image,
                    **common,
                )
            )
        else:
            groups["sculpture-sculptor"].append(
                sculpture_card(
                    kind="sculpture-sculptor",
                    question=w.text["who_sculpted"],
                    answer=who,
                    details=[title, date, place],
                    image=image,
                    **common,
                )
            )
        if not s.title_on_image:
            groups["sculpture-title"].append(
                sculpture_card(
                    kind="sculpture-title",
                    question=w.text["what_sculpture"],
                    answer=title,
                    details=[s.note[lang]],
                    image=image,
                    **common,
                )
            )
        if not (s.anonymous or s.date_on_image):
            groups["sculpture-date"].append(
                sculpture_card(
                    kind="sculpture-date",
                    question=w.text["sculpture_date"],
                    answer=date,
                    details=[title, who],
                    image=image,
                    **common,
                )
            )
        groups["sculpture-recall"].append(
            sculpture_card(
                kind="sculpture-recall",
                question=w.text["sculpture_recall"].format(title=title, sculptor=who),
                answer="",
                answer_image=image,
                details=[date, movement, place],
                image=None,
                **common,
            )
        )
    return [c for group in groups.values() for c in group]


def sculptors_cards(branch: SculptureBranch, w: Writer, painters: set[str]) -> list[Card]:
    """Country and dates, major works, anecdote; a painter of the painting branch keeps only his
    major sculptures. A work counts for sculptor X when X is among its catalog creators."""
    lang = w.lang
    rank = {m.id: i for i, m in enumerate(branch.movements)}
    movements = {m.id: m for m in branch.movements}
    people = sorted(
        branch.sculptors.items(),
        key=lambda item: (rank[item[1].movement], w.catalog.painters[item[0]].born or 0),
    )
    works = _ordered(branch)
    by_id = {s.id: s for s in works}
    kinds: dict[str, list[Card]] = {
        k: [] for k in ("sculptor-origin", "sculptor-works", "sculptor-anecdote")
    }
    for key, person in people:
        name = w.name(key)
        movement = movements[person.movement].name[lang]
        own = [s for s in works if key in w.catalog.works[s.id].painters]
        # The highlights first, then the other works in order; two or three in all.
        first = [*person.highlights, *(s.id for s in own)]
        chosen = [by_id[i] for i in dict.fromkeys(first)][:3]
        common = dict(
            module="sculptors",
            key=key,
            image=None,
            sources=[WIKIDATA + key],
            tags=(f"movement::{person.movement}",),
        )
        known = key in painters
        if person.country and not known:
            kinds["sculptor-origin"].append(
                sculpture_card(
                    kind="sculptor-origin",
                    question=w.text["sculptor_origin"].format(name=name),
                    answer=" · ".join(
                        x for x in (person.country[lang], lifespan(w, key), movement) if x
                    ),
                    details=[],
                    **common,
                )
            )
        if len(chosen) >= 2:
            shown = [(s, image_of(w, s)) for s in chosen]
            sources = list(dict.fromkeys(src for _, (_, ss) in shown for src in ss))
            kinds["sculptor-works"].append(
                sculpture_card(
                    kind="sculptor-works",
                    question=w.text["sculptor_works"].format(name=name),
                    answer=" · ".join(w.quoted(s.title[lang]) for s, _ in shown),
                    details=[movement],
                    back_images=tuple(i for _, (i, _) in shown),
                    **{**common, "sources": sources},
                )
            )
        if person.anecdote and not known:
            suffix = "_f" if person.feminine else ""
            kinds["sculptor-anecdote"].append(
                sculpture_card(
                    kind="sculptor-anecdote",
                    question=w.text["sculptor_anecdote" + suffix].format(
                        text=person.anecdote[lang]
                    ),
                    answer=name,
                    details=[movement],
                    **common,
                )
            )
    return [c for group in kinds.values() for c in group] + style_sculpture_cards(branch, w)


def style_sculpture_cards(branch: SculptureBranch, w: Writer) -> list[Card]:
    """Training sculptures in rounds (one per sculptor), then the confusable pairs."""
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
            sculpture_card(
                module="sculptors",
                kind="sculpture-style",
                key=t.id,
                question=w.text["sculpture_style"],
                answer=w.name(t.painter),
                details=[
                    w.quoted(t.title[lang]),
                    w.text[movements[t.movement].kind].format(
                        value=movements[t.movement].name[lang]
                    ),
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
            sculpture_card(
                module="sculptors",
                kind="sculpture-pair",
                key=pair.id,
                question=w.text["sculpture_pair"].format(a=names[0], b=names[1]),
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


def movements_cards(branch: SculptureBranch, w: Writer, painting_levels: list[Level]) -> list[Card]:
    """Period, traits, figures (a movement only), then the emblem; a kind only when filled."""
    lang = w.lang
    painting = {m.id: m for level in painting_levels for m in level.movements}
    works = {s.id: s for s in branch.sculptures}
    kinds: dict[str, list[Card]] = {
        k: []
        for k in (
            "sculpture-movement-period",
            "sculpture-movement-traits",
            "sculpture-movement-figures",
            "sculpture-movement-emblem",
        )
    }
    for m in branch.movements:
        name = m.name[lang]
        period = f"{format_date(*m.period, False, False, lang)} · {m.place[lang]}"
        common = dict(
            module="civilisations",
            key=m.id,
            image=None,
            sources=[],
            tags=(f"movement::{m.id}",),
        )
        link = (
            [w.text["painting_link"].format(value=painting[m.painting].name[lang])]
            if m.painting in painting
            else []
        )
        kinds["sculpture-movement-period"].append(
            sculpture_card(
                kind="sculpture-movement-period",
                question=w.text["movement_period"].format(name=name),
                answer=period,
                details=link,
                **common,
            )
        )
        if m.traits:
            kinds["sculpture-movement-traits"].append(
                sculpture_card(
                    kind="sculpture-movement-traits",
                    question=w.text["movement_traits"].format(name=name),
                    answer=" · ".join(m.traits[lang]),
                    details=[period],
                    **common,
                )
            )
        if m.figures:
            kinds["sculpture-movement-figures"].append(
                sculpture_card(
                    kind="sculpture-movement-figures",
                    question=w.text["sculpture_movement_figures"].format(name=name),
                    answer=", ".join(f[lang] for f in m.figures),
                    details=[period],
                    **common,
                )
            )
        if m.emblem:
            image, sources = image_of(w, works[m.emblem])
            kinds["sculpture-movement-emblem"].append(
                sculpture_card(
                    kind="sculpture-movement-emblem",
                    question=w.text["sculpture_movement_emblem"],
                    answer=name,
                    details=[period],
                    **{**common, "image": image, "sources": sources},
                )
            )
    return [c for group in kinds.values() for c in group]


def chronology_cards(branch: SculptureBranch, w: Writer) -> list[Card]:
    """The events by year (BC first), asked for their year, then (last) for the event."""
    lang = w.lang
    events = sorted(branch.events, key=lambda e: e.year)
    cards = []
    for event in events:
        cards.append(
            sculpture_card(
                module="chronology",
                kind="sculpture-event-year",
                key=event.id,
                question=w.text["event_year"].format(name=event.name[lang]),
                answer=format_date(event.year, None, False, False, lang),
                details=[event.place[lang], event.impact[lang]],
                image=None,
                sources=[],
            )
        )
    for event in events:
        cards.append(
            sculpture_card(
                module="chronology",
                kind="sculpture-year-event",
                key=event.id,
                question=w.text["sculpture_year_event"].format(
                    place=event.place[lang], year=format_date(event.year, None, False, False, lang)
                ),
                answer=event.name[lang],
                details=[event.impact[lang]],
                image=None,
                sources=[],
            )
        )
    return cards
