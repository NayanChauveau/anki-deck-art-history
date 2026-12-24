# Branche Sculpture — plan de mise en œuvre

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ajouter au deck « Histoire de l'art » une troisième branche, « Sculpture · 1 ·
Incontournables » : ≈ 150 sculptures célèbres du monde entier (≈ 100 Occident, ≈ 50 reste du
monde), ≈ 35 sculpteurs, courants et civilisations, chronologie. Rien ne change pour les cartes
publiées.

**Architecture:** Un module à part, `src/art_history/sculpture.py`, sur le modèle de
`photo.py` : sélection (`data/sculpture-1.yml`), validation, cartes. Il partage le catalogue,
`make fetch`, les images, le build, `make compare` et la publication. Nouveauté propre à la
sculpture : une œuvre sans auteur connu est rattachée à une civilisation et reçoit la carte
« D'où et de quand vient-elle ? » à la place de « Qui l'a sculptée ? ».

**Tech Stack:** Python 3.13, uv (`uv run --frozen`), pydantic, PyYAML, genanki, pytest, ruff.

**Spec:** `docs/superpowers/specs/2026-12-24-sculpture-branch-design.md`

## Global Constraints

- Ne jamais renommer ni réutiliser un id de carte (`<kind>::<id>`), un id de mouvement, les espaces de noms (`art-history-v1`, `art-history-v1-en`), les ids de modèle (1725505381, 1849109135), les ids de deck existants, l'id du deck Engrami (`art-history`).
- Aucune carte publiée (peinture, photo) ne change de champs, de tags ni de deck : `make compare COMPARE_ARGS="--new-tag branch::sculpture"` doit dire « 0 modifiées, 0 retirées », seules des notes `branch::sculpture` sont nouvelles.
- `data/catalog.yml` n'est jamais édité à la main ; 0 entrée existante ne change après `make fetch`.
- Chaque texte éditorial existe en français et en anglais ; typographie française du dépôt (apostrophe droite, « » avec espaces, espace avant : ; ! ?) ; anglais britannique.
- Une œuvre a soit la carte « Qui ? » (auteur connu), soit « D'où et de quand ? » (anonyme), jamais les deux.
- Aucune carte ne montre la même image qu'une autre carte du même niveau avec presque la même réponse ; aucune image où se lit le titre ou le nom de l'auteur.
- Accords au genre (`feminine: true` → « née », « sculptrice ») ; dates incertaines avec « v. » / "c." ; dates avant notre ère « v. 190 av. J.-C. » / "c. 190 BC" ; siècles « XIIe–XVe s. » / "12th–15th c.".
- Pas d'image dans le dépôt du deck ; les images vont dans `../anki-deck-art-history-media` (`make publish-media`), jamais renommées ni supprimées. Droits des images ignorés (choix de Nayan).
- Pousser `main` publie sur engrami.app : **aucun push (deck ou images) sans le feu vert explicite de Nayan** ; avant d'agir dans son Anki, lui dire exactement ce qui sera fait.
- Les commits finissent par `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

1. **Les dates avant notre ère et les siècles** (« v. 2500 av. J.-C. », « IVe s. ») s'affichent juste en français et en anglais et se trient dans le bon ordre (années négatives) → tests de la tâche 1 (`format_date`) et de la tâche 4 (ordre de la chronologie).
2. **Une œuvre anonyme pour laquelle Wikidata donne quand même un auteur** (attribution traditionnelle), ou l'inverse : la sélection décide, jamais Wikidata seul → test de la tâche 1 (`is_anonymous`) et de la tâche 5 (contrôle catalogue).
3. **Un sculpteur déjà peintre en peinture** (Michel-Ange, Degas, Picasso) : pas de carte « pays, dates » ni d'anecdote en double, et son nom n'est pas renommé → tests des tâches 3 et 5.
4. **Une même image montrée par deux cartes du niveau avec presque la même réponse** (œuvre célèbre et œuvre d'entraînement, emblème) → test de la tâche 1 (validation) et de la tâche 3.
5. **Une œuvre déjà présente dans une autre branche** (une sculpture citée en peinture ou en photo) → test de la tâche 5 (`check_distinct_works` sur trois branches).

---

### Task 1: La sélection sculpture et sa validation

**Files:**
- Create: `src/art_history/sculpture.py` (modèles et chargement seulement dans cette tâche)
- Test: `tests/test_sculpture.py`

**Interfaces:**
- Consumes: `Strict`, `QID`, `Label`, `Labels`, `Event`, `Person`, `TrainingWork`, `Pair` de `art_history.selection`.
- Produces:
  - `SculptureMovement(Strict)`: `id: str`, `kind: Literal["movement", "civilisation"]`, `name: Label`, `period: tuple[int, int]` (années, négatives avant notre ère), `place: Label`, `traits: Labels | None`, `figures: list[Label] = []` (vide pour une civilisation), `emblem: QID | None`, `painting: str | None` (mouvement de peinture qui lui répond).
  - `Sculptor(Person)`: `name: str` (rappel), `movement: str`, `country: Label | None`, `anecdote: Label | None`, `highlights: list[QID] = []`.
  - `Sculpture(Strict)`: `id: QID`, `title: Label`, `year: int`, `year_end: int | None = None`, `circa: bool = False`, `century: bool = False` (affiché en siècles), `copy: Label | None = None` (« copie romaine »), `movement: str`, `region: Literal["west", "africa", "asia", "americas"]`, `origin: Label | None = None` (civilisation et région affichées, obligatoire pour une œuvre anonyme), `anonymous: bool = False`, `attributed: bool = False` (« attribué à »), `sculptor_name: Label | None = None`, `place: Label` (lieu de conservation ou site), `note: Label`, `image: str | None = None`, `title_on_image: bool = False`.
  - `SculptureBranch(Strict)`: `level: Literal[1]`, `movements`, `events: list[Event] = []`, `sculptors: dict[QID, Sculptor]`, `creator_names: dict[QID, Label] = {}`, `styles: dict[QID, Label] = {}`, `sculptures: list[Sculpture]`, `training: list[TrainingWork] = []`, `pairs: list[Pair] = []`; propriétés `all_works` et `key_painters` comme `PhotoBranch`.
  - `load_sculpture(root: Path, other_movements: set[str]) -> SculptureBranch | None` (lit `data/sculpture-1.yml`, contexte de validation `other_movements` = ids de mouvements peinture + photo).
  - `format_date(year: int, end: int | None, circa: bool, century: bool, lang: str) -> str`.

- [ ] **Step 1: Write the failing tests** dans `tests/test_sculpture.py`, avec une mini-sélection en dict :
  - `test_format_date` : `format_date(1504, None, False, False, "fr") == "1504"` ; `(-190, None, True, False, "fr") == "v. 190 av. J.-C."` ; `(-190, None, True, False, "en") == "c. 190 BC"` ; `(1100, 1499, False, True, "fr") == "XIIe–XVe s."` ; `(1100, 1499, False, True, "en") == "12th–15th c."` ; `(-450, -440, True, False, "fr") == "v. 450–440 av. J.-C."` ; `(-30, 14, False, False, "fr") == "30 av. J.-C.–14 apr. J.-C."`.
  - `test_valid_selection_loads`.
  - Refus (chacun `pytest.raises(ValidationError)`) : `test_movement_ids_must_not_reuse_other_branches` (id présent dans `other_movements`), `test_civilisation_has_no_figures`, `test_anonymous_needs_origin_and_civilisation` (`anonymous: true` sans `origin`, ou rattaché à un `kind: movement`), `test_anonymous_cannot_name_a_sculptor` (`anonymous` avec `sculptor_name` ou `attributed`), `test_emblem_inside_period` (emblème daté hors de `period`), `test_training_is_not_a_famous_work` (même QID dans `sculptures` et `training`), `test_sculptor_highlights_are_his_works` (highlight absent des œuvres), `test_titles_unique_per_language`, `test_pair_needs_two_sculptors`, `test_events_distinct`.
- [ ] **Step 2: Run** `uv run --frozen pytest tests/test_sculpture.py -v` → FAIL (`ModuleNotFoundError`).
- [ ] **Step 3: Implement** les modèles, le validateur `references_resolve` (sur le modèle de `PhotoBranch.references_resolve`, plus les règles ci-dessus), `load_sculpture` et `format_date` (siècles en chiffres romains en français, ordinaux anglais ; « av. J.-C. » / "BC" sur les deux bornes seulement si les deux sont avant notre ère ; « apr. J.-C. » / "AD" seulement quand une plage traverse l'an 1).
- [ ] **Step 4: Run** `uv run --frozen pytest tests/test_sculpture.py -v` → PASS ; `make check` → passe.
- [ ] **Step 5: Commit** `git commit -m "Add the sculpture selection model and its validation"`.

### Task 2: Decks, ids et tags de la branche

**Files:**
- Modify: `src/art_history/locales.py`, `src/art_history/deck.py`
- Test: `tests/test_cards.py`, `tests/test_sculpture.py`

**Interfaces:**
- Consumes: `Card.branch` (`"painting"` par défaut, `"photo"`).
- Produces: `SCULPTURE_MODULES = ("sculptures", "sculptors", "civilisations", "chronology")` dans `locales.py` ; clés de deck `sculpture-1/<module>` avec 8 ids neufs (4 fr, 4 en), distincts de tous les ids existants ; textes `branch_sculpture` (« Sculpture » / "Sculpture"), `sculpture_level_1` (« 1 · Incontournables » / "1 · Essentials"), `sculptures` (« Sculptures célèbres » / "Famous sculptures"), `sculptors` (« Sculpteurs » / "Sculptors"), `civilisations` (« Courants et civilisations » / "Movements and civilisations") ; `chronology` existe déjà. `deck_key`, `subdeck_name` et `tags` gèrent `branch == "sculpture"` : tags `level::sculpture-1` et `branch::sculpture`.
- La description du deck mentionne la sculpture à côté de la peinture et de la photographie (fr et en).

- [ ] **Step 1: Write the failing tests** :
  - `test_sculpture_deck_names` : `subdeck_name("sculpture-1/civilisations", FR) == "Sculpture::1 · Incontournables::Courants et civilisations"` ; en `"Sculpture::1 · Essentials::Movements and civilisations"` ; idem pour les trois autres modules.
  - `test_sculpture_tags` : une `Card(branch="sculpture", level=1, …)` porte `level::sculpture-1` et `branch::sculpture`, jamais `level::1`.
  - `test_all_deck_ids_distinct` (toutes branches, deux éditions) et `test_fr_en_text_keys_identical` (existent peut-être : les étendre).
  - `test_painting_and_photo_tags_unchanged` : les tags d'une carte peinture et d'une carte photo restent exactement ceux d'aujourd'hui.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement** dans `locales.py` et `deck.py`.
- [ ] **Step 4: Run** `make check` → PASS ; `make build && make compare` → « 0 modifiées, 0 retirées, 0 nouvelles » (aucune carte sculpture encore).
- [ ] **Step 5: Commit** `git commit -m "Add the sculpture decks, ids and tags"`.

### Task 3: Cartes « Sculptures célèbres » et « Sculpteurs »

**Files:**
- Modify: `src/art_history/sculpture.py`, `src/art_history/locales.py`
- Test: `tests/test_sculpture.py`

**Interfaces:**
- Consumes: Task 1 models, `format_date` ; Task 2 modules ; `Writer` (`name`, `lifespan`, `people`, `names`) et `image_of` de `cards.py`.
- Produces: `sculpture_cards(branch: SculptureBranch, catalog: Catalog, edition: Edition, painting_levels: list[Level], photo: PhotoBranch | None) -> list[Card]` (modules dans l'ordre : sculptures, sculptors, civilisations, chronology ; les deux derniers en tâche 4), et `sculptor_of(s: Sculpture, w: Writer) -> str` (« attribué à » quand `attributed`).
- Types de cartes (ids `<kind>::<QID>`) :
  - `sculpture-sculptor` (œuvre non anonyme) : image, « Qui a sculpté cette œuvre ? » → auteur ; détails : titre, date, lieu.
  - `sculpture-origin` (œuvre anonyme) : image, « D'où et de quand vient cette œuvre ? » → `origin`, date ; détails : titre, lieu.
  - `sculpture-title` : image, « Quelle est cette œuvre ? » → titre ; détails : note « à retenir » (sautée si `title_on_image`).
  - `sculpture-date` : image, « De quand date cette œuvre ? » → date (avec `copy` s'il y en a).
  - `sculpture-recall` : « {titre} — {auteur ou origine} : à quoi ressemble cette œuvre ? » → l'image en réponse.
  - `sculptor-origin`, `sculptor-anecdote` : seulement pour un sculpteur qui **n'est pas** un créateur de la peinture (ni peintre clé d'un niveau ni créateur d'une œuvre de peinture du catalogue).
  - `sculptor-works` : 2 ou 3 œuvres phares, `highlights` d'abord, en images.
  - `sculpture-style` (œuvre d'entraînement) : « Autre œuvre : qui l'a sculptée ? » → sculpteur ; détails : le style (`styles`).
  - `sculpture-pair` : deux œuvres d'entraînement → qui a fait chacune, et l'indice.

- [ ] **Step 1: Write the failing tests** :
  - `test_known_author_gets_who_card_only` et `test_anonymous_gets_origin_card_only` : jamais `sculpture-sculptor` et `sculpture-origin` pour le même QID.
  - `test_attributed_shows_attribue_a` : fr « attribué à Phidias », en "attributed to Phidias".
  - `test_bc_date_on_card` : la carte `sculpture-date` d'une œuvre `year: -190, circa: true` répond « v. 190 av. J.-C. ».
  - `test_painter_sculptor_has_no_origin_or_anecdote` : un sculpteur qui est peintre clé d'un niveau de peinture n'a ni `sculptor-origin` ni `sculptor-anecdote`, mais a `sculptor-works`.
  - `test_feminine_sculptor` : « née en » pour une sculptrice vivante.
  - `test_recall_answer_is_the_image`.
  - `test_title_on_image_skips_title_card`.
  - `test_no_card_and_reverse_adjacent` : `sculpture-title` et `sculpture-recall` d'une même œuvre ne se suivent jamais (même règle que la photo).
  - `test_no_image_twice_with_same_answer` : sur la sortie de la mini-sélection, deux cartes du niveau qui montrent la même image ont des réponses différentes.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement** (sur le modèle de `photos_cards`, `photographers_cards`, `style_photo_cards`), textes fr/en dans `locales.py`.
- [ ] **Step 4: Run** `uv run --frozen pytest tests/test_sculpture.py -v` → PASS ; `make check` → passe.
- [ ] **Step 5: Commit** `git commit -m "Generate the famous sculpture and sculptor cards"`.

### Task 4: Cartes « Courants et civilisations » et « Chronologie »

**Files:**
- Modify: `src/art_history/sculpture.py`, `src/art_history/locales.py`
- Test: `tests/test_sculpture.py`

**Interfaces:**
- Consumes: Task 3 `sculpture_cards` (ajoute les deux derniers modules).
- Produces: cartes `sculpture-movement-period`, `sculpture-movement-traits`, `sculpture-movement-figures` (seulement `kind: movement`), `sculpture-movement-emblem`, `sculpture-event-year`, `sculpture-year-event`. Questions distinctes pour courant et civilisation (« {nom} : quelle période, où ? » vaut pour les deux ; l'emblème : « À quel courant ou civilisation appartient cette œuvre ? »). Le renvoi à un mouvement de peinture apparaît seulement sur les cartes de la sculpture.

- [ ] **Step 1: Write the failing tests** :
  - `test_civilisation_has_no_figures_card`.
  - `test_period_with_bc_years` : une période `(-3100, -30)` s'affiche « 3100–30 av. J.-C. » / "3100–30 BC" ; `(1880, 1917)` s'affiche « 1880–1917 ».
  - `test_chronology_sorted_by_year` (années négatives comprises).
  - `test_year_event_not_same_front_as_painting` : un événement sculpture de même année et même lieu qu'un événement de peinture est refusé par la validation (contexte `painting_events`), pour qu'aucune carte « {lieu}, {année} : … ? » n'existe deux fois.
  - `test_painting_cards_unchanged` : les cartes de peinture générées sont identiques avec et sans branche sculpture.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** → PASS ; `make check` → passe.
- [ ] **Step 5: Commit** `git commit -m "Generate the sculpture movement, civilisation and chronology cards"`.

### Task 5: Brancher la sculpture dans fetch, validate et build

**Files:**
- Modify: `src/art_history/cli.py`, `src/art_history/sculpture.py`, `src/art_history/photo.py` (seulement si `check_distinct_works` / `check_shared_creators` y sont généralisés ; sinon des fonctions sœurs dans `sculpture.py`), `Makefile` et README (commande compare documentée)
- Test: `tests/test_sculpture.py`

**Interfaces:**
- Consumes: `load_sculpture`, `sculpture_cards`.
- Produces: `check_distinct_works_across(branches: list) -> None` (aucun QID dans deux branches parmi peinture, photo, sculpture) et `check_sculpture_creators(levels, photo, sculpture, catalog) -> None` (la sculpture ne renomme pas un créateur de la peinture ou de la photo ; une œuvre non anonyme a un auteur, du catalogue ou `sculptor_name` ; une œuvre anonyme n'en reçoit pas de Wikidata sans que la sélection l'accepte : si le catalogue donne un auteur à une œuvre `anonymous`, erreur ; une œuvre d'entraînement est bien du sculpteur annoncé).
- `make fetch` lit déjà P170 et P18 : rien à changer côté `catalog.py`, sauf si un test montre qu'une sculpture célèbre n'a son auteur que dans une autre propriété (le dire dans le rapport avant d'ajouter quoi que ce soit).

- [ ] **Step 1: Write the failing tests** :
  - `test_work_in_two_branches_is_refused` (peinture/sculpture et photo/sculpture).
  - `test_sculpture_cannot_rename_painting_creator`.
  - `test_anonymous_with_catalog_creator_is_refused`.
  - `test_named_work_without_author_is_refused`.
  - `test_fetch_keeps_sculptures` : le catalogue produit par `catalog.fetch` (Wikidata simulé) contient les œuvres de la sculpture et garde les entrées existantes à l'identique.
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement** dans `cli.py` : charger la sculpture après la photo (`other_movements` = peinture + photo), l'ajouter aux sources de `fetch`, aux contrôles, à `edition_cards`. Documenter dans le README et le commentaire du Makefile la commande de publication : `make compare COMPARE_ARGS="--new-tag branch::sculpture"`.
- [ ] **Step 4: Run** `make check`, `make build`, `make compare COMPARE_ARGS="--new-tag branch::sculpture"` → 0 problème, 0 modifiée, 0 retirée.
- [ ] **Step 5: Commit** `git commit -m "Wire the sculpture branch into fetch, validate and build"`.

### Task 6: La sélection « Sculpture · 1 · Incontournables »

**Files:**
- Create: `data/sculpture-1.yml`
- Modify: `data/catalog.yml` (par `make fetch` seulement)
- Test: `tests/test_sculpture.py` (`test_sculpture_selection_is_balanced`)

**Interfaces:**
- Consumes: tout ce qui précède.

- [ ] **Step 1: Write the failing test** `test_sculpture_selection_is_balanced` sur le vrai fichier : 140 à 160 sculptures ; `region == "west"` entre 90 et 110 ; `africa`, `asia`, `americas` chacune ≥ 12 ; 30 à 40 sculpteurs ; aucun auteur avec plus de 4 sculptures célèbres ; au moins 4 sculptrices (`feminine`) ; 35 à 55 œuvres d'entraînement, 3 ou 4 par sculpteur entraîné ; 4 à 6 paires ; 15 à 25 courants et civilisations ; 12 à 18 événements ; au moins une œuvre par grande époque (Égypte, Grèce, Rome, Moyen Âge, Renaissance, baroque, XIXe, XXe, XXIe).
- [ ] **Step 2: Run** → FAIL (fichier absent).
- [ ] **Step 3: Write** `data/sculpture-1.yml` par lots, avec un commit de progression par lot. Chaque œuvre : élément Wikidata vérifié (bonne œuvre, bon auteur ou bonne civilisation), date, lieu, note fr/en. Les sculpteurs : pays, anecdote vraie, `feminine` quand il le faut, dates corrigées par `born`/`died`/`circa_*` si Wikidata se trompe. Les vues : `image:` quand l'image Wikidata n'est pas la meilleure vue (œuvre entière, de face ou de trois quarts, sans cartel lisible).
- [ ] **Step 4: Run** `ART_HISTORY_SPARQL=https://query.wikidata.org/sparql make fetch` ; vérifier que `git diff data/catalog.yml` n'a que des ajouts (et la date d'en-tête) ; ouvrir **chaque** nouvelle image (Read sur `../anki-deck-art-history-media/<fichier>`) et la confronter à sa carte.
- [ ] **Step 5: Run** `make check`, `make build`, `make compare COMPARE_ARGS="--new-tag branch::sculpture"` → 0 problème ; le test d'équilibre passe ; tirer 20 cartes au hasard dans `dist/engrami/fr/deck.json` et les lire.
- [ ] **Step 6: Commit** `git commit -m "Write the sculpture essentials selection"` (+ les commits de lots). Ne pas lancer `make publish-media` (c'est un push).

### Task 7: Documentation, relecture de contenu, publication et Anki

**Files:**
- Create: `docs/sculpture-1.md` (sur le modèle de `docs/photo-1.md`)
- Modify: `docs/ROADMAP.md` (section « Branches » : Sculpture ✅), `README.md` (modules, cartes, tags, fichier de sélection, nombre de cartes)

- [ ] **Step 1: Écrire la documentation** et vérifier chaque nombre contre le build.
- [ ] **Step 2: Relecture de contenu** de toutes les cartes de la branche, fr et en (faits, langue, images, doublons, équilibre), comme la grande relecture du 2026-12-24 ; corriger dans la sélection et relancer `make check`, `make build`, `make compare`.
- [ ] **Step 3: Commit** `git commit -m "Document the sculpture branch"`.
- [ ] **Step 4: Publier, avec le feu vert de Nayan.** Lui demander les deux pushs ; après accord : `make publish-media`, attendre que `make verify-media` passe, avancer `main` sur la branche, `git push`, suivre la CI jusqu'à « Publish to engrami.app ».
- [ ] **Step 5: Anki, après avoir dit à Nayan ce qui sera fait.** Relevé AnkiConnect avant (decks, presets, cartes vues et leurs révisions) ; Outils › Engrami › Vérifier, puis Appliquer ; modules sculpture sur le preset 1797412717745 (« 1 nouvelle/jour ») ; `Histoire de l'art::Sculpture` et `…::Sculpture::1 · Incontournables` sur 1798020796888 (« niveaux »), dont la limite passe de 28 à 32 ; relevé après : cartes de peinture et de photo intactes, révisions inchangées, aucun deck en double.
