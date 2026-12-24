"""Safety gate: a rebuilt deck must not change any published note."""

import json


def compare(old: dict, new: dict, prefix: str) -> list[str]:
    """Problems between two deck.json files; empty when the new build is safe."""
    problems = []
    if old["deck"]["id"] != new["deck"]["id"]:
        problems.append(f"deck id changed: {old['deck']['id']} -> {new['deck']['id']}")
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
            problems.append(f"{guid}: note removed")
            continue
        for key in ("fields", "tags", "notetype"):
            if note[key] != other[key]:
                problems.append(f"{guid}: {key} changed")
        if other["deck"] != prefix + note["deck"]:
            problems.append(f"{guid}: deck {note['deck']!r} -> {other['deck']!r}")
    for guid, note in new_notes.items():
        if guid not in old_guids and "branch::photo" not in note["tags"]:
            problems.append(f"{guid}: new note without the branch::photo tag")
    return problems
