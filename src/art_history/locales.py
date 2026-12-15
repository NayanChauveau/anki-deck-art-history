"""Editions: one per language, each with its own permanent Anki identities and fixed texts.

Never change or reuse a namespace, model id or deck id: the French and English editions can be
installed side by side, and updates find existing notes through these identities.

Decks are `<root>::<level>::<module>`; `deck_ids` is keyed by `<level>/<module>`.
"""

from __future__ import annotations

from dataclasses import dataclass

MODULES = (
    "works",
    "painters",
    "movements",
    "chronology",
    "style",
    "reading",
    "vocabulary",
)  # Subdeck order inside a level.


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
        deck_ids={
            "1/works": 1382362111,
            "1/painters": 1417995437,
            "1/movements": 1384297336,
            "1/chronology": 1886021421,
            "1/style": 2109157909,
            "1/reading": 1587902612,
            "1/vocabulary": 1149514031,
        },
        text={
            "root_deck": "Histoire de l'art",
            "level_1": "1 · Incontournables",
            "works": "Chefs-d'œuvre",
            "painters": "Peintres",
            "movements": "Mouvements",
            "chronology": "Chronologie",
            "style": "Style",
            "reading": "Lire un tableau",
            "vocabulary": "Vocabulaire",
            "heading": "Histoire de l'art",
            "sources": "Sources",
            "model_name": "Histoire de l'art",
            "template_name": "Carte",
            "description": "Histoire de l'art par niveaux : reconnaître les chefs-d'œuvre, "
            "leurs peintres et leurs mouvements, de Giotto au pop art.",
            "who_painted": "Qui a peint cette œuvre ?",
            "what_title": "Quel est le titre de cette œuvre ?",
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
            "movement_traits": "{name} : quels traits visuels ?",
            "trait_movement": "Quel mouvement ? {traits}",
            "movement_reaction": "{name} : en réaction à quoi ?",
            "movement_leaders": "{name} : quels chefs de file ?",
            "movement_emblem": "À quel mouvement appartient cette œuvre ?",
            "timeline_gap": "Frise : {before} → … → {after}",
            "work_date": "De quand date cette œuvre ?",
            "event_year": "{name} : en quelle année ?",
            "year_event": "{place}, {year} : quel événement marque la peinture ?",
            "period": "{start}–{end} · {place}",
            "century": "{n} siècle",
            "style_painter": "Œuvre moins connue : qui l'a peinte ?",
            "painter_origin": "{name} : de quel pays, et quand ?",
            "painter_anecdote": "Quel peintre ? {text}",
            "painter_works": "{name} : quelles œuvres phares ?",
            "self_portrait": "Qui s'est représenté dans cet autoportrait ?",
            "scene_image": "Quelle scène est représentée ?",
            "scene_clues": "{name} : comment reconnaître la scène ?",
            "saint_attribute": "{name} : à quel attribut le reconnaît-on ?",
            "attribute_saint": "Quel saint ? {attribute}",
            "genre_image": "À quel genre appartient ce tableau ?",
            "genre_definition": "Quel genre ? {definition}",
            "genre_hierarchy": "La hiérarchie des genres, du plus noble au moins noble ?",
            "symbol_meaning": "Que symbolise « {symbol} » dans un tableau ?",
            "term_definition": "Que désigne le terme « {term} » ?",
            "definition_term": "Quel terme ? {definition}",
            "example": "Exemple : {value}",
            "style_pair": "{a} ou {b} : qui a peint chacune ?",
            "left_right": "À gauche : {left} · À droite : {right}",
        },
    ),
    "en": Edition(
        language="en",
        filename="art-history-en.apkg",
        namespace="art-history-v1-en",
        model_id=1849109135,
        deck_ids={
            "1/works": 1911882970,
            "1/painters": 1862461458,
            "1/movements": 1880265579,
            "1/chronology": 1988963459,
            "1/style": 1315106283,
            "1/reading": 1449957337,
            "1/vocabulary": 1670448975,
        },
        text={
            "root_deck": "Art history",
            "level_1": "1 · Essentials",
            "works": "Masterpieces",
            "painters": "Painters",
            "movements": "Movements",
            "chronology": "Chronology",
            "style": "Style",
            "reading": "Reading a painting",
            "vocabulary": "Vocabulary",
            "heading": "Art history",
            "sources": "Sources",
            "model_name": "Art history",
            "template_name": "Card",
            "description": "Art history by levels: recognize masterpieces, their painters and "
            "their movements, from Giotto to Pop Art.",
            "who_painted": "Who painted this work?",
            "what_title": "What is the title of this work?",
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
            "movement_traits": "{name}: what are its visual hallmarks?",
            "trait_movement": "Which movement? {traits}",
            "movement_reaction": "{name}: a reaction against what?",
            "movement_leaders": "{name}: who are its leading figures?",
            "movement_emblem": "Which movement does this work belong to?",
            "timeline_gap": "Timeline: {before} → … → {after}",
            "work_date": "When was this work made?",
            "event_year": "{name}: what year?",
            "year_event": "{place}, {year}: what event marks painting?",
            "period": "{start}–{end} · {place}",
            "century": "{n} century",
            "style_painter": "A less famous work: who painted it?",
            "painter_origin": "{name}: which country, and when?",
            "painter_anecdote": "Which painter? {text}",
            "painter_works": "{name}: which major works?",
            "self_portrait": "Who painted this self-portrait?",
            "scene_image": "Which scene is depicted?",
            "scene_clues": "{name}: how do you recognise the scene?",
            "saint_attribute": "{name}: which attribute identifies them?",
            "attribute_saint": "Which saint? {attribute}",
            "genre_image": "Which genre does this painting belong to?",
            "genre_definition": "Which genre? {definition}",
            "genre_hierarchy": "The hierarchy of genres, from noblest to least noble?",
            "symbol_meaning": "What does {symbol} symbolise in a painting?",
            "term_definition": "What does the term '{term}' mean?",
            "definition_term": "Which term? {definition}",
            "example": "Example: {value}",
            "style_pair": "{a} or {b}: who painted each?",
            "left_right": "Left: {left} · Right: {right}",
        },
    ),
}
LANGUAGES = tuple(EDITIONS)
