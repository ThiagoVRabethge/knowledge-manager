from app.domain.models import Note
from src.services.notes.extract_wiki_links_service import extract_wiki_links_service


def find_backlinks_service(target: Note, all_notes: list[Note]) -> list[Note]:
    backlinks = []
    seen = set()
    for note in all_notes:
        if note.id == target.id:
            continue
        linked_titles = [
            title.lower() for title in extract_wiki_links_service(note.content)
        ]
        if target.title.lower() in linked_titles and note.id not in seen:
            seen.add(note.id)
            backlinks.append(note)
    return backlinks
