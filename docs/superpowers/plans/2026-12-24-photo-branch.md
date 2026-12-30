# Photography branch — implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Move painting under « Peinture » (Painting) without changing any published card, then
add a « Photographie · 1 · Incontournables » (Photography · 1 · Essentials) branch (≈ 150
famous photos, ≈ 40 photographers, movements, chronology) to the same deck.

**Architecture:** A safeguard first: a command that compares the `deck.json` produced with the
one of the last published commit and rejects any change to an existing note. Then the renaming
of the subdecks (text only). Photography lives in a module of its own
(`src/art_history/photo.py`: selection, validation, cards). It shares the catalogue, the data
fetching, the images, the build and the publishing.

**Tech Stack:** Python 3.13, uv (`uv run --frozen`), pydantic, PyYAML, genanki, pytest, ruff.

**Spec:** `docs/superpowers/specs/2026-12-24-photo-branch-design.md`

## Global Constraints

- Never rename or reuse a card id (`<kind>::<id>`), a movement id, the namespaces (`art-history-v1`, `art-history-v1-en`), the model ids (1725505381, 1849109135), the existing deck ids, the Engrami deck id (`art-history`).
- No painting card changes its fields or tags. Only its deck path changes (prefix `Peinture::` in French, `Painting::` in English).
- The French names produced are exactly those in Nayan's Anki (list in task 2), character for character.
- `data/catalog.yml` is never edited by hand. 0 existing entries change after `make fetch`.
- Every editorial text exists in French and English.
- No image in the deck repository. Images go into `../anki-deck-art-history-media` (`make publish-media`), never renamed or deleted.
- Pushing `main` publishes on engrami.app: **no push without Nayan's explicit go-ahead**, and never before `make compare` passes.
- Commits are authored by Nayan Chauveau <47757645+NayanChauveau@users.noreply.github.com>, with no Claude co-author line and no "Generated with Claude Code" line.

## Review Focus

1. **A single difference in a deck name** (« · », typographic apostrophe, accent) recreates duplicate decks in Nayan's Anki → task 2 compares the names with the exact list from his Anki.
2. **The baseline build** must run with the old commit's code, not with the current code installed in editable mode → task 1 tests this by checking that the baseline keeps the old deck names.
3. **A photo or a photographer already present in painting** (Hockney…): the photography selection must not change its name or its entry → test in task 7.
4. **`make fetch` must not forget the photos** (the catalogue keeps only the listed works) nor touch existing entries → test in task 7.
5. **A card and its reverse introduced one after the other** (photo → title, then title → photo) → order test in task 5.

---

### Task 1: The `make compare` safeguard

**Files:**
- Create: `src/art_history/compare.py`
- Modify: `src/art_history/cli.py` (`compare` command), `Makefile` (`baseline` and `compare` targets)
- Test: `tests/test_compare.py`

**Interfaces:**
- Produces: `compare(old: dict, new: dict, prefix: str) -> list[str]` — list of problems, empty if all is well. `old` and `new` are two loaded `deck.json` files. `prefix` is the path prefix expected for existing notes (`"Peinture::"` or `"Painting::"`, or `""` when no renaming is in progress).
- Rules: each note of `old` (by `guid`) exists in `new` with identical `fields`, `tags` and `notetype`, and `new.deck == prefix + old.deck`; new notes in `new` must all carry the `branch::photo` tag; `notetypes` identical byte for byte; `deck.id` identical.

- [ ] **Step 1: Write the failing tests** in `tests/test_compare.py`, with two small `deck.json` built as dicts:
  - `test_identical_decks_pass`: `compare(d, d, "") == []`
  - `test_expected_rename_passes`: note `deck: "1 · Incontournables::Style"` → `"Peinture::1 · Incontournables::Style"`, `prefix="Peinture::"` → `[]`
  - `test_changed_field_fails`, `test_changed_tag_fails`, `test_removed_note_fails`, `test_unexpected_deck_fails` (`"Peinture::2 · Amateur::Style"` for a level 1 note), `test_changed_notetype_fails`: each returns a non-empty list that contains the `guid` at fault (or `"notetypes"`).
  - `test_new_note_needs_photo_branch_tag`: a new note without `branch::photo` → problem; with it → `[]`.
