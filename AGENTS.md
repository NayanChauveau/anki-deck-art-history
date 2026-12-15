# Project instructions

Read README.md and docs/ROADMAP.md before implementation.
The selection (`data/level-*.yml`) is editorial and written by hand; `data/catalog.yml` is
generated from Wikidata by `make fetch` and never edited by hand. Never write cards by hand:
add a card kind in `src/art_history/cards.py` instead.
Every editorial text exists in French and English.
Never rename or reuse a released card id (`<kind>::<id>`), a movement id, the namespaces, the
model ids or the deck ids.
Builds read only `data/`; images are downloaded at build time and never versioned.
Do not copy content or identifiers from the other deck repositories.
