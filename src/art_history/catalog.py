"""Facts from Wikidata about the works the selection lists, frozen in `data/catalog.yml`.

`make fetch` rewrites this file; builds only read it. For each work: its English and French
title, its painter(s), the source of its image and the name of the reduced copy hosted on our
GitHub Pages site (see media.py); for each painter: name and dates.
"""

from __future__ import annotations

import datetime
import re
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


def fetch(levels: list[Level], cache: Path, target: Path, report=print) -> Catalog:
    """Facts for every work of the levels; new reduced images are written into `target`."""
    works = [w for level in levels for w in [*level.works, *level.training]]
    ids = [w.id for w in works]
    claims: dict[str, dict[str, list[str]]] = {}
    for chunk in batches(ids):
        claims |= wikidata.claims(chunk, {"P170": "creator", "P18": "image"})
    creators = {
        c for key in ids for c in claims.get(key, {}).get("creator", []) if re.fullmatch(r"Q\d+", c)
    }
    painter_ids = sorted(creators | {key for level in levels for key in level.key_painters})
    painter_claims: dict[str, dict[str, list[str]]] = {}
    for chunk in batches(painter_ids):
        painter_claims |= wikidata.claims(chunk, {"P569": "birth", "P570": "death"})
    names: dict[str, dict[str, str]] = {}
    for chunk in batches(ids + painter_ids):
        names |= wikidata.labels(chunk)
    links = articles(ids)

    facts = {}
    for work in works:
        props = claims.get(work.id, {})
        commons = props.get("image", [None])[0]
        if commons:
            commons = urllib.parse.unquote(commons.removeprefix(COMMONS_FILE))
        if work.image:
            media.download(work.image, cache)
            image = work.image
        else:
            image = media.usable_image(commons, links.get(work.id, {}), cache)
        if not image:
            report(f"no image: {work.id} {work.title['fr']}")
        elif not image.startswith(media.COMMONS):
            report(f"image from Wikipedia: {work.id} {work.title['fr']} → {image}")
        facts[work.id] = WorkFacts(
            title=names[work.id],
            painters=[c for c in props.get("creator", []) if re.fullmatch(r"Q\d+", c)],
            source=image,
            file=media.host_file(image, cache, target) if image else None,
        )
    return Catalog(
        works=facts,
        painters={
            key: Painter(
                name=names[key],
                born=first_year(painter_claims.get(key, {}).get("birth", [])),
                died=first_year(painter_claims.get(key, {}).get("death", [])),
            )
            for key in painter_ids
        },
    )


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
