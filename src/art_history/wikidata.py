"""Read paintings, painters and movements from Wikidata, and freeze them in `data/catalog.yml`.

Queries run on QLever (a fast Wikidata mirror): the official endpoint times out when ranking
every painting by fame. Fame = number of Wikipedia articles (sitelinks) about the painting.
"""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from collections import defaultdict

ENDPOINT = "https://qlever.dev/api/wikidata"
USER_AGENT = "art-history-anki/0.1 (personal study deck)"
PREFIXES = """PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX wikibase: <http://wikiba.se/ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
"""
ENTITY = "http://www.wikidata.org/entity/"
# Label language order for each edition; "mul" is the language-neutral label.
FALLBACKS = {"fr": ("fr", "en", "mul"), "en": ("en", "mul", "fr")}
PAINTING = "Q3305213"
PAINTING_PROPERTIES = {
    "P170": "creator",
    "P571": "date",
    "P18": "image",
    "P135": "movement",
    "P195": "collection",
}
PAINTER_PROPERTIES = {"P135": "movement", "P569": "birth", "P570": "death"}


def query(sparql: str) -> list[dict[str, str]]:
    data = urllib.parse.urlencode({"query": PREFIXES + sparql}).encode()
    request = urllib.request.Request(
        ENDPOINT,
        data,
        headers={"Accept": "application/sparql-results+json", "User-Agent": USER_AGENT},
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        bindings = json.load(response)["results"]["bindings"]
    rows = []
    for row in bindings:
        flat = {key: value["value"] for key, value in row.items()}
        flat.update({f"{key}@lang": v["xml:lang"] for key, v in row.items() if "xml:lang" in v})
        rows.append(flat)
    return rows


def qid(value: str) -> str:
    return value.removeprefix(ENTITY)


def values(qids) -> str:
    return " ".join(f"wd:{q}" for q in sorted(set(qids)))


def most_famous_paintings(limit: int) -> list[tuple[str, int]]:
    rows = query(
        f"""SELECT ?item ?sitelinks WHERE {{
  ?item wdt:P31 wd:{PAINTING} ; wikibase:sitelinks ?sitelinks .
}} ORDER BY DESC(?sitelinks) LIMIT {int(limit)}"""
    )
    return [(qid(row["item"]), int(row["sitelinks"])) for row in rows]


def claims(qids, properties: dict[str, str]) -> dict[str, dict[str, list[str]]]:
    """`{qid: {name: [values]}}`; entity values become QIDs."""
    branches = " UNION ".join(
        f'{{ ?item wdt:{pid} ?value . BIND("{name}" AS ?property) }}'
        for pid, name in properties.items()
    )
    rows = query(
        f"SELECT ?item ?property ?value WHERE {{ VALUES ?item {{ {values(qids)} }} {branches} }}"
    )
    result: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    for row in rows:
        found = result[qid(row["item"])][row["property"]]
        value = qid(row["value"])
        if value not in found:
            found.append(value)
    return {
        key: {name: sorted(items) for name, items in props.items()} for key, props in result.items()
    }


def labels(qids) -> dict[str, dict[str, str]]:
    """`{qid: {language: label}}` for each language in FALLBACKS, falling back in order."""
    rows = query(
        f"""SELECT ?item ?label WHERE {{
  VALUES ?item {{ {values(qids)} }}
  ?item rdfs:label ?label . FILTER(LANG(?label) IN ("fr", "en", "mul"))
}}"""
    )
    found: dict[str, dict[str, str]] = defaultdict(dict)
    for row in rows:
        found[qid(row["item"])][row["label@lang"]] = row["label"]
    return {
        key: {
            language: next((by[lang] for lang in order if lang in by), key)
            for language, order in FALLBACKS.items()
        }
        for key in set(qids)
        for by in [found.get(key, {})]
    }
