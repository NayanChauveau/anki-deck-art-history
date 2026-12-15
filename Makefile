MEDIA ?= ../anki-deck-art-history-media

.PHONY: fetch validate build check verify-media publish-media test format
fetch validate build check verify-media:
	uv run --frozen art-history $@
# Push the reduced images written by make fetch; GitHub Pages then serves them.
publish-media:
	cd $(MEDIA) && git add -A && (git diff --cached --quiet || git commit -q -m "Add images" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>") && git push -q
test:
	uv run --frozen pytest
format:
	uv run --frozen ruff check --fix .
	uv run --frozen ruff format .