- [ ] **Step 2: Run** `uv run --frozen pytest tests/test_compare.py -v` → FAIL (`ModuleNotFoundError: art_history.compare`).
- [ ] **Step 3: Implement** `compare()` in `src/art_history/compare.py`, then the command `art-history compare --baseline <dir> --prefix-fr <p> --prefix-en <p>` in `cli.py`: it reads `<dir>/<lang>/deck.json` and `dist/engrami/<lang>/deck.json`, prints each problem, exits with an error (code 1) if there are any, and otherwise prints `Comparaison réussie : N notes inchangées, M nouvelles (fr)…` ("Comparison passed: N notes unchanged, M new").
- [ ] **Step 4: Makefile.**
  ```make
  REF ?= origin/main
  baseline:  # Builds REF with REF's own code into build/baseline/engrami.
  	rm -rf build/baseline && mkdir -p build/baseline/src
  	git archive $(REF) | tar -x -C build/baseline/src
  	cd build/baseline/src && PYTHONPATH=src uv run --frozen --project ../../.. python -m art_history.cli build --root .
  	mv build/baseline/src/dist/engrami build/baseline/engrami
  compare:
  	uv run --frozen art-history compare --baseline build/baseline/engrami $(COMPARE_ARGS)
  ```
  `COMPARE_ARGS ?= --prefix-fr Peinture:: --prefix-en Painting::` (default value after task 2; before it, pass `COMPARE_ARGS="--prefix-fr '' --prefix-en ''"`).
- [ ] **Step 5: Verify the baseline uses the old code.** `make baseline REF=e7616c2` then `python3 -c "import json;d=json.load(open('build/baseline/engrami/fr/deck.json'));print(len(d['notes']), d['notes'][0]['deck'])"` → `6670 1 · Incontournables::…` (without `Peinture::`). Then `make build && make compare COMPARE_ARGS="--prefix-fr '' --prefix-en ''"` → `Comparaison réussie : 6670 notes inchangées, 0 nouvelles` for fr and en.
- [ ] **Step 6: Run** `make check` → `Contrôles réussis` ("Checks passed").
- [ ] **Step 7: Commit** `git commit -m "Add make compare: refuse any change to a published note"`.

### Task 2: Move painting under « Peinture »

**Files:**
- Modify: `src/art_history/deck.py` (`subdeck_name`), `src/art_history/locales.py` (texts)
- Test: `tests/test_cards.py` (`test_subdecks_nest_module_in_level` replaced)

**Interfaces:**
- Produces: `subdeck_name(key, edition)` returns `"<branch>::<level>::<module>"`. For a painting key (`"1/works"`), the branch is `edition.text["branch_painting"]`. Task 4 extends the same function to the `photo-1/…` keys.
- Added texts: fr `"branch_painting": "Peinture"`, en `"branch_painting": "Painting"`. The descriptions become: fr « Histoire de l'art par branches et par niveaux : la peinture, des incontournables à l'amateur éclairé, de Giotto au pop art ; la photographie, ses photos célèbres et ses photographes. »; en "Art history by branches and levels: painting, from the essentials to the connoisseur, from Giotto to Pop Art; photography, its famous photographs and its photographers."

- [ ] **Step 1: Write the failing test** `test_painting_decks_match_nayans_anki`: for each key of `EDITIONS["fr"].deck_ids` without `photo-`, `"Histoire de l'art::" + subdeck_name(key, fr)` belongs to this exact set (copied from his Anki on 24 December 2026):
  ```python
  LEVELS = ["1 · Incontournables", "2 · Amateur", "3 · Amateur éclairé"]
  MODULES = [
      "Chefs-d'œuvre",
      "Peintres",
      "Mouvements",
      "Chronologie",
      "Style",
      "Lire un tableau",
      "Vocabulaire",
      "Musées",
  ]
  INSTALLED = {f"Histoire de l'art::Peinture::{l}::{m}" for l in LEVELS for m in MODULES}
  ```
  and the set produced equals `INSTALLED` (24 names). Also: `subdeck_name("1/movements", EDITIONS["en"]) == "Painting::1 · Essentials::Movements"`.
