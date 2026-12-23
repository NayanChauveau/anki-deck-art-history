# Project instructions

Read README.md and docs/ROADMAP.md before implementation.
The selection (`data/level-*.yml`) is editorial and written by hand; `data/catalog.yml` is
generated from Wikidata by `make fetch` and never edited by hand. Never write cards by hand:
add a card kind in `src/art_history/cards.py` instead.
Every editorial text exists in French and English.
Never rename or reuse a released card id (`<kind>::<id>`), a movement id, the namespaces, the
model ids or the deck ids.
When a released card goes away, add its id to `data/retired-cards.txt`: validation refuses it
from then on.
Builds read only `data/`. Cards link to images hosted on the GitHub Pages site of
anki-deck-art-history-media (written by `make fetch`, pushed by `make publish-media`); decks
carry no image file. Never rename or delete a published image file.
Do not copy content or identifiers from the other deck repositories.
