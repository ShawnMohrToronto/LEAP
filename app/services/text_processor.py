import re


def clean_markdown(raw_text: str) -> str:
    """
    Strip noise from raw scraped markdown before LLM processing.
    Removes images, links, nav boilerplate, and excessive whitespace.
    Returns cleaned plain text.
    """

    # Remove image tags
    text = re.sub(r'!\[.*?\]\(.*?\)', '', raw_text)

    # Remove markdown links but keep the link text
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)

    # Remove bare URLs
    text = re.sub(r'https?://\S+', '', text)

    # Remove markdown headers hashes but keep text
    text = re.sub(r'^#{1,6}\s+', '', text, flags=re.MULTILINE)

    # Remove horizontal rules
    text = re.sub(r'^[-*_]{3,}$', '', text, flags=re.MULTILINE)

    # Remove lines that are just navigation noise
    # (short lines that are likely menu items)
    lines = text.split('\n')
    cleaned_lines = []
    for line in lines:
        stripped = line.strip()
        # Skip empty, very short nav-like lines under 4 words
        if not stripped:
            continue
        word_count = len(stripped.split())
        if word_count < 4 and not any(
            stripped.startswith(p) for p in ['•', '-', '*']
        ):
            continue
        cleaned_lines.append(stripped)

    text = '\n'.join(cleaned_lines)

    # Collapse multiple blank lines
    text = re.sub(r'\n{3,}', '\n\n', text)

    return text.strip()


def evaluate_scrape_signal(raw_text: str) -> dict:
    """
    Check if scraped content has enough signal to warrant LLM processing.
    Returns a signal assessment dict.
    """
    CHARACTER_THRESHOLD = 800

    if len(raw_text) < CHARACTER_THRESHOLD:
        return {
            "enrichment_status": "Low_Signal_Scrape",
            "proceed": False,
            "character_count": len(raw_text),
        }

    return {
        "enrichment_status": "OK",
        "proceed": True,
        "character_count": len(raw_text),
    }