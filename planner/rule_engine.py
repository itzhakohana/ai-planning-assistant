"""Load planning rules from JSON and evaluate a room against them."""

import json
from json import JSONDecodeError

from config import (
    DECISION_APPROVED,
    DECISION_INSUFFICIENT,
    DECISION_REJECTED,
    RULES_FILE,
)

REQUIRED_RULES = {
    "minimum_room_area",
    "minimum_room_height",
    "ventilation_required",
    "water_proximity_allowed",
    "maintenance_access_required",
}


def load_rules() -> dict:
    """Read and validate the rules JSON file."""
    if not RULES_FILE.is_file():
        raise FileNotFoundError(
            f"קובץ החוקים לא נמצא: {RULES_FILE}\n"
            "ודא שהקובץ 'data/planning_rules.json' קיים."
        )

    try:
        with RULES_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except JSONDecodeError as error:
        raise ValueError(
            f"יש שגיאת JSON בקובץ החוקים: {RULES_FILE}\n"
            f"פרטים: {error.msg} (שורה {error.lineno}, עמודה {error.colno})"
        ) from error

    rules = data.get("rules")
    if not isinstance(rules, dict):
        raise ValueError("קובץ החוקים חייב לכלול אובייקט ראשי בשם 'rules'.")

    missing_rules = sorted(REQUIRED_RULES - set(rules))
    if missing_rules:
        missing_text = ", ".join(missing_rules)
        raise ValueError(f"חסרים בקובץ החוקים הכללים הבאים: {missing_text}")

    return rules


def check_rules(room_data: dict) -> dict:
    """Compare room input data against the configured planning rules."""
    rules = load_rules()
    violations = []
    passed_checks = []

    area = room_data.get("area")
    height = room_data.get("height")
    missing_fields = [
        field_name
        for field_name, value in (("area", area), ("height", height))
        if value is None
    ]

    if missing_fields:
        return {
            "decision": DECISION_INSUFFICIENT,
            "violations": [],
            "passes": [],
            "rules": rules,
            "missing_fields": missing_fields,
        }

    min_area = rules["minimum_room_area"]["value"]
    if area < min_area:
        violations.append(
            {
                "rule": "minimum_room_area",
                "message": (
                    f"שטח החדר הוא {area:.2f} מ\"ר, אך שטח המינימום הנדרש הוא "
                    f"{min_area:.2f} מ\"ר."
                ),
            }
        )
    else:
        passed_checks.append(
            {
                "rule": "minimum_room_area",
                "message": (
                    f"שטח החדר ({area:.2f} מ\"ר) עומד בדרישת המינימום "
                    f"של {min_area:.2f} מ\"ר."
                ),
            }
        )

    min_height = rules["minimum_room_height"]["value"]
    if height < min_height:
        violations.append(
            {
                "rule": "minimum_room_height",
                "message": (
                    f"גובה החדר הוא {height:.2f} מ', אך גובה המינימום הנדרש "
                    f"הוא {min_height:.2f} מ'."
                ),
            }
        )
    else:
        passed_checks.append(
            {
                "rule": "minimum_room_height",
                "message": (
                    f"גובה החדר ({height:.2f} מ') עומד בדרישת המינימום "
                    f"של {min_height:.2f} מ'."
                ),
            }
        )

    has_ventilation = room_data.get("has_ventilation", False)
    if rules["ventilation_required"]["value"] and not has_ventilation:
        violations.append(
            {
                "rule": "ventilation_required",
                "message": "נדרש אוורור, אך הוא לא סומן או לא אושר.",
            }
        )
    else:
        passed_checks.append(
            {
                "rule": "ventilation_required",
                "message": "דרישת האוורור מתקיימת.",
            }
        )

    near_water = room_data.get("near_water", False)
    if not rules["water_proximity_allowed"]["value"] and near_water:
        violations.append(
            {
                "rule": "water_proximity_allowed",
                "message": (
                    "החדר קרוב למקור מים. חדרי חשמל לא אמורים להיות ממוקמים "
                    "ליד מים מטעמי בטיחות."
                ),
            }
        )
    else:
        passed_checks.append(
            {
                "rule": "water_proximity_allowed",
                "message": "דרישת המרחק ממקור מים מתקיימת.",
            }
        )

    has_maintenance_access = room_data.get("has_maintenance_access", False)
    if rules["maintenance_access_required"]["value"] and not has_maintenance_access:
        violations.append(
            {
                "rule": "maintenance_access_required",
                "message": "נדרשת גישת תחזוקה, אך היא לא סומנה או לא אושרה.",
            }
        )
    else:
        passed_checks.append(
            {
                "rule": "maintenance_access_required",
                "message": "דרישת גישת התחזוקה מתקיימת.",
            }
        )

    decision = DECISION_REJECTED if violations else DECISION_APPROVED

    return {
        "decision": decision,
        "violations": violations,
        "passes": passed_checks,
        "rules": rules,
    }
