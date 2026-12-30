# Architecture branch — design document

Date: 24 December 2026. Status: on hold. In the end, Nayan prefers a **separate "Architecture"
deck** (same repository and same tools, its own Engrami project and its own levels) to a branch
of the painting deck. Section 5.1 needs revisiting along these lines when we pick this work up
again. The rest of the design holds.

## 1. Why

The three painting levels are finished (6,670 cards per edition). Going further into painting
would only bring more and more secondary painters, and level 3 was already short of material.
So we open up other arts, as **separate branches** next to the levels, and we start with
**architecture**, the art in front of which Nayan feels the most helpless.

The branch must make two things possible, in equal measure:

1. **Recognise the world's great monuments**: the name, the architect, the place, the date,
   and what to remember about it (the Pantheon, Hagia Sophia, Angkor Wat, the Sagrada Família,
   the Villa Savoye…).
2. **Read any building**: in front of a village church, a mosque, a temple or a block of flats
   never seen before, name the style, the period and the region, and say why ("round arches,
   thick walls, small windows: Romanesque, 11th–12th century").

This is the exact counterpart of points 1 and 2 of the painting promise (see docs/ROADMAP.md).
The heart of the branch is point 2: going from "I know this monument" to "I know how to look at
a building".

## 2. Goals, non-goals, anti-goals

**Goals**

- An "Architecture" branch in the same deck, published on Engrami like the levels, in French
  and English.
- **Worldwide and across all of history**: from ancient Egypt and Greece to contemporary
  architecture, Europe, the Islamic world, Asia, the Americas, Africa.
- A first slice, « Architecture · 1 · Incontournables » (Architecture · 1 · Essentials),
  complete on its own. The branch can go deeper later (« 2 », « 3 ») on the same principle as
  the levels.
- Architectural styles that match a painting movement link to it ("Borromini's Baroque is
  Caravaggio's").

**Non-goals (for this branch)**

- Sculpture, photography, art after 1970: other branches, later.
- Town planning, gardens, design and the decorative arts, except when a monument makes them
  essential (Versailles and its garden stay one monument).
- Anonymous vernacular architecture (farmhouses, fine regional variants): reading happens at
  the level of the major styles.

**Anti-goals (what would make the branch fail even if it works)**

- A list of monument photos to memorise without ever learning to read a building.
- An imbalance that would turn it into a deck about French cathedrals: each major area
  (Antiquity, medieval Europe, modern Europe, the Islamic world, Asia, the Americas, the
  20th century) gets its share, as each movement gets its share in painting.
- Touching the painting cards already published: the branch does not modify, rename or retire
  any existing card.

## 3. Constraints

The repository's constraints (AGENTS.md), all kept:

- The selection is editorial and written by hand. The catalogue is generated from Wikidata by
  `make fetch` and never corrected by hand. We never write a card by hand: we add a card kind
  in `src/art_history/cards.py`.
- Every editorial text exists in French and English.
- We never rename or reuse a published card id (`<kind>::<id>`), a movement id, the
  namespaces, the model ids or the deck ids. New decks and new card kinds get fresh ids.
- Builds read only `data/`. Images are links to the GitHub Pages site of
  anki-deck-art-history-media. The deck carries no image file.
- Image rights: ignored, as for painting (personal deck). Recent buildings in countries without
  freedom of panorama (France, for example) have few photos on Commons. We then take the image
  from the English Wikipedia, as for paintings under copyright.

What the data says (survey of 24 December 2026):

- Wikidata gives, for a building: its photo (P18), its style (P149), its architect (P84), its
  date (P571), its location (P131, P17). In France alone, buildings that have both a style and
  a photo number in the thousands: Romanesque 2,349, Gothic 1,130, Neoclassical 388,
  Renaissance 275, Baroque 235, Modern movement 137. So reading practice has plenty to draw on
  for Europe.
- Outside Europe, the style is filled in much less often: Khmer, Ottoman, Mughal or Japanese
  training buildings will be chosen more by hand.

## 4. Approaches considered

- **A. Same tools, separate data — chosen.** A separate catalogue of buildings, generated from
  Wikidata like the paintings' one; a selection written by hand; new card kinds; a list of
  architectural styles of its own, which links to painting movements when they match. We reuse
  everything else (incremental fetching, images, validation, checks, publishing), and painting
  stays untouched.
- **B. Everything in the existing catalogue and movement list.** Less code, but the movement
  list would become a catch-all (5,000 years, dozens of styles with no painting equivalent) and
  every change would touch published data. Rejected.
- **C. A separate deck.** Rejected: Nayan wants a branch in the same deck.

Nayan chose A.

## 5. What is decided

### 5.1 Place in the deck

```
Histoire de l'art
├─ 1 · Incontournables
├─ 2 · Amateur
├─ 3 · Amateur éclairé
└─ Architecture
   └─ 1 · Incontournables
      ├─ Monuments
      ├─ Styles
      ├─ Chronologie
      ├─ Architectes
      ├─ Lire un bâtiment
      ├─ Vocabulaire
      └─ Villes
```

(In English: « Architecture › 1 · Essentials », with the same modules translated.) The branch
is published in the same Engrami deck as painting, in each edition.

### 5.2 The modules and their cards

Same design principles as painting (ROADMAP, section 4): the image first, one thing per card, a
"key point" on the back, both directions only when useful, confusions tackled head-on, sources
on the back.

**Monuments — recognise.**

| Front | Back |
| --- | --- |
| the photo: "Which monument is this?" | the name, then place, date, style; a "key point" line |
| the photo: "Who designed it?" (only monuments with a known architect) | the architect |
| the photo: "Where is it?" | the city and the country |
| the name | the photo (you picture it before turning the card) |

**Styles — placing the unknown.** The most valuable module, like "Style" in painting.

| Front | Back |
| --- | --- |
| the style | the period and the geographical area |
| the style | 3 typical visible hallmarks |
| a hallmark or a combination of hallmarks | the style |
| the style's emblematic building | the style |
| a training building never seen before | the style, the period, and the clues that give it away |
| two buildings side by side (Romanesque and Gothic, Renaissance and Baroque, Art Nouveau and Art Deco) | which is which, and what sets them apart |
| the style | the matching painting movement, when there is one |

**Chronology — put in order.**

| Front | Back |
| --- | --- |
| a monument | its date, within 25 years after 1400, within a century before |
| two styles | which one comes first |
| a key event (Brunelleschi's dome, the safety elevator, reinforced concrete, Haussmann's plan, the Bauhaus) | the date and what it changes |

**Architects — know the people.**

| Front | Back |
| --- | --- |
| the architect | century, country, main style |
| the architect | 2 or 3 major buildings, as images |
| a striking anecdote | the architect |
| the architect | their master, pupil or rival (Bernini against Borromini) |

**Reading a building — the types and their parts.**

| Front | Back |
| --- | --- |
| a photo, with an arrow on one part (see 5.4) | the name of the part (chevet, transept, mihrab, minaret, stupa…) |
| a building type (basilica, courtyard mosque, Greek temple, pagoda, castle) | its typical parts |
| a photo | the building type |
| a column | the order: Doric, Ionic, Corinthian, Tuscan, Composite |

**Vocabulary.**

| Front | Back |
| --- | --- |
| the term (rib vault, flying buttress, pediment, pilaster, muqarnas, corbelling, curtain wall) | the definition and an example as an image |
| the definition | the term |

**Cities — where to see what.** The counterpart of museums: Rome, Paris, Istanbul, Kyoto,
Barcelona, Cairo…

| Front | Back |
| --- | --- |
| the city | its 3 monuments not to miss |
| the monument | the city |

One tag per city lets you review "what I am going to see in Istanbul".

### 5.3 The first slice: « Architecture · 1 · Incontournables »

Orders of magnitude, to refine during the selection:

| Content | Volume |
| --- | --- |
| Styles | ≈ 30, spread over all areas |
| Monuments | ≈ 150, balanced across the styles |
| Architects | ≈ 40 |
| Training buildings | ≈ 100, 3 to 5 per major style |
| Pairs of styles people confuse | ≈ 8 |
| Building types and parts | ≈ 15 types |
| Terms | ≈ 40 |
| Events | ≈ 15 |
| Cities | ≈ 12 |

That gives on the order of 1,200 to 1,500 cards per edition.

A starting list of styles, to set the scale: Egyptian, Greek, Roman, Early Christian and
Byzantine, early Islamic (Umayyad, Abbasid), Romanesque, Gothic, Renaissance, Mannerist,
Baroque, French Classical, Rococo, Neoclassical, Gothic Revival and Historicism, Beaux-Arts,
iron architecture, Art Nouveau, Art Deco, Modern movement and International Style, Brutalism,
Postmodern, Deconstructivism and contemporary; Ottoman, Persian (Safavid), Mughal, imperial
Chinese, traditional Japanese, Khmer, Hindu (Nagara and Dravidian), Maya and Aztec, Inca.

### 5.4 Arrows on the photos (Nayan's choice)

To show a part of a building (the chevet, the mihrab, a pilaster, muqarnas), we **draw an
arrow or an outline on the photo**, rather than use labelled plans or ask the question in text
alone.

- For each card concerned, the selection gives the source photo (a Commons or Wikipedia file,
  like the `image:` overrides) and the target: a point or a rectangle, in coordinates relative
  to the image (from 0 to 1), so it stays valid whatever the size.
- `make fetch` downloads the photo, reduces it like the others, draws the arrow or the outline
  (Pillow), and publishes the result as a **new image** on the image site. Its name comes from
  a hash of the photo and the target: changing the target creates a new file, and the old one
  is still served (we never rename or delete a published image).
- The front shows the photo with the arrow ("What is this part called?"). The back shows the
  name, a short definition and the same photo.
- These images also serve as examples for Vocabulary when a monument's main photo does not
  show the detail.
- The coordinates are set by hand. A contact sheet (all the photos with arrows side by side)
  lets you check at a glance that each arrow lands in the right place before publishing.

### 5.5 The pace in Anki

Each module gives 1 new card per day, as in the levels: the branch adds 7 new cards per day.
The root deck's limit goes from 24 to 31 so that it does not cap the rest.

These settings are not in the build: the deck carries no options. They live in Nayan's Anki,
set after publishing through AnkiConnect, as for the levels. The new subdecks arrive on the
Default preset and are moved by hand to the preset « Histoire de l'art — 1 nouvelle/jour »
(1 new per day; modules) or « Histoire de l'art — niveaux » (levels; « Architecture » and « 1 · Incontournables »),
whose limit goes to 31.

### 5.6 Links between styles and painting movements (Claude's choice)

An architectural style can link to any movement of levels 1 to 3: Nayan follows the three
levels in parallel, so no movement is unknown to him. The link is optional, validated against
the existing movements, and creates no card when there is none.

## 6. What is left to the builder

- The code layout: the shape of the building catalogue (separate file or section of the
  generated file), the pydantic models, how `cards.py` is split, loading the branch's files
  next to `data/level-*.yml`.
- The exact names of the files (proposal: `data/architecture-1.yml` for the selection), of the
  card kinds (prefixed so they never clash with the painting ones) and of the tags.
- The ids of the new decks in `locales.py`, fresh and never reused.
- The selection itself: the monuments, the training buildings, the texts, within the volumes
  and the balance above.
- How images are found for buildings with no photo on Commons (English Wikipedia, then an
  editorial override, as at level 3).
- The split into publishable steps, on the model of level 1 (monuments and styles first, then
  chronology, architects, reading, vocabulary, cities), each step published on its own.
- The documentation: a "Branches" section in docs/ROADMAP.md, and a `docs/architecture-1.md`
  on the model of `docs/niveau-3.md`.
