# Branche Photographie — document de conception

Date : 2026-12-24. Statut : approuvé par Nayan le 2026-12-24.

## 1. Pourquoi

Les trois niveaux de peinture sont terminés. Nayan veut ouvrir d'autres arts en **branches** à
côté de la peinture, dans le même deck « Histoire de l'art ». La photographie vient en premier
(l'architecture sera un deck à part, voir `2026-12-24-architecture-branch-design.md`).

Ce que la branche doit permettre, et rien de plus :

1. **Reconnaître les photos célèbres** : devant la photo, dire son titre, son auteur, sa date et
   son contexte.
2. **Connaître les photographes** : qui ils sont, leurs photos phares, et reconnaître leur
   regard sur une photo qu'on n'a jamais vue.

La technique (procédés, appareils) et la lecture d'image ne sont là que pour situer, pas pour
elles-mêmes.

## 2. Objectifs, non-objectifs, anti-objectifs

**Objectifs**

- Ranger la peinture dans un sous-deck « Peinture » et ajouter un sous-deck « Photographie »,
  dans le même deck Engrami, en français et en anglais.
- Les photos célèbres **à parts égales** entre la photo comme art (Stieglitz, Weston,
  Cartier-Bresson, Arbus, Gursky…) et les icônes de l'histoire (Iwo Jima, le Che de Korda, la
  fillette au napalm, l'homme de Tiananmen, *Earthrise*…).
- Une première tranche, « Photographie · 1 · Incontournables », complète à elle seule.

**Non-objectifs**

- Les modules Lire une image, Vocabulaire et Musées : ils ne servent pas les deux objectifs.
- L'histoire des procédés pour elle-même : seuls les jalons qui aident à dater une photo
  entrent dans la chronologie.
- Les images d'institutions sans auteur identifié (*Pale Blue Dot*, photos de la NASA sans
  photographe nommé) : chaque photo a un photographe connu.

**Anti-objectifs**

- **Casser la peinture.** Aucune carte de peinture ne change d'id, de contenu ou de tags, aucune
  n'est retirée, et Nayan ne perd aucune révision. C'est la contrainte la plus forte de ce
  chantier (voir 5.1 et 5.5).
