"""Small tests for the lightweight document retrieval feature."""

import unittest

from planner.document_search import search_documents


class DocumentSearchTests(unittest.TestCase):
    """Check that the local retrieval layer returns useful matches."""

    def test_search_documents_finds_ventilation_snippet(self) -> None:
        matches = search_documents("What are the ventilation requirements?")

        self.assertGreater(len(matches), 0)
        self.assertIn("ventilation", matches[0]["snippet"].lower())

    def test_search_documents_finds_water_guidance(self) -> None:
        matches = search_documents("Can an electrical room be near water?")

        self.assertGreater(len(matches), 0)
        combined_text = " ".join(match["snippet"].lower() for match in matches)
        self.assertIn("water", combined_text)


if __name__ == "__main__":
    unittest.main()
