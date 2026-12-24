# Branche Sculpture — document de conception

Date : 2026-12-24. Statut : approuvé par Nayan le 2026-12-24.

## 1. Pourquoi

Le deck « Histoire de l'art » a deux branches publiées : « Peinture » (trois niveaux) et
« Photographie » (un niveau). Nayan avait imaginé la sculpture avec l'architecture et la photo ;
l'architecture est mise en attente comme deck à part, la photo est faite. La sculpture devient
la troisième branche du deck.

Ce que la branche doit permettre, selon Nayan : **reconnaître l'œuvre et son auteur**, devant
une sculpture, au musée ou en voyage. Quand l'auteur n'est pas connu, ce qu'on retient à sa
place, c'est **d'où et de quand** elle vient (civilisation, région, époque).

## 2. Objectifs, non-objectifs, anti-objectifs

**Objectifs**

- Un sous-deck « Sculpture » à côté de « Peinture » et « Photographie », dans le même deck
  Engrami, en français et en anglais.
- **Le monde entier** (choix de Nayan) : de l'Égypte ancienne à aujourd'hui, l'Occident, mais
  aussi l'Afrique, l'Asie et les Amériques.
- **Deux tiers / un tiers** (choix de Nayan) : ≈ 100 sculptures occidentales (Grèce et Rome
  comprises) et ≈ 50 du reste du monde.
- Une première tranche, « Sculpture · 1 · Incontournables », complète à elle seule.

**Non-objectifs**

- Les modules Lire une image, Vocabulaire et Musées, comme pour la photo : ils ne servent pas
  l'objectif. Le lieu de conservation figure au verso, sans carte à lui.
- Les techniques (taille, fonte à la cire perdue, matériaux) pour elles-mêmes : elles ne
  servent qu'à situer, dans les textes de courants.
- L'architecture et ses décors pris comme ensembles (une façade de cathédrale entière, un
  temple) : ils relèvent du futur deck d'architecture. Une statue ou un relief précis tiré d'un
  édifice reste possible (le Portail royal de Chartres non, une statue-colonne précise oui).

**Anti-objectifs**

- **Casser la peinture ou la photo.** Aucune carte publiée ne change d'id, de contenu, de tags
  ou de deck ; Nayan ne perd aucune révision.
- Un « tour du monde » de façade : 50 œuvres hors Occident qui ne seraient que des curiosités.
  Elles couvrent les grandes civilisations de sculpture et ont des cartes aussi solides que les
  autres.
- Des cartes qui donnent la réponse : une image où le nom de l'auteur ou le titre se lit, deux
  cartes qui montrent la même image avec presque la même réponse, une carte « Qui ? » pour une
  œuvre anonyme. (Leçon de la grande relecture du 2026-12-24.)

## 3. Contraintes

Celles du dépôt (AGENTS.md), toutes conservées : sélection écrite à la main ; catalogue généré
par `make fetch`, jamais corrigé à la main ; aucune carte écrite à la main ; français et
anglais pour chaque texte ; on ne renomme ni ne réutilise jamais un id de carte
(`<kind>::<id>`), un id de mouvement, les espaces de noms, les ids de modèle ou de deck ; un id
publié qui disparaît va dans `data/retired-cards.txt` ; les builds ne lisent que `data/` ; les
images sont des liens vers le site GitHub Pages d'anki-deck-art-history-media, jamais
renommées ni supprimées. Droits des images : ignorés, comme pour la peinture et la photo
(choix de Nayan).

Ce qui est propre à la sculpture :

- **L'image est une photo de l'œuvre**, et Commons en a souvent des dizaines. L'image
  Wikidata (P18) n'est pas toujours la meilleure vue : la sélection la remplace par une
  surcharge `image:` quand une autre vue montre mieux l'œuvre (vue de face ou de trois quarts,
  œuvre entière, fond lisible, pas de cartel lisible).
- **L'auteur est souvent inconnu** pour l'Antiquité, le Moyen Âge et hors d'Occident. Une
  œuvre anonyme est rattachée à une civilisation (champ de la sélection) au lieu d'un auteur.
  Une attribution traditionnelle (« attribuée à Phidias ») n'est un auteur que si la sélection
  le dit, avec la mention « attribué à ».
- **Beaucoup de sculpteurs sont déjà des peintres du deck** (Michel-Ange, Léonard pour ses
  projets, Degas, Gauguin, Matisse, Picasso, Modigliani…). Leur entrée de créateur et leur nom
  restent ceux de la peinture (validation déjà écrite pour la photo).
