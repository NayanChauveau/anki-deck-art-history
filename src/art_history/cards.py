"""Cards are generated from the selection and the catalog, never written by hand.

Level 1 (see docs/ROADMAP.md). Step 1.1:
- `painting-painter`: the work is shown; give its painter. Back: title, date, movement.
- `painting-title`: the work is shown; give its title. Back: painter, place, « à retenir ».
- `painter-movement`: a key painter is named; give their main movement.
- `movement-period`: a movement is named; give its period and place.
Step 1.2:
- `movement-traits`, `trait-movement`: a movement's three visual hallmarks, both ways.
- `movement-reaction`: what the movement reacts against.
- `movement-leaders`: its leading figures.
- `movement-emblem`: one of its emblematic works is shown; name the movement.
- `timeline-gap`: the main timeline with one movement missing.
- `work-date`: the work is shown; give its date.
- `event-year`, `year-event`: the key events that changed painting, both ways.
Step 1.4:
- `painter-origin`: a key painter's country and dates.
- `painter-anecdote`: a memorable fact; name the painter.
- `painter-relation`: masters, pupils and rivals.
- `painter-works`: name a key painter's major works (shown on the back).
- `painter-self-portrait`: a self-portrait is shown; name the painter.
Step 1.5:
- `scene-image`, `scene-clues`: a biblical or mythological scene, shown by a work, and its clues.
- `saint-attribute`, `attribute-saint`: saints and their attributes, both ways.
- `genre-image`, `genre-definition`, `genre-hierarchy`: the genres and their academic ranking.
- `symbol-meaning`: what a symbol means in a painting.
Step 1.6:
- `term-definition`, `definition-term`: the painter's vocabulary, both ways, with an example work
  shown on the back.
Step 1.7:
- `museum-city`: a major museum's city.
- `museum-works`: three works to see in a museum (shown on the back).
- `work-museum`: a work held in a major museum is shown; where can you see it?
Every card about a work held in a major museum carries the tag `museum::<id>`.
Step 1.3:
- `style-painter`: a less famous work is shown; name its painter. Back: style hints.
- `style-pair`: two works by painters one confuses; say who painted each.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from art_history import media
from art_history.catalog import Catalog
from art_history.locales import Edition
from art_history.selection import Level, SceneWork, TrainingWork, Work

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
    second_image: str | None = None  # Shown to the right of `image` (confusable pairs).
    back_images: tuple[str, ...] = ()  # Shown on the back only (a painter's major works).
    branch: str = "painting"  # "painting", "photo" or "sculpture".
    answer_image: str | None = None  # The answer is this image (a photo recalled from its title).
    answer_list: tuple[tuple[str, str], ...] = ()  # Shown in place of `answer`: (title, author).


def roman(n: int) -> str:
    numerals = [(10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    out = ""
    for value, letters in numerals:
        while n >= value:
            out += letters
            n -= value
    return out


class Writer:
    """Texts in one edition's language."""

    def __init__(self, catalog: Catalog, edition: Edition, levels: list[Level] = ()):
        self.catalog = catalog
        self.lang = edition.language
        self.text = edition.text
        self.names = {key: name for level in levels for key, name in level.painter_names.items()}
        self.people = {key: p for level in levels for key, p in level.key_painters.items()}

    def title(self, work: Work) -> str:
        return work.title[self.lang]

    def name(self, painter: str) -> str:
        """The painter's name: the selection's correction, else Wikidata's."""
        return (self.names.get(painter) or self.catalog.painters[painter].name)[self.lang]

    def painter(self, work: Work | TrainingWork | SceneWork) -> str:
        if isinstance(work, TrainingWork):
            return self.name(work.painter)
        if work.painter_name:
            return work.painter_name[self.lang]
        painters = self.catalog.works[work.id].painters
        return self.text["and"].join(self.name(p) for p in painters)

    def line(self, key: str, values: list[str]) -> list[str]:
        """`[« Œuvres : a, b »]`, or nothing when there are no values."""
        return [self.text[key].format(value=" · ".join(values))] if values else []

    def quoted(self, title: str) -> str:
        return self.text["title"].format(title=title)

    def date(self, work: Work) -> str:
        """« 1503–1519 », « v. 1500 »; a circa decade (1530-1539) reads « années 1530 »."""
        decade = re.fullmatch(r"(\d*)0-(\d*)9", work.date)
        if work.circa and decade and decade.group(1) == decade.group(2):
            return self.text["decade"].format(decade=decade.group(1) + "0")
        date = work.date.replace("-", "–")
        return self.text["circa"].format(date=date) if work.circa else date

    def century(self, year: int) -> str:
        n = (year - 1) // 100 + 1
        if self.lang == "fr":
            label = roman(n) + ("er" if n == 1 else "e")
        else:
            suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
            label = f"{n}{suffix}"
        return self.text["century"].format(n=label)

    def work_answer(self, work: Work) -> str:
        return self.text["work_answer"].format(
            title=self.text["title"].format(title=self.title(work)), painter=self.painter(work)
        )

    def lifespan(self, key: str) -> str:
        """« 1452–1519 », « v. 1399–1464 », « née en 1954 »: the selection corrects Wikidata."""
        facts = self.catalog.painters[key]
        person = self.people.get(key)
        born, died = facts.born, facts.died
        circa_born = circa_died = feminine = False
        if person is not None:
            born = facts.born if person.born is None else person.born
            died = None if person.living else (facts.died if person.died is None else person.died)
            circa_born, circa_died, feminine = person.circa_born, person.circa_died, person.feminine

        def shown(year: int, circa: bool) -> str:
            return self.text["circa"].format(date=year) if circa else str(year)

        suffix = "_f" if feminine else ""
        if born is not None and died is not None:
            return f"{shown(born, circa_born)}–{shown(died, circa_died)}"
        if born is not None:
            return self.text["born" + suffix].format(year=shown(born, circa_born))
        if died is not None:
            return self.text["died" + suffix].format(year=shown(died, circa_died))
        return ""


