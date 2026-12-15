"""Painting images: downloaded from Wikimedia Commons at build time, never versioned.

Downloads are cached in `build/cache/`; the files bundled in the decks are content-addressed
(`art-<sha256>.<ext>`), so a changed image gets a new name and Anki picks it up.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from art_history.wikidata import USER_AGENT

WIDTH = 1200
THUMBNAIL = "https://commons.wikimedia.org/wiki/Special:FilePath/{name}?width={width}"


class UnusableImage(Exception):
    pass


def get_json(url: str) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def wikipedia_image(item: str) -> str | None:
    """Lead image of the painting's Wikipedia article (French, else English)."""
    entity = get_json(
        "https://www.wikidata.org/w/api.php?action=wbgetentities&props=sitelinks&format=json"
        f"&sitefilter=frwiki|enwiki&ids={item}"
    )["entities"][item]["sitelinks"]
    for site in ("frwiki", "enwiki"):
        if site not in entity:
            continue
        title = urllib.parse.quote(entity[site]["title"])
        pages = get_json(
            f"https://{site[:2]}.wikipedia.org/w/api.php?action=query&prop=pageimages"
            f"&piprop=name&format=json&titles={title}"
        )["query"]["pages"]
        for page in pages.values():
            if page.get("pageimage"):
                return page["pageimage"].replace("_", " ")
    return None


def usable_image(name: str, item: str, cache: Path) -> str:
    """`name` if Commons can serve it, else the Wikipedia lead image (downloaded into the cache)."""
    try:
        download(name, cache)
        return name
    except UnusableImage:
        fallback = wikipedia_image(item)
        if not fallback or fallback == name:
            raise
        download(fallback, cache)
        return fallback


def extension(data: bytes) -> str:
    """File extension from the image bytes (Commons may serve JPEG, PNG or WebP)."""
    if data.startswith(b"\xff\xd8"):
        return ".jpg"
    if data.startswith(b"\x89PNG"):
        return ".png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return ".webp"
    raise ValueError(f"unknown image format: {data[:12]!r}")


def download(name: str, cache: Path) -> Path:
    key = hashlib.sha256(f"{name}@{WIDTH}".encode()).hexdigest()[:20]
    path = cache / key
    if path.exists():
        return path
    url = THUMBNAIL.format(name=urllib.parse.quote(name), width=WIDTH)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                data = response.read()
            break
        except urllib.error.HTTPError as error:
            if error.code == 422:  # Commons cannot thumbnail some huge originals.
                raise UnusableImage(name) from error
            if error.code != 429 or attempt == 3:
                raise
            time.sleep(2**attempt * 5)
    cache.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def bundle(names: set[str], root: Path) -> dict[str, Path]:
    """`{commons name: content-addressed file in build/media}`."""
    media = root / "build/media"
    media.mkdir(parents=True, exist_ok=True)
    result = {}
    for name in sorted(names):
        source = download(name, root / "build/cache")
        data = source.read_bytes()
        digest = hashlib.sha256(data).hexdigest()[:20]
        target = media / f"art-{digest}{extension(data)}"
        if not target.exists():
            shutil.copyfile(source, target)
        result[name] = target
    return result