- **Copies romaines et répliques** : une œuvre grecque connue par une copie romaine est
  présentée par sa copie la plus célèbre, avec une date double (« original v. 450 av. J.-C.,
  copie romaine »). Plusieurs fontes d'un même bronze (Le Penseur) comptent pour une seule
  œuvre.
- Les dates avant notre ère s'écrivent « v. 190 av. J.-C. » / "c. 190 BC" ; les siècles
  « XIIe–XVe s. » / "12th–15th c.".

Ce que fait l'extension Engrami (vérifié en publiant la photo) : elle ne déplace jamais une
note installée ; elle crée les decks par leur nom ; une carte retirée reçoit le tag
`Engrami::Deleted` et reste dans Anki.

## 4. Approches envisagées

- **A. Un module « sculpture » à part, sur le modèle de la photo — retenue par Nayan.**
  `src/art_history/sculpture.py` et `data/sculpture-1.yml`, avec leurs propres modèles de
  sélection, contrôles et types de cartes. Il reprend la mécanique de la photo et ajoute
  l'œuvre anonyme rattachée à une civilisation. Le code de la peinture et de la photo ne bouge
  pas.
- **B. Généraliser d'abord la photo en un moteur commun « branche »**, puis y brancher la
  sculpture. Écartée pour l'instant : il faudrait réécrire du code qui produit des cartes
  publiées, juste après une grosse publication. On mettra en commun plus tard, avec trois
  branches sous les yeux.
- **C. La sculpture comme niveaux 4 et 5 de la peinture.** Écartée : Nayan a choisi des
  branches séparées, et les ids de cartes porteraient des noms de peinture.

## 5. Ce qui est décidé

### 5.1 Place dans le deck

```
Histoire de l'art
├─ Peinture
├─ Photographie
└─ Sculpture
   └─ 1 · Incontournables
      ├─ Sculptures célèbres
      ├─ Sculpteurs
      ├─ Courants et civilisations
      └─ Chronologie
```

En anglais : `Art History::Sculpture::1 · Essentials::…` (noms anglais des modules au choix du
constructeur, cohérents avec ceux de la photo).

### 5.2 Les modules et leurs cartes

Mêmes principes que la peinture et la photo : l'image d'abord, une seule chose par carte, un
« à retenir » au verso, jamais une carte et son inverse l'une après l'autre, les sources au
verso. Et les règles tirées de la grande relecture : aucune carte ne montre la même image
qu'une autre carte du même niveau avec presque la même réponse ; les accords suivent le genre
(« née », « sculptrice »…) ; les dates incertaines portent « v. ».

**Sculptures célèbres.** Chaque œuvre a soit la carte « Qui ? », soit la carte « D'où et de
quand ? », jamais les deux.

| Recto | Verso |
| --- | --- |
| l'œuvre (auteur connu) : « Qui a sculpté cette œuvre ? » | l'auteur, puis titre, date, lieu de conservation |
| l'œuvre (anonyme) : « D'où et de quand vient-elle ? » | la civilisation et la région, l'époque, puis titre et lieu |
| l'œuvre : « Quelle est cette œuvre ? » | le titre, et une ligne « à retenir » |
| l'œuvre : « De quand date-t-elle ? » | la date (siècle ou année, « v. » si incertaine) |
| titre et auteur (ou civilisation) | l'œuvre, en image (on se la représente avant de retourner) |

**Sculpteurs** (≈ 35, ceux qui ont leur propre fiche).

| Recto | Verso |
| --- | --- |
| le sculpteur | pays, dates, courant principal |
| le sculpteur | 2 ou 3 œuvres phares, en images (choisies à la main) |
| une anecdote marquante | le sculpteur |
| une autre œuvre : « Qui l'a sculptée ? » | le sculpteur, et ce qui trahit sa main |
| deux œuvres côte à côte (Canova ou Thorvaldsen, Rodin ou Camille Claudel, Brancusi ou Arp, Moore ou Hepworth…) | qui a fait chacune, et ce qui les distingue |

Un sculpteur déjà présent comme peintre dans la peinture (Michel-Ange, Degas, Picasso…) n'a
pas de carte « pays, dates, courant » ni d'anecdote côté sculpture : ces faits sont déjà
appris. Il garde ses œuvres phares sculptées, les cartes « autre œuvre » et les paires.

**Courants et civilisations.** Là où il y a des auteurs, ce sont des courants (Renaissance
florentine, baroque, néoclassicisme, Rodin et la modernité, avant-gardes, sculpture
contemporaine…) ; là où il n'y en a pas, des civilisations (Égypte ancienne, Grèce classique,
Grèce hellénistique, Rome, art roman, art gothique, Ife et Bénin, Gandhara, art khmer,
bronzes chola, Chine des Qin, Japon de Kamakura, Olmèques, Aztèques, Rapa Nui…).

