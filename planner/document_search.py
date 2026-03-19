"""Simple local document loading and keyword-based retrieval."""

import json
import re
from pathlib import Path
from typing import List

from config import DOCUMENTS_DIR, MAX_SEARCH_RESULTS

STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "be",
    "can",
    "for",
    "in",
    "is",
    "it",
    "of",
    "or",
    "the",
    "to",
    "what",
    "when",
    "where",
    "which",
    "with",
}


def load_document_snippets() -> List[dict]:
    """Load local planning documents and split them into searchable snippets."""
    if not DOCUMENTS_DIR.is_dir():
        raise FileNotFoundError(
            f"Documents folder not found: {DOCUMENTS_DIR}\n"
            "Make sure 'data/documents' exists and contains text files."
        )

    snippets = []
    for path in sorted(DOCUMENTS_DIR.iterdir()):
        if path.suffix.lower() == ".txt":
            snippets.extend(_load_text_document(path))
        elif path.suffix.lower() == ".json":
            snippets.extend(_load_json_document(path))

    if not snippets:
        raise ValueError(
            "No planning documents were found. Add .txt or .json files to 'data/documents'."
        )

    return snippets


def search_documents(question: str, top_k: int = MAX_SEARCH_RESULTS) -> List[dict]:
    """Return the most relevant document snippets for a user question."""
    clean_question = question.strip()
    if not clean_question:
        raise ValueError("Please enter a planning question.")

    question_tokens = _tokenize(clean_question)
    snippets = load_document_snippets()
    ranked_matches = []

    for snippet in snippets:
        score = _score_snippet(clean_question, question_tokens, snippet)
        if score > 0:
            ranked_matches.append(
                {
                    "document": snippet["document"],
                    "title": snippet["title"],
                    "snippet": snippet["snippet"],
                    "score": score,
                }
            )

    ranked_matches.sort(key=lambda item: (-item["score"], item["title"]))
    return ranked_matches[:top_k]


def _load_text_document(path: Path) -> List[dict]:
    """Load a plain text document and split it into paragraphs."""
    text = path.read_text(encoding="utf-8").strip()
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", text) if part.strip()]
    title = path.stem.replace("_", " ").replace("-", " ").title()

    return [
        {"document": path.name, "title": title, "snippet": paragraph}
        for paragraph in paragraphs
    ]


def _load_json_document(path: Path) -> List[dict]:
    """Load simple JSON documents with a title and snippet list."""
    data = json.loads(path.read_text(encoding="utf-8"))
    title = data.get("title", path.stem.replace("_", " ").title())
    snippets = data.get("snippets", [])

    return [
        {"document": path.name, "title": title, "snippet": str(snippet).strip()}
        for snippet in snippets
        if str(snippet).strip()
    ]


def _tokenize(text: str) -> List[str]:
    """Tokenize text and remove common filler words."""
    tokens = re.findall(r"[a-zA-Z0-9]+", text.lower())
    filtered_tokens = [token for token in tokens if token not in STOP_WORDS and len(token) > 1]
    return filtered_tokens or tokens


def _score_snippet(question: str, question_tokens: List[str], snippet: dict) -> int:
    """Assign a simple relevance score based on keyword overlap."""
    snippet_text = snippet["snippet"].lower()
    snippet_tokens = _tokenize(snippet["snippet"])
    title_tokens = _tokenize(snippet["title"])

    overlap_score = sum(snippet_tokens.count(token) for token in question_tokens)
    title_bonus = sum(2 for token in question_tokens if token in title_tokens)
    phrase_bonus = 3 if question.lower() in snippet_text else 0

    return overlap_score + title_bonus + phrase_bonus
