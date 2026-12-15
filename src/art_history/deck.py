"""Build each edition as an Anki package and in the Engrami format (`engrami/1`).

Both share the note GUIDs and the notetype id, so a learner who imported the `.apkg` keeps
their cards and review history when Engrami takes the deck over.
"""

from __future__ import annotations

import hashlib
import html
import json
import os
import shutil
from pathlib import Path

import genanki

from art_history.cards import Card
from art_history.locales import Edition

DECK_ID = "art-history"
ICON = "🎨"
LICENSE = "CC-BY-SA-4.0"
HOMEPAGE = "https://github.com/NayanChauveau/anki-deck-art-history"
FIELDS = ["NoteId", "Question", "Image", "Answer", "Details", "Sources"]


def guid(card: Card, edition: Edition) -> str:
    return genanki.guid_for(edition.namespace, card.id)


def links(urls: list[str]) -> str:
    return "<br>".join(
        f'<a href="{html.escape(url, quote=True)}">{html.escape(url)}</a>' for url in urls
    )


def fields(card: Card, files: dict[str, Path]) -> list[str]:
    image = ""
    if card.image:
        alt = html.escape(card.question, quote=True)
        image = f'<img src="{files[card.image].name}" alt="{alt}">'
    return [
        card.id,
        html.escape(card.question),
        image,
        html.escape(card.answer),
        "<br>".join(html.escape(line) for line in card.details),
        links(card.sources),
    ]


def tags(card: Card, edition: Edition) -> list[str]:
    return [
        "art-history",
        f"language::{edition.language}",
        f"level::{card.level}",
        f"kind::{card.kind}",
        *card.tags,
        f"id::{card.id}",
    ]


def template(root: Path, side: str, edition: Edition) -> str:
    text = (root / f"templates/anki/{side}.html").read_text(encoding="utf-8")
    for key in ("heading", "sources"):
        text = text.replace(f"__{key.upper()}__", html.escape(edition.text[key]))
    return text


def css(root: Path) -> str:
    return (root / "templates/anki/style.css").read_text(encoding="utf-8")


def deck_key(card: Card) -> str:
    return f"{card.level}/{card.module}"


def subdeck_name(key: str, edition: Edition) -> str:
    """`<level>::<module>`, below the root deck, e.g. `1 · Incontournables::Chefs-d'œuvre`."""
    level, module = key.split("/")
    return f"{edition.text['level_' + level]}::{edition.text[module]}"


def build_apkg(
    cards: list[Card], files: dict[str, Path], root: Path, out: Path, edition: Edition
) -> Path:
    model = genanki.Model(
        edition.model_id,
        edition.text["model_name"],
        fields=[{"name": name} for name in FIELDS],
        templates=[
            {
                "name": edition.text["template_name"],
                "qfmt": template(root, "front", edition),
                "afmt": template(root, "back", edition),
            }
        ],
        css=css(root),
        sort_field_index=0,
    )
    root_deck = edition.text["root_deck"]
    decks = {
        key: genanki.Deck(deck_id, f"{root_deck}::{subdeck_name(key, edition)}")
        for key, deck_id in edition.deck_ids.items()
    }
    for position, card in enumerate(cards, start=1):
        decks[deck_key(card)].add_note(
            genanki.Note(
                model=model,
                guid=guid(card, edition),
                due=position,
                fields=fields(card, files),
                tags=tags(card, edition),
            )
        )
    package = genanki.Package(list(decks.values()))
    package.media_files = sorted(str(f) for f in files.values())
    out.mkdir(parents=True, exist_ok=True)
    path = out / edition.filename
    package.write_to_file(str(path))
    return path


def build_engrami(
    cards: list[Card], files: dict[str, Path], root: Path, out: Path, edition: Edition
) -> Path:
    """`<out>/<language>/deck.json` and its `media/`, versioned by ENGRAMI_VERSION (set by CI)."""
    folder = out / edition.language
    if folder.exists():
        shutil.rmtree(folder)
    (folder / "media").mkdir(parents=True)
    media = sorted(files.values())
    for f in media:
        shutil.copyfile(f, folder / "media" / f.name)
    deck = {
        "format": "engrami/1",
        "deck": {
            "id": DECK_ID,
            "edition": edition.language,
            "name": edition.text["root_deck"],
            "description": edition.text["description"],
            "language": [edition.language],
            "icon": ICON,
            "homepage": HOMEPAGE,
            "license": LICENSE,
            "version": os.environ.get("ENGRAMI_VERSION") or "local",
            "generator": "art-history",
        },
        "notetypes": [
            {
                "id": "artwork",
                "anki_id": edition.model_id,
                "name": edition.text["model_name"],
                "kind": "standard",
                "fields": FIELDS,
                "templates": [
                    {
                        "name": edition.text["template_name"],
                        "front": template(root, "front", edition),
                        "back": template(root, "back", edition),
                    }
                ],
                "css": css(root),
            }
        ],
        "notes": [
            {
                "guid": guid(card, edition),
                "notetype": "artwork",
                "deck": subdeck_name(deck_key(card), edition),
                "fields": dict(zip(FIELDS, fields(card, files), strict=True)),
                "tags": tags(card, edition),
            }
            for card in cards
        ],
        "media": [
            {
                "filename": f.name,
                "sha256": hashlib.sha256(f.read_bytes()).hexdigest(),
                "size": f.stat().st_size,
            }
            for f in media
        ],
    }
    path = folder / "deck.json"
    path.write_text(json.dumps(deck, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return path


def build_preview(
    cards: list[Card], files: dict[str, Path], root: Path, out: Path, edition: Edition
) -> Path:
    """`<out>/<language>/index.html`: every card (front then back), to check it in a browser."""
    articles = []
    for card in cards:
        values = dict(zip(FIELDS, fields(card, files), strict=True))
        values["Image"] = values["Image"].replace('src="', 'src="../../media/')
        sides = []
        for side in ("front", "back"):
            text = template(root, side, edition)
            for name, value in values.items():
                text = text.replace("{{#" + name + "}}", "" if value else "<!--")
                text = text.replace("{{/" + name + "}}", "" if value else "-->")
                text = text.replace("{{" + name + "}}", value)
            sides.append(f'<div class="card side">{text}</div>')
        articles.append(
            f'<article><p class="id">{html.escape(card.id)}</p>{"".join(sides)}</article>'
        )
    heading = html.escape(
        edition.text["preview"].format(deck=edition.text["root_deck"], count=len(cards))
    )
    document = (
        f'<!doctype html><html lang="{edition.language}"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{heading}</title><style>{css(root)}"
        "body{margin:0;background:#ddd}article{display:flex;gap:12px;padding:12px}"
        ".side{flex:1;min-width:0;padding:8px 0}.id{writing-mode:vertical-rl;font:12px monospace}"
        "@media(max-width:800px){article{display:block}}</style>"
        f"<body><h1 style='text-align:center'>{heading}</h1>" + "".join(articles) + "</body></html>"
    )
    folder = out / edition.language
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "index.html"
    path.write_text(document, encoding="utf-8")
    return path
