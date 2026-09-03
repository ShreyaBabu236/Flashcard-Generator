"""JSON persistence helpers."""

import json
from pathlib import Path


def save_study_history(materials: list[dict], path: str | Path) -> None:
    """Persist all generated study materials."""
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(json.dumps({"materials": materials}, indent=2), encoding="utf-8")


def load_study_history(path: str | Path) -> list[dict]:
    """Load history and migrate all previously supported storage formats."""
    file_path = Path(path)
    if not file_path.exists():
        return []
    try:
        raw = file_path.read_text(encoding="utf-8")
        if not raw.strip():
            return []
        stored = json.loads(raw)
    except (OSError, json.JSONDecodeError):
        return []
    if isinstance(stored, list):
        stored = {"flashcards": stored}
    if isinstance(stored, dict) and isinstance(stored.get("materials"), list):
        materials = stored["materials"]
    elif isinstance(stored, dict):
        materials = [stored] if stored.get("revision_notes") or stored.get("flashcards") else []
    else:
        materials = []
    normalized: list[dict] = []
    for index, material in enumerate(materials, 1):
        if not isinstance(material, dict):
            continue
        normalized.append({
            "id": str(material.get("id", f"legacy-{index}")),
            "title": str(material.get("title", f"Study Material {index}")),
            "source": str(material.get("source", "Typed Text")),
            "created_at": str(material.get("created_at", "")),
            "revision_notes": material.get("revision_notes", [])
            if isinstance(material.get("revision_notes", []), list) else [],
            "flashcards": material.get("flashcards", [])
            if isinstance(material.get("flashcards", []), list) else [],
        })
    return normalized


def save_study_material(revision_notes, flashcards, path):
    """Backward-compatible single-material save wrapper."""
    save_study_history([{
        "id": "legacy",
        "title": "Study Material",
        "source": "Typed Text",
        "created_at": "",
        "revision_notes": revision_notes,
        "flashcards": flashcards,
    }], path)


def load_study_material(path: str | Path) -> dict:
    """Backward-compatible view of the most recently saved material."""
    materials = load_study_history(path)
    if not materials:
        return {"revision_notes": [], "flashcards": []}
    return materials[-1]


def save_flashcards(cards: list[dict[str, str]], path: str | Path) -> None:
    save_study_material([], cards, path)


def load_flashcards(path: str | Path) -> list[dict[str, str]]:
    return load_study_material(path).get("flashcards", [])
