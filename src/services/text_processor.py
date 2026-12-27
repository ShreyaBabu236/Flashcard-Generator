"""Deterministic local text processing for study material."""

import re
from collections import Counter
from dataclasses import dataclass, field
import math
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
    "what", "when", "where", "which", "with", "would", "your","the", "all", "any", "will", "how", "has", "had", "not",
}


_BULLET = re.compile(r"^(?:[-*\u2022]|\d+[.)])\s+")


def _is_heading(line: str) -> bool:
    """A short title-like line without ending punctuation."""
    words = _WORD_PATTERN.findall(line)
    if not words or len(words) > 8 or re.search(r"[.!?,;]$", line):
        return False
    return all(word[0].isupper() for word in words if len(word) > 3)


def clean_text(text: str) -> str:
    """Normalize whitespace and rejoin lines that were wrapped mid-sentence."""
    lines: list[str] = []
    can_join = False
    for raw in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        line = " ".join(raw.split())
        if not line:
            can_join = False
            continue
        previous = lines[-1] if lines else ""
        wrapped = (
            can_join
            and not re.search(r"[.!?:]$", previous)
            and not _BULLET.match(line)
            and (line[0].islower() or previous.endswith((",", "-"))
                 or (len(previous.split()) >= 8 and not _is_heading(previous)))
        )
        if not wrapped:
            lines.append(line)
        elif previous.endswith("-") and line[0].islower():
            lines[-1] = previous[:-1] + line
        else:
            lines[-1] = f"{previous} {line}"
        can_join = True
    return "\n".join(lines)


def split_headings(text: str) -> tuple[list[str], list[str]]:
    """Separate standalone headings from prose lines."""
    headings: list[str] = []
    prose: list[str] = []
    for line in text.splitlines():
        (headings if _is_heading(line) else prose).append(line)
    return headings, "\n".join(prose)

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
    sentences = [s for line in prose.splitlines() for s in _sentences_from_nltk(line)]
    return sentences, headings


def extract_key_sentences(sentences: list[str]) -> list[str]:
    """Rank informative, distinct sentences while spreading selections out."""
    words_by_sentence = [
        [word.lower() for word in _WORD_PATTERN.findall(sentence)
         if word.lower() not in _STOP_WORDS]
        for sentence in sentences
    ]
    frequencies = Counter(word for words in words_by_sentence for word in words)
    sentence_counts = Counter(word for words in words_by_sentence for word in set(words))
    weights = {
        word: count * (math.log((1 + len(sentences)) / (1 + sentence_counts[word])) + 1)
        for word, count in frequencies.items()
    }
    scored = []
    for index, (sentence, words) in enumerate(zip(sentences, words_by_sentence)):
        if len(words) < 5 or len(words) > 45:
            continue
        frequency_score = sum(weights[word] for word in set(words)) / len(set(words))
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
        key_points = extract_key_sentences(sentences)
    key_points = extract_key_sentences(sentences)
    return ProcessedText(
        cleaned_text=cleaned,
        key_points=key_points,
        sentences=sentences,
        revision_notes=generate_revision_notes(sentences, key_points),
        headings=headings,
    )