def generate(levels: list[Level], catalog: Catalog, edition: Edition) -> list[Card]:
    w = Writer(catalog, edition, levels)
    cards: list[Card] = []
    for level in levels:
        # Chronological: by the period of the movement (whatever level defines it), then by date.
        def era(movement: str, level: Level = level) -> int:
            return level.rank(movement)

        works = sorted(level.works, key=lambda x: (era(x.movement), x.start))
        painters = sorted(
            level.key_painters.items(),
            key=lambda item: (era(item[1].movement), catalog.painters[item[0]].born or 0),
        )
        cards += work_cards(level, works, w)
        cards += painter_cards(level, works, painters, w)
        cards += movement_cards(level, works, painters, w)
        cards += chronology_cards(level, works, w)
        cards += style_cards(level, w)
        cards += reading_cards(level, w)
        cards += vocabulary_cards(level, w)
        cards += museum_cards(level, works, w)
    return cards


def card(level: Level, module: str, kind: str, key: str, **fields) -> Card:
    return Card(id=f"{kind}::{key}", level=level.level, module=module, kind=kind, **fields)


def image_of(w: Writer, work: Work) -> tuple[str | None, list[str]]:
    """The work's image URL, and its sources (Wikidata, then the image's own page)."""
    facts = w.catalog.works[work.id]
    image = media.url(facts.file) if facts.file else None
    if image is None:
        raise ValueError(f"{work.id}: no image, run make fetch or set image: in the selection")
    sources = [WIKIDATA + work.id] + ([media.page_url(facts.source)] if facts.source else [])
    return image, sources


def work_cards(level: Level, works: list[Work], w: Writer) -> list[Card]:
    """Two cards per work, each asking one thing: its painter, then its title.

    All painter cards come before all title cards, so the same image is never shown twice in a row.
    """
    painted_by, titled = [], []
    for work in works:
        ask_painter = not (work.anonymous or work.painter_on_image)
        movement = w.text["movement"].format(value=level.movement(work.movement).name[w.lang])
        title = w.text["title"].format(title=w.title(work))
        image, sources = image_of(w, work)
        tags = (f"movement::{work.movement}", *museum_tags(level, work))
        common = dict(image=image, sources=sources, tags=tags)
        if ask_painter:
            painted_by.append(
                card(
                    level,
                    "works",
                    "painting-painter",
                    work.id,
                    question=w.text["who_painted"],
                    answer=w.painter(work),
                    details=[title, w.date(work), movement],
                    **common,
                )
            )
        if not work.title_on_image:
            titled.append(
                card(
                    level,
                    "works",
                    "painting-title",
                    work.id,
                    question=w.text["what_title"],
                    answer=title,
                    details=[
                        w.painter(work),
                        w.text["place"].format(value=work.place[w.lang]),
                        work.note[w.lang],
                    ],
                    **common,
                )
            )
    return painted_by + titled


