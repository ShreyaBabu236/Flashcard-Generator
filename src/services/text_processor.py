"""Deterministic local text processing for study material."""

import re
from collections import Counter
from dataclasses import dataclass, field

import nltk


@dataclass(frozen=True)
class ProcessedText:
    """Normalized input and the sentence-level material derived from it."""

    cleaned_text: str
    key_points: list[str]
    sentences: list[str]
    revision_notes: list[str]
    headings: list[str] = field(default_factory=list)


_WORD_PATTERN = re.compile(r"[A-Za-z][A-Za-z'-]{2,}")
_STOP_WORDS = {
    "about", "after", "again", "also", "and", "are", "because", "been",
    "before", "being", "between", "but", "can", "could", "does", "each",
    "for", "from", "have", "into", "its", "more", "most", "other", "our",
    "same", "some", "such", "than", "that", "their", "there", "these",
    "they", "this", "those", "through", "under", "use", "was", "were",
    "what", "when", "where", "which", "with", "would", "your",
}


def clean_text(text: str) -> str:
    """Normalize whitespace while retaining paragraph boundaries."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    paragraphs = [" ".join(line.split()) for line in normalized.split("\n")]
    return "\n".join(line for line in paragraphs if line).strip()


_HEADING_PREFIX = re.compile(
    r"^(?P<heading>(?:\d+(?:\.\d+)*[.)]?\s+)?"
    r"(?:introduction|overview|important concepts?|chapter|section|"
    r"computer networks?|network protocols?|key concepts?)[^\n.!?]{1,70}?)"
    r"(?=\s+(?:A|An|The)\s+[a-z])",
    re.IGNORECASE,
)


def _is_heading(line: str) -> bool:
    words = _WORD_PATTERN.findall(line)
    if not words or len(words) > 10 or re.search(r"[.!?]$", line):
        return False
    return bool(
        re.match(r"^\s*\d+(?:\.\d+)*[.)]?\s+", line)
        or line.lower().startswith(
            ("introduction", "overview", "important concepts", "chapter", "section")
        )
    )


def split_headings(text: str) -> tuple[list[str], list[str]]:
    """Separate standalone headings and common heading prefixes from prose."""
    headings: list[str] = []
    prose_lines: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        match = _HEADING_PREFIX.match(line)
        if match:
            heading = match.group("heading").strip()
            headings.append(heading)
            prose_lines.append(line[match.end():].strip())
        elif _is_heading(line):
            headings.append(line)
        else:
            prose_lines.append(line)
    return headings, "\n".join(prose_lines)


def _sentences_from_nltk(text: str) -> list[str]:
    try:
        return [sentence.strip() for sentence in nltk.sent_tokenize(text) if sentence.strip()]
    except LookupError:
        # Keep the app usable offline when punkt data has not been downloaded.
        return [
            sentence.strip()
            for sentence in re.split(r"(?<=[.!?])\s+", text)
            if sentence.strip()
        ]


def extract_sentences(text: str) -> tuple[list[str], list[str]]:
    """Return prose sentences and headings kept separately for organization."""
    headings, prose = split_headings(text)
    return _sentences_from_nltk(prose), headings


def extract_key_sentences(text: str) -> list[str]:
    """Rank informative, distinct sentences while spreading selections out."""
    sentences = _sentences_from_nltk(text)
    words_by_sentence = [
        [word.lower() for word in _WORD_PATTERN.findall(sentence)
         if word.lower() not in _STOP_WORDS]
        for sentence in sentences
    ]
    frequencies = Counter(word for words in words_by_sentence for word in words)
    scored = []
    for index, (sentence, words) in enumerate(zip(sentences, words_by_sentence)):
        if len(words) < 5 or len(words) > 45:
            continue
        frequency_score = sum(frequencies[word] for word in set(words)) / len(set(words))
        length_score = 1.0 - abs(16 - len(words)) / 32
        score = frequency_score + max(0.0, length_score)
        scored.append((score, index, sentence))
    scored.sort(key=lambda item: (-item[0], item[1]))
    selected: list[tuple[float, int, str]] = []
    for score, index, sentence in scored:
        words = _similarity_key(sentence)
        if any(
            len(words & _similarity_key(previous[2]))
            / max(1, len(words | _similarity_key(previous[2]))) >= 0.72
            for previous in selected
        ):
            continue
        adjacency_penalty = sum(abs(index - previous[1]) == 1 for previous in selected)
        if adjacency_penalty and any(item[0] > score + 0.35 for item in scored if item not in selected):
            continue
        selected.append((score, index, sentence))
        if len(selected) >= max(1, min(10, (len(sentences) + 2) // 3)):
            break
    return [item[2] for item in sorted(selected, key=lambda item: item[1])]


def _similarity_key(sentence: str) -> set[str]:
    return {
        word.lower()
        for word in _WORD_PATTERN.findall(sentence)
        if word.lower() not in _STOP_WORDS
    }


def generate_revision_notes(sentences: list[str], key_points: list[str]) -> list[str]:
    """Select distinct, informative sentences as concise revision points."""
    candidates = key_points + [sentence for sentence in sentences if sentence not in key_points]
    notes: list[str] = []
    for sentence in candidates:
        words = _WORD_PATTERN.findall(sentence)
        if len(words) < 4 or len(words) > 45:
            continue
        current_words = _similarity_key(sentence)
        if any(
            len(current_words & _similarity_key(note))
            / max(1, len(current_words | _similarity_key(note))) >= 0.75
            for note in notes
        ):
            continue
        notes.append(sentence)
        if len(notes) >= max(3, min(12, (len(sentences) + 1) // 2)):
            break
    return notes


def process_text(text: str) -> ProcessedText:
    """Clean raw input and return sentences plus deterministic key points."""
    cleaned = clean_text(text)
    if len(_WORD_PATTERN.findall(cleaned)) < 3:
        raise ValueError("Please provide at least a few meaningful words.")
    sentences, headings = extract_sentences(cleaned)
    if not sentences:
        raise ValueError("Could not identify any sentences in the study material.")
    return ProcessedText(
        cleaned_text=cleaned,
        key_points=extract_key_sentences("\n".join(sentences)),
        sentences=sentences,
        revision_notes=generate_revision_notes(
            sentences, extract_key_sentences("\n".join(sentences))
        ),
        headings=headings,
    )
