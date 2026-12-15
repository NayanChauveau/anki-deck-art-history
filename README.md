# Histoire de l'art — Anki et Engrami

Reconnaître les tableaux, leurs peintres et leurs mouvements. Les cartes sont générées depuis
une base de tableaux importée de Wikidata : on n'écrit jamais de carte à la main.

Premier jet : les 10 tableaux les plus connus (classés par nombre d'articles Wikipédia) et
leurs 9 peintres, soit 19 cartes, en deux éditions complètes : française et anglaise.
Les deux peuvent être installées dans la même collection Anki.

## Les cartes

| Sous-deck | Recto | Verso |
| --- | --- | --- |
| Œuvres | l'image du tableau : « Qui a peint ce tableau ? » | le peintre (dates), puis titre, année, mouvement, musée |
| Peintres | « À quel(s) mouvement(s) rattache-t-on X ? » | les mouvements, dates, œuvres du deck |

## Fonctionnement

```text
Wikidata (QLever) ──make fetch──▶ data/catalog.yml ──make build──▶ dist/art-history-{fr,en}.apkg
                                   (versionné, FR+EN)              dist/engrami/{fr,en}/deck.json
                                                                   build/preview/{fr,en}/index.html
```

- `make fetch` lit Wikidata via [QLever](https://qlever.dev), un miroir rapide : le serveur
  officiel dépasse son délai quand il classe tous les tableaux. Seuls les tableaux avec un seul
  peintre et une image sont retenus (`--limit` pour en prendre plus). Si Commons ne peut pas
  servir l'image (original trop lourd), l'image de l'article Wikipédia est retenue à la place.
- Chaque libellé (titre, peintre, mouvement, musée) est importé en français et en anglais ;
  s'il manque dans une langue, on prend l'autre ou le libellé neutre de Wikidata.
- Les textes fixes et les identifiants Anki de chaque édition sont dans `locales.py`.
- `make build` ne lit que `data/catalog.yml`. Les images sont téléchargées depuis Wikimedia
  Commons dans `build/cache/` (jamais versionnées), puis intégrées aux paquets sous un nom
  dérivé de leur contenu.
- `make check` lance ruff et pytest. La CI construit le deck, le valide avec `engrami check`
  et le publie sur engrami.app à chaque push sur `main` quand le secret `ENGRAMI_TOKEN` existe.

Le code est dans `src/art_history/` : `wikidata.py` (requêtes), `catalog.py` (la base),
`locales.py` (les éditions), `cards.py` (les types de cartes), `media.py` (images), `deck.py` (Anki, Engrami, aperçu).

## Développer

```sh
uv sync --frozen --extra dev
make fetch    # réimporter la base depuis Wikidata
make build
make check
python3 -m http.server 8000 --bind 127.0.0.1 --directory build   # puis /preview/fr/ ou /preview/en/
```

Les identifiants de cartes (`<type>::<QID>`), les espaces de noms, les identifiants de modèle
et ceux des decks de chaque édition sont permanents : ne jamais les renommer ni les réutiliser.