def painter_cards(level: Level, works: list[Work], painters, w: Writer) -> list[Card]:
    """Grouped by kind: movement, then origin, anecdote, relations, major works, self-portrait."""
    lang = w.lang
    kinds: dict[str, list[Card]] = {
        k: []
        for k in (
            "painter-movement",
            "painter-origin",
            "painter-anecdote",
            "painter-relation",
            "painter-works",
            "painter-self-portrait",
        )
    }
    portraits = {p.painter: p for p in level.self_portraits}
    for key, painter in painters:
        name = w.name(key)
        own = [x for x in works if key in w.catalog.works[x.id].painters]
        if not own:
            continue  # A painter the level never shows: no card about them.
        titles = [w.title(x) for x in own]
        by_id = {x.id: x for x in own}
        if unknown := [h for h in painter.highlights if h not in by_id]:
            raise ValueError(f"{key}: highlights not painted by them: {unknown}")
        major = [by_id[h] for h in painter.highlights]
        if not painter.highlights_only:
            major += [x for x in own if x not in major]
        life = w.lifespan(key)
        movement = level.movement(painter.movement).name[lang]
        common = dict(
            level=level,
            module="painters",
            key=key,
            image=None,
            sources=[WIKIDATA + key],
            tags=(f"movement::{painter.movement}", f"painter::{key}"),
        )
        kinds["painter-movement"].append(
            card(
                kind="painter-movement",
                question=w.text["painter_movement"].format(name=name),
                answer=movement,
                details=([life] if life else []) + w.line("works_list", titles),
                **common,
            )
        )
        if painter.country:
            kinds["painter-origin"].append(
                card(
                    kind="painter-origin",
                    question=w.text["painter_origin"].format(name=name),
                    answer=" · ".join(x for x in (painter.country[lang], life) if x),
                    details=[movement],
                    **common,
                )
            )
        if painter.anecdote:
            kinds["painter-anecdote"].append(
                card(
                    kind="painter-anecdote",
                    question=w.text["painter_anecdote"].format(text=painter.anecdote[lang]),
                    answer=name,
                    details=[movement],
                    **common,
                )
            )
        if len(own) >= 2:
            first, second = (image_of(w, x) for x in major[:2])
            kinds["painter-works"].append(
                card(
                    kind="painter-works",
                    question=w.text["painter_works"].format(name=name),
                    answer=" · ".join(w.quoted(w.title(x)) for x in major[:3]),
                    details=[movement],
                    back_images=(first[0], second[0]),
                    **{**common, "sources": first[1] + second[1]},
                )
            )
        if key in portraits:
            portrait = portraits[key]
            image, sources = image_of(w, portrait)
            kinds["painter-self-portrait"].append(
                card(
                    kind="painter-self-portrait",
                    question=w.text["self_portrait"],
                    answer=name,
                    details=[w.text["title"].format(title=portrait.title[lang]), movement],
                    **{**common, "image": image, "sources": sources},
                )
            )
    for relation in level.relations:
        kinds["painter-relation"].append(
            card(
                level,
                "painters",
                "painter-relation",
                relation.id,
                question=relation.question[lang],
                answer=relation.answer[lang],
                details=[relation.detail[lang]],
                image=None,
                sources=[],
            )
        )
    return [c for group in kinds.values() for c in group]


