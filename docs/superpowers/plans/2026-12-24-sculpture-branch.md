# Sculpture branch — implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a third branch to the « Histoire de l'art » (Art history) deck, « Sculpture · 1 ·
Incontournables » (Sculpture · 1 · Essentials): ≈ 150 famous sculptures from the whole world
(≈ 100 West, ≈ 50 rest of the world), ≈ 35 sculptors, movements and civilisations, chronology.
Nothing changes for the published cards.

**Architecture:** A separate module, `src/art_history/sculpture.py`, on the model of
`photo.py`: selection (`data/sculpture-1.yml`), validation, cards. It shares the catalogue,
`make fetch`, the images, the build, `make compare` and the publishing. What is new and
specific to sculpture: a work with no known author is tied to a civilisation and gets the
« D'où et de quand vient-elle ? » card ("Where and when does it come from?") instead of
« Qui l'a sculptée ? » ("Who sculpted it?").

**Tech Stack:** Python 3.13, uv (`uv run --frozen`), pydantic, PyYAML, genanki, pytest, ruff.

**Spec:** `docs/superpowers/specs/2026-12-24-sculpture-branch-design.md`

## Global Constraints

- Never rename or reuse a card id (`<kind>::<id>`), a movement id, the namespaces (`art-history-v1`, `art-history-v1-en`), the model ids (1725505381, 1849109135), the existing deck ids, the Engrami deck id (`art-history`).
- No published card (painting, photography) changes its fields, tags or deck: `make compare COMPARE_ARGS="--new-tag branch::sculpture"` must say « 0 modifiées, 0 retirées » (0 modified, 0 retired), and only `branch::sculpture` notes are new.
- `data/catalog.yml` is never edited by hand. 0 existing entries change after `make fetch`.
- Every editorial text exists in French and English. The repository's French typography (straight apostrophe, « » with spaces, a space before : ; ! ?); British English.
- A work has either the "Who?" card (known author) or the "Where and when?" card (anonymous), never both.
- No card shows the same image as another card of the same level with almost the same answer. No image where the title or the author's name can be read.
- Gender agreement (`feminine: true` → « née », « sculptrice », the French feminine forms); uncertain dates with « v. » / "c."; dates before the Common Era « v. 190 av. J.-C. » / "c. 190 BC"; centuries « XIIe–XVe s. » / "12th–15th c.".
- No image in the deck repository. Images go into `../anki-deck-art-history-media` (`make publish-media`), never renamed or deleted. Image rights ignored (Nayan's choice).
- Pushing `main` publishes on engrami.app: **no push (deck or images) without Nayan's explicit go-ahead**. Before acting in his Anki, tell him exactly what will be done.
- Commits are authored by Nayan Chauveau <47757645+NayanChauveau@users.noreply.github.com>, with no Claude co-author line and no "Generated with Claude Code" line.

## Review Focus

1. **Dates before the Common Era and centuries** (« v. 2500 av. J.-C. », « IVe s. ») display correctly in French and English and sort in the right order (negative years) → tests in task 1 (`format_date`) and task 4 (chronology order).
2. **An anonymous work for which Wikidata still gives an author** (traditional attribution), or the reverse: the selection decides, never Wikidata alone → tests in task 1 (`is_anonymous`) and task 5 (catalogue check).
3. **A sculptor who is already a painter in painting** (Michelangelo, Degas, Picasso): no duplicate "country, dates" or anecdote card, and their name is not renamed → tests in tasks 3 and 5.
4. **The same image shown by two cards of the level with almost the same answer** (famous work and training work, emblem) → tests in task 1 (validation) and task 3.
5. **A work already present in another branch** (a sculpture cited in painting or photography) → test in task 5 (`check_distinct_works` over three branches).

---

### Task 1: The sculpture selection and its validation

**Files:**
- Create: `src/art_history/sculpture.py` (models and loading only in this task)
- Test: `tests/test_sculpture.py`

**Interfaces:**
- Consumes: `Strict`, `QID`, `Label`, `Labels`, `Event`, `Person`, `TrainingWork`, `Pair` from `art_history.selection`.
- Produces:
  - `SculptureMovement(Strict)`: `id: str`, `kind: Literal["movement", "civilisation"]`, `name: Label`, `period: tuple[int, int]` (years, negative before the Common Era), `place: Label`, `traits: Labels | None`, `figures: list[Label] = []` (empty for a civilisation), `emblem: QID | None`, `painting: str | None` (the painting movement that echoes it).
  - `Sculptor(Person)`: `name: str` (reminder), `movement: str`, `country: Label | None`, `anecdote: Label | None`, `highlights: list[QID] = []`.
  - `Sculpture(Strict)`: `id: QID`, `title: Label`, `year: int`, `year_end: int | None = None`, `circa: bool = False`, `century: bool = False` (shown in centuries), `copy: Label | None = None` (« copie romaine », Roman copy), `movement: str`, `region: Literal["west", "africa", "asia", "americas"]`, `origin: Label | None = None` (civilisation and region shown, required for an anonymous work), `anonymous: bool = False`, `attributed: bool = False` (« attribué à », attributed to), `sculptor_name: Label | None = None`, `place: Label` (where it is held, or the site), `note: Label`, `image: str | None = None`, `title_on_image: bool = False`.
  - `SculptureBranch(Strict)`: `level: Literal[1]`, `movements`, `events: list[Event] = []`, `sculptors: dict[QID, Sculptor]`, `creator_names: dict[QID, Label] = {}`, `styles: dict[QID, Label] = {}`, `sculptures: list[Sculpture]`, `training: list[TrainingWork] = []`, `pairs: list[Pair] = []`; properties `all_works` and `key_painters` like `PhotoBranch`.
  - `load_sculpture(root: Path, other_movements: set[str]) -> SculptureBranch | None` (reads `data/sculpture-1.yml`; validation context `other_movements` = painting + photography movement ids).
  - `format_date(year: int, end: int | None, circa: bool, century: bool, lang: str) -> str`.

- [ ] **Step 1: Write the failing tests** in `tests/test_sculpture.py`, with a small selection as a dict:
  - `test_format_date`: `format_date(1504, None, False, False, "fr") == "1504"`; `(-190, None, True, False, "fr") == "v. 190 av. J.-C."`; `(-190, None, True, False, "en") == "c. 190 BC"`; `(1100, 1499, False, True, "fr") == "XIIe–XVe s."`; `(1100, 1499, False, True, "en") == "12th–15th c."`; `(-450, -440, True, False, "fr") == "v. 450–440 av. J.-C."`; `(-30, 14, False, False, "fr") == "30 av. J.-C.–14 apr. J.-C."`.
  - `test_valid_selection_loads`.
  - Rejections (each `pytest.raises(ValidationError)`): `test_movement_ids_must_not_reuse_other_branches` (id present in `other_movements`), `test_civilisation_has_no_figures`, `test_anonymous_needs_origin_and_civilisation` (`anonymous: true` without `origin`, or tied to a `kind: movement`), `test_anonymous_cannot_name_a_sculptor` (`anonymous` with `sculptor_name` or `attributed`), `test_emblem_inside_period` (emblem dated outside `period`), `test_training_is_not_a_famous_work` (same QID in `sculptures` and `training`), `test_sculptor_highlights_are_his_works` (a highlight missing from the works), `test_titles_unique_per_language`, `test_pair_needs_two_sculptors`, `test_events_distinct`.
- [ ] **Step 2: Run** `uv run --frozen pytest tests/test_sculpture.py -v` → FAIL (`ModuleNotFoundError`).
- [ ] **Step 3: Implement** the models, the `references_resolve` validator (on the model of `PhotoBranch.references_resolve`, plus the rules above), `load_sculpture` and `format_date` (centuries in Roman numerals in French, English ordinals; « av. J.-C. » / "BC" on both ends only if both are before the Common Era; « apr. J.-C. » / "AD" only when a range crosses year 1).
- [ ] **Step 4: Run** `uv run --frozen pytest tests/test_sculpture.py -v` → PASS; `make check` → passes.
- [ ] **Step 5: Commit** `git commit -m "Add the sculpture selection model and its validation"`.

### Task 2: The branch's decks, ids and tags

**Files:**
- Modify: `src/art_history/locales.py`, `src/art_history/deck.py`
- Test: `tests/test_cards.py`, `tests/test_sculpture.py`

**Interfaces:**
- Consumes: `Card.branch` (`"painting"` by default, `"photo"`).
- Produces: `SCULPTURE_MODULES = ("sculptures", "sculptors", "civilisations", "chronology")` in `locales.py`; deck keys `sculpture-1/<module>` with 8 fresh ids (4 fr, 4 en), distinct from all existing ids; texts `branch_sculpture` (« Sculpture » / "Sculpture"), `sculpture_level_1` (« 1 · Incontournables » / "1 · Essentials"), `sculptures` (« Sculptures célèbres » / "Famous sculptures"), `sculptors` (« Sculpteurs » / "Sculptors"), `civilisations` (« Courants et civilisations » / "Movements and civilisations"); `chronology` already exists. `deck_key`, `subdeck_name` and `tags` handle `branch == "sculpture"`: tags `level::sculpture-1` and `branch::sculpture`.
- The deck description mentions sculpture next to painting and photography (fr and en).

- [ ] **Step 1: Write the failing tests**:
  - `test_sculpture_deck_names`: `subdeck_name("sculpture-1/civilisations", FR) == "Sculpture::1 · Incontournables::Courants et civilisations"`; en `"Sculpture::1 · Essentials::Movements and civilisations"`; the same for the other three modules.
  - `test_sculpture_tags`: a `Card(branch="sculpture", level=1, …)` carries `level::sculpture-1` and `branch::sculpture`, never `level::1`.
  - `test_all_deck_ids_distinct` (all branches, both editions) and `test_fr_en_text_keys_identical` (they may already exist: extend them).
  - `test_painting_and_photo_tags_unchanged`: the tags of a painting card and of a photography card stay exactly as they are today.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement** in `locales.py` and `deck.py`.
- [ ] **Step 4: Run** `make check` → PASS; `make build && make compare` → « 0 modifiées, 0 retirées, 0 nouvelles » (0 modified, 0 retired, 0 new: no sculpture card yet).
- [ ] **Step 5: Commit** `git commit -m "Add the sculpture decks, ids and tags"`.

### Task 3: "Famous sculptures" and "Sculptors" cards

**Files:**
- Modify: `src/art_history/sculpture.py`, `src/art_history/locales.py`
- Test: `tests/test_sculpture.py`

**Interfaces:**
- Consumes: Task 1 models, `format_date`; Task 2 modules; `Writer` (`name`, `lifespan`, `people`, `names`) and `image_of` from `cards.py`.
- Produces: `sculpture_cards(branch: SculptureBranch, catalog: Catalog, edition: Edition, painting_levels: list[Level], photo: PhotoBranch | None) -> list[Card]` (modules in order: sculptures, sculptors, civilisations, chronology; the last two in task 4), and `sculptor_of(s: Sculpture, w: Writer) -> str` (« attribué à » when `attributed`).
- Card kinds (ids `<kind>::<QID>`):
  - `sculpture-sculptor` (non-anonymous work): image, « Qui a sculpté cette œuvre ? » → author; details: title, date, place.
  - `sculpture-origin` (anonymous work): image, « D'où et de quand vient cette œuvre ? » → `origin`, date; details: title, place.
  - `sculpture-title`: image, « Quelle est cette œuvre ? » → title; details: the "key point" note (skipped if `title_on_image`).
  - `sculpture-date`: image, « De quand date cette œuvre ? » → date (with `copy` if there is one).
  - `sculpture-recall`: « {titre} — {auteur ou origine} : à quoi ressemble cette œuvre ? » → the image as the answer.
  - `sculptor-origin`, `sculptor-anecdote`: only for a sculptor who **is not** a painting creator (neither a key painter of a level nor the creator of a painting work in the catalogue).
  - `sculptor-works`: 2 or 3 major works, `highlights` first, as images.
  - `sculpture-style` (training work): « Autre œuvre : qui l'a sculptée ? » → sculptor; details: the style (`styles`).
  - `sculpture-pair`: two training works → who made each one, and the clue.

- [ ] **Step 1: Write the failing tests**:
  - `test_known_author_gets_who_card_only` and `test_anonymous_gets_origin_card_only`: never both `sculpture-sculptor` and `sculpture-origin` for the same QID.
  - `test_attributed_shows_attribue_a`: fr « attribué à Phidias », en "attributed to Phidias".
  - `test_bc_date_on_card`: the `sculpture-date` card of a work with `year: -190, circa: true` answers « v. 190 av. J.-C. ».
  - `test_painter_sculptor_has_no_origin_or_anecdote`: a sculptor who is a key painter of a painting level has neither `sculptor-origin` nor `sculptor-anecdote`, but has `sculptor-works`.
  - `test_feminine_sculptor`: « née en » for a living woman sculptor.
  - `test_recall_answer_is_the_image`.
  - `test_title_on_image_skips_title_card`.
  - `test_no_card_and_reverse_adjacent`: `sculpture-title` and `sculpture-recall` of the same work never follow each other (same rule as photography).
  - `test_no_image_twice_with_same_answer`: on the output of the small selection, two cards of the level that show the same image have different answers.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement** (on the model of `photos_cards`, `photographers_cards`, `style_photo_cards`), fr/en texts in `locales.py`.
- [ ] **Step 4: Run** `uv run --frozen pytest tests/test_sculpture.py -v` → PASS; `make check` → passes.
- [ ] **Step 5: Commit** `git commit -m "Generate the famous sculpture and sculptor cards"`.

### Task 4: "Movements and civilisations" and "Chronology" cards

**Files:**
- Modify: `src/art_history/sculpture.py`, `src/art_history/locales.py`
- Test: `tests/test_sculpture.py`

**Interfaces:**
- Consumes: Task 3 `sculpture_cards` (adds the last two modules).
- Produces: cards `sculpture-movement-period`, `sculpture-movement-traits`, `sculpture-movement-figures` (only `kind: movement`), `sculpture-movement-emblem`, `sculpture-event-year`, `sculpture-year-event`. Distinct questions for movement and civilisation (« {nom} : quelle période, où ? » works for both; the emblem: « À quel courant ou civilisation appartient cette œuvre ? »). The link to a painting movement appears only on the sculpture cards.

- [ ] **Step 1: Write the failing tests**:
  - `test_civilisation_has_no_figures_card`.
  - `test_period_with_bc_years`: a period `(-3100, -30)` displays « 3100–30 av. J.-C. » / "3100–30 BC"; `(1880, 1917)` displays « 1880–1917 ».
  - `test_chronology_sorted_by_year` (negative years included).
  - `test_year_event_not_same_front_as_painting`: a sculpture event with the same year and the same place as a painting event is rejected by validation (context `painting_events`), so that no « {lieu}, {année} : … ? » card exists twice.
  - `test_painting_cards_unchanged`: the painting cards generated are identical with and without the sculpture branch.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** → PASS; `make check` → passes.
- [ ] **Step 5: Commit** `git commit -m "Generate the sculpture movement, civilisation and chronology cards"`.

### Task 5: Wire sculpture into fetch, validate and build

**Files:**
- Modify: `src/art_history/cli.py`, `src/art_history/sculpture.py`, `src/art_history/photo.py` (only if `check_distinct_works` / `check_shared_creators` are generalised there; otherwise sister functions in `sculpture.py`), `Makefile` and README (compare command documented)
- Test: `tests/test_sculpture.py`

**Interfaces:**
- Consumes: `load_sculpture`, `sculpture_cards`.
- Produces: `check_distinct_works_across(branches: list) -> None` (no QID in two branches among painting, photography, sculpture) and `check_sculpture_creators(levels, photo, sculpture, catalog) -> None` (sculpture does not rename a painting or photography creator; a non-anonymous work has an author, from the catalogue or `sculptor_name`; an anonymous work does not get one from Wikidata unless the selection accepts it: if the catalogue gives an author to an `anonymous` work, error; a training work is indeed by the stated sculptor).
- `make fetch` already reads P170 and P18: nothing to change on the `catalog.py` side, unless a test shows that a famous sculpture has its author only in another property (say so in the report before adding anything).

- [ ] **Step 1: Write the failing tests**:
  - `test_work_in_two_branches_is_refused` (painting/sculpture and photography/sculpture).
  - `test_sculpture_cannot_rename_painting_creator`.
  - `test_anonymous_with_catalog_creator_is_refused`.
  - `test_named_work_without_author_is_refused`.
  - `test_fetch_keeps_sculptures`: the catalogue produced by `catalog.fetch` (simulated Wikidata) contains the sculpture works and keeps the existing entries identical.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement** in `cli.py`: load sculpture after photography (`other_movements` = painting + photography), add it to the `fetch` sources, to the checks, to `edition_cards`. Document the release command in the README and in the Makefile comment: `make compare COMPARE_ARGS="--new-tag branch::sculpture"`.
- [ ] **Step 4: Run** `make check`, `make build`, `make compare COMPARE_ARGS="--new-tag branch::sculpture"` → 0 problems, 0 modified, 0 retired.
- [ ] **Step 5: Commit** `git commit -m "Wire the sculpture branch into fetch, validate and build"`.

### Task 6: The « Sculpture · 1 · Incontournables » selection

**Files:**
- Create: `data/sculpture-1.yml`
- Modify: `data/catalog.yml` (by `make fetch` only)
- Test: `tests/test_sculpture.py` (`test_sculpture_selection_is_balanced`)

**Interfaces:**
- Consumes: everything above.

- [ ] **Step 1: Write the failing test** `test_sculpture_selection_is_balanced` on the real file: 140 to 160 sculptures; `region == "west"` between 90 and 110; `africa`, `asia`, `americas` each ≥ 12; 30 to 40 sculptors; no author with more than 4 famous sculptures; at least 4 women sculptors (`feminine`); 35 to 55 training works, 3 or 4 per trained sculptor; 4 to 6 pairs; 15 to 25 movements and civilisations; 12 to 18 events; at least one work per major period (Egypt, Greece, Rome, Middle Ages, Renaissance, Baroque, 19th, 20th, 21st century).
- [ ] **Step 2: Run** → FAIL (missing file).
- [ ] **Step 3: Write** `data/sculpture-1.yml` in batches, with one progress commit per batch. Each work: a checked Wikidata item (right work, right author or right civilisation), date, place, fr/en note. The sculptors: country, a true anecdote, `feminine` when needed, dates corrected with `born`/`died`/`circa_*` if Wikidata is wrong. The views: `image:` when the Wikidata image is not the best view (the whole work, from the front or three-quarters, no readable label).
- [ ] **Step 4: Run** `ART_HISTORY_SPARQL=https://query.wikidata.org/sparql make fetch`; check that `git diff data/catalog.yml` has only additions (and the header date); open **each** new image (Read on `../anki-deck-art-history-media/<file>`) and compare it with its card.
- [ ] **Step 5: Run** `make check`, `make build`, `make compare COMPARE_ARGS="--new-tag branch::sculpture"` → 0 problems; the balance test passes; pick 20 cards at random in `dist/engrami/fr/deck.json` and read them.
- [ ] **Step 6: Commit** `git commit -m "Write the sculpture essentials selection"` (+ the batch commits). Do not run `make publish-media` (it is a push).

### Task 7: Documentation, content review, publishing and Anki

**Files:**
- Create: `docs/sculpture-1.md` (on the model of `docs/photo-1.md`)
- Modify: `docs/ROADMAP.md` ("Branches" section: Sculpture ✅), `README.md` (modules, cards, tags, selection file, number of cards)

- [ ] **Step 1: Write the documentation** and check each number against the build.
- [ ] **Step 2: Content review** of all the branch's cards, fr and en (facts, language, images, duplicates, balance), like the big review of 24 December 2026; fix things in the selection and run `make check`, `make build`, `make compare` again.
- [ ] **Step 3: Commit** `git commit -m "Document the sculpture branch"`.
- [ ] **Step 4: Publish, with Nayan's go-ahead.** Ask him for the two pushes. Once he agrees: `make publish-media`, wait for `make verify-media` to pass, move `main` forward onto the branch, `git push`, follow the CI until "Publish to engrami.app".
- [ ] **Step 5: Anki, after telling Nayan what will be done.** AnkiConnect snapshot before (decks, presets, cards seen and their reviews); Outils › Engrami › Vérifier (Tools › Engrami › Check), then Appliquer (Apply); sculpture modules on preset 1797412717745 (« 1 nouvelle/jour », 1 new per day); `Histoire de l'art::Sculpture` and `…::Sculpture::1 · Incontournables` on 1798020796888 (« niveaux », levels), whose limit goes from 28 to 32; snapshot after: painting and photography cards intact, reviews unchanged, no duplicate deck.
