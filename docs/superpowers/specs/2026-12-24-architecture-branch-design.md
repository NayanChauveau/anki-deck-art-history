# Branche Architecture — document de conception

Date : 2026-12-24. Statut : en attente. Nayan préfère finalement un **deck « Architecture » à
part** (même dépôt et mêmes outils, son propre projet Engrami et ses propres niveaux) plutôt
qu'une branche du deck de peinture ; la section 5.1 est à revoir en ce sens quand on reprendra
ce chantier. Le reste de la conception tient.

## 1. Pourquoi

Les trois niveaux de peinture sont terminés (6 670 cartes par édition). Creuser encore la
peinture n'apporterait que des peintres de plus en plus secondaires, et le niveau 3 manquait
déjà de matière. On ouvre donc d'autres arts, en **branches à part** à côté des niveaux, et on
commence par **l'architecture**, l'art devant lequel Nayan se sent le plus démuni.

La branche doit permettre deux choses, à parts égales :

1. **Reconnaître les grands monuments du monde** : le nom, l'architecte, le lieu, la date, et
   ce qu'il faut en retenir (le Panthéon, Sainte-Sophie, Angkor Vat, la Sagrada Família, la
   villa Savoye…).
2. **Lire n'importe quel bâtiment** : devant une église de village, une mosquée, un temple ou
   un immeuble jamais vus, dire le style, l'époque et la région, et pourquoi (« arcs en plein
   cintre, murs épais, petites fenêtres : roman, XIe-XIIe siècle »).

C'est le pendant exact des points 1 et 2 de la promesse de la peinture (voir docs/ROADMAP.md) :
le cœur de la branche est le point 2, passer de « je connais ce monument » à « je sais regarder
un bâtiment ».

## 2. Objectifs, non-objectifs, anti-objectifs

**Objectifs**

- Une branche « Architecture » dans le même deck, publiée sur Engrami comme les niveaux, en
  français et en anglais.
- **Mondiale et sur toute l'histoire** : de l'Égypte ancienne et de la Grèce à l'architecture
  contemporaine, Europe, monde islamique, Asie, Amériques, Afrique.
- Une première tranche, « Architecture · 1 · Incontournables », complète à elle seule ; la
  branche pourra s'approfondir plus tard (« 2 », « 3 ») sur le même principe que les niveaux.
