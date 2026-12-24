"""Painting images: found on the wikis, reduced, then hosted on our own GitHub Pages site.

A *source* is named `<wiki host>/<file name>`: usually `commons.wikimedia.org/…` (Wikidata's
image), else the lead image of the painting's English or French Wikipedia article, which may
be a file kept on that wiki only (protected works). Sources are downloaded once into
`build/cache/`.

`make fetch` reduces each source (at most SIZE pixels per side, JPEG) and writes it into the
image repository (`../anki-deck-art-history-media`, or $ART_HISTORY_MEDIA) under a name taken
from its content, `art-<sha256>.jpg`: a published file never changes, a changed image gets a
new name. `make publish-media` pushes that repository; GitHub Pages serves it at HOST_URL.
The cards only hold links: the decks carry no image files.
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

from art_history.wikidata import USER_AGENT

HOST_URL = "https://nayanchauveau.github.io/anki-deck-art-history-media/"
SIZE = 1000  # Longest side, in pixels.
QUALITY = 82
DOWNLOAD_WIDTH = 1280  # Source width requested from the wiki, before reduction: one of the
# standard thumbnail sizes, since Wikimedia rate-limits the others (https://w.wiki/GHai).
PAUSE = 1.0  # Seconds between two downloads, to stay under that rate limit.
COMMONS = "commons.wikimedia.org"


class UnusableImage(Exception):
    """The wiki cannot serve this file (for instance an original too large to thumbnail)."""


def media_dir(root: Path) -> Path:
    return Path(os.environ.get("ART_HISTORY_MEDIA") or root.parent / "anki-deck-art-history-media")


def fetch_url(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            if error.code in (301, 302, 303, 307, 308, 404, 422):
                # Too large to thumbnail, missing, or a redirect loop on the wiki's side.
                raise UnusableImage(url) from error
            if error.code != 429 or attempt == 4:
                raise
            time.sleep(2**attempt * 15)
        except (urllib.error.URLError, TimeoutError):
            if attempt == 4:
                raise
            time.sleep(2**attempt * 5)
    raise AssertionError("unreachable")


def split(source: str) -> tuple[str, str]:
    host, file = source.split("/", 1)
    return host, file


def wikipedia_image(articles: dict[str, str]) -> str | None:
    """Lead image of the first article that has one; `articles` maps wiki host to title."""
    for host, title in articles.items():
        url = (
            f"https://{host}/w/api.php?action=query&prop=pageimages&piprop=name&pilicense=any"
            f"&redirects=1&format=json&titles={urllib.parse.quote(title)}"
        )
        pages = json.loads(fetch_url(url))["query"]["pages"]
        for page in pages.values():
            if page.get("pageimage"):
                return f"{host}/{page['pageimage'].replace('_', ' ')}"
    return None


def thumbnail_url(host: str, file: str) -> str:
    """Direct address of the file's DOWNLOAD_WIDTH thumbnail (the original when it is smaller).

    Asked from the wiki's API: Special:FilePath redirects there too, but its redirect chain is
    rate-limited much harder."""
    query = urllib.parse.urlencode(
        {
            "action": "query",
            "titles": f"File:{file}",
            "prop": "imageinfo",
            "iiprop": "url",
            "iiurlwidth": DOWNLOAD_WIDTH,
            "redirects": 1,
            "format": "json",
            "formatversion": 2,
        }
    )
    pages = json.loads(fetch_url(f"https://{host}/w/api.php?{query}"))["query"]["pages"]
    info = pages[0].get("imageinfo")
    if not info:
        raise UnusableImage(f"{host}/{file}")
    thumb = info[0].get("thumburl", "")
    if "/thumb/" in thumb:
        return thumb
    # Original smaller than the width: the API gives the original, which is rate-limited
    # hard; the standard thumbnail path serves the same picture without that limit.
    original = info[0]["url"].split("?")[0]
    base, name = original.rsplit("/", 1)
    head, tail = base.split("/wikipedia/", 1)
    repo, hashed = tail.split("/", 1)
    return f"{head}/wikipedia/{repo}/thumb/{hashed}/{name}/{DOWNLOAD_WIDTH}px-{name}"


def download(source: str, cache: Path) -> Path:
    key = hashlib.sha256(f"{source}@{DOWNLOAD_WIDTH}".encode()).hexdigest()[:20]
    path = cache / key
    if path.exists():
        return path
    host, file = split(source)
    time.sleep(PAUSE)
    data = fetch_url(thumbnail_url(host, file))
    cache.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def usable_image(commons_file: str | None, articles: dict[str, str], cache: Path) -> str | None:
    """Wikidata's Commons image if it can be served, else the Wikipedia lead image, else None."""
    if commons_file:
        try:
            download(f"{COMMONS}/{commons_file}", cache)
            return f"{COMMONS}/{commons_file}"
        except UnusableImage:
            pass
    fallback = wikipedia_image(articles)
    if fallback:
        try:
            download(fallback, cache)
        except UnusableImage:
            return None
    return fallback


def reduce(data: bytes) -> bytes:
    """At most SIZE pixels per side, as a progressive JPEG."""
    image = Image.open(io.BytesIO(data))
    image = image.convert("RGB")
    image.thumbnail((SIZE, SIZE), Image.Resampling.LANCZOS)
    out = io.BytesIO()
    image.save(out, "JPEG", quality=QUALITY, optimize=True, progressive=True)
    return out.getvalue()


def host_file(source: str, cache: Path, target: Path) -> str:
    """Reduce the source and write it into the image repository; return its hosted file name."""
    data = reduce(download(source, cache).read_bytes())
    name = f"art-{hashlib.sha256(data).hexdigest()[:20]}.jpg"
    path = target / name
    if not path.exists():
        target.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return name


def url(file: str) -> str:
    return HOST_URL + file


def page_url(source: str) -> str:
    """The source's description page on its wiki, for the Sources field."""
    host, file = split(source)
    return f"https://{host}/wiki/File:{urllib.parse.quote(file.replace(' ', '_'))}"


def missing_online(files: list[str], rounds: int = 4, pause: float = 20.0) -> list[str]:
    """Hosted files that GitHub Pages does not serve (yet).

    Checking some 1 900 files one after the other from CI loses a few requests to transient
    errors, so a file counts as missing only if it still fails after `rounds` checks.
    """
    missing = [file for file in files if not served(file)]
    for _ in range(rounds - 1):
        if not missing:
            break
        time.sleep(pause)
        missing = [file for file in missing if not served(file)]
    return missing


def served(file: str) -> bool:
    request = urllib.request.Request(url(file), method="HEAD", headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status == 200
    except (urllib.error.URLError, OSError):
        return False