def movement_cards(level: Level, works: list[Work], painters, w: Writer) -> list[Card]:
    """Grouped by kind, so that a card and its reverse are never introduced one after the other."""
    lang = w.lang
    movements = [m for m in level.movements if not m.outside]
    by_id = {x.id: x for x in works}
    kinds: dict[str, list[Card]] = {
        k: []
        for k in (
            "movement-period",
            "movement-traits",
            "movement-reaction",
            "movement-leaders",
            "movement-emblem",
            "trait-movement",
        )
    }
    for m in movements:
        name = m.name[lang]
        tags = (f"movement::{m.id}",)
        start, end = m.period
        period = w.text["period"].format(start=start, end=end, place=m.place[lang])
        key_names = [w.name(key) for key, p in painters if p.movement == m.id]
        examples = [f"{w.title(x)} ({w.painter(x)})" for x in examples_of(m, works, w)]
        common = dict(level=level, module="movements", key=m.id, image=None, sources=[], tags=tags)
        kinds["movement-period"].append(
            card(
                kind="movement-period",
                question=w.text["movement_period"].format(name=name),
                answer=period,
                details=w.line("painters_list", key_names) + w.line("works_list", examples),
                **common,
            )
        )
        if m.traits:
            traits = " · ".join(m.traits[lang])
            kinds["movement-traits"].append(
                card(
                    kind="movement-traits",
                    question=w.text["movement_traits"].format(name=name),
                    answer=traits,
                    details=[period],
                    **common,
                )
            )
            kinds["trait-movement"].append(
                card(
                    kind="trait-movement",
                    question=w.text["trait_movement"].format(traits=traits),
                    answer=name,
                    details=[period],
                    **common,
                )
            )
        if m.reaction:
            kinds["movement-reaction"].append(
                card(
                    kind="movement-reaction",
                    question=w.text["movement_reaction"].format(name=name),
                    answer=m.reaction[lang],
                    details=[period],
                    **common,
                )
            )
        if m.leaders:
            kinds["movement-leaders"].append(
                card(
                    kind="movement-leaders",
                    question=w.text["movement_leaders"].format(name=name),
                    answer=", ".join(leader[lang] for leader in m.leaders),
                    details=[period],
                    **common,
                )
            )
        if m.emblem:
            work = by_id[m.emblem]
            image, sources = image_of(w, work)
            kinds["movement-emblem"].append(
                card(
                    kind="movement-emblem",
                    question=w.text["movement_emblem"],
                    answer=name,
                    details=[w.work_answer(work), w.date(work), period],
                    **{**common, "image": image, "sources": sources},
                )
            )
    return [c for group in kinds.values() for c in group]


def examples_of(movement, works: list[Work], w: Writer) -> list[Work]:
    """Three works: the movement's highlights first, then at most one work per painter."""
    by_id = {x.id: x for x in works}
    chosen = [by_id[h] for h in movement.highlights]
    painters = {w.painter(x) for x in chosen}
    for x in works:
        if len(chosen) >= 3:
            break
        if x.movement == movement.id and x not in chosen and w.painter(x) not in painters:
            chosen.append(x)
            painters.add(w.painter(x))
    return chosen[:3]


def chronology_cards(level: Level, works: list[Work], w: Writer) -> list[Card]:
    lang = w.lang
    cards = []
    timeline = [level.movement(key) for key in level.timeline]
    own = {m.id for m in level.movements}
    for before, missing, after in zip(timeline, timeline[1:], timeline[2:], strict=False):
        if missing.id not in own:
            continue  # An earlier level already asks for it, under the same card id.
        start, end = missing.period
        cards.append(
            card(
                level,
                "chronology",
                "timeline-gap",
                missing.id,
                question=w.text["timeline_gap"].format(
                    before=before.name[lang], after=after.name[lang]
                ),
                answer=missing.name[lang],
                details=[w.text["period"].format(start=start, end=end, place=missing.place[lang])],
                image=None,
                sources=[],
                tags=(f"movement::{missing.id}",),
            )
        )
    for event in level.events:
        common = dict(level=level, module="chronology", key=event.id, image=None, sources=[])
        cards.append(
            card(
                kind="event-year",
                question=w.text["event_year"].format(name=event.name[lang]),
                answer=str(event.year),
                details=[event.place[lang], event.impact[lang]],
                **common,
            )
        )
    for work in works:
        image, sources = image_of(w, work)
        cards.append(
            card(
                level,
                "chronology",
                "work-date",
                work.id,
                question=w.text["work_date"],
                answer=w.date(work),
                details=[
                    w.work_answer(work),
                    w.century(work.start),
                    w.text["movement"].format(value=level.movement(work.movement).name[lang]),
                ],
                image=image,
                sources=sources,
                tags=(f"movement::{work.movement}", *museum_tags(level, work)),
            )
        )
    for event in level.events:
        cards.append(
            card(
                level,
                "chronology",
                "year-event",
                event.id,
                question=w.text["year_event"].format(place=event.place[lang], year=event.year),
                answer=event.name[lang],
                details=[event.impact[lang]],
                image=None,
                sources=[],
            )
        )
    return cards


