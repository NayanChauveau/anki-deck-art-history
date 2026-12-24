from art_history import media


def test_missing_online_retries_transient_failures(monkeypatch):
    answers = {"a.jpg": [False, True], "b.jpg": [True], "c.jpg": [False, False, False]}
    monkeypatch.setattr(media, "served", lambda file: answers[file].pop(0))
    assert media.missing_online(["a.jpg", "b.jpg", "c.jpg"], rounds=3, pause=0) == ["c.jpg"]
