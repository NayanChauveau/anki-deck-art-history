# Project instructions

Read README.md before implementation.
The base (`data/catalog.yml`) is imported from Wikidata with `make fetch`; never write cards by hand:
add a card kind in `src/art_history/cards.py` instead.
Never rename or reuse a released card id (`<kind>::<QID>`), the namespace, the model id or a deck id.
Builds read only `data/catalog.yml`; images are downloaded from Commons at build time and never versioned.
Do not copy content or identifiers from the other deck repositories.