- Les styles architecturaux qui correspondent à un mouvement de peinture y renvoient (« le
  baroque de Borromini, c'est celui de Caravage »).

**Non-objectifs (pour cette branche)**

- Sculpture, photographie, art après 1970 : d'autres branches, plus tard.
- L'urbanisme, les jardins, le design et les arts décoratifs, sauf quand un monument les
  rend incontournables (Versailles et son jardin restent un seul monument).
- L'architecture vernaculaire anonyme (maisons paysannes, régionalismes fins) : la lecture se
  fait au niveau des grands styles.

**Anti-objectifs (ce qui ferait échouer la branche même si elle fonctionne)**

- Une liste de photos de monuments à mémoriser sans jamais apprendre à lire un bâtiment.
- Un déséquilibre qui en ferait un deck sur les cathédrales françaises : chaque grande aire
  (Antiquité, Europe médiévale, Europe moderne, monde islamique, Asie, Amériques, XXe siècle)
  a sa part, comme chaque mouvement a la sienne en peinture.
- Toucher aux cartes de peinture déjà publiées : la branche ne modifie, ne renomme et ne
  retire aucune carte existante.

## 3. Contraintes

Celles du dépôt (AGENTS.md), toutes conservées :

- La sélection est éditoriale, écrite à la main ; le catalogue est généré depuis Wikidata par
  `make fetch` et jamais corrigé à la main. On n'écrit jamais de carte à la main : on ajoute un
  type de carte dans `src/art_history/cards.py`.
- Chaque texte éditorial existe en français et en anglais.
- On ne renomme ni ne réutilise jamais un id de carte publié (`<kind>::<id>`), un id de
  mouvement, les espaces de noms, les ids de modèle ou de deck. Les nouveaux decks et les
  nouveaux types de cartes reçoivent des ids neufs.
- Les builds ne lisent que `data/`. Les images sont des liens vers le site GitHub Pages
  d'anki-deck-art-history-media ; le deck ne porte aucun fichier image.
- Droits des images : ignorés, comme pour la peinture (deck personnel). Les bâtiments récents
  de pays sans liberté de panorama (la France, par exemple) ont peu de photos sur Commons ;
  on prend alors l'image de Wikipedia en anglais, comme pour les tableaux protégés.

Ce que disent les données (relevé du 2026-12-24) :

- Wikidata donne pour un bâtiment : sa photo (P18), son style (P149), son architecte (P84), sa
  date (P571), son lieu (P131, P17). En France seulement, les bâtiments qui ont à la fois un
  style et une photo se comptent par milliers : roman 2 349, gothique 1 130, néoclassique 388,
  Renaissance 275, baroque 235, mouvement moderne 137. L'entraînement à la lecture a donc de
  quoi se nourrir pour l'Europe.
- Hors d'Europe, le style est beaucoup moins souvent renseigné : les bâtiments d'entraînement
  khmers, ottomans, moghols ou japonais se choisiront davantage à la main.

## 4. Approches envisagées

- **A. Mêmes outils, données séparées — retenue.** Un catalogue des bâtiments à part, généré
  depuis Wikidata comme celui des tableaux ; une sélection écrite à la main ; de nouveaux types
  de cartes ; une liste de styles architecturaux propre, qui renvoie aux mouvements de peinture
  quand ils correspondent. On réutilise tout le reste (récupération incrémentale, images,
  validation, contrôles, publication), et la peinture reste intacte.
- **B. Tout dans le catalogue et la liste de mouvements existants.** Moins de code, mais la
  liste des mouvements deviendrait un fourre-tout (5 000 ans, des dizaines de styles sans
  équivalent en peinture) et chaque changement toucherait les données publiées. Écartée.
- **C. Un deck séparé.** Écartée : Nayan veut une branche dans le même deck.

Nayan a choisi A.

## 5. Ce qui est décidé

### 5.1 Place dans le deck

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

(En anglais : « Architecture › 1 · Essentials », avec les mêmes modules traduits.) La branche
est publiée dans le même deck Engrami que la peinture, dans chaque édition.

### 5.2 Les modules et leurs cartes

Mêmes principes de conception que la peinture (ROADMAP, section 4) : l'image d'abord, une seule
chose par carte, un « à retenir » au verso, les deux sens seulement quand c'est utile, les
confusions traitées de front, les sources au verso.

**Monuments — reconnaître.**

| Recto | Verso |
| --- | --- |
| la photo : « Quel est ce monument ? » | le nom, puis lieu, date, style ; une ligne « à retenir » |
| la photo : « Qui l'a conçu ? » (monuments à architecte connu seulement) | l'architecte |
| la photo : « Où est-il ? » | la ville et le pays |
| le nom | la photo (on se le représente avant de retourner) |

**Styles — situer l'inconnu.** Le module le plus précieux, comme « Style » en peinture.

| Recto | Verso |
| --- | --- |
| le style | la période et l'aire géographique |
| le style | 3 traits visibles caractéristiques |
| un trait ou une combinaison de traits | le style |
| le bâtiment emblématique du style | le style |
| un bâtiment d'entraînement jamais vu | le style, l'époque, et les indices qui le trahissent |
| deux bâtiments côte à côte (roman et gothique, Renaissance et baroque, Art nouveau et Art déco) | lequel est lequel, et ce qui les distingue |
| le style | le mouvement de peinture correspondant, quand il existe |

**Chronologie — ordonner.**

| Recto | Verso |
| --- | --- |
| un monument | sa date, à 25 ans près après 1400, au siècle près avant |
| deux styles | lequel vient avant |
| un événement clé (la coupole de Brunelleschi, l'ascenseur de sécurité, le béton armé, le plan Haussmann, le Bauhaus) | la date et ce qu'il change |

**Architectes — connaître les personnes.**

| Recto | Verso |
| --- | --- |
| l'architecte | siècle, pays, style principal |
| l'architecte | 2 ou 3 bâtiments phares, en images |
| une anecdote marquante | l'architecte |
| l'architecte | son maître, son élève ou son rival (Bernin contre Borromini) |

**Lire un bâtiment — les types et leurs parties.**

| Recto | Verso |
| --- | --- |
| une photo, une partie fléchée (voir 5.4) | le nom de la partie (chevet, transept, mihrab, minaret, stupa…) |
| un type de bâtiment (basilique, mosquée à cour, temple grec, pagode, château fort) | ses parties caractéristiques |
| une photo | le type de bâtiment |
| une colonne | l'ordre : dorique, ionique, corinthien, toscan, composite |

**Vocabulaire.**

| Recto | Verso |
| --- | --- |
| le terme (voûte d'ogive, arc-boutant, fronton, pilastre, muqarnas, encorbellement, mur-rideau) | la définition et un exemple en image |
| la définition | le terme |

**Villes — où voir quoi.** Le pendant des musées : Rome, Paris, Istanbul, Kyoto, Barcelone,
Le Caire…

| Recto | Verso |
| --- | --- |
| la ville | ses 3 monuments à ne pas manquer |
| le monument | la ville |

Un tag par ville permet de réviser « ce que je vais voir à Istanbul ».

### 5.3 La première tranche : « Architecture · 1 · Incontournables »

Ordres de grandeur, à affiner pendant la sélection :

| Contenu | Volume |
| --- | --- |
| Styles | ≈ 30, répartis sur toutes les aires |
| Monuments | ≈ 150, équilibrés entre les styles |
| Architectes | ≈ 40 |
| Bâtiments d'entraînement | ≈ 100, 3 à 5 par grand style |
| Paires de styles qu'on confond | ≈ 8 |
| Types de bâtiments et parties | ≈ 15 types |
| Termes | ≈ 40 |
| Événements | ≈ 15 |
| Villes | ≈ 12 |

Cela donne de l'ordre de 1 200 à 1 500 cartes par édition.

Une liste de styles de départ, pour fixer l'échelle : architecture égyptienne, grecque,
romaine, paléochrétienne et byzantine, islamique ancienne (omeyyade, abbasside), romane,
gothique, Renaissance, maniériste, baroque, classique français, rococo, néoclassique,
néogothique et historicisme, Beaux-Arts, architecture métallique, Art nouveau, Art déco,
mouvement moderne et style international, brutalisme, postmoderne, déconstructivisme et
contemporain ; ottomane, persane (safavide), moghole, chinoise impériale, japonaise
traditionnelle, khmère, hindoue (nagara et dravidienne), maya et aztèque, inca.

### 5.4 Les flèches sur les photos (choix de Nayan)

Pour montrer une partie d'un bâtiment (le chevet, le mihrab, un pilastre, des muqarnas), on
**dessine une flèche ou un contour sur la photo**, plutôt que de prendre des plans légendés ou
de poser la question en texte seul.

- La sélection donne, pour chaque carte concernée, la photo source (un fichier Commons ou
  Wikipedia, comme les surcharges `image:`) et la cible : un point ou un rectangle, en
  coordonnées relatives à l'image (de 0 à 1), pour rester valable quelle que soit la taille.
- `make fetch` télécharge la photo, la réduit comme les autres, dessine la flèche ou le
  contour (Pillow), et publie le résultat comme une **nouvelle image** sur le site des images.
  Son nom vient d'une empreinte de la photo et de la cible : changer la cible crée un nouveau
  fichier, l'ancien reste servi (on ne renomme ni ne supprime jamais une image publiée).
- Le recto montre la photo fléchée (« Comment s'appelle cette partie ? ») ; le verso, le nom,
  une définition courte et la même photo.
- Ces images servent aussi d'exemples pour le Vocabulaire quand la photo principale d'un
  monument ne montre pas le détail.
- Les coordonnées sont posées à la main ; une planche de contrôle (toutes les photos fléchées
  côte à côte) permet de vérifier d'un coup d'œil que chaque flèche tombe au bon endroit avant
  publication.

### 5.5 Le rythme dans Anki

Chaque module donne 1 nouvelle carte par jour, comme dans les niveaux : la branche ajoute
7 nouvelles cartes par jour. La limite du deck racine passe de 24 à 31 pour qu'elle ne
plafonne pas le reste.

Ces réglages ne sont pas dans le build : le deck n'emporte aucune option. Ils vivent dans l'Anki
de Nayan, réglés après la publication par AnkiConnect, comme pour les niveaux : les nouveaux
sous-decks arrivent sur le preset Default et reçoivent à la main le preset « Histoire de l'art
— 1 nouvelle/jour » (modules) ou « Histoire de l'art — niveaux » (« Architecture » et
« 1 · Incontournables »), dont la limite passe à 31.

### 5.6 Liens entre styles et mouvements de peinture (choix de Claude)

Un style architectural peut renvoyer à n'importe quel mouvement des niveaux 1 à 3 : Nayan suit
les trois niveaux en parallèle, donc aucun mouvement n'est inconnu de lui. Le renvoi est
facultatif, validé contre les mouvements existants, et ne crée pas de carte quand il n'y en a
pas.

## 6. Ce qui est laissé au constructeur

- L'organisation du code : la forme du catalogue des bâtiments (fichier séparé ou section du
  fichier généré), les modèles pydantic, le découpage de `cards.py`, le chargement des fichiers
  de la branche à côté de `data/level-*.yml`.
- Les noms exacts des fichiers (proposition : `data/architecture-1.yml` pour la sélection),
  des types de cartes (préfixés pour ne jamais rencontrer ceux de la peinture) et des tags.
- Les ids des nouveaux decks dans `locales.py`, neufs, jamais réutilisés.
- La sélection elle-même : les monuments, les bâtiments d'entraînement, les textes, dans le
  respect des volumes et de l'équilibre ci-dessus.
- Comment les images des bâtiments sans photo sur Commons sont trouvées (Wikipedia en anglais,
  puis surcharge éditoriale, comme au niveau 3).
- Le découpage en étapes publiables, sur le modèle du niveau 1 (monuments et styles d'abord,
  puis chronologie, architectes, lecture, vocabulaire, villes), chaque étape publiée seule.
- La documentation : une section « Branches » dans docs/ROADMAP.md, et un
  `docs/architecture-1.md` sur le modèle de `docs/niveau-3.md`.
