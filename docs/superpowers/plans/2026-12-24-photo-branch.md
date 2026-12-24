# Branche Photographie — plan de mise en œuvre

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ranger la peinture sous « Peinture » sans rien changer aux cartes publiées, puis
ajouter une branche « Photographie · 1 · Incontournables » (≈ 150 photos célèbres, ≈ 40
photographes, courants, chronologie) au même deck.

**Architecture:** Un garde-fou d'abord : une commande qui compare le `deck.json` produit à celui
du dernier commit publié et refuse toute modification d'une note existante. Ensuite le
renommage des sous-decks (texte seulement). La photo vit dans un module à elle
(`src/art_history/photo.py` : sélection, validation, cartes) ; elle partage le catalogue, la
récupération des données, les images, le build et la publication.

**Tech Stack:** Python 3.13, uv (`uv run --frozen`), pydantic, PyYAML, genanki, pytest, ruff.

**Spec:** `docs/superpowers/specs/2026-12-24-photo-branch-design.md`

## Global Constraints

- Ne jamais renommer ni réutiliser un id de carte (`<kind>::<id>`), un id de mouvement, les espaces de noms (`art-history-v1`, `art-history-v1-en`), les ids de modèle (1725505381, 1849109135), les ids de deck existants, l'id du deck Engrami (`art-history`).
- Aucune carte de peinture ne change de champs ni de tags ; seul son chemin de deck change (préfixe `Peinture::` en français, `Painting::` en anglais).
- Les noms français produits sont exactement ceux de l'Anki de Nayan (liste dans la tâche 2), caractère pour caractère.
- `data/catalog.yml` n'est jamais édité à la main ; 0 entrée existante ne change après `make fetch`.
- Chaque texte éditorial existe en français et en anglais.
- Pas d'image dans le dépôt du deck ; les images vont dans `../anki-deck-art-history-media` (`make publish-media`), jamais renommées ni supprimées.
- Pousser `main` publie sur engrami.app : **aucun push sans le feu vert explicite de Nayan**, et jamais avant que `make compare` passe.
- Les commits finissent par `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

1. **Une seule différence de nom de deck** (« · », apostrophe typographique, accent) recrée des decks en double dans l'Anki de Nayan → la tâche 2 compare les noms à la liste exacte de son Anki.
2. **Le build de référence** doit tourner avec le code de l'ancien commit, pas avec le code courant installé en mode éditable → la tâche 1 le teste en vérifiant que la référence garde les anciens noms de decks.
3. **Une photo ou un photographe déjà présent en peinture** (Hockney…) : la sélection photo ne doit pas modifier son nom ni son entrée → test de la tâche 7.
4. **`make fetch` ne doit pas oublier les photos** (le catalogue ne garde que les œuvres listées) ni toucher aux entrées existantes → test de la tâche 7.
5. **Une carte et son inverse introduites l'une après l'autre** (photo → titre puis titre → photo) → test d'ordre de la tâche 5.

---

### Task 1: Le garde-fou `make compare`

**Files:**
- Create: `src/art_history/compare.py`
- Modify: `src/art_history/cli.py` (commande `compare`), `Makefile` (cibles `baseline` et `compare`)
- Test: `tests/test_compare.py`

**Interfaces:**
- Produces: `compare(old: dict, new: dict, prefix: str) -> list[str]` — liste des problèmes, vide si tout va bien. `old` et `new` sont deux `deck.json` chargés ; `prefix` est le préfixe de chemin attendu pour les notes existantes (`"Peinture::"` ou `"Painting::"`, ou `""` quand aucun renommage n'est en cours).
- Règles : chaque note de `old` (par `guid`) existe dans `new` avec `fields`, `tags` et `notetype` identiques, et `new.deck == prefix + old.deck` ; les notes nouvelles de `new` doivent toutes porter le tag `branch::photo` ; `notetypes` identiques à l'octet près ; `deck.id` identique.

- [ ] **Step 1: Write the failing tests** dans `tests/test_compare.py`, avec deux mini `deck.json` construits en dict :
  - `test_identical_decks_pass` : `compare(d, d, "") == []`
  - `test_expected_rename_passes` : note `deck: "1 · Incontournables::Style"` → `"Peinture::1 · Incontournables::Style"`, `prefix="Peinture::"` → `[]`
  - `test_changed_field_fails`, `test_changed_tag_fails`, `test_removed_note_fails`, `test_unexpected_deck_fails` (`"Peinture::2 · Amateur::Style"` pour une note de niveau 1), `test_changed_notetype_fails` : chacun renvoie une liste non vide qui contient le `guid` en cause (ou `"notetypes"`).
  - `test_new_note_needs_photo_branch_tag` : une note nouvelle sans `branch::photo` → problème ; avec → `[]`.
- [ ] **Step 2: Run** `uv run --frozen pytest tests/test_compare.py -v` → FAIL (`ModuleNotFoundError: art_history.compare`).
- [ ] **Step 3: Implement** `compare()` dans `src/art_history/compare.py`, puis la commande `art-history compare --baseline <dir> --prefix-fr <p> --prefix-en <p>` dans `cli.py` : lit `<dir>/<lang>/deck.json` et `dist/engrami/<lang>/deck.json`, affiche chaque problème, sort en erreur (code 1) s'il y en a, sinon affiche `Comparaison réussie : N notes inchangées, M nouvelles (fr)…`.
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
  `COMPARE_ARGS ?= --prefix-fr Peinture:: --prefix-en Painting::` (valeur par défaut après la tâche 2 ; avant elle, passer `COMPARE_ARGS="--prefix-fr '' --prefix-en ''"`).
- [ ] **Step 5: Verify the baseline uses the old code.** `make baseline REF=e7616c2` puis `python3 -c "import json;d=json.load(open('build/baseline/engrami/fr/deck.json'));print(len(d['notes']), d['notes'][0]['deck'])"` → `6670 1 · Incontournables::…` (sans `Peinture::`). Puis `make build && make compare COMPARE_ARGS="--prefix-fr '' --prefix-en ''"` → `Comparaison réussie : 6670 notes inchangées, 0 nouvelles` pour fr et en.
- [ ] **Step 6: Run** `make check` → `Contrôles réussis`.
- [ ] **Step 7: Commit** `git commit -m "Add make compare: refuse any change to a published note"`.

### Task 2: Ranger la peinture sous « Peinture »

**Files:**
- Modify: `src/art_history/deck.py` (`subdeck_name`), `src/art_history/locales.py` (textes)
- Test: `tests/test_cards.py` (`test_subdecks_nest_module_in_level` remplacé)

**Interfaces:**
- Produces: `subdeck_name(key, edition)` rend `"<branche>::<niveau>::<module>"` ; pour une clé de peinture (`"1/works"`), la branche est `edition.text["branch_painting"]`. La tâche 4 étend la même fonction aux clés `photo-1/…`.
- Textes ajoutés : fr `"branch_painting": "Peinture"`, en `"branch_painting": "Painting"`. Les descriptions deviennent : fr « Histoire de l'art par branches et par niveaux : la peinture, des incontournables à l'amateur éclairé, de Giotto au pop art ; la photographie, ses photos célèbres et ses photographes. » ; en « Art history by branches and levels: painting, from the essentials to the connoisseur, from Giotto to Pop Art; photography, its famous photographs and its photographers. »

- [ ] **Step 1: Write the failing test** `test_painting_decks_match_nayans_anki` : pour chaque clé de `EDITIONS["fr"].deck_ids` sans `photo-`, `"Histoire de l'art::" + subdeck_name(key, fr)` appartient à cet ensemble exact (copié de son Anki le 2026-12-24) :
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
  et l'ensemble produit est égal à `INSTALLED` (24 noms). Plus : `subdeck_name("1/movements", EDITIONS["en"]) == "Painting::1 · Essentials::Movements"`.
- [ ] **Step 2: Run** `uv run --frozen pytest tests/test_cards.py -k subdeck -v` → FAIL.
- [ ] **Step 3: Implement** dans `subdeck_name` et `locales.py`.
- [ ] **Step 4: Run** `make check` → réussi ; `make build && make compare` (préfixes par défaut) → `Comparaison réussie : 6670 notes inchangées, 0 nouvelles` (fr et en).
- [ ] **Step 5: Commit** `git commit -m "Nest the painting levels under a Peinture subdeck, ids unchanged"`.
- [ ] **Step 6: Publier l'étape 0, avec le feu vert de Nayan.** Lui demander le push ; après accord : `git push`, suivre la CI (`gh run watch`), puis dans Anki : Outils › Engrami › Vérifier › Appliquer. Attendu : « 0 new, 0 updated, 0 retired » (seuls les noms de decks et la description changent, et Engrami ne déplace pas les notes installées). Vérifier par AnkiConnect (lecture seule) qu'il n'existe aucun deck `Histoire de l'art::1 · Incontournables` et que les 6 670 cartes sont toujours sous `Histoire de l'art::Peinture`.

### Task 3: La sélection photo et sa validation

**Files:**
- Create: `src/art_history/photo.py`
- Test: `tests/test_photo.py`

**Interfaces:**
- Consumes: `Strict`, `Label`, `Labels`, `QID`, `Event`, `TrainingWork`, `Pair` de `selection.py`.
- Produces (dans `photo.py`) :
  - `PhotoMovement(Strict)` : `id: str`, `name: Label`, `period: tuple[int, int]`, `place: Label`, `traits: Labels | None = None` (3 exactement), `figures: list[Label] = []` (3 au plus), `emblem: QID | None = None` (une photo de ce courant), `painting: str | None = None` (id d'un mouvement de peinture).
  - `Photographer(Strict)` : `name: str` (rappel), `movement: str`, `country: Label | None = None`, `anecdote: Label | None = None`.
  - `Photo(Strict)` : `id: QID`, `title: Label`, `date: str`, `circa: bool = False`, `movement: str`, `kind: Literal["art", "history"]`, `context: Label`, `note: Label`, `photographer_name: Label | None = None`, `image: str | None = None` ; propriété `start -> int` comme `Work`.
  - `PhotoBranch(Strict)` : `level: int`, `movements: list[PhotoMovement]`, `events: list[Event] = []`, `photographers: dict[QID, Photographer]`, `creator_names: dict[QID, Label] = {}`, `styles: dict[QID, Label] = {}`, `photos: list[Photo]`, `training: list[TrainingWork] = []` (le champ `painter` y désigne le photographe), `pairs: list[Pair] = []` ; propriétés `all_works -> list` (`photos + training`) et `key_painters -> dict` (= `photographers`), pour que `catalog.fetch` les traite comme un niveau.
  - `load_photo(root: Path, painting_movements: set[str]) -> PhotoBranch | None` : lit `data/photo-1.yml` s'il existe.
- Validation (`model_validator`, contexte `painting_movements`) : ids de courants uniques et **disjoints** des mouvements de peinture ; photos, photographes et entraînement rattachés à un courant de la photo ; `painting` ∈ mouvements de peinture ; emblème = photo du même courant ; 3 traits ; ≤ 3 figures ; ids de photos uniques, aucune à la fois photo et entraînement ; entraînement → photographe présent dans `styles` ; paires = deux photos d'entraînement de deux photographes ; événements à ids et années distincts.

- [ ] **Step 1: Write the failing tests** dans `tests/test_photo.py`, avec une petite sélection en dict (`PHOTO_BRANCH`) : un courant `humaniste` (`painting: None`), un courant `surrealisme-photo` (`painting: "surrealisme"`), deux photos (`kind: "art"` et `"history"`), un photographe, deux photos d'entraînement, une paire.
  - `test_valid_branch_loads`
  - `test_movement_id_must_not_reuse_a_painting_movement` (`id: "surrealisme"` → `ValidationError`)
  - `test_painting_link_must_exist` (`painting: "inconnu"` → erreur)
  - `test_photo_needs_a_photo_movement` (`movement: "impressionnisme"` → erreur)
  - `test_kind_is_art_or_history` (`kind: "sport"` → erreur)
  - `test_emblem_traits_figures_pairs_are_checked` (un cas d'erreur chacun)
  - `test_load_photo_without_file_returns_none(tmp_path)`
- [ ] **Step 2: Run** `uv run --frozen pytest tests/test_photo.py -v` → FAIL (`ModuleNotFoundError`).
- [ ] **Step 3: Implement** les modèles, le validateur et `load_photo` dans `photo.py`.
- [ ] **Step 4: Run** `uv run --frozen pytest tests/test_photo.py -v` → PASS ; `make check` → réussi.
- [ ] **Step 5: Commit** `git commit -m "Add the photography selection model and its validation"`.

### Task 4: Decks, ids et tags de la branche

**Files:**
- Modify: `src/art_history/cards.py` (`Card.branch`), `src/art_history/deck.py` (`deck_key`, `subdeck_name`, `tags`), `src/art_history/locales.py`
- Test: `tests/test_cards.py`

**Interfaces:**
- Produces:
  - `Card.branch: str = "painting"` (dernier champ, avec défaut : aucune carte de peinture ne change).
  - `deck_key(card)` : `f"{card.level}/{card.module}"` pour la peinture (inchangé), `f"photo-{card.level}/{card.module}"` pour `branch == "photo"`.
  - `subdeck_name("photo-1/photos", fr) == "Photographie::1 · Incontournables::Photos célèbres"`.
  - `tags(card, edition)` : inchangé pour la peinture ; pour la photo, `level::photo-1` à la place de `level::1`, et `branch::photo` ajouté juste après.
  - Nouveaux `deck_ids` (fr) : `"photo-1/photos": 1319647879`, `"photo-1/photographers": 1917015188`, `"photo-1/movements": 2133962236`, `"photo-1/chronology": 1665800945` ; (en) : `"photo-1/photos": 1139744456`, `"photo-1/photographers": 1745689145`, `"photo-1/movements": 1438216669`, `"photo-1/chronology": 1081810601`.
  - Textes : fr `branch_photo: "Photographie"`, `photo_level_1: "1 · Incontournables"`, `photos: "Photos célèbres"`, `photographers: "Photographes"` ; en `branch_photo: "Photography"`, `photo_level_1: "1 · Essentials"`, `photos: "Famous photographs"`, `photographers: "Photographers"`. Les modules `movements` et `chronology` réutilisent les textes existants.
  - `PHOTO_MODULES = ("photos", "photographers", "movements", "chronology")` dans `locales.py`.

- [ ] **Step 1: Write the failing tests** : `test_photo_subdecks` (les 4 noms fr ci-dessus, et `"Photography::1 · Essentials::Famous photographs"` en anglais) ; `test_photo_tags` (une `Card(branch="photo", level=1, …)` → tags contiennent `level::photo-1` et `branch::photo`, pas `level::1`) ; `test_painting_tags_unchanged` (une carte de peinture → exactement la liste actuelle) ; `test_editions_have_distinct_identities` passe toujours avec les 8 nouveaux ids.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** `make check` → réussi ; `make build && make compare` → `6670 notes inchangées, 0 nouvelles`.
- [ ] **Step 5: Commit** `git commit -m "Add the photography decks, ids and tags"`.

### Task 5: Cartes « Photos célèbres » et « Photographes »

**Files:**
- Modify: `src/art_history/photo.py` (`photo_cards`), `src/art_history/locales.py`
- Test: `tests/test_photo.py`

**Interfaces:**
- Consumes: `Card`, `Writer`, `image_of`, `card` de `cards.py` ; `PhotoBranch` (tâche 3) ; `Card.branch` (tâche 4).
- Produces: `photo_cards(branch: PhotoBranch, catalog: Catalog, edition: Edition, painting_levels: list[Level]) -> list[Card]` — toutes les cartes de la branche (cette tâche : modules `photos` et `photographers` ; la tâche 6 ajoute les deux autres). Un `Writer` dont les noms = corrections de la peinture ∪ `branch.creator_names`.
- Types de cartes (id `<kind>::<clé>`), dans cet ordre de groupes, une carte et son inverse jamais côte à côte :
  - module `photos` : `photo-photographer` (photo → photographe ; détails : titre, date, courant), `photo-title` (photo → titre ; détails : photographe, contexte, à retenir), `photo-date` (photo → année ; détails : titre, photographe), puis en dernier `photo-recall` (titre et photographe → la photo, en `back_images`, sans image au recto).
  - module `photographers` : `photographer-origin` (pays, dates, courant), `photographer-works` (2 ou 3 photos de lui en `back_images`), `photographer-anecdote`, `photo-style` (photo d'entraînement → photographe ; détails : indices de `styles`), `photo-pair` (deux images, `second_image`).
  - Tags : `photo-kind::art` ou `photo-kind::history` sur les cartes d'une photo ; `movement::<courant>`.
- Textes fr / en : `who_photographed` « Qui a pris cette photo ? » / “Who took this photograph?” ; `what_photo` « Quelle est cette photo ? » / “Which photograph is this?” ; `photo_date` « De quand date cette photo ? » / “When was this photograph taken?” ; `photo_recall` « {title} — {photographer} : à quoi ressemble cette photo ? » / “{title} — {photographer}: what does this photograph look like?” ; `photographer_origin` « {name} : de quel pays, et quand ? » / “{name}: which country, and when?” ; `photographer_works` « {name} : quelles photos phares ? » / “{name}: which major photographs?” ; `photographer_anecdote` « Quel photographe ? {text} » / “Which photographer? {text}” ; `photo_style` « Photo moins connue : qui l'a prise ? » / “A less famous photograph: who took it?” ; `photo_pair` « {a} ou {b} : qui a pris chacune ? » / “{a} or {b}: who took each?” ; `context` « Contexte : {value} » / “Context: {value}”.

- [ ] **Step 1: Write the failing tests** (avec `PHOTO_BRANCH` et un petit catalogue) :
  - `test_each_photo_has_four_cards` : ids `photo-photographer::Q10`, `photo-title::Q10`, `photo-date::Q10`, `photo-recall::Q10` ; `branch == "photo"`, `module == "photos"` ; `photo-recall` n'a pas d'`image` et a `back_images`.
  - `test_photo_card_and_its_reverse_are_not_neighbours` : dans la liste rendue, aucun `photo-title::X` n'est suivi de `photo-recall::X`, et les `photo-recall` viennent tous après les `photo-title`.
  - `test_photographer_cards` : `photographer-origin::Q20` donne pays et dates ; `photographer-works::Q20` a 2 ou 3 `back_images`.
  - `test_style_and_pair_cards`.
  - `test_photo_tags` : `photo-kind::history` sur les cartes de la photo d'histoire.
  - `test_photo_texts_in_both_languages` : toutes les nouvelles clés existent dans les deux éditions.
- [ ] **Step 2: Run** `uv run --frozen pytest tests/test_photo.py -v` → FAIL.
- [ ] **Step 3: Implement** `photo_cards` et les textes.
- [ ] **Step 4: Run** → PASS ; `make check` → réussi.
- [ ] **Step 5: Commit** `git commit -m "Generate the famous-photograph and photographer cards"`.

### Task 6: Cartes « Mouvements » et « Chronologie » de la photo

**Files:**
- Modify: `src/art_history/photo.py`, `src/art_history/locales.py`
- Test: `tests/test_photo.py`

**Interfaces:**
- Consumes: `photo_cards` (tâche 5), dont elle complète la liste.
- Produces, modules `movements` puis `chronology` de la branche, groupés par type :
  - `photo-movement-period` (courant → période et lieu ; détail « Peinture : {mouvement} » quand `painting` est donné), `photo-movement-traits`, `photo-movement-figures`, `photo-movement-emblem` (photo emblème → courant). Un type n'est produit que si le champ est rempli.
  - `photo-event-year`, `photo-year-event` (inverse, en dernier).
- Textes : `painting_link` « Peinture : {value} » / “Painting: {value}” ; `photo_movement_figures` « {name} : quelles figures ? » / “{name}: who are its leading figures?” ; `photo_movement_emblem` « À quel courant appartient cette photo ? » / “Which movement does this photograph belong to?” ; `photo_year_event` « {place}, {year} : quel événement marque la photographie ? » / “{place}, {year}: what event marks photography?”. `movement_period`, `movement_traits`, `event_year` sont réutilisés.

- [ ] **Step 1: Write the failing tests** : `test_photo_movement_cards` (4 types pour `surrealisme-photo`, dont le détail `Peinture : Surréalisme`) ; `test_movement_without_traits_has_no_traits_card` ; `test_photo_event_cards_reverse_last` ; `test_painting_cards_untouched_by_painting_link` : les cartes de peinture générées avec et sans la branche photo sont identiques.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** → PASS ; `make check` → réussi.
- [ ] **Step 5: Commit** `git commit -m "Generate the photography movement and chronology cards"`.

### Task 7: Brancher la photo dans fetch, validate et build

**Files:**
- Modify: `src/art_history/cli.py`, `src/art_history/catalog.py` (annotations et docstring seulement si besoin)
- Test: `tests/test_photo.py`

**Interfaces:**
- Consumes: `load_photo` (tâche 3), `photo_cards` (tâches 5-6).
- Produces : dans `cli.main`, `photo = load_photo(root, {m.id for l in levels for m in l.movements})` ; `sources = [*levels, photo] if photo else levels` passé à `catalog.fetch` ; `listed` inclut `photo.all_works` ; les cartes de chaque édition = `generate(levels, …) + photo_cards(photo, …)` ; une photo qui serait aussi une œuvre de peinture est refusée (« a work appears in painting and photography ») ; `check_shared_creators(levels, photo, catalog) -> None` lève `ValueError` si `photo.creator_names` corrige un créateur présent côté peinture (créateurs des œuvres de peinture et `key_painters`).

- [ ] **Step 1: Write the failing tests** :
  - `test_fetch_keeps_photos_and_existing_entries` : `catalog.fetch([level, photo], …, previous=CATALOG)` avec `wikidata` et `media` remplacés par des doublures (`monkeypatch`) → les entrées de `previous` sont identiques, et les photos sont dans le résultat.
  - `test_photo_cannot_rename_a_painting_creator` : `creator_names` sur `Q2` (peintre de `CATALOG`) → `ValueError`.
  - `test_photo_cannot_be_a_painting_work`.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** `make check` → réussi ; `make build && make compare` → `6670 notes inchangées, 0 nouvelles` (pas encore de `data/photo-1.yml`).
- [ ] **Step 5: Commit** `git commit -m "Wire the photography branch into fetch, validate and build"`.

### Task 8: La sélection « Photographie · 1 · Incontournables »

**Files:**
- Create: `data/photo-1.yml` (en-tête de commentaires sur le modèle de `data/level-1.yml`)
- Modify: `data/catalog.yml` (par `make fetch` uniquement)
- Test: `tests/test_photo.py`

Volumes et équilibres de la spec (5.4) : ≈ 150 photos, moitié `art`, moitié `history`, chacune avec un photographe identifié et un élément Wikidata ; ≈ 40 photographes avec pays et anecdote ; ≈ 60 photos d'entraînement (3 à 5 pour ≈ 15 photographes) ; ≈ 6 paires (Cartier-Bresson / Doisneau, Weston / Adams, Avedon / Penn, Brassaï / Kertész…) ; ≈ 12 courants avec traits, figures, emblème et renvoi à la peinture quand il existe ; ≈ 15 jalons. Époques des années 1820 à aujourd'hui ; pas plus d'un tiers de photos des États-Unis ; pas plus d'un quart de photos de guerre. Pas d'image d'institution sans photographe (*Pale Blue Dot*).

- [ ] **Step 1: Write the failing test** `test_photo_selection_is_balanced` (sur les vraies données) : entre 140 et 170 photos ; `art` et `history` chacun entre 45 % et 55 % ; au moins 35 photographes ; chaque photographe a `country` ; au moins 50 photos d'entraînement ; au moins 10 courants complets (traits, figures, emblème) ; au moins 12 événements ; chaque photo a une date ≥ 1826.
- [ ] **Step 2: Run** → FAIL (pas de fichier).
- [ ] **Step 3: Write `data/photo-1.yml`**, photo par photo, en vérifiant l'id Wikidata de chacune (titre et auteur sur Wikidata).
- [ ] **Step 4: Fetch.** `make fetch 2>&1 | tee build/fetch-photo.log`. Relancer tant que des photos sont « postponed ». Pour chaque « no image », trouver le fichier sur Wikipedia en anglais (ou Commons) et l'ajouter en `image:` ; relancer.
- [ ] **Step 5: Verify the catalog.** Comparer `data/catalog.yml` à `git show HEAD:data/catalog.yml` : 0 entrée existante modifiée ou retirée, seules des photos et des photographes ajoutés.
- [ ] **Step 6: Run** `make check` → réussi ; `make build && make compare` → `6670 notes inchangées, ≈ 1000 nouvelles` (fr et en), aucun problème.
- [ ] **Step 7: Contrôle visuel.** Ouvrir `build/preview` et regarder 20 cartes photo au hasard (image correcte, textes, pas de doublon).
- [ ] **Step 8: Commit** `git commit -m "Select the photography essentials: N photographs, M photographers"`.

### Task 9: Documentation, publication et réglages Anki

**Files:**
- Create: `docs/photo-1.md` (tableau par courant, sur le modèle de `docs/niveau-3.md`)
- Modify: `docs/ROADMAP.md` (section « Branches » : Peinture, Photographie ✅, Architecture comme deck à part prévu), `README.md`

- [ ] **Step 1: Écrire la documentation** et la vérifier contre les chiffres réels du build.
- [ ] **Step 2: Run** `make check && make build && make compare` → réussi ; `make publish-media` puis `make verify-media` → toutes les images servies.
- [ ] **Step 3: Commit** `git commit -m "Document the photography branch"`.
- [ ] **Step 4: Publier, avec le feu vert de Nayan.** Lui demander le push ; après accord : `git push`, suivre la CI jusqu'à « Publish to engrami.app ».
- [ ] **Step 5: Anki.** Outils › Engrami › Vérifier › Appliquer (attendu : ≈ 1 000 nouvelles, 0 retirée). Par AnkiConnect : les 4 modules photo sur le preset 1797412717745 (« 1 nouvelle/jour ») ; `Histoire de l'art::Photographie` et `…::Photographie::1 · Incontournables` sur 1798020796888 (« niveaux »), dont la limite de nouvelles cartes passe à 28. Vérifier : 6 670 cartes de peinture toujours sous `Peinture`, les cartes déjà vues et leurs révisions inchangées, aucun deck en double.
