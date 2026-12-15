"""Painting images: downloaded at build time, never versioned.

An image is named `<wiki host>/<file name>`: usually `commons.wikimedia.org/…` (Wikidata's
image), else the lead image of the painting's English or French Wikipedia article, which may
be a file kept on that wiki only (non-free works). Downloads are cached in `build/cache/`; the
files bundled in the decks are content-addressed (`art-<sha256>.<ext>`).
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
COMMONS = "commons.wikimedia.org"
FILE_PATH = "https://{host}/wiki/Special:FilePath/{file}?width={width}"


class UnusableImage(Exception):
    """The wiki cannot serve this file (for instance an original too large to thumbnail)."""


def fetch_url(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            if error.code == 422:
                raise UnusableImage(url) from error
            if error.code != 429 or attempt == 4:
                raise
            time.sleep(2**attempt * 5)
    raise AssertionError("unreachable")


def split(image: str) -> tuple[str, str]:
    host, file = image.split("/", 1)
    return host, file


def wikipedia_image(articles: dict[str, str]) -> str | None:
    """Lead image of the first article that has one; `articles` maps wiki host to title."""
    for host, title in articles.items():
        url = (
            f"https://{host}/w/api.php?action=query&prop=pageimages&piprop=name&pilicense=any"
            "&format=json"
            f"&titles={urllib.parse.quote(title)}"
        )
        pages = json.loads(fetch_url(url))["query"]["pages"]
        for page in pages.values():
            if page.get("pageimage"):
                return f"{host}/{page['pageimage'].replace('_', ' ')}"
    return None


def download(image: str, cache: Path) -> Path:
    key = hashlib.sha256(f"{image}@{WIDTH}".encode()).hexdigest()[:20]
    path = cache / key
    if path.exists():
        return path
    host, file = split(image)
    data = fetch_url(FILE_PATH.format(host=host, file=urllib.parse.quote(file), width=WIDTH))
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
        download(fallback, cache)
    return fallback


def extension(data: bytes) -> str:
    """File extension from the image bytes (wikis may serve JPEG, PNG or WebP)."""
    if data.startswith(b"\xff\xd8"):
        return ".jpg"
    if data.startswith(b"\x89PNG"):
        return ".png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return ".webp"
    raise ValueError(f"unknown image format: {data[:12]!r}")


def bundle(images: set[str], root: Path) -> dict[str, Path]:
    """`{image: content-addressed file in build/media}`."""
    media = root / "build/media"
    media.mkdir(parents=True, exist_ok=True)
    result = {}
    for image in sorted(images):
        source = download(image, root / "build/cache")
        data = source.read_bytes()
        digest = hashlib.sha256(data).hexdigest()[:20]
        target = media / f"art-{digest}{extension(data)}"
        if not target.exists():
            shutil.copyfile(source, target)
        result[image] = target
    return result


def page_url(image: str) -> str:
    """The image's description page, for the Sources field."""
    host, file = split(image)
    return f"https://{host}/wiki/File:{urllib.parse.quote(file.replace(' ', '_'))}"