def style_cards(level: Level, w: Writer) -> list[Card]:
    """Training works in rounds (one work per painter, then the next), so the same painter does not
    come twice in a row; then the confusable pairs."""
    lang = w.lang
    by_painter: dict[str, list] = {}
    for t in level.training:
        by_painter.setdefault(t.painter, []).append(t)
    rounds = max((len(v) for v in by_painter.values()), default=0)
    ordered = [v[i] for i in range(rounds) for v in by_painter.values() if i < len(v)]
    cards = []
    for t in ordered:
        image, sources = image_of(w, t)
        cards.append(
            card(
                level,
                "style",
                "style-painter",
                t.id,
                question=w.text["style_painter"],
                answer=w.name(t.painter),
                details=[
                    w.text["title"].format(title=t.title[lang]),
                    w.text["movement"].format(value=level.movement(t.movement).name[lang]),
                    level.style(t.painter)[lang],
                ],
                image=image,
                sources=sources,
                tags=(f"movement::{t.movement}", f"painter::{t.painter}"),
            )
        )
    training = {t.id: t for t in level.training}
    for pair in level.pairs:
        left, right = (training[i] for i in pair.works)
        names = sorted([w.name(left.painter), w.name(right.painter)])
        left_image, left_sources = image_of(w, left)
        right_image, right_sources = image_of(w, right)
        cards.append(
            card(
                level,
                "style",
                "style-pair",
                pair.id,
                question=w.text["style_pair"].format(a=names[0], b=names[1]),
                answer=w.text["left_right"].format(
                    left=w.name(left.painter), right=w.name(right.painter)
                ),
                details=[
                    w.text["title"].format(title=left.title[lang])
                    + " · "
                    + w.text["title"].format(title=right.title[lang]),
                    pair.clue[lang],
                ],
                image=left_image,
                second_image=right_image,
                sources=left_sources + right_sources,
            )
        )
    return cards


def gendered(key: str, feminine: bool) -> str:
    return key + "_f" if feminine else key


def lower_first(text: str) -> str:
    return text[:1].lower() + text[1:]


def reading_cards(level: Level, w: Writer) -> list[Card]:
    """Grouped by kind, reverses last: a card and its reverse are never introduced together."""
    lang = w.lang
    shown = {x.id: x for x in [*level.works, *level.training]}
    own = shown.keys() | {p.id for p in level.self_portraits}
    kinds: dict[str, list[Card]] = {
        k: []
        for k in (
            "scene-image",
            "saint-attribute",
            "genre-image",
            "genre-hierarchy",
            "symbol-meaning",
            "scene-clues",
            "attribute-saint",
            "genre-definition",
        )
    }
    text = dict(level=level, module="reading", image=None, sources=[])
    for scene in level.scenes:
        tags = (f"scene::{scene.kind}",)
        if scene.work not in own:  # Else a card of the level already shows the work.
            work = level.scene_work(scene.work)
            image, sources = image_of(w, work)
            kinds["scene-image"].append(
                card(
                    level,
                    "reading",
                    "scene-image",
                    scene.id,
                    question=w.text["scene_image"],
                    answer=scene.name[lang],
                    details=[scene.clues[lang], w.work_answer(work)],
                    image=image,
                    sources=sources,
                    tags=tags,
                )
            )
        kinds["scene-clues"].append(
            card(
                kind="scene-clues",
                key=scene.id,
                question=w.text["scene_clues"].format(name=scene.name[lang]),
                answer=scene.clues[lang],
                details=[],
                tags=tags,
                **text,
            )
        )
    for saint in level.saints:
        kinds["saint-attribute"].append(
            card(
                kind="saint-attribute",
                key=saint.id,
                question=w.text[gendered("saint_attribute", saint.feminine)].format(
                    name=saint.name[lang]
                ),
                answer=saint.attribute[lang],
                details=[],
                **text,
            )
        )
        kinds["attribute-saint"].append(
            card(
                kind="attribute-saint",
                key=saint.id,
                question=w.text[gendered("attribute_saint", saint.feminine)].format(
                    attribute=saint.attribute[lang]
                ),
                answer=saint.name[lang],
                details=[],
                **text,
            )
        )
    for genre in level.genres:
        work = shown[genre.example]
        image, sources = image_of(w, work)
        kinds["genre-image"].append(
            card(
                level,
                "reading",
                "genre-image",
                genre.id,
                question=w.text["genre_image"],
                answer=genre.name[lang],
                details=[genre.definition[lang], w.work_answer(work)],
                image=image,
                sources=sources,
            )
        )
        kinds["genre-definition"].append(
            card(
                kind="genre-definition",
                key=genre.id,
                question=w.text["genre_definition"].format(definition=genre.definition[lang]),
                answer=genre.name[lang],
                details=[],
                **text,
            )
        )
    if level.genres and level.genre_hierarchy:
        kinds["genre-hierarchy"].append(
            card(
                kind="genre-hierarchy",
                key="academie",
                question=w.text["genre_hierarchy"],
                answer=" › ".join(g.name[lang] for g in level.genres),
                details=[level.genre_hierarchy[lang]],
                **text,
            )
        )
    for symbol in level.symbols:
        kinds["symbol-meaning"].append(
            card(
                kind="symbol-meaning",
                key=symbol.id,
                question=w.text[
                    "symbol_meaning_plural" if symbol.plural else "symbol_meaning"
                ].format(symbol=lower_first(symbol.symbol[lang])),
                answer=symbol.meaning[lang],
                details=[],
                **text,
            )
        )
    return [c for group in kinds.values() for c in group]


