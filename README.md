# AI Planning Assistant

A small Python desktop application for electrical room planning. It combines two beginner-friendly AI ideas in one local Windows app:

- rule-based room evaluation
- lightweight document search and question answering

The project uses `Tkinter`, local `JSON` and `.txt` files, and a simple modular structure that is easy to run in Visual Studio.

![AI Planning Assistant Preview](/C:/Users/DELL/Downloads/ai-planning-assistant/assets/app-preview.svg)

## Short implementation plan

1. Keep the existing room evaluation flow.
2. Add a local `data/documents/` folder with short planning documents.
3. Add a lightweight retrieval layer that searches those documents with keyword matching.
4. Add a question-answering layer that builds an answer from the best matching snippets.
5. Add a second GUI tab so the user can either evaluate a room or ask a planning question.

## Updated project structure

```text
ai-planning-assistant/
|-- main.py
|-- config.py
|-- requirements.txt
|-- README.md
|-- README_he.md
|-- data/
|   |-- planning_rules.json
|   `-- documents/
|       |-- electrical_room_basics.txt
|       |-- ventilation_requirements.txt
|       `-- water_and_access_guidance.txt
|-- planner/
|   |-- __init__.py
|   |-- evaluator.py
|   |-- rule_engine.py
|   |-- document_search.py
|   `-- question_answering.py
|-- tests/
|   |-- test_rule_engine.py
|   `-- test_document_search.py
`-- ui/
    |-- __init__.py
    `-- app_window.py
```

## Features

### 1. Room evaluation

The user enters:

- room area
- room height
- ventilation availability
- water proximity
- maintenance access

When the user clicks `Check Room`, the app checks the values against local rules and returns:

- `APPROVED`
- `REJECTED`
- `INSUFFICIENT_DATA`

### 2. Planning Q&A with document search

The user can also ask questions such as:

- `What are the ventilation requirements for an electrical room?`
- `Can an electrical room be near a water source?`
- `What is the minimum room area?`

The app then:

1. loads local planning documents from [data/documents](/C:/Users/DELL/Downloads/ai-planning-assistant/data/documents)
2. searches for the most relevant snippets
3. builds a short answer from those snippets
4. shows the answer and the matched sources in the GUI

If an OpenAI API key is configured in [config.py](/C:/Users/DELL/Downloads/ai-planning-assistant/config.py), the app can improve the final wording of the answer. If not, the built-in answer generator still works.

## Hebrew documentation

For a full Hebrew explanation of the project, see [README_he.md](/C:/Users/DELL/Downloads/ai-planning-assistant/README_he.md).

## How to run on Windows

1. Open the folder in Visual Studio or VS Code.
2. Make sure Python 3.9 or newer is installed.
3. Set [main.py](/C:/Users/DELL/Downloads/ai-planning-assistant/main.py) as the startup file if needed.
4. Run:

```bash
python main.py
```

If `python` does not work, try:

```bash
py main.py
```

## Running tests

```bash
python -m unittest discover tests
```

## Portfolio value

This project demonstrates:

- Python fundamentals
- Tkinter GUI development
- rule-based engineering checks
- local document retrieval
- simple question answering
- modular software structure
- graceful error handling
