# AI Planning Assistant

אפליקציית דסקטופ קטנה ב-Python לתכנון חדרי חשמל. הפרויקט משלב שני רעיונות פשוטים וידידותיים לסטודנט בתוך אפליקציה מקומית ל-Windows:

- הערכת חדר לפי חוקים
- חיפוש במסמכי תכנון ומענה על שאלות

הפרויקט משתמש ב-`Tkinter`, קבצי `JSON` ו-`.txt` מקומיים, ומבנה מודולרי פשוט שקל להריץ ב-Visual Studio.

## תוכנית מימוש קצרה

1. לשמור על תהליך הערכת החדר הקיים.
2. להוסיף תיקייה מקומית `data/documents/` עם מסמכי תכנון קצרים.
3. להוסיף שכבת חיפוש פשוטה שמבצעת התאמת מילות מפתח.
4. להוסיף שכבת מענה שבונה תשובה מהקטעים שנמצאו.
5. להוסיף טאב שני ב-GUI כדי שהמשתמש יוכל לבחור בין הערכת חדר לבין שאלות על מסמכים.

## מבנה הפרויקט המעודכן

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

## יכולות עיקריות

### 1. בדיקת חדר

המשתמש מזין:

- שטח חדר
- גובה חדר
- האם יש אוורור
- האם החדר קרוב למים
- האם יש גישת תחזוקה

כאשר לוחצים על `בדוק חדר`, האפליקציה בודקת את הנתונים מול החוקים המקומיים ומחזירה:

- `APPROVED`
- `REJECTED`
- `INSUFFICIENT_DATA`

### 2. שאלות ותשובות על מסמכי תכנון

המשתמש יכול לשאול גם שאלות כמו:

- `What are the ventilation requirements for an electrical room?`
- `Can an electrical room be near a water source?`
- `What is the minimum room area?`

האפליקציה אז:

1. טוענת מסמכי תכנון מקומיים מתוך [data/documents](/C:/Users/DELL/Downloads/ai-planning-assistant/data/documents)
2. מחפשת את קטעי הטקסט הכי רלוונטיים
3. בונה תשובה קצרה על בסיס הקטעים שנמצאו
4. מציגה גם את התשובה וגם את קטעי המקור בממשק

אם מוגדר מפתח OpenAI בתוך [config.py](/C:/Users/DELL/Downloads/ai-planning-assistant/config.py), האפליקציה יכולה לשפר את ניסוח התשובה. אם לא, המנגנון הפנימי עדיין עובד.

## איך מריצים ב-Windows

1. פותחים את התיקייה ב-Visual Studio או VS Code.
2. מוודאים שמותקן Python 3.9 ומעלה.
3. אם צריך, מגדירים את [main.py](/C:/Users/DELL/Downloads/ai-planning-assistant/main.py) כקובץ ההפעלה הראשי.
4. מריצים:

```bash
python main.py
```

אם `python` לא עובד, נסה:

```bash
py main.py
```

## הרצת טסטים

```bash
python -m unittest discover tests
```

## ערך לתיק עבודות

הפרויקט מדגים:

- יסודות Python
- פיתוח GUI עם Tkinter
- בדיקות הנדסיות מבוססות חוקים
- חיפוש במסמכים מקומיים
- מענה פשוט על שאלות
- מבנה תוכנה מודולרי
- טיפול מסודר בשגיאות
