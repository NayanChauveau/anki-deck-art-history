# Histoire de l'art — Anki et Engrami

Reconnaître les chefs-d'œuvre, leurs peintres et leurs mouvements, de Giotto au pop art. Le
deck se suit par niveaux, comme un cursus ; la vision complète est dans
[la feuille de route](docs/ROADMAP.md).

Aujourd'hui, en français et en anglais (installables côte à côte) :

- **Niveau 1 · Incontournables** ([liste](docs/niveau-1.md)) — 174 chefs-d'œuvre, 55 grands
  peintres et 27 de leurs autoportraits, 22 mouvements, la frise, 16 événements clés,
  112 œuvres d'entraînement au style, 25 scènes, 17 saints, les genres, 15 symboles, 26 termes
  et 8 grands musées : 1 331 cartes par édition.
- **Niveau 2 · Amateur** ([liste](docs/niveau-2.md)) — 388 œuvres de plus, 20 nouveaux
  mouvements (gothique international, caravagisme européen, nabis, Blaue Reiter, De Stijl…),
  82 nouveaux grands peintres et 15 autoportraits, 75 œuvres d'entraînement et 8 paires,
  25 scènes, 12 saints, 12 symboles, 30 termes, 14 événements et 9 musées de plus.
- **Niveau 3 · Amateur éclairé** ([liste](docs/niveau-3.md)) — 674 œuvres de plus, 20 nouveaux
  mouvements (école du Danube, nazaréens, Hudson River School, Ambulants, macchiaioli, Color
  Field…), 86 nouveaux grands peintres et 15 autoportraits, 101 œuvres d'entraînement et
  10 paires, 30 scènes, 15 saints, 15 symboles, 40 termes, 15 événements et 12 musées de plus :
  3 211 cartes, 6 670 au total par édition.

Un niveau peut s'appuyer sur les précédents : ses œuvres appartiennent aux mouvements de
n'importe quel niveau, et le tag `museum::…` réunit toutes les œuvres d'un musée, quel que soit
leur niveau.

## Les cartes

Chaque niveau est un sous-deck, qui contient un sous-deck par module :
`Histoire de l'art › 1 · Incontournables › Chefs-d'œuvre`.

| Module | Recto | Verso |
| --- | --- | --- |
| Chefs-d'œuvre | l'image : « Qui a peint cette œuvre ? » | le peintre, puis le titre, la date et le mouvement |
| Chefs-d'œuvre | l'image : « Quel est le titre de cette œuvre ? » | le titre, puis le peintre, le lieu de conservation et un « à retenir » |
| Peintres | « À quel mouvement rattache-t-on Vermeer ? » | le mouvement principal, les dates, ses œuvres du deck |
| Peintres | « Van Gogh : de quel pays, et quand ? » | le pays et les dates |
| Peintres | « Quel peintre ? Il jouait du violon… » | le peintre |
| Peintres | « Monet : quelles œuvres phares ? » | trois titres, et deux œuvres en images |
| Peintres | un autoportrait : « Qui s'est représenté ici ? » | le peintre |
| Peintres | « Qui fut le maître de Raphaël ? » | le maître, l'élève ou le rival |
| Mouvements | « Impressionnisme : quand et où ? » | la période et le lieu, ses grands peintres, des œuvres |
| Mouvements | « Impressionnisme : quels traits visuels ? », et l'inverse | trois traits qui le reconnaissent |
| Mouvements | « Réalisme : en réaction à quoi ? » · « … : quels chefs de file ? » | ce contre quoi il réagit · ses chefs de file |
| Mouvements | une œuvre emblématique : « À quel mouvement appartient-elle ? » | le mouvement |
| Chronologie | une œuvre : « De quand date-t-elle ? » | la date, le siècle, le mouvement |
| Chronologie | « Frise : Romantisme → … → Impressionnisme » | le mouvement manquant |
| Chronologie | « Invention du tube de peinture : en quelle année ? », et « Paris, 1874 : quel événement ? » | l'année ou l'événement, et ce qu'il change |
| Lire un tableau | une œuvre : « Quelle scène est représentée ? », et « L'Annonciation : comment la reconnaître ? » | la scène, ses indices |
| Lire un tableau | « Saint Pierre : à quel attribut le reconnaît-on ? », et l'inverse | l'attribut ou le saint |
| Lire un tableau | une œuvre : « À quel genre appartient ce tableau ? » · la hiérarchie des genres | le genre, l'ordre de l'Académie |
| Lire un tableau | « Que symbolise un crâne dans un tableau ? » | le sens du symbole |
| Vocabulaire | « Que désigne le terme sfumato ? », et l'inverse | la définition ou le terme, avec une œuvre en exemple |
| Musées | une œuvre : « Où peut-on voir cette œuvre ? » | le musée et la ville |
| Musées | « Musée du Prado : quelles œuvres phares y voir ? » · « … : dans quelle ville ? » | trois œuvres, en images · la ville |
| Style | une œuvre moins connue : « Qui l'a peinte ? » | le peintre, et les indices qui trahissent son style |
| Style | deux œuvres côte à côte : « Monet ou Manet : qui a peint chacune ? » | qui est à gauche, qui est à droite, et comment les distinguer |

Chaque carte porte les tags `level::1`, `kind::…` et, selon le cas, `movement::…`,
`painter::…` ou `museum::…` : le tag d'un musée réunit toutes les cartes des œuvres qu'on y
voit, pour réviser avant une visite.

**Les images ne sont pas dans le deck** : les cartes contiennent des liens vers
[notre site d'images](https://github.com/NayanChauveau/anki-deck-art-history-media), servi par
GitHub Pages. Le deck reste léger (environ 300 Ko), mais il faut Internet pour voir les images.

## Fonctionnement

```text
data/level-1.yml ─┐
  (éditorial)     ├─make fetch──▶ data/catalog.yml ─┐
Wikidata (QLever)─┘   (faits)       (versionné)     ├─make build──▶ dist/art-history-{fr,en}.apkg
                                                    │               dist/engrami/{fr,en}/deck.json
data/level-1.yml ───────────────────────────────────┘               build/preview/{fr,en}/index.html
```

- **`data/level-<n>.yml` est écrit à la main** : les mouvements et leur période, les grands
  peintres et leur mouvement principal, et pour chaque œuvre son identifiant Wikidata, son
  titre français, sa date, son mouvement, son lieu de conservation et son « à retenir », en
  français et en anglais. C'est là qu'on corrige ou qu'on ajoute.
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
`cards.py` (les types de cartes), `deck.py` (Anki, Engrami, aperçu).

## Développer

```sh
uv sync --frozen --extra dev
make fetch           # après avoir modifié data/level-*.yml (--refresh : tout réimporter)
make publish-media   # avant de pousser le deck : la CI refuse les images absentes
make build
make check
python3 -m http.server 8000 --bind 127.0.0.1 --directory build   # puis /preview/fr/ ou /preview/en/
```

Les identifiants de cartes (`<type>::<id>`), les espaces de noms, les identifiants de modèle
et ceux des decks de chaque édition sont permanents : ne jamais les renommer ni les réutiliser.