def vocabulary_cards(level: Level, w: Writer) -> list[Card]:
    """Every term to its definition, then every definition to its term; the example work shows on
    the back only."""
    lang = w.lang
    shown = {x.id: x for x in [*level.works, *level.training]}
    forward, backward = [], []
    for term in level.terms:
        details, back, sources = [], (), []
        if term.example:
            work = shown[term.example]
            image, sources = image_of(w, work)
            details = [w.text["example"].format(value=w.work_answer(work))]
            back = (image,)
        common = dict(
            level=level,
            module="vocabulary",
            key=term.id,
            image=None,
            back_images=back,
            sources=sources,
        )
        forward.append(
            card(
                kind="term-definition",
                question=w.text["term_definition"].format(term=term.term[lang]),
                answer=term.definition[lang],
                details=details,
                **common,
            )
        )
        backward.append(
            card(
                kind="definition-term",
                question=w.text["definition_term"].format(definition=term.definition[lang]),
                answer=term.term[lang],
                details=details,
                **common,
            )
        )
    return forward + backward


def museum_tags(level: Level, work: Work) -> tuple[str, ...]:
    museum = level.museum_of(work) if isinstance(work, Work) else None
    return (f"museum::{museum.id}",) if museum else ()


def museum_cards(level: Level, works: list[Work], w: Writer) -> list[Card]:
    """Each museum's city and highlights, then where to see each work held in one of them."""
    lang = w.lang
    by_id = {x.id: x for x in works}
    cities, highlights, held = [], [], []
    for museum in level.museums:
        name = museum.name[lang]
        tags = (f"museum::{museum.id}",)
        count = sum(1 for x in works if level.museum_of(x) == museum)
        common = dict(level=level, module="museums", key=museum.id, image=None, tags=tags)
        cities.append(
            card(
                kind="museum-city",
                question=w.text["museum_city"].format(museum=name),
                answer=museum.city[lang],
                details=[w.text["museum_count"].format(count=count)],
                sources=[],
                **common,
            )
        )
        shown = [by_id[i] for i in museum.highlights]
        pictures = [image_of(w, x) for x in shown[:2]]
        listed = tuple((w.quoted(w.title(x)), w.painter(x)) for x in shown)
        highlights.append(
            card(
                kind="museum-works",
                question=w.text["museum_works"].format(museum=name),
                answer=" · ".join(f"{title} — {painter}" for title, painter in listed),
                answer_list=listed,
                details=[museum.city[lang]],
                back_images=tuple(image for image, _ in pictures),
                sources=[source for _, sources in pictures for source in sources],
                **common,
            )
        )
    for work in works:
        museum = level.museum_of(work)
        if museum is None or museum not in level.known_museums():
            continue  # A museum introduced by a later level does not reach back.
        image, sources = image_of(w, work)
        held.append(
            card(
                level,
                "museums",
                "work-museum",
                work.id,
                question=w.text["work_museum"],
                answer=work.place[lang],
                details=[w.work_answer(work)],
                image=image,
                sources=sources,
                tags=(f"museum::{museum.id}",),
            )
        )
    return cities + highlights + held