- Une branche qui ne serait qu'une liste de photos sans les photographes, ou l'inverse.
- Un déséquilibre au profit des photos de guerre, ou au profit des seuls Américains : les
  époques (des années 1820 à aujourd'hui) et les pays ont leur part.

## 3. Contraintes

Celles du dépôt (AGENTS.md), toutes conservées : sélection éditoriale écrite à la main ;
catalogue généré par `make fetch`, jamais corrigé à la main ; aucune carte écrite à la main ;
français et anglais pour chaque texte ; on ne renomme ni ne réutilise jamais un id de carte
(`<kind>::<id>`), un id de mouvement, les espaces de noms, les ids de modèle ou de deck ; les
builds ne lisent que `data/` ; les images sont des liens vers le site GitHub Pages
d'anki-deck-art-history-media, jamais renommées ni supprimées.

Ce que disent les données (relevé du 2026-12-24) :

- `make fetch` lit déjà, pour chaque œuvre, son auteur (P170) et son image (P18) : une photo a
  exactement les mêmes données qu'un tableau.
- Wikidata décrit mal les photos : environ 10 000 photos ont un auteur, mais beaucoup de photos
  célèbres sont mal typées. La sélection se fait à la main, par id Wikidata, plus encore qu'en
  peinture. Une photo célèbre sans élément Wikidata est écartée.
- Les photos iconiques du XXe siècle sont pour la plupart protégées : leur image vient de
  Wikipedia en anglais (droits ignorés, comme pour la peinture), souvent par une surcharge
  `image:` dans la sélection.

Ce que fait l'extension Engrami dans Anki (lu dans son code, `engine.py`) :

- Elle ne déplace **jamais** une note déjà installée : le deck d'une note ne sert qu'à la
  création. Une mise à jour ne touche que les champs et les tags.
- Elle range les nouvelles notes en cherchant leur deck **par son nom**, et le crée s'il
  n'existe pas.

## 4. Approches envisagées

- **A. Même catalogue, sélection et cartes propres à la photo — retenue.** Les photos et les
  photographes entrent dans `data/catalog.yml` comme des œuvres et des créateurs, récupérés par
  le même `make fetch`. La branche a sa propre sélection (`data/photo-1.yml`), ses propres
  mouvements et ses propres types de cartes, formulés pour la photo (« Qui a pris cette
  photo ? »). On réutilise images, contrôles, publication et presets.
- **B. Réutiliser la machine des niveaux telle quelle**, la photo comme un niveau de plus avec
  d'autres textes. Écartée : les ids de cartes porteraient pour toujours des noms de peinture
  (`painter-…`), et les modules propres à la peinture n'ont pas de sens ici.
- **C. Un catalogue séparé**, comme pour l'architecture. Écartée : inutile, une photo a les
  mêmes données qu'un tableau.

Nayan a choisi A.

## 5. Ce qui est décidé

### 5.1 Étape 0 : ranger la peinture dans « Peinture »

Dans l'Anki de Nayan, c'est **déjà fait** (2026-12-24) : les cartes de chaque module ont été
déplacées vers `Histoire de l'art::Peinture::<niveau>::<module>`, les anciens decks vides
supprimés, les presets réappliqués ; les 6 670 cartes, les 71 cartes commencées et leurs 656
révisions sont intactes.

Dans le dépôt, il reste à faire suivre le build :

- Les sous-decks deviennent `Histoire de l'art::Peinture::1 · Incontournables::Chefs-d'œuvre`
  (en anglais : `Art History::Painting::1 · Essentials::…`, selon les noms anglais actuels),
  dans le `.apkg` comme dans `deck.json`. Seuls les **noms affichés** changent : les ids de
  deck, les ids de cartes, l'espace de noms, le modèle et le deck Engrami restent les mêmes.
- **Contrôle obligatoire avant toute publication** : comparer le `deck.json` produit à celui
  de la version publiée. Attendu : 0 note retirée, 0 note ajoutée, 0 champ modifié, 0 tag
  modifié ; seul le chemin de deck des notes change. Toute autre différence bloque la
  publication.
- Les noms produits pour l'édition française doivent être **exactement** ceux de l'Anki de
  Nayan, caractère pour caractère (« · », apostrophes, accents), sinon Engrami créerait des
  decks en double pour les prochaines cartes. Ses decks aujourd'hui :
  `Histoire de l'art::Peinture::1 · Incontournables`, `…::2 · Amateur`, `…::3 · Amateur éclairé`,
  chacun avec `Chefs-d'œuvre`, `Peintres`, `Mouvements`, `Chronologie`, `Style`,
  `Lire un tableau`, `Vocabulaire`, `Musées`. Contrôle : lire ses noms de decks par AnkiConnect
  (lecture seule) et les comparer aux chemins du `deck.json` français. Seule l'édition
  française est installée chez lui ; en anglais, le deck intermédiaire s'appelle « Painting ».
- La référence de la comparaison est le build du dernier commit publié (aujourd'hui
  `e7616c2`, publié par la CI), refait en local avec le même `uv.lock` avant tout changement.
- Le texte de description du deck mentionne la photographie à côté de la peinture.
- Cette étape peut être publiée seule, avant la photo : elle ne change rien pour l'Anki de
  Nayan (Engrami ne déplace pas les notes installées, et elles sont déjà au bon endroit).

**Pas avant** : ne rien publier avec de nouvelles cartes de peinture tant que cette étape
n'est pas faite, sinon elles recréeraient les anciens decks.

### 5.2 Place dans le deck

```
Histoire de l'art
├─ Peinture
│  ├─ 1 · Incontournables
│  ├─ 2 · Amateur
│  └─ 3 · Amateur éclairé
└─ Photographie
   └─ 1 · Incontournables
      ├─ Photos célèbres
      ├─ Photographes
      ├─ Mouvements
      └─ Chronologie
```

### 5.3 Les modules et leurs cartes

Mêmes principes que la peinture (ROADMAP, section 4) : l'image d'abord, une seule chose par
carte, un « à retenir » au verso, les deux sens seulement quand c'est utile, jamais une carte
et son inverse l'une après l'autre, les confusions traitées de front, les sources au verso.

**Photos célèbres.**

| Recto | Verso |
| --- | --- |
| la photo : « Qui a pris cette photo ? » | le photographe, puis titre, date, contexte |
| la photo : « Quelle est cette photo ? » | le titre et le contexte (lieu, événement) ; une ligne « à retenir » |
| la photo : « De quand date-t-elle ? » | l'année |
| titre et photographe | la photo (on se la représente avant de retourner) |

**Photographes.**

| Recto | Verso |
| --- | --- |
| le photographe | pays, période, courant principal |
| le photographe | 2 ou 3 photos phares, en images |
| une anecdote marquante | le photographe |
| une photo moins connue : « Qui a pris cette photo ? » | le photographe, et ce qui trahit son regard |
| deux photos côte à côte (Cartier-Bresson ou Doisneau, Weston ou Adams, Avedon ou Penn…) | qui a pris chacune, et ce qui les distingue |

**Mouvements** (en léger : de quoi situer un photographe).

| Recto | Verso |
| --- | --- |
| le courant (pictorialisme, Straight photography, Nouvelle Vision, photographie humaniste, photojournalisme, école de Düsseldorf…) | la période et le lieu |
| le courant | 3 traits visibles |
| le courant | 2 ou 3 figures |
| la photo emblématique du courant | le courant |

Un courant peut renvoyer à un mouvement de peinture des niveaux 1 à 3 quand ils se répondent
(Man Ray et le surréalisme, Moholy-Nagy et le Bauhaus, le pictorialisme et l'impressionnisme).
Le renvoi va **dans un seul sens** : il est écrit côté photo et n'apparaît que sur les cartes
de la photo ; les cartes de peinture ne changent pas. Les courants de la photo ont leurs propres
ids ; photos et photographes se rattachent à eux, jamais directement à un mouvement de
peinture. Un créateur déjà présent côté peinture (Hockney, par exemple) garde son entrée et son
nom : la sélection photo ne peut pas corriger le nom d'un créateur utilisé par la peinture
(validation).

**Chronologie.**

| Recto | Verso |
| --- | --- |
| un jalon (Niépce 1827, daguerréotype 1839, Kodak 1888, Leica 1925, *Life* 1936, Magnum 1947, Polaroid 1948, *The Family of Man* 1955, l'appareil numérique…) | l'année et ce qu'il change |
| une année et un lieu | ce qui s'y passe |

(« De quand date cette photo ? » est dans Photos célèbres, comme « De quand date cette
œuvre ? » est dans la Chronologie de la peinture : le constructeur choisit le module où la
ranger, sans changer le contenu.)

### 5.4 La première tranche : « Photographie · 1 · Incontournables »

| Contenu | Volume |
| --- | --- |
| Photos célèbres | ≈ 150 : ≈ 75 photo d'art, ≈ 75 icônes de l'histoire |
| Photographes avec leurs propres cartes | ≈ 40 |
| Photos d'entraînement | ≈ 60 : 3 à 5 pour ≈ 15 photographes au regard reconnaissable |
| Paires qu'on confond | ≈ 6 |
| Courants | ≈ 12 |
| Jalons | ≈ 15 |

Cela donne de l'ordre de 1 000 cartes par édition.

### 5.5 Garanties pour ne rien casser

- Aucun id existant ne change : ids de cartes, de decks, de modèle, espaces de noms, id du deck
  Engrami. Les nouveaux decks et types de cartes reçoivent des ids neufs, préfixés pour ne
  jamais rencontrer ceux de la peinture (par exemple `photo-…`).
- Les photos entrent dans `data/catalog.yml` sans toucher aux entrées existantes : `make fetch`
  est incrémental, il ne récupère que les nouvelles œuvres. Contrôle : 0 entrée existante
  modifiée dans le catalogue.
- Avant chaque publication, la comparaison du `deck.json` avec la version publiée : 0 note de
  peinture retirée ou modifiée, seules les notes de la photo sont ajoutées.
- `make check` (tests, validation, contrôles) passe, `make verify-media` confirme que toutes
  les images sont servies, et la CI fait les mêmes contrôles avant de publier.
- Les ids de la photo publiés deviennent permanents comme les autres ; un retrait passe par
  `data/retired-cards.txt`.
- Chaque publication attend le feu vert de Nayan.

### 5.6 Le rythme dans Anki

Chaque module donne 1 nouvelle carte par jour : la branche ajoute 4 nouvelles cartes par jour.
Ces réglages ne sont pas dans le build ; ils vivent dans l'Anki de Nayan et Claude les règle
par AnkiConnect après la publication, comme pour les niveaux. Aujourd'hui, la racine
« Histoire de l'art », « Peinture » et les trois niveaux sont sur « Histoire de l'art —
niveaux » (24 par jour) ; les modules sur « 1 nouvelle/jour ». Les modules de la photo prennent le preset « Histoire de
l'art — 1 nouvelle/jour » ; « Photographie » et son « 1 · Incontournables » prennent
« Histoire de l'art — niveaux », dont la limite passe de 24 à 28 (sans effet sur les niveaux de
peinture, qui n'ont que 8 modules).

## 6. Ce qui est laissé au constructeur

- L'organisation du code : chargement de `data/photo-1.yml` à côté de `data/level-*.yml`,
  modèles pydantic de la sélection photo, découpage de `cards.py`, textes dans `locales.py`.
- Les noms exacts des types de cartes, des tags (proposition : `branch::photo`, en plus d'un
  tag de niveau propre à la branche) et des clés de decks, avec des ids neufs.
- La sélection : les photos, les photographes, les textes, dans le respect des volumes, de
  l'équilibre art / histoire et de l'équilibre entre époques et pays.
- Le découpage en étapes publiables : l'étape 0 seule d'abord, puis photos célèbres et
  photographes, puis courants et chronologie.
- La documentation : `docs/photo-1.md` sur le modèle de `docs/niveau-3.md`, une section
  « Branches » dans docs/ROADMAP.md, le README.