- [ ] **Step 2: Run** `uv run --frozen pytest tests/test_cards.py -k subdeck -v` → FAIL.
- [ ] **Step 3: Implement** in `subdeck_name` and `locales.py`.
- [ ] **Step 4: Run** `make check` → passes; `make build && make compare` (default prefixes) → `Comparaison réussie : 6670 notes inchangées, 0 nouvelles` (fr and en).
- [ ] **Step 5: Commit** `git commit -m "Nest the painting levels under a Peinture subdeck, ids unchanged"`.
- [ ] **Step 6: Publish step 0, with Nayan's go-ahead.** Ask him for the push. Once he agrees: `git push`, follow the CI (`gh run watch`), then in Anki: Outils › Engrami › Vérifier › Appliquer (Tools › Engrami › Check › Apply). Expected: « 0 new, 0 updated, 0 retired » (only the deck names and the description change, and Engrami does not move installed notes). Check through AnkiConnect (read only) that there is no `Histoire de l'art::1 · Incontournables` deck and that the 6,670 cards are still under `Histoire de l'art::Peinture`.

### Task 3: The photography selection and its validation

**Files:**
- Create: `src/art_history/photo.py`
- Test: `tests/test_photo.py`

**Interfaces:**
- Consumes: `Strict`, `Label`, `Labels`, `QID`, `Event`, `TrainingWork`, `Pair` from `selection.py`.
- Produces (in `photo.py`):
  - `PhotoMovement(Strict)`: `id: str`, `name: Label`, `period: tuple[int, int]`, `place: Label`, `traits: Labels | None = None` (exactly 3), `figures: list[Label] = []` (3 at most), `emblem: QID | None = None` (a photo of this movement), `painting: str | None = None` (id of a painting movement).
  - `Photographer(Strict)`: `name: str` (reminder), `movement: str`, `country: Label | None = None`, `anecdote: Label | None = None`.
  - `Photo(Strict)`: `id: QID`, `title: Label`, `date: str`, `circa: bool = False`, `movement: str`, `kind: Literal["art", "history"]`, `context: Label`, `note: Label`, `photographer_name: Label | None = None`, `image: str | None = None`; property `start -> int` like `Work`.
  - `PhotoBranch(Strict)`: `level: int`, `movements: list[PhotoMovement]`, `events: list[Event] = []`, `photographers: dict[QID, Photographer]`, `creator_names: dict[QID, Label] = {}`, `styles: dict[QID, Label] = {}`, `photos: list[Photo]`, `training: list[TrainingWork] = []` (the `painter` field there means the photographer), `pairs: list[Pair] = []`; properties `all_works -> list` (`photos + training`) and `key_painters -> dict` (= `photographers`), so that `catalog.fetch` treats them like a level.
  - `load_photo(root: Path, painting_movements: set[str]) -> PhotoBranch | None`: reads `data/photo-1.yml` if it exists.
- Validation (`model_validator`, context `painting_movements`): unique movement ids, **disjoint** from the painting movements; photos, photographers and training tied to a photography movement; `painting` ∈ painting movements; emblem = a photo of the same movement; 3 traits; ≤ 3 figures; unique photo ids, none both a photo and a training photo; training → photographer present in `styles`; pairs = two training photos by two photographers; events with distinct ids and years.

- [ ] **Step 1: Write the failing tests** in `tests/test_photo.py`, with a small selection as a dict (`PHOTO_BRANCH`): a `humaniste` movement (`painting: None`), a `surrealisme-photo` movement (`painting: "surrealisme"`), two photos (`kind: "art"` and `"history"`), one photographer, two training photos, one pair.
  - `test_valid_branch_loads`
  - `test_movement_id_must_not_reuse_a_painting_movement` (`id: "surrealisme"` → `ValidationError`)
  - `test_painting_link_must_exist` (`painting: "inconnu"` → error)
  - `test_photo_needs_a_photo_movement` (`movement: "impressionnisme"` → error)
  - `test_kind_is_art_or_history` (`kind: "sport"` → error)
  - `test_emblem_traits_figures_pairs_are_checked` (one error case each)
  - `test_load_photo_without_file_returns_none(tmp_path)`
- [ ] **Step 2: Run** `uv run --frozen pytest tests/test_photo.py -v` → FAIL (`ModuleNotFoundError`).
- [ ] **Step 3: Implement** the models, the validator and `load_photo` in `photo.py`.
- [ ] **Step 4: Run** `uv run --frozen pytest tests/test_photo.py -v` → PASS; `make check` → passes.
- [ ] **Step 5: Commit** `git commit -m "Add the photography selection model and its validation"`.

### Task 4: The branch's decks, ids and tags

