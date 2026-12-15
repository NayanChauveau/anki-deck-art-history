"""Editions: one per language, each with its own permanent Anki identities and fixed texts.

Never change or reuse a namespace, model id or deck id: the French and English editions can be
installed side by side, and updates find existing notes through these identities.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Edition:
    language: str
    filename: str
    namespace: str
    model_id: int
    deck_ids: dict[str, int]  # subdeck key -> Anki deck id
    text: dict[str, str]


EDITIONS = {
    "fr": Edition(
        language="fr",
        filename="art-history-fr.apkg",
        namespace="art-history-v1",
        model_id=1725505381,
        deck_ids={"works": 1382362111, "painters": 1417995437},
        text={
            "root_deck": "Histoire de l'art",
            "works": "Œuvres",
            "painters": "Peintres",
            "heading": "Histoire de l'art",
            "sources": "Sources",
            "model_name": "Histoire de l'art",
            "template_name": "Carte",
            "description": "Histoire de l'art : reconnaître les tableaux, leurs peintres "
            "et leurs mouvements.",
            "who_painted": "Qui a peint ce tableau ?",
            "painter_movement": "À quel(s) mouvement(s) rattache-t-on {name} ?",
            "title": "« {title} »",
            "movement": "Mouvement : {value}",
            "collection": "Conservé à : {value}",
            "works_list": "Œuvres : {value}",
            "born": "né en {year}",
            "died": "mort en {year}",
            "preview": "{deck} — {count} cartes",
        },
    ),
    "en": Edition(
        language="en",
        filename="art-history-en.apkg",
        namespace="art-history-v1-en",
        model_id=1849109135,
        deck_ids={"works": 1911882970, "painters": 1862461458},
        text={
            "root_deck": "Art history",
            "works": "Artworks",
            "painters": "Painters",
            "heading": "Art history",
            "sources": "Sources",
            "model_name": "Art history",
            "template_name": "Card",
            "description": "Art history: recognize paintings, their painters and their movements.",
            "who_painted": "Who painted this?",
            "painter_movement": "Which movement(s) is {name} associated with?",
            "title": "“{title}”",
            "movement": "Movement: {value}",
            "collection": "Held at: {value}",
            "works_list": "Works: {value}",
            "born": "born {year}",
            "died": "died {year}",
            "preview": "{deck} — {count} cards",
        },
    ),
}
LANGUAGES = tuple(EDITIONS)
