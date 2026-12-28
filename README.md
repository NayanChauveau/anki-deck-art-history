# Histoire de l'art — Anki et Engrami

[![Follow on Engrami](https://engrami.app/badge/nayan/art-history.svg)](https://engrami.app/fr/d/nayan/art-history)

Reconnaître les chefs-d'œuvre, leurs peintres et leurs mouvements, de Giotto au pop art, puis
la photographie. Le deck se suit par branches et par niveaux, comme un cursus ; la vision
complète est dans [la feuille de route](docs/ROADMAP.md).

Aujourd'hui, en français et en anglais (installables côte à côte), trois branches :
**Peinture** (trois niveaux), **Photographie** (un niveau) et **Sculpture** (un niveau).

### Peinture

- **Niveau 1 · Incontournables** ([liste](docs/niveau-1.md)) — 174 chefs-d'œuvre, 55 grands
  peintres et 27 de leurs autoportraits, 22 mouvements, la frise, 16 événements clés,
  112 œuvres d'entraînement au style, 25 scènes, 17 saints, les genres, 15 symboles, 26 termes
  et 8 grands musées : 1 329 cartes par édition.
- **Niveau 2 · Amateur** ([liste](docs/niveau-2.md)) — 388 œuvres de plus, 20 nouveaux
  mouvements (gothique international, caravagisme européen, nabis, Blaue Reiter, De Stijl…),
  81 nouveaux grands peintres et 15 autoportraits, 75 œuvres d'entraînement et 8 paires,
  25 scènes, 12 saints, 12 symboles, 30 termes, 14 événements et 9 musées de plus.
- **Niveau 3 · Amateur éclairé** ([liste](docs/niveau-3.md)) — 674 œuvres de plus, 20 nouveaux
  mouvements (école du Danube, nazaréens, Hudson River School, Ambulants, macchiaioli, Color
  Field…), 86 nouveaux grands peintres et 15 autoportraits, 101 œuvres d'entraînement et
  10 paires, 30 scènes, 15 saints, 15 symboles, 40 termes, 15 événements et 12 musées de plus :
  3 210 cartes, 6 657 au total par édition.

### Photographie

- **Niveau 1 · Incontournables** ([liste](docs/photo-1.md)) — 145 photographies célèbres
  (73 photos d'art, 72 photos d'histoire), 43 photographes, 15 courants (des pionniers à la
  photographie mise en scène et au photojournalisme contemporain), 17 événements, 66 photos
  d'entraînement au regard et 6 paires de photographes qu'on confond : 851 cartes par édition.
  Les courants renvoient au mouvement de peinture qui leur répond, quand il existe.

### Sculpture

- **Niveau 1 · Incontournables** ([liste](docs/sculpture-1.md)) — 151 sculptures célèbres
  (81 d'auteur connu, 70 anonymes rattachées à une civilisation ; 100 d'Occident, 19 d'Asie,
  16 d'Afrique et 16 des Amériques), 35 sculpteurs, 25 courants et civilisations (de la
  préhistoire à la sculpture contemporaine), 15 jalons, 38 œuvres d'entraînement à la main du
  sculpteur et 5 paires de sculpteurs qu'on confond : 750 cartes par édition.
  Une œuvre d'auteur connu a la carte « Qui ? », une œuvre anonyme la carte « D'où et de
  quand ? », jamais les deux.

Les trois branches font **8 258 cartes** par édition. L'architecture est prévue comme un deck à
part ([conception](docs/superpowers/specs/2026-12-24-architecture-branch-design.md)).

Un niveau peut s'appuyer sur les précédents : ses œuvres appartiennent aux mouvements de
n'importe quel niveau, et le tag `museum::…` réunit toutes les œuvres d'un musée, quel que soit
leur niveau.

## Les cartes

Chaque branche est un sous-deck, qui contient un sous-deck par niveau, puis un par module :
`Histoire de l'art › Peinture › 1 · Incontournables › Chefs-d'œuvre`.

| Module | Recto | Verso |
| --- | --- | --- |
| Chefs-d'œuvre | l'image : « Qui a peint cette œuvre ? » | le peintre, puis le titre, la date et le mouvement |
| Chefs-d'œuvre | l'image : « Quel est le titre de cette œuvre ? » | le titre, puis le peintre, le lieu de conservation et un « à retenir » |
| Peintres | « À quel mouvement rattache-t-on Vermeer ? » | le mouvement principal, les dates, ses œuvres du deck |
| Peintres | « Van Gogh : de quel pays, et quand ? » | le pays et les dates |
| Peintres | « Quel peintre ? Il jouait du violon… » | le peintre |
| Peintres | « Monet : quelles œuvres phares ? » | deux ou trois titres, et deux œuvres en images |
| Peintres | un autoportrait : « Qui s'est représenté ici ? » | le peintre |
| Peintres | « Qui fut le maître de Raphaël ? » | le maître, l'élève ou le rival |
| Mouvements | « Impressionnisme : quand et où ? » | la période et le lieu, ses grands peintres, des œuvres |
| Mouvements | « Impressionnisme : quels traits visuels ? », et l'inverse | trois traits qui le reconnaissent |
| Mouvements | « Réalisme : en réaction à quoi, dans quel contexte ? » · « … : quels chefs de file ? » | ce contre quoi il réagit, ou d'où il naît · ses chefs de file |
| Mouvements | une œuvre emblématique : « À quel mouvement appartient-elle ? » | le mouvement |
| Chronologie | une œuvre : « De quand date-t-elle ? » | la date, le siècle, le mouvement |
| Chronologie | « Frise : Romantisme → … → Impressionnisme » | le mouvement manquant |
| Chronologie | « Invention du tube de peinture : en quelle année ? », et « Paris, 1874 : quel événement ? » | l'année ou l'événement, et ce qu'il change |
| Lire un tableau | une autre version de la scène, que le deck ne montre pas ailleurs : « Quelle scène est représentée ? », et « L'Annonciation : comment la reconnaître ? » | la scène, ses indices |
| Lire un tableau | « Saint Pierre : à quel attribut le reconnaît-on ? », et l'inverse | l'attribut ou le saint |
| Lire un tableau | une œuvre : « À quel genre appartient ce tableau ? » · la hiérarchie des genres | le genre, l'ordre de l'Académie |
| Lire un tableau | « Que symbolise un crâne dans un tableau ? » | le sens du symbole |
| Vocabulaire | « Que désigne le terme sfumato ? », et l'inverse | la définition ou le terme, avec une œuvre en exemple |
| Musées | une œuvre : « Où peut-on voir cette œuvre ? » | le musée et la ville |
| Musées | « Musée du Prado : quelles œuvres phares y voir ? » · « … : dans quelle ville ? » | trois œuvres, en images · la ville |
| Style | une œuvre d'entraînement : « Autre œuvre : qui l'a peinte ? » | le peintre, et les indices qui trahissent son style |
| Style | deux œuvres côte à côte : « Monet ou Manet : qui a peint chacune ? » | qui est à gauche, qui est à droite, et comment les distinguer |

Chaque carte de peinture porte les tags `level::1`, `kind::…` et, selon le cas, `movement::…`,
`painter::…` ou `museum::…` : le tag d'un musée réunit toutes les cartes des œuvres qu'on y
voit, pour réviser avant une visite.

La photographie a ses modules (`Histoire de l'art › Photographie › 1 · Incontournables ›
Photos célèbres`, `Photographes`, `Mouvements`, `Chronologie`) et ses tags `branch::photo`,
`level::photo-1`, `kind::…` et `movement::…` :

| Module | Recto | Verso |
| --- | --- | --- |
| Photos célèbres | l'image : « Qui a pris cette photo ? » · « Quelle est cette photo ? » | le photographe, puis le titre, la date et le courant · le titre, puis le photographe, le contexte et un « à retenir » |
| Photos célèbres | l'image : « De quand date cette photo ? » · titre et photographe : « à quoi ressemble cette photo ? » | la date, puis le titre et le photographe · l'image, puis la date, le courant et le contexte |
| Photographes | « Nadar : de quel pays, et quand ? » · « Quel photographe ? Il fit… » | le pays, les dates et le courant · le photographe et son courant |
| Photographes | « Nadar : quelles photos phares ? » | deux ou trois titres, et autant de photos en images |
| Photographes | une autre photo du photographe : « Qui l'a prise ? » · « Stieglitz ou Steichen : qui a pris chacune ? » | le photographe, puis le titre, le courant et les indices de son regard · qui est à gauche, qui est à droite, et comment les distinguer |
| Mouvements | « Pictorialisme : quand et où ? », « … : quels traits visuels ? » · « … : quelles figures ? » | la période et le lieu, et le mouvement de peinture qui lui répond s'il existe · trois traits · ses figures, trois au plus |
| Mouvements | une photo emblématique : « À quel courant appartient-elle ? » | le courant et sa période |
| Chronologie | « Paris, 1839 : quel événement marque la photographie ? », et l'inverse | l'événement, ou l'année, et ce que cela change |

La sculpture a ses modules (`Histoire de l'art › Sculpture › 1 · Incontournables › Sculptures
célèbres`, `Sculpteurs`, `Courants et civilisations`, `Chronologie`) et ses tags
`branch::sculpture`, `level::sculpture-1`, `kind::…`, `movement::…` et
`sculpture-region::west|africa|asia|americas` :

| Module | Recto | Verso |
| --- | --- | --- |
| Sculptures célèbres | l'image : « Qui a sculpté cette œuvre ? » (auteur connu) · « D'où et de quand vient cette œuvre ? » (anonyme) | le sculpteur, puis le titre, la date et le lieu · la civilisation, la région et l'époque, puis le titre et le lieu |
| Sculptures célèbres | l'image : « Quelle est cette œuvre ? » · « De quand date cette œuvre ? » (auteur connu) | le titre, puis un « à retenir » · la date, puis le titre et le sculpteur |
| Sculptures célèbres | titre et sculpteur (ou civilisation) : « à quoi ressemble cette œuvre ? » | l'image, puis la date, le courant et le lieu |
| Sculpteurs | « Rodin : de quel pays, et quand ? » · « Quel sculpteur ? Il… » | le pays, les dates et le courant · le sculpteur |
| Sculpteurs | « Rodin : quelles sculptures phares ? » | deux ou trois titres, et autant de sculptures en images |
| Sculpteurs | une autre œuvre : « Qui l'a sculptée ? » · « Canova ou Thorvaldsen : qui a sculpté chacune ? » | le sculpteur, puis le titre, le courant et les indices de sa main · qui est à gauche, qui est à droite, et comment les distinguer |
| Courants et civilisations | « Art gothique : quand et où ? », « … : quels traits visuels ? » · « … : quelles figures ? » | la période et le lieu, et le mouvement de peinture qui lui répond s'il existe · trois traits · ses figures, trois au plus (courants seulement) |
| Courants et civilisations | une sculpture emblématique : « À quel courant ou civilisation appartient cette œuvre ? » | le courant ou la civilisation |
| Chronologie | « Le David de Michel-Ange est dressé devant le Palazzo Vecchio : en quelle année ? », « Florence, 1504 : quel événement marque la sculpture ? » | l'année, le lieu et ce que cela change · l'événement |

**Les images ne sont pas dans le deck** : les cartes contiennent des liens vers
[notre site d'images](https://github.com/NayanChauveau/anki-deck-art-history-media), servi par
GitHub Pages. Le deck reste léger (environ 300 Ko), mais il faut Internet pour voir les images.

## Fonctionnement

```text
data/level-*.yml ────┐
data/photo-1.yml ────┤
data/sculpture-1.yml ┤
  (éditorial)        ├─make fetch──▶ data/catalog.yml ─┐
Wikidata (QLever) ───┘   (faits)       (versionné)     ├─make build──▶ dist/art-history-{fr,en}.apkg
                                                       │               dist/engrami/{fr,en}/deck.json
data/level-*.yml, photo-1.yml, sculpture-1.yml ────────┘               build/preview/{fr,en}/index.html
```

- **`data/level-<n>.yml` est écrit à la main** : les mouvements et leur période, les grands
  peintres et leur mouvement principal, et pour chaque œuvre son identifiant Wikidata, son
  titre français, sa date, son mouvement, son lieu de conservation et son « à retenir », en
  français et en anglais. C'est là qu'on corrige ou qu'on ajoute.
- **`data/photo-1.yml`** est la sélection de la branche photographie, écrite à la main aussi :
  les courants, les événements, les photographes, les photos célèbres, celles d'entraînement
  et les paires. Le photographe d'une photo (propriété P14574) et l'image
  viennent de Wikidata.
- **`data/sculpture-1.yml`** est la sélection de la branche sculpture, écrite à la main aussi :
  les courants et les civilisations, les jalons, les sculpteurs, les sculptures célèbres,
  celles d'entraînement et les paires. Le sculpteur d'une œuvre et l'image viennent de Wikidata ;
  une œuvre anonyme porte à la place sa civilisation et sa région (`origin`), et une
  surcharge `image:` remplace la vue de Wikidata quand une autre montre mieux l'œuvre.
- **`make fetch`** complète les œuvres **nouvelles** depuis Wikidata, via [QLever](https://qlever.dev) :
  peintre(s) et leurs dates, image. Il réécrit `data/catalog.yml`. L'image vient de Wikimedia
  Commons ; si Commons n'en a pas (œuvres encore protégées) ou ne peut pas la servir, c'est
  l'image de l'article Wikipédia anglais, puis français (`image:` dans la sélection pour en
  imposer une). Chaque image est réduite (1 000 px au plus, JPEG) et écrite dans le dépôt
  d'images voisin, `../anki-deck-art-history-media`, sous un nom tiré de son contenu : un
  fichier publié ne change jamais.
- **`make publish-media`** pousse ce dépôt ; GitHub Pages sert les nouvelles images en une
  minute environ. `make verify-media` vérifie qu'elles sont toutes en ligne.
- **`make build`** ne lit que `data/` et n'utilise pas le réseau.
- **`make check`** lance ruff et pytest. La CI vérifie aussi les images en ligne, construit le
  deck, le valide avec `engrami check` et le publie sur engrami.app à chaque push sur `main`.

Le code est dans `src/art_history/` : `selection.py` (la sélection éditoriale), `wikidata.py`
(requêtes), `catalog.py` (les faits importés), `media.py` (images), `locales.py` (les éditions),
`photo.py` (la branche photographie), `sculpture.py` (la branche sculpture), `cards.py` (les
types de cartes), `deck.py` (Anki, Engrami, aperçu).

## Développer

```sh
uv sync --frozen --extra dev
make fetch           # après avoir modifié data/level-*.yml (--refresh : tout réimporter)
make publish-media   # avant de pousser le deck : la CI refuse les images absentes
make build
make check
python3 -m http.server 8000 --bind 127.0.0.1 --directory build   # puis /preview/fr/ ou /preview/en/
```

Avant de publier, comparer le deck construit à celui qui est en ligne :

```sh
make baseline        # construit origin/main (REF=… pour un autre commit) dans build/baseline/engrami
make build
make compare         # échoue si une note publiée disparaît sans être retirée, change de deck…
```

`make compare` classe chaque note publiée : inchangée, modifiée (mêmes guid et modèle, champs ou
tags différents : Engrami les met à jour et garde les révisions) ou retirée (son id doit être dans
`data/retired-cards.txt`). Il écrit le détail des notes modifiées dans `build/compare-changes.md`.
Pour la publication de la photographie (la peinture passait sous « Peinture », la photographie
arrivait) :

```sh
make compare COMPARE_ARGS="--prefix-fr Peinture:: --prefix-en Painting:: --new-tag branch::photo --allow-new style-painter::Q48808013,style-painter::Q12859122"
```

Pour la publication de la sculpture (aucune note publiée ne change) :

```sh
make compare COMPARE_ARGS="--new-tag branch::sculpture"
```

Les identifiants de cartes (`<type>::<id>`), les espaces de noms, les identifiants de modèle
et ceux des decks de chaque édition sont permanents : ne jamais les renommer ni les réutiliser.