**Files:**
- Modify: `src/art_history/cards.py` (`Card.branch`), `src/art_history/deck.py` (`deck_key`, `subdeck_name`, `tags`), `src/art_history/locales.py`
- Test: `tests/test_cards.py`

**Interfaces:**
- Produces:
  - `Card.branch: str = "painting"` (last field, with a default: no painting card changes).
  - `deck_key(card)`: `f"{card.level}/{card.module}"` for painting (unchanged), `f"photo-{card.level}/{card.module}"` for `branch == "photo"`.
  - `subdeck_name("photo-1/photos", fr) == "Photographie::1 · Incontournables::Photos célèbres"`.
  - `tags(card, edition)`: unchanged for painting. For photography, `level::photo-1` instead of `level::1`, and `branch::photo` added right after it.
  - New `deck_ids` (fr): `"photo-1/photos": 1319647879`, `"photo-1/photographers": 1917015188`, `"photo-1/movements": 2133962236`, `"photo-1/chronology": 1665800945`; (en): `"photo-1/photos": 1139744456`, `"photo-1/photographers": 1745689145`, `"photo-1/movements": 1438216669`, `"photo-1/chronology": 1081810601`.
  - Texts: fr `branch_photo: "Photographie"`, `photo_level_1: "1 · Incontournables"`, `photos: "Photos célèbres"`, `photographers: "Photographes"`; en `branch_photo: "Photography"`, `photo_level_1: "1 · Essentials"`, `photos: "Famous photographs"`, `photographers: "Photographers"`. The `movements` and `chronology` modules reuse the existing texts.
  - `PHOTO_MODULES = ("photos", "photographers", "movements", "chronology")` in `locales.py`.

- [ ] **Step 1: Write the failing tests**: `test_photo_subdecks` (the 4 fr names above, and `"Photography::1 · Essentials::Famous photographs"` in English); `test_photo_tags` (a `Card(branch="photo", level=1, …)` → tags contain `level::photo-1` and `branch::photo`, not `level::1`); `test_painting_tags_unchanged` (a painting card → exactly the current list); `test_editions_have_distinct_identities` still passes with the 8 new ids.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** `make check` → passes; `make build && make compare` → `6670 notes inchangées, 0 nouvelles`.
- [ ] **Step 5: Commit** `git commit -m "Add the photography decks, ids and tags"`.

### Task 5: "Famous photographs" and "Photographers" cards

**Files:**
- Modify: `src/art_history/photo.py` (`photo_cards`), `src/art_history/locales.py`
- Test: `tests/test_photo.py`

**Interfaces:**
- Consumes: `Card`, `Writer`, `image_of`, `card` from `cards.py`; `PhotoBranch` (task 3); `Card.branch` (task 4).
- Produces: `photo_cards(branch: PhotoBranch, catalog: Catalog, edition: Edition, painting_levels: list[Level]) -> list[Card]` — all the branch's cards (this task: the `photos` and `photographers` modules; task 6 adds the other two). A `Writer` whose names = painting's corrections ∪ `branch.creator_names`.
- Card kinds (id `<kind>::<key>`), in this group order, a card and its reverse never side by side:
  - `photos` module: `photo-photographer` (photo → photographer; details: title, date, movement), `photo-title` (photo → title; details: photographer, context, key point), `photo-date` (photo → year; details: title, photographer), then last `photo-recall` (title and photographer → the photo, in `back_images`, with no image on the front).
  - `photographers` module: `photographer-origin` (country, dates, movement), `photographer-works` (2 or 3 of their photos in `back_images`), `photographer-anecdote`, `photo-style` (training photo → photographer; details: clues from `styles`), `photo-pair` (two images, `second_image`).
  - Tags: `photo-kind::art` or `photo-kind::history` on a photo's cards; `movement::<movement>`.
- Texts fr / en: `who_photographed` « Qui a pris cette photo ? » / “Who took this photograph?”; `what_photo` « Quelle est cette photo ? » / “Which photograph is this?”; `photo_date` « De quand date cette photo ? » / “When was this photograph taken?”; `photo_recall` « {title} — {photographer} : à quoi ressemble cette photo ? » / “{title} — {photographer}: what does this photograph look like?”; `photographer_origin` « {name} : de quel pays, et quand ? » / “{name}: which country, and when?”; `photographer_works` « {name} : quelles photos phares ? » / “{name}: which major photographs?”; `photographer_anecdote` « Quel photographe ? {text} » / “Which photographer? {text}”; `photo_style` « Photo moins connue : qui l'a prise ? » / “A less famous photograph: who took it?”; `photo_pair` « {a} ou {b} : qui a pris chacune ? » / “{a} or {b}: who took each?”; `context` « Contexte : {value} » / “Context: {value}”.

