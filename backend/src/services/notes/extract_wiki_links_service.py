import re

WIKI_LINK_PATTERN = re.compile(r"\[\[((?:[^\]]|\](?!\]))+)\]\]")


def extract_wiki_links_service(content: str) -> list[str]:
    return WIKI_LINK_PATTERN.findall(content)
