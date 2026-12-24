"""Facts from Wikidata about the works the selection lists, frozen in `data/catalog.yml`.

`make fetch` rewrites this file; builds only read it. For each work: its English and French
title, its painter(s), the source of its image and the name of the reduced copy hosted on our
GitHub Pages site (see media.py); for each painter: name and dates.
"""

from __future__ import annotations

import datetime
import re
import urllib.error
import urllib.parse
from pathlib import Path

import yaml
from pydantic import model_validator

from art_history import media, wikidata
from art_history.selection import QID, Label, Level, Strict

COMMONS_FILE = "http://commons.wikimedia.org/wiki/Special:FilePath/"
WIKIPEDIAS = ("en.wikipedia.org", "fr.wikipedia.org")  # English first: it keeps non-free images.


class WorkFacts(Strict):
    title: Label
    painters: list[QID] = []
    source: str | None = None  # Where the image comes from: "<wiki host>/<file name>".
    file: str | None = None  # The reduced copy on our image site: "art-<sha256>.jpg".


class Painter(Strict):
    name: Label
    born: int | None = None
    died: int | None = None
    group: bool = False  # Not a person: a people, a culture or a place given as creator.


class Catalog(Strict):
    works: dict[QID, WorkFacts]
    painters: dict[QID, Painter]

    @model_validator(mode="after")
    def painters_resolve(self):
        for key, work in self.works.items():
            missing = set(work.painters) - self.painters.keys()
            if missing:
                raise ValueError(f"{key}: unknown painters {sorted(missing)}")
        return self


def year(value: str) -> int | None:
    """Year of a Wikidata date (`1503-01-01T00:00:00Z`, `-0450-…`); None if unreadable."""
    try:
        return int(value[:5] if value.startswith("-") else value[:4])
    except ValueError:
        return None


def first_year(values: list[str]) -> int | None:
    years = [y for y in map(year, values) if y is not None]
    return min(years) if years else None


def batches(items: list[str], size: int = 200):
    for i in range(0, len(items), size):
        yield items[i : i + size]


def articles(qids: list[str]) -> dict[str, dict[str, str]]:
    """`{qid: {wiki host: article title}}` for the English and French Wikipedias."""
    found: dict[str, dict[str, str]] = {}
    for chunk in batches(qids):
        rows = wikidata.query(
            f"""PREFIX schema: <http://schema.org/>
SELECT ?item ?site ?title WHERE {{
  VALUES ?item {{ {wikidata.values(chunk)} }}
  ?article schema:about ?item ; schema:isPartOf ?site ; schema:name ?title .
  FILTER(?site IN (<https://en.wikipedia.org/>, <https://fr.wikipedia.org/>))
}}"""
        )
        for row in rows:
            host = row["site"].removeprefix("https://").rstrip("/")
            found.setdefault(wikidata.qid(row["item"]), {})[host] = row["title"]
    return {
        key: {host: by_host[host] for host in WIKIPEDIAS if host in by_host}
        for key, by_host in found.items()
    }


def fetch(
    levels: list[Level], cache: Path, target: Path, previous: Catalog | None = None, report=print
) -> Catalog:
    """Facts for every work of the levels; new reduced images are written into `target`.

    Works and painters already in `previous` are kept as they are: published cards must not
    change because Wikidata did (an image replaced, a label vandalised). Only new ones are fetched.
    A work whose editorial `image` changed is fetched again."""
    old_works = previous.works if previous else {}
    old_painters = previous.painters if previous else {}
    every = [w for level in levels for w in level.all_works]
    works = [
        w for w in every if w.id not in old_works or (w.image and old_works[w.id].source != w.image)
    ]
    ids = [w.id for w in works]
    claims: dict[str, dict[str, list[str]]] = {}
    for chunk in batches(ids):
        # A photograph names its author with P14574 (photographer), a painting with P170.
        claims |= wikidata.claims(chunk, {"P170": "creator", "P14574": "creator", "P18": "image"})
    creators = {
        c for key in ids for c in claims.get(key, {}).get("creator", []) if re.fullmatch(r"Q\d+", c)
    }
    painter_ids = sorted(
        (creators | {key for level in levels for key in level.key_painters}) - old_painters.keys()
    )
    painter_claims: dict[str, dict[str, list[str]]] = {}
    for chunk in batches(painter_ids):
        # Several dates: the preferred-rank one (a painter's dates can be disputed).
        painter_claims |= wikidata.best_claims(chunk, {"P569": "birth", "P570": "death"})
    kinds: dict[str, dict[str, list[str]]] = {}
    for chunk in batches(painter_ids):
        # What each creator is: a person (Q5), or a people or place (the Mexica, Chalco…).
        kinds |= wikidata.claims(chunk, {"P31": "kind"})
    names: dict[str, dict[str, str]] = {}
    for chunk in batches(ids + painter_ids):
        names |= wikidata.labels(chunk)
    links = articles(ids) if ids else {}

    facts = {}
    postponed = []
    for work in works:
        if postponed:
            # The wikis are refusing us: keep the rest for the next `make fetch`.
            postponed.append(work.id)
            continue
        props = claims.get(work.id, {})
        commons = props.get("image", [None])[0]
        if commons:
            commons = urllib.parse.unquote(commons.removeprefix(COMMONS_FILE))
        try:
            if work.image:
                media.download(work.image, cache)
                image = work.image
            else:
                image = media.usable_image(commons, links.get(work.id, {}), cache)
            file = media.host_file(image, cache, target) if image else None
        except (media.UnusableImage, urllib.error.URLError, TimeoutError) as error:
            # Rate limit or network failure (an editorial image is known to exist): the work
            # stays out of the catalog, and the next `make fetch` tries it again.
            report(f"postponed: {work.id} {work.title['fr']} ({error})")
            postponed.append(work.id)
            continue
        if not image:
            report(f"no image: {work.id} {work.title['fr']}")
        elif not image.startswith(media.COMMONS):
            report(f"image from Wikipedia: {work.id} {work.title['fr']} → {image}")
        facts[work.id] = WorkFacts(
            title=names[work.id],
            painters=[c for c in props.get("creator", []) if re.fullmatch(r"Q\d+", c)],
            source=image,
            file=file,
        )
    if postponed:
        report(f"{len(postponed)} works postponed: run make fetch again later")
    listed = {w.id for w in every}
    kept = {k: v for k, v in old_works.items() if k in listed and k not in facts}
    new_painters = {
        key: Painter(
            name=names[key],
            born=first_year(painter_claims.get(key, {}).get("birth", [])),
            died=first_year(painter_claims.get(key, {}).get("death", [])),
            group=bool(kind := kinds.get(key, {}).get("kind")) and "Q5" not in kind,
        )
        for key in painter_ids
    }
    all_works = {**kept, **facts}
    needed = {p for w in all_works.values() for p in w.painters} | {
        key for level in levels for key in level.key_painters
    }
    painters = {k: v for k, v in {**old_painters, **new_painters}.items() if k in needed}
    return Catalog(works=all_works, painters=painters)


def save(catalog: Catalog, path: Path) -> None:
    header = (
        f"# Généré par `make fetch` depuis Wikidata le {datetime.date.today().isoformat()}.\n"
        "# Ne pas corriger à la main : le fichier est réécrit à chaque import.\n"
        "# Les choix éditoriaux (titres français, dates, mouvements…) sont dans data/level-*.yml.\n"
    )
    body = yaml.safe_dump(
        catalog.model_dump(exclude_defaults=True), allow_unicode=True, sort_keys=False, width=100
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(header + body, encoding="utf-8")


def load(path: Path) -> Catalog:
    return Catalog.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