- [ ] **Step 1: Write the failing tests** (with `PHOTO_BRANCH` and a small catalogue):
  - `test_each_photo_has_four_cards`: ids `photo-photographer::Q10`, `photo-title::Q10`, `photo-date::Q10`, `photo-recall::Q10`; `branch == "photo"`, `module == "photos"`; `photo-recall` has no `image` and has `back_images`.
  - `test_photo_card_and_its_reverse_are_not_neighbours`: in the returned list, no `photo-title::X` is followed by `photo-recall::X`, and all the `photo-recall` cards come after the `photo-title` cards.
  - `test_photographer_cards`: `photographer-origin::Q20` gives country and dates; `photographer-works::Q20` has 2 or 3 `back_images`.
  - `test_style_and_pair_cards`.
  - `test_photo_tags`: `photo-kind::history` on the cards of the history photo.
  - `test_photo_texts_in_both_languages`: all the new keys exist in both editions.
- [ ] **Step 2: Run** `uv run --frozen pytest tests/test_photo.py -v` → FAIL.
- [ ] **Step 3: Implement** `photo_cards` and the texts.
- [ ] **Step 4: Run** → PASS; `make check` → passes.
- [ ] **Step 5: Commit** `git commit -m "Generate the famous-photograph and photographer cards"`.

### Task 6: Photography "Movements" and "Chronology" cards

**Files:**
- Modify: `src/art_history/photo.py`, `src/art_history/locales.py`
- Test: `tests/test_photo.py`

**Interfaces:**
- Consumes: `photo_cards` (task 5), whose list it completes.
- Produces, the branch's `movements` then `chronology` modules, grouped by kind:
  - `photo-movement-period` (movement → period and place; detail « Peinture : {mouvement} » when `painting` is given), `photo-movement-traits`, `photo-movement-figures`, `photo-movement-emblem` (emblem photo → movement). A kind is produced only if its field is filled in.
  - `photo-event-year`, `photo-year-event` (the reverse, last).
- Texts: `painting_link` « Peinture : {value} » / “Painting: {value}”; `photo_movement_figures` « {name} : quelles figures ? » / “{name}: who are its leading figures?”; `photo_movement_emblem` « À quel courant appartient cette photo ? » / “Which movement does this photograph belong to?”; `photo_year_event` « {place}, {year} : quel événement marque la photographie ? » / “{place}, {year}: what event marks photography?”. `movement_period`, `movement_traits`, `event_year` are reused.

- [ ] **Step 1: Write the failing tests**: `test_photo_movement_cards` (4 kinds for `surrealisme-photo`, including the detail `Peinture : Surréalisme`); `test_movement_without_traits_has_no_traits_card`; `test_photo_event_cards_reverse_last`; `test_painting_cards_untouched_by_painting_link`: the painting cards generated with and without the photography branch are identical.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** → PASS; `make check` → passes.
- [ ] **Step 5: Commit** `git commit -m "Generate the photography movement and chronology cards"`.

### Task 7: Wire photography into fetch, validate and build

**Files:**
- Modify: `src/art_history/cli.py`, `src/art_history/catalog.py` (annotations and docstring only if needed)
- Test: `tests/test_photo.py`

**Interfaces:**
- Consumes: `load_photo` (task 3), `photo_cards` (tasks 5-6).
- Produces: in `cli.main`, `photo = load_photo(root, {m.id for l in levels for m in l.movements})`; `sources = [*levels, photo] if photo else levels` passed to `catalog.fetch`; `listed` includes `photo.all_works`; each edition's cards = `generate(levels, …) + photo_cards(photo, …)`; a photo that would also be a painting work is rejected ("a work appears in painting and photography"); `check_shared_creators(levels, photo, catalog) -> None` raises `ValueError` if `photo.creator_names` corrects a creator present on the painting side (creators of the painting works and `key_painters`).

