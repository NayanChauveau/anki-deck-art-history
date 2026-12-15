import argparse
import subprocess
import sys
from pathlib import Path

from art_history import catalog, deck, media
from art_history.cards import generate
from art_history.locales import EDITIONS
from art_history.selection import load_levels

CATALOG = Path("data/catalog.yml")


def main():
    parser = argparse.ArgumentParser(description="Histoire de l'art — decks Anki et Engrami")
    parser.add_argument("command", choices=["fetch", "validate", "build", "check"])
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        levels = load_levels(root)
        if args.command == "fetch":
            base = catalog.fetch(levels, root / "build/cache")
            catalog.save(base, root / CATALOG)
            print(f"{len(base.works)} œuvres, {len(base.painters)} peintres → {CATALOG}")
            return
        base = catalog.load(root / CATALOG)
        missing = {w.id for level in levels for w in level.works} - base.works.keys()
        if missing:
            raise ValueError(f"works missing from the catalog, run make fetch: {sorted(missing)}")
        editions = {lang: generate(levels, base, edition) for lang, edition in EDITIONS.items()}
        for cards in editions.values():
            ids = [card.id for card in cards]
            if len(ids) != len(set(ids)):
                raise ValueError("duplicate card ids")
        summary = ", ".join(f"{len(cards)} ({lang})" for lang, cards in editions.items())
        if args.command == "validate":
            print(f"Cartes valides : {summary}.")
        elif args.command == "build":
            images = {c.image for cards in editions.values() for c in cards if c.image}
            files = media.bundle(images, root)
            for lang, cards in editions.items():
                edition = EDITIONS[lang]
                print(deck.build_apkg(cards, files, root, root / "dist", edition))
                print(deck.build_engrami(cards, files, root, root / "dist/engrami", edition))
                print(deck.build_preview(cards, files, root, root / "build/preview", edition))
        else:
            for command in [["ruff", "check", "."], ["ruff", "format", "--check", "."], ["pytest"]]:
                subprocess.run([sys.executable, "-m", *command], cwd=root, check=True)
            print(f"Contrôles réussis : {summary}.")
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Erreur : {error}\n")


if __name__ == "__main__":
    main()
