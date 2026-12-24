"""Safety gate between the published deck and a new build (two deck.json files).

Every published note is unchanged, changed (same guid and notetype, expected deck; its fields or
tags differ: Engrami updates them and keeps the reviews) or retired (gone from the new build,
allowed only when its card id is listed in data/retired-cards.txt). Anything else is a problem,
including a change of the NoteId field or of the identity tags (id::, level::, kind::).
"""

from __future__ import annotations

import html
import json
import re
from dataclasses import dataclass, field

DECK_KEYS = ("id", "name", "edition", "language")  # The root deck's identity.
CONTEXT = 30  # Characters kept around a change in the report.
IDENTITY_TAGS = ("id::", "level::", "kind::")  # Tags that name the card: they never change.


@dataclass
class Comparison:
    problems: list[str] = field(default_factory=list)
    unchanged: int = 0
    changed: list[tuple[str, list[tuple[str, str, str]]]] = field(default_factory=list)
    retired: list[str] = field(default_factory=list)
    added: int = 0

    def summary(self) -> str:
        return (
            f"{self.unchanged} inchangées, {len(self.changed)} modifiées, "
            f"{len(self.retired)} retirées, {self.added} nouvelles"
        )


def note_id(note: dict) -> str:
    return note["fields"].get("NoteId", note["guid"])


def compare(
    old: dict,
    new: dict,
    prefix: str = "",
    retired: set[str] = frozenset(),
    new_tag: str | None = None,
    allow_new: set[str] = frozenset(),
) -> Comparison:
    """Classify every published note; `problems` is empty when the new build is safe."""
    result = Comparison()
    problems = result.problems
    for key in DECK_KEYS:
        if old["deck"].get(key) != new["deck"].get(key):
            problems.append(
                f"deck {key} changed: {old['deck'].get(key)!r} -> {new['deck'].get(key)!r}"
            )
    if json.dumps(old["notetypes"], sort_keys=True) != json.dumps(new["notetypes"], sort_keys=True):
        problems.append("notetypes changed")
    for label, deck in (("old", old), ("new", new)):
        guids = [note["guid"] for note in deck["notes"]]
        for guid in sorted({g for g in guids if guids.count(g) > 1}):
            problems.append(f"{guid}: duplicate guid in {label}")
    new_notes = {note["guid"]: note for note in new["notes"]}
    old_guids = set()
    for note in old["notes"]:
        guid = note["guid"]
        old_guids.add(guid)
        other = new_notes.get(guid)
        if other is None:
            if note_id(note) in retired:
                result.retired.append(note_id(note))
            else:
                problems.append(f"{guid} {note_id(note)}: removed but not in retired-cards.txt")
            continue
        if note["notetype"] != other["notetype"]:
            problems.append(f"{guid}: notetype changed")
        if other["deck"] != prefix + note["deck"]:
            problems.append(f"{guid}: deck {note['deck']!r} -> {other['deck']!r}")
        diffs = [
            (name, value, other["fields"].get(name, ""))
            for name, value in note["fields"].items()
            if other["fields"].get(name, "") != value
        ]
        diffs += [
            (name, "", value)
            for name, value in other["fields"].items()
            if name not in note["fields"]
        ]
        if note["fields"].get("NoteId") != other["fields"].get("NoteId"):
            problems.append(f"{guid}: NoteId {note_id(note)!r} -> {note_id(other)!r}")
        identity = [
            sorted(t for t in tags if t.startswith(IDENTITY_TAGS))
            for tags in (note["tags"], other["tags"])
        ]
        if identity[0] != identity[1]:
            problems.append(f"{guid} {note_id(note)}: identity tags {identity[0]} -> {identity[1]}")
        if note["tags"] != other["tags"]:
            diffs.append(("tags", " ".join(note["tags"]), " ".join(other["tags"])))
        if diffs:
            result.changed.append((note_id(note), diffs))
        else:
            result.unchanged += 1
    for guid, note in new_notes.items():
        if guid in old_guids:
            continue
        result.added += 1
        if new_tag and new_tag not in note["tags"] and note_id(note) not in allow_new:
            problems.append(f"{guid}: new note without the {new_tag} tag")
    return result


def plain(text: str) -> str:
    """Text without HTML: `<img src=x>` becomes `[x]`, `<br>` a line break mark."""
    text = re.sub(
        r'<img[^>]*src="([^"]*)"[^>]*>', lambda m: f"[{m.group(1).rsplit('/', 1)[-1]}]", text
    )
    text = re.sub(r"<br\s*/?>", " / ", text)
    return html.unescape(re.sub(r"<[^>]+>", "", text))


def short(before: str, after: str) -> tuple[str, str]:
    """Both texts cut to what differs, with a little context on each side."""
    start = 0
    while start < min(len(before), len(after)) and before[start] == after[start]:
        start += 1
    end = 0
    while (
        end < min(len(before), len(after)) - start
        and before[len(before) - 1 - end] == after[len(after) - 1 - end]
    ):
        end += 1

    def cut(text: str) -> str:
        left = max(0, start - CONTEXT)
        right = min(len(text), len(text) - end + CONTEXT)
        return ("…" if left else "") + text[left:right] + ("…" if right < len(text) else "")

    return cut(before), cut(after)


def report(results: dict[str, Comparison]) -> str:
    """Markdown: per edition, its summary line, then every changed note, field by field."""
    lines = ["# Notes modifiées", ""]
    for lang, result in results.items():
        lines += [f"## {lang} — {result.summary()}", ""]
        if result.retired:
            lines += ["Retirées : " + ", ".join(result.retired), ""]
        for card_id, diffs in result.changed:
            lines.append(f"### {card_id}")
            for name, before, after in diffs:
                if name == "tags":
                    gone = [t for t in before.split() if t not in after.split()]
                    came = [t for t in after.split() if t not in before.split()]
                    lines.append(
                        "- tags : " + " ".join([*("-" + t for t in gone), *("+" + t for t in came)])
                    )
                    continue
                old, new = short(plain(before), plain(after))
                lines.append(f"- {name} : {old} → {new}")
            lines.append("")
    return "\n".join(lines)