- [ ] **Step 1: Write the failing tests**:
  - `test_fetch_keeps_photos_and_existing_entries`: `catalog.fetch([level, photo], …, previous=CATALOG)` with `wikidata` and `media` replaced by test doubles (`monkeypatch`) → the entries of `previous` are identical, and the photos are in the result.
  - `test_photo_cannot_rename_a_painting_creator`: `creator_names` on `Q2` (a painter in `CATALOG`) → `ValueError`.
  - `test_photo_cannot_be_a_painting_work`.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** `make check` → passes; `make build && make compare` → `6670 notes inchangées, 0 nouvelles` (no `data/photo-1.yml` yet).
- [ ] **Step 5: Commit** `git commit -m "Wire the photography branch into fetch, validate and build"`.

### Task 8: The « Photographie · 1 · Incontournables » selection

**Files:**
- Create: `data/photo-1.yml` (comment header on the model of `data/level-1.yml`)
- Modify: `data/catalog.yml` (by `make fetch` only)
- Test: `tests/test_photo.py`

Volumes and balances from the spec (5.4): ≈ 150 photos, half `art`, half `history`, each with an identified photographer and a Wikidata item; ≈ 40 photographers with country and anecdote; ≈ 60 training photos (3 to 5 for ≈ 15 photographers); ≈ 6 pairs (Cartier-Bresson / Doisneau, Weston / Adams, Avedon / Penn, Brassaï / Kertész…); ≈ 12 movements with traits, figures, emblem and a link to painting when there is one; ≈ 15 milestones. Periods from the 1820s to today; no more than a third of photos from the United States; no more than a quarter of war photos. No institution image without a photographer (*Pale Blue Dot*).

- [ ] **Step 1: Write the failing test** `test_photo_selection_is_balanced` (on the real data): between 140 and 170 photos; `art` and `history` each between 45 % and 55 %; at least 35 photographers; each photographer has `country`; at least 50 training photos; at least 10 complete movements (traits, figures, emblem); at least 12 events; each photo has a date ≥ 1826.
- [ ] **Step 2: Run** → FAIL (no file).
- [ ] **Step 3: Write `data/photo-1.yml`**, photo by photo, checking each one's Wikidata id (title and author on Wikidata).
- [ ] **Step 4: Fetch.** `make fetch 2>&1 | tee build/fetch-photo.log`. Run it again as long as some photos are "postponed". For each "no image", find the file on the English Wikipedia (or Commons) and add it as `image:`; run again.
- [ ] **Step 5: Verify the catalog.** Compare `data/catalog.yml` with `git show HEAD:data/catalog.yml`: 0 existing entries modified or removed, only photos and photographers added.
- [ ] **Step 6: Run** `make check` → passes; `make build && make compare` → `6670 notes inchangées, ≈ 1000 nouvelles` (fr and en), no problem.
- [ ] **Step 7: Visual check.** Open `build/preview` and look at 20 photo cards at random (correct image, texts, no duplicate).
- [ ] **Step 8: Commit** `git commit -m "Select the photography essentials: N photographs, M photographers"`.

### Task 9: Documentation, publishing and Anki settings

**Files:**
- Create: `docs/photo-1.md` (one table per movement, on the model of `docs/niveau-3.md`)
- Modify: `docs/ROADMAP.md` ("Branches" section: Painting, Photography ✅, Architecture as a planned separate deck), `README.md`

- [ ] **Step 1: Write the documentation** and check it against the real numbers from the build.
- [ ] **Step 2: Run** `make check && make build && make compare` → passes; `make publish-media` then `make verify-media` → all images served.
- [ ] **Step 3: Commit** `git commit -m "Document the photography branch"`.
- [ ] **Step 4: Publish, with Nayan's go-ahead.** Ask him for the push. Once he agrees: `git push`, follow the CI until "Publish to engrami.app".
- [ ] **Step 5: Anki.** Outils › Engrami › Vérifier › Appliquer (Tools › Engrami › Check › Apply; expected: ≈ 1,000 new, 0 retired). Through AnkiConnect: the 4 photography modules on preset 1797412717745 (« 1 nouvelle/jour », 1 new per day); `Histoire de l'art::Photographie` and `…::Photographie::1 · Incontournables` on 1798020796888 (« niveaux », levels), whose new-card limit goes to 28. Check: 6,670 painting cards still under `Peinture`, the cards already seen and their reviews unchanged, no duplicate deck.
