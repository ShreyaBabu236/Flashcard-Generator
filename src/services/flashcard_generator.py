"""Deterministic question-and-answer flashcard generation."""

import re


_HEADING_LINE = re.compile(
    r"^\s*(?:\d+(?:\.\d+)*[.)]?\s+)?"
    r"(?:introduction|overview|important concepts?|chapter|section|"
    r"computer networks?|network protocols?|key concepts?)"
    r"(?:\s+[\w-]+){0,8}\s*$",
    re.IGNORECASE,
)
_HEADING_PREFIX = re.compile(
    r"^(?:\d+(?:\.\d+)*[.)]?\s+)?"
    r"(?:introduction|overview|important concepts?|chapter|section|"
    r"computer networks?|network protocols?|key concepts?)[^\n.!?]{1,70}?"
    r"(?=\s+(?:A|An|The)\s+[a-z])",
    re.IGNORECASE,
)
_INVALID_SUBJECTS = {"it", "this", "that", "they", "these", "those", "there"}


def _clean_source_sentences(sentences: list[str]) -> list[str]:
    cleaned: list[str] = []
    for sentence in sentences:
        for line in sentence.splitlines():
            line = " ".join(line.split()).strip()
            if not line or _HEADING_LINE.fullmatch(line):
                continue
            line = _HEADING_PREFIX.sub("", line).strip()
            if line and not _HEADING_LINE.fullmatch(line):
                cleaned.append(line)
    return cleaned


def _question_subject(value: str) -> str:
    subject = value.strip()
    if subject.lower().startswith(("a ", "an ", "the ")):
        article, subject = subject.split(" ", 1)
        return f"{article.lower()} {_lower_initial(subject)}"
    subject = _lower_initial(subject)
    return subject


def _action_subject(value: str) -> str:
    subject = value.strip()
    return _lower_initial(subject)


def _lower_initial(value: str) -> str:
    if not value or value.isupper():
        return value
    return value[0].lower() + value[1:]


def _base_verb(value: str) -> str:
    verb = value.lower()
    common_forms = {
        "translates": "translate",
        "manages": "manage",
        "controls": "control",
        "processes": "process",
        "converts": "convert",
        "stores": "store",
        "provides": "provide",
        "enables": "enable",
        "allows": "allow",
    }
    if verb in common_forms:
        return common_forms[verb]
    irregular = {"is": "be", "are": "be", "has": "have", "does": "do"}
    if verb in irregular:
        return irregular[verb]
    if verb.endswith("ies"):
        return verb[:-3] + "y"
    if verb.endswith("es") and not verb.endswith("ses"):
        return verb[:-2]
    if verb.endswith("s"):
        return verb[:-1]
    return verb


def _action_question(subject: str, verb: str) -> str:
    natural_subject = _action_subject(subject)
    if verb.lower() in {"translates", "connects"}:
        return f"What does {natural_subject} do?"
    return f"What does {natural_subject} {_base_verb(verb)}?"


def _is_valid_question(question: str, source: str, subject: str) -> bool:
    """Reject awkward, oversized, or source-contaminated questions."""
    subject_words = subject.split()
    lowered = question.lower()
    if not subject_words or len(subject_words) > 8:
        return False
    if subject.lower().strip() in _INVALID_SUBJECTS:
        return False
    if len(question.split()) > 12 or not question.endswith("?"):
        return False
    if any(marker in lowered for marker in ("introduction", "chapter", "section", "overview")):
        return False
    if question[:-1].lower() in source.lower():
        return False
    if re.search(r"[,:;]", subject):
        return False
    return True


def generate_flashcards(sentences: list[str] | str) -> list[dict[str, str | int]]:
    """Create cards only when a sentence yields a natural concept question."""
    if isinstance(sentences, str):
        sentences = [
            part.strip() for part in re.split(r"(?<=[.!?])\s+", sentences) if part.strip()
        ]
    sentences = _clean_source_sentences(sentences)
    cards: list[dict[str, str | int]] = []
    seen: set[str] = set()
    patterns = (
        (re.compile(r"^(.+?)\s+is responsible for\s+(.+?)[.!?]?$", re.I),
         lambda match: f"What is {_question_subject(match.group(1))} responsible for?"),
        (re.compile(r"^(.+?)\s+(is|are|refers to|means|is known as)\s+(.+?)[.!?]?$", re.I),
         lambda match: f"What is {_question_subject(match.group(1))}?"),
        (re.compile(r"^(.+?)\s+(consists of|contains|uses)\s+(.+?)[.!?]?$", re.I),
         lambda match: f"What does {_action_subject(match.group(1))} {match.group(2).lower()}?"),
        (re.compile(r"^(.+?)\s+operates?\s+at\s+(.+?)[.!?]?$", re.I),
         lambda match: f"At which layer does {_action_subject(match.group(1))} operate?"),
        (re.compile(r"^(.+?)\s+(provides|enables|allows)\s+(.+?)[.!?]?$", re.I),
         lambda match: _action_question(match.group(1), match.group(2))),
        (re.compile(r"^(.+?)\s+(translates|manages|controls|processes|converts|stores)\s+(.+?)[.!?]?$", re.I),
         lambda match: _action_question(match.group(1), match.group(2))),
        (re.compile(r"^(.+?)\s+(connects|handles|performs|supports)\s+(.+?)[.!?]?$", re.I),
         lambda match: _action_question(match.group(1), match.group(2))),
    )
    for sentence in sentences:
        normalized = " ".join(sentence.split()).strip()
        if len(normalized.split()) < 5 or len(normalized.split()) > 45:
            continue
        for pattern, question_builder in patterns:
            match = pattern.match(normalized)
            if not match:
                continue
            question = question_builder(match)
            if not _is_valid_question(question, normalized, match.group(1).strip()):
                break
            key = re.sub(r"\W+", " ", question.lower()).strip()
            if key in seen:
                break
            seen.add(key)
            cards.append({"id": len(cards) + 1, "question": question, "answer": normalized})
            break
    return cards
