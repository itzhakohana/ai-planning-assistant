"""Question answering built on top of the simple document retrieval layer."""

import re
from typing import List

from config import OPENAI_API_KEY, OPENAI_MODEL
from planner.document_search import search_documents


def answer_planning_question(question: str) -> dict:
    """Answer a planning question using retrieved local document snippets."""
    matches = search_documents(question)

    if matches:
        if OPENAI_API_KEY:
            answer = _get_ai_answer(question, matches)
        else:
            answer = _get_builtin_answer(question, matches)
    else:
        answer = (
            "לא נמצא התאמה מספיק טובה במסמכי התכנון המקומיים. "
            "נסה לנסח מחדש את השאלה עם מילים כמו אוורור, מים, שטח או גישה."
        )

    return {
        "question": question.strip(),
        "answer": answer,
        "matches": matches,
    }


def _get_builtin_answer(question: str, matches: List[dict]) -> str:
    """Build a clear answer from the best matching local snippets."""
    top_match = matches[0]
    keywords = _extract_keywords(question)
    best_sentences = []

    for match in matches:
        sentences = _split_sentences(match["snippet"])
        for sentence in sentences:
            sentence_lower = sentence.lower()
            if any(keyword in sentence_lower for keyword in keywords):
                best_sentences.append(sentence.strip())
        if best_sentences:
            break

    if not best_sentences:
        best_sentences = _split_sentences(top_match["snippet"])[:2]

    answer_body = " ".join(best_sentences).strip()
    return (
        f"על בסיס מסמכי התכנון, {answer_body}\n\n"
        f"מקור עיקרי: {top_match['title']} ({top_match['document']})"
    )


def _get_ai_answer(question: str, matches: List[dict]) -> str:
    """Use OpenAI optionally to improve the final wording of the answer."""
    try:
        import openai

        openai.api_key = OPENAI_API_KEY
        context = "\n\n".join(
            f"Source: {match['title']} ({match['document']})\n{match['snippet']}"
            for match in matches
        )

        prompt = (
            "You are helping with building planning questions.\n\n"
            "Answer the user's question using only the provided local document excerpts.\n"
            "If the excerpts do not fully answer the question, say so clearly.\n\n"
            f"Question: {question}\n\n"
            f"Document excerpts:\n{context}\n\n"
            "Write a short, clear answer in plain English and mention the most relevant source."
        )

        response = openai.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=250,
            temperature=0.3,
        )
        return response.choices[0].message.content.strip()
    except ImportError:
        return _get_builtin_answer(question, matches) + (
            "\n\nהערה: החבילה 'openai' אינה מותקנת, לכן נעשה שימוש בתשובה המובנית."
        )
    except Exception as error:
        return _get_builtin_answer(question, matches) + (
            f"\n\nהערה: ניסוח ה-AI אינו זמין כרגע ({error})."
        )


def _extract_keywords(question: str) -> List[str]:
    """Extract simple keywords from the question."""
    return re.findall(r"[a-zA-Z0-9]+", question.lower())


def _split_sentences(text: str) -> List[str]:
    """Split a snippet into short sentences."""
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+", text) if part.strip()]
