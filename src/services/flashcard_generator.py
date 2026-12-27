"""Flashcard generation: a sentence must be eligible before it becomes a card."""

import re
from collections import Counter

import nltk

# Sentences starting like this depend on the sentence before them.
_DEPENDENT_START = re.compile(
    r"^(it|its|this|that|these|those|they|them|their|he|she|such|here|there|"
    r"however|also|so|thus|therefore|hence|but|and|or|for example|for instance|"
    r"in addition|moreover|another|each|some|many|one|we|you|"
    r"if|when|while|because|although|though|since|unless|whenever)\b",
    re.IGNORECASE,
)
_REFERENCE = re.compile(r"\b(following|above|below|figure|fig\.|as follows)\b", re.I)
_GENERIC = {
    "process", "system", "data", "way", "type", "types", "example", "method",
    "number", "time", "part", "use", "information", "different", "thing",
}
# (pattern, question). Group 1 is the subject, group 2 is the answer.
_RULES = (
    (r"^(.+?) is responsible for (.+)$", "What is {s} responsible for?"),
    (r"^(.+?) (?:is defined as|refers to|is known as|means) (.+)$", "What is {s}?"),
    (r"^(.+?) is ((?:a|an|the) .+)$", "What is {s}?"),
    (r"^(.+?) are ((?:\w+ ){0,2}\w+ (?:that|which|used) .+)$", "What are {s}?"),
    (r"^(.+?) uses (.+)$", "What does {s} use?"),
    (r"^(.+?) consists of (.+)$", "What does {s} consist of?"),
    (r"^(.+?) contains (.+)$", "What does {s} contain?"),
    (r"^(.+?) manages (.+)$", "What does {s} manage?"),
    (r"^(.+?) provides (.+)$", "What does {s} provide?"),
)


def _is_eligible(sentence: str) -> bool:
    """A complete, medium-length sentence that makes sense on its own."""
    return (
        6 <= len(sentence.split()) <= 35
        and sentence[0].isupper()
        and sentence[-1] in ".!"
        and not _DEPENDENT_START.match(sentence)
        and not _REFERENCE.search(sentence)
    )


def _lower_initial(value: str) -> str:
    """Lowercase ordinary words, but leave acronyms such as DNS alone."""
    if any(char.isupper() for char in value.split()[0][1:]):
        return value
    return value[0].lower() + value[1:]


def _question_answer(sentence: str) -> tuple[str, str] | None:
    body = sentence.rstrip(".!")
    for pattern, template in _RULES:
        match = re.match(pattern, body)
        if not match:
            continue
        subject, answer = match.group(1), match.group(2)
        # A clear subject is short and is not a clause.
        if len(subject.split()) > 5 or re.search(r"[,;:]|\b(which|that|when|if)\b", subject):
            return None
        if len(answer.split()) < 2:
            return None
        return (template.format(s=_lower_initial(subject)),
                answer[0].upper() + answer[1:] + ".")
    return None


def _tag(sentence: str) -> list[tuple[str, str]]:
    try:
        return nltk.pos_tag(re.findall(r"[A-Za-z][A-Za-z0-9-]*", sentence))
    except LookupError:
        return []


def _blank_card(sentence: str, term_counts: Counter) -> tuple[str, str] | None:
    """Blank a noun only if it is a key term of this material."""
    candidates = []
    for word, tag in _tag(sentence):
        key = word.lower()
        acronym = len(word) > 1 and word.isupper()
        if not tag.startswith("NN") or key in _GENERIC or len(word) < 3:
            continue
        if acronym or term_counts[key] >= 2:
            candidates.append(word)
    for word in sorted(candidates, key=lambda w: (w.isupper(), term_counts[w.lower()]), reverse=True):
        blanked, count = re.subn(rf"\b{re.escape(word)}\b", "_____", sentence)
        if count == 1:
            return f"Fill in the blank: {blanked}", word
    return None


def generate_flashcards(sentences: list[str] | str) -> list[dict[str, str | int]]:
    """Return fewer cards rather than unclear ones."""
    if isinstance(sentences, str):
        sentences = re.split(r"(?<=[.!?])\s+", sentences)
    sentences = [" ".join(s.split()) for s in sentences if s.strip()]
    term_counts = Counter(
        word.lower() for s in sentences for word, tag in _tag(s) if tag.startswith("NN")
    )
    cards: list[dict[str, str | int]] = []
    seen: set[str] = set()
    for sentence in filter(_is_eligible, sentences):
        result = _question_answer(sentence) or _blank_card(sentence, term_counts)
        if result and result[0].lower() not in seen:
            seen.add(result[0].lower())
            cards.append({"id": len(cards) + 1, "question": result[0], "answer": result[1]})
    return cards