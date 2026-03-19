"""Small unittest suite for the rule engine."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from config import DECISION_APPROVED, DECISION_INSUFFICIENT, DECISION_REJECTED
from planner.rule_engine import check_rules, load_rules


class RuleEngineTests(unittest.TestCase):
    """Basic tests that keep the project portfolio-friendly and easy to read."""

    def _write_rules_file(self, directory: str, content: dict) -> Path:
        rules_path = Path(directory) / "planning_rules.json"
        rules_path.write_text(json.dumps(content), encoding="utf-8")
        return rules_path

    def test_load_rules_reads_valid_json(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            rules_path = self._write_rules_file(
                temp_dir,
                {
                    "rules": {
                        "minimum_room_area": {"value": 8.0},
                        "minimum_room_height": {"value": 2.5},
                        "ventilation_required": {"value": True},
                        "water_proximity_allowed": {"value": False},
                        "maintenance_access_required": {"value": True},
                    }
                },
            )

            with patch("planner.rule_engine.RULES_FILE", rules_path):
                rules = load_rules()

        self.assertIn("minimum_room_area", rules)
        self.assertEqual(rules["minimum_room_height"]["value"], 2.5)

    def test_check_rules_returns_approved_for_valid_room(self) -> None:
        result = check_rules(
            {
                "area": 10.0,
                "height": 3.0,
                "has_ventilation": True,
                "near_water": False,
                "has_maintenance_access": True,
            }
        )

        self.assertEqual(result["decision"], DECISION_APPROVED)
        self.assertEqual(result["violations"], [])
        self.assertGreater(len(result["passes"]), 0)

    def test_check_rules_returns_rejected_when_rules_fail(self) -> None:
        result = check_rules(
            {
                "area": 6.0,
                "height": 2.0,
                "has_ventilation": False,
                "near_water": True,
                "has_maintenance_access": False,
            }
        )

        self.assertEqual(result["decision"], DECISION_REJECTED)
        self.assertGreaterEqual(len(result["violations"]), 4)

    def test_check_rules_returns_insufficient_for_missing_data(self) -> None:
        result = check_rules(
            {
                "area": None,
                "height": 3.0,
                "has_ventilation": True,
                "near_water": False,
                "has_maintenance_access": True,
            }
        )

        self.assertEqual(result["decision"], DECISION_INSUFFICIENT)
        self.assertIn("area", result["missing_fields"])


if __name__ == "__main__":
    unittest.main()
