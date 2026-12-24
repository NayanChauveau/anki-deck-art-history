import copy

from art_history.compare import compare

NOTE_A = {
    "guid": "a1",
    "fields": {"Front": "Q", "Back": "A"},
    "tags": ["niveau::1"],
    "deck": "1 · Incontournables::Style",
    "notetype": "nt",
}
NOTE_B = {**NOTE_A, "guid": "b2", "fields": {"Front": "Q2", "Back": "A2"}}
OLD = {
    "deck": {"id": 42, "name": "Histoire de l'art"},
    "notetypes": [{"id": 1, "css": "x"}],
    "notes": [NOTE_A, NOTE_B],
}


def renamed(deck, prefix):
    new = copy.deepcopy(deck)
    for note in new["notes"]:
        note["deck"] = prefix + note["deck"]
    return new


def test_identical_decks_pass():
    assert compare(OLD, OLD, "") == []


def test_expected_rename_passes():
    assert compare(OLD, renamed(OLD, "Peinture::"), "Peinture::") == []


def test_changed_field_fails():
    new = copy.deepcopy(OLD)
    new["notes"][0]["fields"]["Back"] = "changed"
    assert any("a1" in p for p in compare(OLD, new, ""))


def test_changed_tag_fails():
    new = copy.deepcopy(OLD)
    new["notes"][0]["tags"].append("extra")
    assert any("a1" in p for p in compare(OLD, new, ""))


def test_removed_note_fails():
    new = copy.deepcopy(OLD)
    del new["notes"][1]
    assert any("b2" in p for p in compare(OLD, new, ""))


def test_unexpected_deck_fails():
    new = renamed(OLD, "Peinture::")
    new["notes"][0]["deck"] = "Peinture::2 · Amateur::Style"
    assert any("a1" in p for p in compare(OLD, new, "Peinture::"))


def test_changed_notetype_fails():
    new = copy.deepcopy(OLD)
    new["notes"][0]["notetype"] = "other"
    assert any("a1" in p for p in compare(OLD, new, ""))
    new = copy.deepcopy(OLD)
    new["notetypes"][0]["css"] = "y"
    assert any("notetypes" in p for p in compare(OLD, new, ""))


def test_changed_deck_id_fails():
    new = copy.deepcopy(OLD)
    new["deck"]["id"] = 43
    assert compare(OLD, new, "")


def test_new_note_needs_photo_branch_tag():
    new = copy.deepcopy(OLD)
    new["notes"].append({**NOTE_A, "guid": "c3", "tags": ["niveau::1"]})
    assert any("c3" in p for p in compare(OLD, new, ""))
    new["notes"][-1]["tags"].append("branch::photo")
    assert compare(OLD, new, "") == []


def test_duplicate_guid_fails():
    new = copy.deepcopy(OLD)
    new["notes"].append(copy.deepcopy(new["notes"][0]))
    assert any("a1" in p and "duplicate" in p for p in compare(OLD, new, ""))
    old = copy.deepcopy(OLD)
    old["notes"].append(copy.deepcopy(old["notes"][0]))
    assert any("a1" in p and "duplicate" in p for p in compare(old, OLD, ""))
