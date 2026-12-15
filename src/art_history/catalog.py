"""The art base: paintings, painters, movements and collections, frozen from Wikidata.

`data/catalog.yml` is versioned; builds read it and never query Wikidata. Refresh it with
`make fetch` (the file is rewritten, so lasting corrections must go in Wikidata itself or,
later, in a separate overrides file).
"""

from __future__ import annotations

import datetime
import urllib.parse
from pathlib import Path
from typing import Annotated

import yaml
from pydantic import AfterValidator, BaseModel, ConfigDict, model_validator

from art_history import media, wikidata
from art_history.locales import LANGUAGES

COMMONS_FILE = "http://commons.wikimedia.org/wiki/Special:FilePath/"


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


def check_languages(label: dict[str, str]) -> dict[str, str]:
    if set(label) != set(LANGUAGES) or not all(v.strip() for v in label.values()):
        raise ValueError(f"a label needs exactly {LANGUAGES}: {label}")
    return label


Label = Annotated[dict[str, str], AfterValidator(check_languages)]


class Painting(Strict):
    id: str
    title: Label
    painter: str
    year: int | None = None
    movements: list[str] = []
    collections: list[str] = []
    image: str
    fame: int


class Painter(Strict):
    name: Label
    born: int | None = None
    died: int | None = None
    movements: list[str] = []


class Named(Strict):
    name: Label


class Catalog(Strict):
    paintings: list[Painting]
    painters: dict[str, Painter]
    movements: dict[str, Named]
    collections: dict[str, Named]

    @model_validator(mode="after")
    def references_resolve(self):
        for painting in self.paintings:
            if painting.painter not in self.painters:
                raise ValueError(f"{painting.id}: unknown painter {painting.painter}")
            for key in painting.collections:
                if key not in self.collections:
                    raise ValueError(f"{painting.id}: unknown collection {key}")
        movements = [m for p in self.paintings for m in p.movements] + [
            m for p in self.painters.values() for m in p.movements
        ]
        missing = sorted(set(movements) - self.movements.keys())
        if missing:
            raise ValueError(f"unknown movements: {missing}")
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


def fetch(limit: int, cache: Path) -> Catalog:
    """The `limit` most famous paintings with exactly one painter and an image."""
    ranked = wikidata.most_famous_paintings(limit * 3)
    claims = wikidata.claims([q for q, _ in ranked], wikidata.PAINTING_PROPERTIES)
    chosen = []
    for key, fame in ranked:
        props = claims.get(key, {})
        if len(props.get("creator", [])) == 1 and props.get("image"):
            chosen.append((key, fame, props))
        if len(chosen) == limit:
            break
    painter_ids = sorted({props["creator"][0] for _, _, props in chosen})
    painter_claims = wikidata.claims(painter_ids, wikidata.PAINTER_PROPERTIES)
    movement_ids = {m for _, _, p in chosen for m in p.get("movement", [])} | {
        m for p in painter_claims.values() for m in p.get("movement", [])
    }
    collection_ids = {c for _, _, p in chosen for c in p.get("collection", [])}
    names = wikidata.labels(
        [k for k, _, _ in chosen] + painter_ids + sorted(movement_ids) + sorted(collection_ids)
    )
    return Catalog(
        paintings=[
            Painting(
                id=key,
                title=names[key],
                painter=props["creator"][0],
                year=first_year(props.get("date", [])),
                movements=props.get("movement", []),
                collections=props.get("collection", []),
                image=media.usable_image(
                    urllib.parse.unquote(props["image"][0].removeprefix(COMMONS_FILE)), key, cache
                ),
                fame=fame,
            )
            for key, fame, props in chosen
        ],
        painters={
            key: Painter(
                name=names[key],
                born=first_year(painter_claims.get(key, {}).get("birth", [])),
                died=first_year(painter_claims.get(key, {}).get("death", [])),
                movements=painter_claims.get(key, {}).get("movement", []),
            )
            for key in painter_ids
        },
        movements={key: Named(name=names[key]) for key in sorted(movement_ids)},
        collections={key: Named(name=names[key]) for key in sorted(collection_ids)},
    )


def save(catalog: Catalog, path: Path) -> None:
    header = (
        f"# Généré par `make fetch` depuis Wikidata le {datetime.date.today().isoformat()}.\n"
        "# Ne pas corriger à la main : le fichier est réécrit à chaque import.\n"
    )
    body = yaml.safe_dump(
        catalog.model_dump(exclude_defaults=True), allow_unicode=True, sort_keys=False, width=100
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(header + body, encoding="utf-8")


def load(path: Path) -> Catalog:
    return Catalog.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
