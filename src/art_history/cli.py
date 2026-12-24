import argparse
import json
import subprocess
import sys
from pathlib import Path

from art_history import catalog, deck, media
from art_history.cards import generate
from art_history.compare import compare, report
from art_history.locales import EDITIONS
from art_history.photo import check_distinct_works, check_shared_creators, load_photo, photo_cards
from art_history.sculpture import (
    check_distinct_works_across,
    check_sculpture_creators,
    load_sculpture,
    painting_event_keys,
    sculpture_cards,
)
from art_history.selection import load_levels

CATALOG = Path("data/catalog.yml")
CHANGES = Path("build/compare-changes.md")


def retired_ids(root: Path) -> set[str]:
    """Card ids published then removed (data/retired-cards.txt)."""
    path = root / "data/retired-cards.txt"
    if not path.exists():
        return set()
    lines = (line.strip() for line in path.read_text(encoding="utf-8").splitlines())
    return {line for line in lines if line and not line.startswith("#")}


def run_compare(root: Path, args) -> None:
    if args.baseline is None:
        raise ValueError("compare needs --baseline <dir holding <lang>/deck.json> (make baseline)")
    prefixes = {"fr": args.prefix_fr, "en": args.prefix_en}
    retired = retired_ids(root)
    problems, results = [], {}
    for lang in EDITIONS:
        old = json.loads((args.baseline / lang / "deck.json").read_text(encoding="utf-8"))
        new = json.loads((root / "dist/engrami" / lang / "deck.json").read_text(encoding="utf-8"))
        allowed = set(filter(None, (args.allow_new or "").split(",")))
        result = compare(old, new, prefixes[lang], retired, args.new_tag, allowed)
        problems += [f"({lang}) {problem}" for problem in result.problems]
        results[lang] = result
    path = root / CHANGES
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(report(results), encoding="utf-8")
    summary = " ; ".join(f"{result.summary()} ({lang})" for lang, result in results.items())
    if problems:
        raise ValueError("\n".join([*problems, summary]))
    print(f"Comparaison réussie : {summary}. Détail : {CHANGES}")


def main():
    parser = argparse.ArgumentParser(description="Histoire de l'art — decks Anki et Engrami")
    parser.add_argument(
        "command", choices=["fetch", "validate", "build", "check", "verify-media", "compare"]
    )
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--refresh", action="store_true", help="fetch: refetch every work, not only new ones"
    )
    parser.add_argument("--baseline", type=Path, help="compare: dir holding <lang>/deck.json")
    parser.add_argument("--prefix-fr", default="", help="compare: expected deck prefix (fr)")
    parser.add_argument("--prefix-en", default="", help="compare: expected deck prefix (en)")
    parser.add_argument("--new-tag", help="compare: a tag every new note must carry")
    parser.add_argument(
        "--allow-new", help="compare: card ids, comma-separated, exempt from --new-tag"
    )
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        if args.command == "compare":
            run_compare(root, args)
            return
        levels = load_levels(root)
        photo = load_photo(root, {m.id for level in levels for m in level.movements})
        if photo:
            check_distinct_works(levels, photo)
        sculpture = load_sculpture(
            root,
            {m.id for level in levels for m in level.movements}
            | {m.id for m in (photo.movements if photo else [])},
            painting_event_keys(levels),
            {m.id for level in levels for m in level.movements},
        )
        if sculpture:
            check_distinct_works_across([*levels, *filter(None, [photo]), sculpture])
        sources = [*levels, *filter(None, [photo, sculpture])]
        if args.command == "fetch":
            previous = None
            if (root / CATALOG).exists() and not args.refresh:
                previous = catalog.load(root / CATALOG)
            base = catalog.fetch(sources, root / "build/cache", media.media_dir(root), previous)
            catalog.save(base, root / CATALOG)
            print(f"{len(base.works)} œuvres, {len(base.painters)} peintres → {CATALOG}")
            return
        base = catalog.load(root / CATALOG)
        listed = {w.id for level in sources for w in level.all_works}
        missing = listed - base.works.keys()
        if missing:
            raise ValueError(f"works missing from the catalog, run make fetch: {sorted(missing)}")
        if photo:
            check_shared_creators(levels, photo, base)
        if sculpture:
            check_sculpture_creators(levels, photo, sculpture, base)

        def edition_cards(edition):
            cards = generate(levels, base, edition)
            if photo:
                cards += photo_cards(photo, base, edition, levels)
            if sculpture:
                cards += sculpture_cards(sculpture, base, edition, levels, photo)
            return cards

        editions = {lang: edition_cards(edition) for lang, edition in EDITIONS.items()}
        retired = retired_ids(root)
        for cards in editions.values():
            ids = [card.id for card in cards]
            if len(ids) != len(set(ids)):
                raise ValueError("duplicate card ids")
            if reused := sorted(set(ids) & retired):
                raise ValueError(f"retired card ids must not come back: {reused}")
        summary = ", ".join(f"{len(cards)} ({lang})" for lang, cards in editions.items())
        if args.command == "validate":
            print(f"Cartes valides : {summary}.")
        elif args.command == "build":
            for lang, cards in editions.items():
                edition = EDITIONS[lang]
                print(deck.build_apkg(cards, root, root / "dist", edition))
                print(deck.build_engrami(cards, root, root / "dist/engrami", edition))
                print(deck.build_preview(cards, root, root / "build/preview", edition))
        elif args.command == "verify-media":
            files = sorted({w.file for w in base.works.values() if w.file})
            missing = media.missing_online(files)
            if missing:
                raise ValueError(
                    f"{len(missing)} images not served yet, run make publish-media: {missing[:5]}"
                )
            print(f"{len(files)} images servies par {media.HOST_URL}")
        else:
            for command in [["ruff", "check", "."], ["ruff", "format", "--check", "."], ["pytest"]]:
                subprocess.run([sys.executable, "-m", *command], cwd=root, check=True)
            print(f"Contrôles réussis : {summary}.")
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Erreur : {error}\n")


if __name__ == "__main__":
    main()
