"""High-level evaluation logic for the AI Planning Assistant."""

from config import (
    DECISION_APPROVED,
    DECISION_INSUFFICIENT,
    OPENAI_API_KEY,
    OPENAI_MODEL,
)
from planner.rule_engine import check_rules


def evaluate_room(room_data: dict) -> dict:
    """Evaluate a room and return the decision, explanation, and rule results."""
    result = check_rules(room_data)

    if OPENAI_API_KEY:
        explanation = _get_ai_explanation(room_data, result)
    else:
        explanation = _get_builtin_explanation(result)

    return {
        "decision": result["decision"],
        "explanation": explanation,
        "violations": result.get("violations", []),
        "passes": result.get("passes", []),
    }


def _get_builtin_explanation(result: dict) -> str:
    """Create a readable explanation without using any external service."""
    decision = result["decision"]
    violations = result.get("violations", [])
    passed_checks = result.get("passes", [])
    missing_fields = result.get("missing_fields", [])

    if decision == DECISION_INSUFFICIENT:
        missing_labels = ", ".join(field.replace("_", " ") for field in missing_fields)
        return (
            "לא ניתן להעריך את החדר כי חסר מידע נדרש. "
            f"נא להשלים את הפרטים הבאים: {missing_labels}."
        )

    if decision == DECISION_APPROVED:
        lines = [
            "החדר אושר ומתאים לשימוש כחדר חשמל.",
            "",
            "בדיקות שעברו בהצלחה:",
        ]
        lines.extend(f"- {item['message']}" for item in passed_checks)
        return "\n".join(lines)

    lines = [
        "החדר נדחה כי הוא אינו עומד בכל דרישות התכנון.",
        "",
        "בעיות שנמצאו:",
    ]
    lines.extend(f"- {item['message']}" for item in violations)

    if passed_checks:
        lines.append("")
        lines.append("בדיקות שכן עברו:")
        lines.extend(f"- {item['message']}" for item in passed_checks)

    lines.append("")
    lines.append("עדכן את פרטי החדר ובצע הערכה מחדש.")
    return "\n".join(lines)


def _get_ai_explanation(room_data: dict, result: dict) -> str:
    """Try to generate an explanation with OpenAI, then fall back safely."""
    try:
        import openai

        openai.api_key = OPENAI_API_KEY

        violations_text = (
            "\n".join(f"- {item['message']}" for item in result.get("violations", []))
            or "None"
        )
        passes_text = (
            "\n".join(f"- {item['message']}" for item in result.get("passes", []))
            or "None"
        )

        prompt = (
            "You are a professional building planning advisor.\n\n"
            "A room has been evaluated for use as an electrical room.\n\n"
            "Room details:\n"
            f"- Area: {room_data.get('area')} sq m\n"
            f"- Height: {room_data.get('height')} m\n"
            f"- Ventilation available: {room_data.get('has_ventilation')}\n"
            f"- Near water source: {room_data.get('near_water')}\n"
            f"- Maintenance access: {room_data.get('has_maintenance_access')}\n\n"
            f"Decision: {result['decision']}\n\n"
            f"Rules violated:\n{violations_text}\n\n"
            f"Rules passed:\n{passes_text}\n\n"
            "Write a concise explanation in plain English."
        )

        response = openai.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
            temperature=0.4,
        )
        return response.choices[0].message.content.strip()
    except ImportError:
        return _get_builtin_explanation(result) + (
            "\n\nהערה: החבילה 'openai' אינה מותקנת, לכן נעשה שימוש בהסבר המובנה."
        )
    except Exception as error:
        return _get_builtin_explanation(result) + (
            f"\n\nהערה: הסבר ה-AI אינו זמין כרגע ({error})."
        )
