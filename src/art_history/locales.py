"""Editions: one per language, each with its own permanent Anki identities and fixed texts.

Never change or reuse a namespace, model id or deck id: the French and English editions can be
installed side by side, and updates find existing notes through these identities.

Decks are `<root>::<level>::<module>`; `deck_ids` is keyed by `<level>/<module>`.
"""

from __future__ import annotations

from dataclasses import dataclass

MODULES = ("works", "painters", "movements")  # Subdeck order inside a level.


@dataclass(frozen=True)
class Edition:
    language: str
    filename: str
    namespace: str
    model_id: int
    deck_ids: dict[str, int]
    text: dict[str, str]


EDITIONS = {
    "fr": Edition(
        language="fr",
        filename="art-history-fr.apkg",
        namespace="art-history-v1",
        model_id=1725505381,
        deck_ids={"1/works": 1382362111, "1/painters": 1417995437, "1/movements": 1384297336},
        text={
            "root_deck": "Histoire de l'art",
            "level_1": "1 · Incontournables",
            "works": "Chefs-d'œuvre",
            "painters": "Peintres",
            "movements": "Mouvements",
            "heading": "Histoire de l'art",
            "sources": "Sources",
            "model_name": "Histoire de l'art",
            "template_name": "Carte",
            "description": "Histoire de l'art par niveaux : reconnaître les chefs-d'œuvre, "
            "leurs peintres et leurs mouvements, de Giotto au pop art.",
            "what_work": "Quelle est cette œuvre ?",
            "work_answer": "{title} — {painter}",
            "title": "« {title} »",
            "circa": "v. {date}",
            "and": " et ",
            "painter_movement": "À quel mouvement rattache-t-on {name} ?",
            "movement_period": "{name} : quand et où ?",
            "movement": "Mouvement : {value}",
            "place": "Conservé à : {value}",
            "works_list": "Œuvres : {value}",
            "painters_list": "Peintres : {value}",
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
        deck_ids={"1/works": 1911882970, "1/painters": 1862461458, "1/movements": 1880265579},
        text={
            "root_deck": "Art history",
            "level_1": "1 · Essentials",
            "works": "Masterpieces",
            "painters": "Painters",
            "movements": "Movements",
            "heading": "Art history",
            "sources": "Sources",
            "model_name": "Art history",
            "template_name": "Card",
            "description": "Art history by levels: recognize masterpieces, their painters and "
            "their movements, from Giotto to Pop Art.",
            "what_work": "What is this work?",
            "work_answer": "{title} — {painter}",
            "title": "“{title}”",
            "circa": "c. {date}",
            "and": " and ",
            "painter_movement": "Which movement is {name} associated with?",
            "movement_period": "{name}: when and where?",
            "movement": "Movement: {value}",
            "place": "Held at: {value}",
            "works_list": "Works: {value}",
            "painters_list": "Painters: {value}",
            "born": "born {year}",
            "died": "died {year}",
            "preview": "{deck} — {count} cards",
        },
    ),
}
LANGUAGES = tuple(EDITIONS)
