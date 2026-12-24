"""Small helpers to query Wikidata through QLever, a fast Wikidata mirror.

The official endpoint times out on the larger queries; QLever answers them in seconds.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict

# QLever by default; ART_HISTORY_SPARQL=https://query.wikidata.org/sparql switches to the official
# endpoint, which is slower on large queries but has its own rate limits.
ENDPOINT = os.environ.get("ART_HISTORY_SPARQL") or "https://qlever.dev/api/wikidata"
USER_AGENT = "art-history-anki/0.1 (personal study deck)"
PREFIXES = """PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX wikibase: <http://wikiba.se/ontology#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
"""
ENTITY = "http://www.wikidata.org/entity/"
# Label language order for each edition; "mul" is the language-neutral label.
FALLBACKS = {"fr": ("fr", "en", "mul"), "en": ("en", "mul", "fr")}


def query(sparql: str) -> list[dict[str, str]]:
    data = urllib.parse.urlencode({"query": PREFIXES + sparql}).encode()
    request = urllib.request.Request(
        ENDPOINT,
        data,
        headers={"Accept": "application/sparql-results+json", "User-Agent": USER_AGENT},
    )
    for attempt in range(6):
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                bindings = json.load(response)["results"]["bindings"]
            break
        except urllib.error.HTTPError as error:
            if error.code not in (429, 502, 503, 504) or attempt == 5:
                raise
            time.sleep(15 * 2**attempt)  # Rate limit or overloaded server: wait 15 s, 30 s, 60 s…
        except (urllib.error.URLError, TimeoutError):
            if attempt == 5:
                raise
            time.sleep(15 * 2**attempt)  # Network timeout: same waits.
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


PREFERRED = "http://wikiba.se/ontology#PreferredRank"
DEPRECATED = "http://wikiba.se/ontology#DeprecatedRank"


def best_claims(qids, properties: dict[str, str]) -> dict[str, dict[str, list[str]]]:
    """Like `claims`, but per property only the preferred-rank values when there are any,
    else the normal-rank ones; deprecated values never count."""
    branches = " UNION ".join(
        f"{{ ?item p:{pid} ?statement . ?statement ps:{pid} ?value ; wikibase:rank ?rank . "
        f'BIND("{name}" AS ?property) }}'
        for pid, name in properties.items()
    )
    rows = query(
        "PREFIX p: <http://www.wikidata.org/prop/>\n"
        "PREFIX ps: <http://www.wikidata.org/prop/statement/>\n"
        f"SELECT ?item ?property ?value ?rank WHERE {{ VALUES ?item {{ {values(qids)} }} "
        f"{branches} }}"
    )
    ranked: dict[str, dict[str, dict[bool, list[str]]]] = defaultdict(
        lambda: defaultdict(lambda: {True: [], False: []})
    )
    for row in rows:
        if row["rank"] == DEPRECATED:
            continue
        found = ranked[qid(row["item"])][row["property"]][row["rank"] == PREFERRED]
        if row["value"] not in found:
            found.append(row["value"])
    return {
        key: {name: sorted(by[True] or by[False]) for name, by in props.items()}
        for key, props in ranked.items()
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
