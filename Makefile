MEDIA ?= ../anki-deck-art-history-media

.PHONY: fetch validate build check verify-media publish-media test format
fetch validate build check verify-media:
	uv run --frozen art-history $@
# Push the reduced images written by make fetch; GitHub Pages then serves them.
publish-media:
	cd $(MEDIA) && git add -A && (git diff --cached --quiet || git commit -q -m "Add images") && git push -q
test:
	uv run --frozen pytest
format:
	uv run --frozen ruff check --fix .
	uv run --frozen ruff format .

REF ?= origin/main
# Sculpture publication: make compare COMPARE_ARGS="--new-tag branch::sculpture"
# Photography publication: make compare COMPARE_ARGS="--prefix-fr Peinture:: --prefix-en Painting:: --new-tag branch::photo --allow-new style-painter::Q48808013,style-painter::Q12859122"
COMPARE_ARGS ?=
.PHONY: baseline compare
# Builds REF with REF's own code into build/baseline/engrami; compare then rebuilds dist/engrami
# from the working tree, checks it against the baseline and lists the changed notes in
# build/compare-changes.md.
baseline:
	rm -rf build/baseline && mkdir -p build/baseline/src
	git archive $(REF) | tar -x -C build/baseline/src
	cd build/baseline/src && PYTHONPATH=src uv run --frozen --project ../../.. python -m art_history.cli build --root .
	mv build/baseline/src/dist/engrami build/baseline/engrami
compare:
	uv run --frozen art-history build >/dev/null
	uv run --frozen art-history compare --baseline build/baseline/engrami $(COMPARE_ARGS)
