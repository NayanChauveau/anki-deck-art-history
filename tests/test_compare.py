import copy

from art_history.compare import compare, report

NOTE_A = {
    "guid": "a1",
    "fields": {"NoteId": "painting-title::Q1", "Front": "Q", "Back": "A"},
    "tags": ["niveau::1"],
    "deck": "1 · Incontournables::Style",
    "notetype": "nt",
}
NOTE_B = {
    **NOTE_A,
    "guid": "b2",
    "tags": ["niveau::1"],
    "fields": {"NoteId": "scene-image::cene", "Front": "Q2", "Back": "A2"},
}
OLD = {
    "deck": {"id": "art-history", "edition": "fr", "name": "Histoire de l'art", "language": ["fr"]},
    "notetypes": [{"id": 1, "css": "x"}],
    "notes": [NOTE_A, NOTE_B],
}


def renamed(deck, prefix):
    new = copy.deepcopy(deck)
    for note in new["notes"]:
        note["deck"] = prefix + note["deck"]
    return new


def test_identical_decks_pass():
    result = compare(OLD, OLD)
    assert result.problems == []
    assert (result.unchanged, len(result.changed), result.retired, result.added) == (2, 0, [], 0)


def test_expected_rename_passes():
    assert compare(OLD, renamed(OLD, "Peinture::"), "Peinture::").problems == []


def test_changed_field_is_listed_not_refused():
    new = copy.deepcopy(OLD)
    new["notes"][0]["fields"]["Back"] = "changed"
    result = compare(OLD, new)
    assert result.problems == []
    assert result.unchanged == 1
    [(note_id, diffs)] = result.changed
    assert note_id == "painting-title::Q1"
    assert diffs == [("Back", "A", "changed")]


def test_changed_tag_is_listed_not_refused():
    new = copy.deepcopy(OLD)
    new["notes"][0]["tags"].append("extra")
    result = compare(OLD, new)
    assert result.problems == []
    [(_, [(key, before, after)])] = result.changed
    assert key == "tags" and "extra" in after and "extra" not in before


def test_removed_note_needs_retirement():
    new = copy.deepcopy(OLD)
    del new["notes"][1]
    assert any("scene-image::cene" in p for p in compare(OLD, new).problems)
    result = compare(OLD, new, retired={"scene-image::cene"})
    assert result.problems == []
    assert result.retired == ["scene-image::cene"]


def test_unexpected_deck_fails():
    new = renamed(OLD, "Peinture::")
    new["notes"][0]["deck"] = "Peinture::2 · Amateur::Style"
    assert any("a1" in p for p in compare(OLD, new, "Peinture::").problems)


def test_changed_notetype_fails():
    new = copy.deepcopy(OLD)
    new["notes"][0]["notetype"] = "other"
    assert any("a1" in p for p in compare(OLD, new).problems)
    new = copy.deepcopy(OLD)
    new["notetypes"][0]["css"] = "y"
    assert any("notetypes" in p for p in compare(OLD, new).problems)


def test_changed_deck_metadata_fails():
    for key, value in [("id", "other"), ("name", "Autre"), ("edition", "en"), ("language", ["en"])]:
        new = copy.deepcopy(OLD)
        new["deck"][key] = value
        assert any(key in p for p in compare(OLD, new).problems), key
    new = copy.deepcopy(OLD)
    new["deck"]["description"] = "Nouvelle description"
    assert compare(OLD, new).problems == []


def test_new_note_tag_is_optional():
    new = copy.deepcopy(OLD)
    new["notes"].append({**NOTE_A, "guid": "c3", "tags": ["niveau::1"]})
    assert compare(OLD, new).problems == []
    assert compare(OLD, new).added == 1
    assert any("c3" in p for p in compare(OLD, new, new_tag="branch::photo").problems)
    new["notes"][-1]["tags"].append("branch::photo")
    assert compare(OLD, new, new_tag="branch::photo").problems == []


def test_duplicate_guid_fails():
    new = copy.deepcopy(OLD)
    new["notes"].append(copy.deepcopy(new["notes"][0]))
    assert any("a1" in p and "duplicate" in p for p in compare(OLD, new).problems)
    old = copy.deepcopy(OLD)
    old["notes"].append(copy.deepcopy(old["notes"][0]))
    assert any("a1" in p and "duplicate" in p for p in compare(old, OLD).problems)


def test_report_shows_each_change_briefly():
    new = copy.deepcopy(OLD)
    new["notes"][0]["fields"]["Back"] = "<b>" + "x" * 300 + " fin nouvelle</b>"
    old = copy.deepcopy(OLD)
    old["notes"][0]["fields"]["Back"] = "<b>" + "x" * 300 + " fin ancienne</b>"
    result = compare(old, new)
    assert result.summary() == "1 inchangées, 1 modifiées, 0 retirées, 0 nouvelles"
    text = report({"fr": result})
    assert "painting-title::Q1" in text
    assert "nouvelle" in text and "ancienne" in text
    assert "x" * 100 not in text  # the common part is cut
    assert "<b>" not in text


def test_cli_compare_needs_a_baseline(tmp_path, capsys):
    import subprocess
    import sys

    run = subprocess.run(
        [sys.executable, "-m", "art_history.cli", "compare", "--root", str(tmp_path)],
        capture_output=True,
        text=True,
    )
    assert run.returncode != 0
    assert "--baseline" in run.stderr
    assert "Traceback" not in run.stderr


def test_identity_change_fails():
    new = copy.deepcopy(OLD)
    new["notes"][0]["fields"]["NoteId"] = "painting-title::Q9"
    assert any("NoteId" in p for p in compare(OLD, new).problems)
    for tag in ("id::painting-title::Q1", "level::1", "kind::painting-title"):
        old = copy.deepcopy(OLD)
        old["notes"][0]["tags"].append(tag)
        assert any("identity tags" in p for p in compare(old, OLD).problems), tag
        assert compare(old, old).problems == []


def test_listed_new_notes_need_no_tag():
    new = copy.deepcopy(OLD)
    new["notes"].append({**NOTE_A, "guid": "c3", "fields": {**NOTE_A["fields"], "NoteId": "x::1"}})
    assert compare(OLD, new, new_tag="branch::photo").problems
    assert compare(OLD, new, new_tag="branch::photo", allow_new={"x::1"}).problems == []