| Recto | Verso |
| --- | --- |
| le courant ou la civilisation | la période et le lieu |
| le courant ou la civilisation | 3 traits visibles qui permettent de le reconnaître |
| le courant | 2 ou 3 figures (pas pour une civilisation sans auteurs) |
| l'œuvre emblématique (prise dans la période annoncée) | le courant ou la civilisation |

Un courant peut renvoyer à un mouvement de peinture quand ils se répondent (baroque,
néoclassicisme, cubisme…), dans un seul sens comme pour la photo : écrit côté sculpture, visible
seulement sur les cartes de la sculpture. Les courants de la sculpture ont leurs propres ids,
qui ne rencontrent jamais ceux de la peinture ni de la photo.

**Chronologie** (≈ 15 jalons) : découverte du Laocoon (déjà en peinture : la carte sculpture
doit poser une autre question), la Vénus de Milo retrouvée (1820), les marbres d'Elgin à Londres
(1816), le David de Michel-Ange installé (1504), Rodin et *L'Âge d'airain* (1877), l'Armory
Show (1913), la découverte de l'armée de terre cuite (1974), le procès Brancusi contre les
États-Unis (1928)…

| Recto | Verso |
| --- | --- |
| un jalon | l'année et ce qu'il change |
| une année et un lieu | ce qui s'y passe |

### 5.3 La première tranche : « Sculpture · 1 · Incontournables »

| Contenu | Volume |
| --- | --- |
| Sculptures célèbres | ≈ 150 : ≈ 100 Occident (Antiquité gréco-romaine comprise), ≈ 50 reste du monde |
| Sculpteurs avec leur propre fiche | ≈ 35 |
| Œuvres d'entraînement | ≈ 45 : 3 ou 4 pour ≈ 12 sculpteurs à la main reconnaissable |
| Paires qu'on confond | ≈ 5 |
| Courants et civilisations | ≈ 20 |
| Jalons | ≈ 15 |

Cela donne de l'ordre de 900 à 1 000 cartes par édition. Équilibre à tenir : toutes les
grandes époques ont leur part, aucun sculpteur ne domine (4 œuvres célèbres au plus), les
femmes sont présentes (Camille Claudel, Hepworth, Bourgeois, Kusama…), et les 50 œuvres hors
Occident se répartissent entre l'Afrique, l'Asie et les Amériques (aucune des trois sous
≈ 12).

### 5.4 Garanties pour ne rien casser

- Aucun id existant ne change. Les nouveaux decks et types de cartes reçoivent des ids neufs,
  préfixés (`sculpture-…`, `sculptor-…`) ; tags `branch::sculpture` et `level::sculpture-1`.
- Les œuvres entrent dans `data/catalog.yml` sans toucher aux entrées existantes : 0 entrée
  existante modifiée.
- Avant la publication, `make compare` contre la version publiée : 0 note existante modifiée
  ou retirée, seules des notes `branch::sculpture` ajoutées.
- `make check`, `make verify-media` et la CI passent ; chaque image est ouverte au moins une
  fois par quelqu'un pendant la sélection.
- Avant la publication, une relecture de contenu de toutes les cartes de la branche (faits,
  langue, images), comme la grande relecture du 2026-12-24.
- La publication attend le feu vert de Nayan ; avant d'agir dans son Anki, Claude lui dit
  exactement ce qu'il va y faire.

### 5.5 Le rythme dans Anki

Chaque module donne 1 nouvelle carte par jour : la branche ajoute 4 nouvelles cartes par jour.
Après la publication, Claude règle par AnkiConnect : les 4 modules sur « Histoire de l'art —
1 nouvelle/jour », « Sculpture » et son niveau sur « Histoire de l'art — niveaux », dont la
limite passe de 28 à 32.

## 6. Ce qui est laissé au constructeur

- L'organisation du code dans `sculpture.py` (modèles pydantic, contrôles, cartes), les textes
  dans `locales.py`, l'intégration à `make fetch` et au build.
- Les noms exacts des types de cartes et des clés de decks, avec des ids neufs.
- Comment récupérer la civilisation : champ éditorial de la sélection (proposé), éventuellement
  aidé par Wikidata (P2596, culture) sans en dépendre.
- La sélection : les œuvres, les vues choisies, les sculpteurs, les textes, dans le respect des
  volumes et des équilibres.
- La documentation : `docs/sculpture-1.md` sur le modèle de `docs/photo-1.md`, la section
  « Branches » du ROADMAP, le README.
