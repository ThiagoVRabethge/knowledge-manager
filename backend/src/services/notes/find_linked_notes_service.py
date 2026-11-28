from src.domain.models import Note
from src.services.notes.extract_wiki_links_service import extract_wiki_links_service


def find_linked_notes_service(content: str, all_notes: list[Note]) -> list[Note]:
    titles = [title.lower() for title in extract_wiki_links_service(content)]
    title_map = {note.title.lower(): note for note in all_notes}
    seen = set()
    linked_notes = []
    for title in titles:
        if title in title_map and title not in seen:
            seen.add(title)
            linked_notes.append(title_map[title])
    return linked_notes
