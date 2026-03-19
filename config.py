"""Central configuration for the AI Planning Assistant."""

from pathlib import Path

# Base directories.
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DOCUMENTS_DIR = DATA_DIR / "documents"

# Data files.
RULES_FILE = DATA_DIR / "planning_rules.json"

# Optional OpenAI settings.
# Leave the API key as None to use built-in answer and explanation generators.
OPENAI_API_KEY = None
OPENAI_MODEL = "gpt-3.5-turbo"

# Lightweight retrieval settings.
MAX_SEARCH_RESULTS = 3

# UI settings.
APP_TITLE = "AI Planning Assistant - כלי תכנון לחדרי חשמל"
WINDOW_WIDTH = 980
WINDOW_HEIGHT = 760
WINDOW_MIN_WIDTH = 860
WINDOW_MIN_HEIGHT = 700

# Decision labels used across the project.
DECISION_APPROVED = "APPROVED"
DECISION_REJECTED = "REJECTED"
DECISION_INSUFFICIENT = "INSUFFICIENT_DATA"
