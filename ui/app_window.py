"""Main Tkinter window for the AI Planning Assistant."""

import tkinter as tk
from typing import Optional
from tkinter import messagebox, ttk

from config import (
    APP_TITLE,
    DECISION_APPROVED,
    DECISION_INSUFFICIENT,
    DECISION_REJECTED,
    WINDOW_HEIGHT,
    WINDOW_MIN_HEIGHT,
    WINDOW_MIN_WIDTH,
    WINDOW_WIDTH,
)
from planner.evaluator import evaluate_room
from planner.question_answering import answer_planning_question


class AppWindow:
    """Build and manage the main desktop window."""

    EXAMPLE_ROOM = {
        "area": "10",
        "height": "3",
        "has_ventilation": True,
        "near_water": False,
        "has_maintenance_access": True,
    }

    EXAMPLE_QUESTION = "What are the ventilation requirements for an electrical room?"

    COLORS = {
        "bg": "#F0F4F8",
        "panel": "#FFFFFF",
        "header_bg": "#1B2A4A",
        "header_fg": "#FFFFFF",
        "accent": "#2563EB",
        "accent_hover": "#1D4ED8",
        "approved": "#16A34A",
        "rejected": "#DC2626",
        "insufficient": "#D97706",
        "text": "#1E293B",
        "muted": "#64748B",
        "border": "#CBD5E1",
        "separator": "#E2E8F0",
    }

    def __init__(self, root: tk.Tk):
        self.root = root

        self.area_var = tk.StringVar()
        self.height_var = tk.StringVar()
        self.ventilation_var = tk.BooleanVar()
        self.near_water_var = tk.BooleanVar()
        self.maintenance_var = tk.BooleanVar()
        self.decision_var = tk.StringVar(value="עדיין אין תוצאה")

        self.question_var = tk.StringVar()
        self.answer_status_var = tk.StringVar(
            value="שאל שאלה כדי לחפש במסמכים המקומיים."
        )

        self._configure_root()
        self._setup_styles()
        self._build_ui()

    def _configure_root(self) -> None:
        """Set the main window title, size, and background."""
        self.root.title(APP_TITLE)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.minsize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        self.root.configure(bg=self.COLORS["bg"])
        self.root.eval("tk::PlaceWindow . center")

    def _setup_styles(self) -> None:
        """Configure ttk styles used across the interface."""
        style = ttk.Style(self.root)
        style.theme_use("clam")

        style.configure(
            "Header.TLabel",
            background=self.COLORS["header_bg"],
            foreground=self.COLORS["header_fg"],
            font=("Segoe UI", 18, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background=self.COLORS["header_bg"],
            foreground="#C7D2FE",
            font=("Segoe UI", 9),
        )
        style.configure(
            "Section.TLabel",
            background=self.COLORS["panel"],
            foreground=self.COLORS["muted"],
            font=("Segoe UI", 8, "bold"),
        )
        style.configure(
            "Field.TLabel",
            background=self.COLORS["panel"],
            foreground=self.COLORS["text"],
            font=("Segoe UI", 10),
        )
        style.configure(
            "Unit.TLabel",
            background=self.COLORS["panel"],
            foreground=self.COLORS["muted"],
            font=("Segoe UI", 9),
        )
        style.configure("Tab.TFrame", background=self.COLORS["bg"])
        style.configure("Card.TFrame", background=self.COLORS["panel"])
        style.configure("Header.TFrame", background=self.COLORS["header_bg"])
        style.configure("App.TFrame", background=self.COLORS["bg"])
        style.configure(
            "App.TCheckbutton",
            background=self.COLORS["panel"],
            foreground=self.COLORS["text"],
            font=("Segoe UI", 10),
        )

    def _build_ui(self) -> None:
        """Build the window layout."""
        self._build_header()
        self._build_tabs()

    def _build_header(self) -> None:
        header = ttk.Frame(self.root, style="Header.TFrame")
        header.pack(fill="x")

        inner = ttk.Frame(header, style="Header.TFrame", padding=(24, 16))
        inner.pack(fill="x")

        ttk.Label(inner, text="AI Planning Assistant", style="Header.TLabel").pack(
            anchor="w"
        )
        ttk.Label(
            inner,
            text="בדיקת חדרים וחיפוש במסמכי תכנון",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(2, 0))

    def _build_tabs(self) -> None:
        """Create the two main application tabs."""
        container = ttk.Frame(self.root, style="App.TFrame", padding=(18, 16))
        container.pack(fill="both", expand=True)

        notebook = ttk.Notebook(container)
        notebook.pack(fill="both", expand=True)

        evaluation_tab = ttk.Frame(notebook, style="Tab.TFrame")
        question_tab = ttk.Frame(notebook, style="Tab.TFrame")

        notebook.add(evaluation_tab, text="בדיקת חדר")
        notebook.add(question_tab, text="שאלות ותשובות")

        self._build_evaluation_tab(evaluation_tab)
        self._build_question_tab(question_tab)

    def _build_evaluation_tab(self, parent) -> None:
        """Build the existing room evaluation flow inside a tab."""
        body = ttk.Frame(parent, style="App.TFrame", padding=(4, 6))
        body.pack(fill="both", expand=True)

        left = ttk.Frame(body, style="App.TFrame")
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))
        self._build_input_card(left)

        right = ttk.Frame(body, style="App.TFrame")
        right.pack(side="right", fill="both", expand=True, padx=(10, 0))
        self._build_result_card(right)

        self._build_evaluation_footer(parent)

    def _build_question_tab(self, parent) -> None:
        """Build the lightweight document question-answering tab."""
        body = ttk.Frame(parent, style="App.TFrame", padding=(4, 6))
        body.pack(fill="both", expand=True)

        question_card = ttk.Frame(body, style="Card.TFrame", padding=(20, 16))
        question_card.pack(fill="x", pady=(0, 12))

        ttk.Label(question_card, text="שאלה", style="Section.TLabel").pack(
            anchor="e", pady=(0, 10)
        )
        ttk.Label(
            question_card,
            text="כתוב שאלה על מסמכי התכנון המקומיים.",
            style="Field.TLabel",
        ).pack(anchor="e")

        entry_row = ttk.Frame(question_card, style="Card.TFrame")
        entry_row.pack(fill="x", pady=(10, 0))

        question_entry = tk.Entry(
            entry_row,
            textvariable=self.question_var,
            font=("Segoe UI", 10),
            relief="solid",
            bd=1,
            bg="#FFFFFF",
            fg=self.COLORS["text"],
            highlightthickness=1,
            highlightcolor=self.COLORS["accent"],
            highlightbackground=self.COLORS["border"],
            justify="right",
        )
        question_entry.pack(side="left", fill="x", expand=True, ipady=5)
        question_entry.bind("<Return>", lambda _event: self._on_ask_question_clicked())

        button_row = tk.Frame(question_card, bg=self.COLORS["panel"])
        button_row.pack(anchor="w", pady=(12, 0))

        tk.Button(
            button_row,
            text="שאלת דוגמה",
            font=("Segoe UI", 10),
            bg="#DBEAFE",
            fg=self.COLORS["text"],
            activebackground="#BFDBFE",
            activeforeground=self.COLORS["text"],
            relief="flat",
            padx=18,
            pady=8,
            cursor="hand2",
            command=self._load_example_question,
        ).pack(side="left", padx=(0, 10))

        tk.Button(
            button_row,
            text="שאל",
            font=("Segoe UI", 10, "bold"),
            bg=self.COLORS["accent"],
            fg="#FFFFFF",
            activebackground=self.COLORS["accent_hover"],
            activeforeground="#FFFFFF",
            relief="flat",
            padx=18,
            pady=8,
            cursor="hand2",
            command=self._on_ask_question_clicked,
        ).pack(side="left", padx=(0, 10))

        tk.Button(
            button_row,
            text="נקה",
            font=("Segoe UI", 10),
            bg="#E2E8F0",
            fg=self.COLORS["text"],
            activebackground="#CBD5E1",
            activeforeground=self.COLORS["text"],
            relief="flat",
            padx=18,
            pady=8,
            cursor="hand2",
            command=self._clear_question_answer,
        ).pack(side="left")

        answer_card = ttk.Frame(body, style="Card.TFrame", padding=(20, 16))
        answer_card.pack(fill="both", expand=True)

        ttk.Label(answer_card, text="תשובה", style="Section.TLabel").pack(
            anchor="e", pady=(0, 10)
        )

        self.answer_status_label = tk.Label(
            answer_card,
            textvariable=self.answer_status_var,
            font=("Segoe UI", 11, "bold"),
            bg=self.COLORS["panel"],
            fg=self.COLORS["muted"],
            anchor="e",
            justify="right",
        )
        self.answer_status_label.pack(anchor="e", fill="x")

        ttk.Label(answer_card, text="פירוט", style="Section.TLabel").pack(
            anchor="e", pady=(16, 6)
        )
        self.answer_text = self._build_readonly_text(answer_card, height=8, align="right")

        ttk.Label(answer_card, text="מקורות", style="Section.TLabel").pack(
            anchor="e", pady=(16, 6)
        )
        self.sources_text = self._build_readonly_text(answer_card, height=8, align="right")

    def _build_input_card(self, parent) -> None:
        """Build the room input card."""
        card = ttk.Frame(parent, style="Card.TFrame", padding=(20, 16))
        card.pack(fill="both", expand=True)

        ttk.Label(card, text="פרטי החדר", style="Section.TLabel").pack(
            anchor="e", pady=(0, 12)
        )

        self._build_field_row(card, label="שטח החדר", unit="מ\"ר", variable=self.area_var)
        self._build_field_row(card, label="גובה החדר", unit="מ'", variable=self.height_var)

        separator = tk.Frame(card, bg=self.COLORS["separator"], height=1)
        separator.pack(fill="x", pady=14)

        ttk.Label(card, text="תנאי החדר", style="Section.TLabel").pack(
            anchor="e", pady=(0, 10)
        )

        self._build_checkbox(card, "יש אוורור", self.ventilation_var)
        self._build_checkbox(
            card,
            "קרוב למקור מים",
            self.near_water_var,
            note="בחירה באפשרות זו בדרך כלל תוביל לדחייה.",
        )
        self._build_checkbox(card, "יש גישת תחזוקה", self.maintenance_var)

    def _build_field_row(
        self, parent, label: str, unit: str, variable: tk.StringVar
    ) -> None:
        """Create one input row."""
        row = ttk.Frame(parent, style="Card.TFrame")
        row.pack(fill="x", pady=6)

        ttk.Label(row, text=label, style="Field.TLabel", width=14).pack(side="left")

        entry = tk.Entry(
            row,
            textvariable=variable,
            width=12,
            font=("Segoe UI", 10),
            relief="solid",
            bd=1,
            bg="#FFFFFF",
            fg=self.COLORS["text"],
            highlightthickness=1,
            highlightcolor=self.COLORS["accent"],
            highlightbackground=self.COLORS["border"],
        )
        entry.pack(side="left", padx=(8, 6), ipady=4)

        ttk.Label(row, text=unit, style="Unit.TLabel").pack(side="left")

    def _build_checkbox(
        self, parent, text: str, variable: tk.BooleanVar, note: str = ""
    ) -> None:
        """Create one checkbox row."""
        ttk.Checkbutton(
            parent,
            text=text,
            variable=variable,
            style="App.TCheckbutton",
        ).pack(anchor="w", pady=3)

        if note:
            ttk.Label(parent, text=f"   {note}", style="Unit.TLabel").pack(
                anchor="w", pady=(0, 4)
            )

    def _build_result_card(self, parent) -> None:
        """Build the room evaluation result card."""
        card = ttk.Frame(parent, style="Card.TFrame", padding=(20, 16))
        card.pack(fill="both", expand=True)

        ttk.Label(card, text="תוצאת הבדיקה", style="Section.TLabel").pack(
            anchor="e", pady=(0, 12)
        )

        self.decision_label = tk.Label(
            card,
            textvariable=self.decision_var,
            font=("Segoe UI", 20, "bold"),
            bg=self.COLORS["panel"],
            fg=self.COLORS["muted"],
            pady=8,
        )
        self.decision_label.pack(anchor="e")

        separator = tk.Frame(card, bg=self.COLORS["separator"], height=1)
        separator.pack(fill="x", pady=10)

        ttk.Label(card, text="הסבר", style="Section.TLabel").pack(
            anchor="e", pady=(0, 6)
        )
        self.explanation_text = self._build_readonly_text(card, height=14, align="right")

    def _build_readonly_text(self, parent, height: int, align: str = "left") -> tk.Text:
        """Create a reusable read-only text area with a scrollbar."""
        frame = ttk.Frame(parent, style="Card.TFrame")
        frame.pack(fill="both", expand=True)

        text_widget = tk.Text(
            frame,
            font=("Segoe UI", 10),
            wrap="word",
            relief="flat",
            bg=self.COLORS["panel"],
            fg=self.COLORS["text"],
            padx=4,
            pady=4,
            state="disabled",
            cursor="arrow",
            height=height,
        )
        text_widget.tag_configure("content", justify=align)
        text_widget.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(frame, command=text_widget.yview)
        scrollbar.pack(side="right", fill="y")
        text_widget.configure(yscrollcommand=scrollbar.set)
        return text_widget

    def _build_evaluation_footer(self, parent) -> None:
        """Build the footer buttons for the room evaluation tab."""
        footer = tk.Frame(parent, bg=self.COLORS["bg"])
        footer.pack(fill="x", pady=(8, 6))

        button_row = tk.Frame(footer, bg=self.COLORS["bg"])
        button_row.pack()

        tk.Button(
            button_row,
            text="איפוס",
            font=("Segoe UI", 10),
            bg="#E2E8F0",
            fg=self.COLORS["text"],
            activebackground="#CBD5E1",
            activeforeground=self.COLORS["text"],
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2",
            command=self._reset_form,
        ).pack(side="left", padx=(0, 10))

        tk.Button(
            button_row,
            text="דוגמה",
            font=("Segoe UI", 10),
            bg="#DBEAFE",
            fg=self.COLORS["text"],
            activebackground="#BFDBFE",
            activeforeground=self.COLORS["text"],
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2",
            command=self._load_example,
        ).pack(side="left", padx=(0, 10))

        self.eval_button = tk.Button(
            button_row,
            text="בדוק חדר",
            font=("Segoe UI", 11, "bold"),
            bg=self.COLORS["accent"],
            fg="#FFFFFF",
            activebackground=self.COLORS["accent_hover"],
            activeforeground="#FFFFFF",
            relief="flat",
            padx=30,
            pady=10,
            cursor="hand2",
            command=self._on_evaluate_clicked,
        )
        self.eval_button.pack(side="left")

        self.eval_button.bind(
            "<Enter>",
            lambda _event: self.eval_button.configure(bg=self.COLORS["accent_hover"]),
        )
        self.eval_button.bind(
            "<Leave>",
            lambda _event: self.eval_button.configure(bg=self.COLORS["accent"]),
        )

    def _reset_form(self) -> None:
        """Clear the room evaluation form and result area."""
        self.area_var.set("")
        self.height_var.set("")
        self.ventilation_var.set(False)
        self.near_water_var.set(False)
        self.maintenance_var.set(False)
        self.decision_var.set("עדיין אין תוצאה")
        self.decision_label.configure(fg=self.COLORS["muted"])
        self._set_text_content(self.explanation_text, "")

    def _load_example(self) -> None:
        """Fill the room form with a simple approved example."""
        self.area_var.set(self.EXAMPLE_ROOM["area"])
        self.height_var.set(self.EXAMPLE_ROOM["height"])
        self.ventilation_var.set(self.EXAMPLE_ROOM["has_ventilation"])
        self.near_water_var.set(self.EXAMPLE_ROOM["near_water"])
        self.maintenance_var.set(self.EXAMPLE_ROOM["has_maintenance_access"])
        self.decision_var.set("עדיין אין תוצאה")
        self.decision_label.configure(fg=self.COLORS["muted"])
        self._set_text_content(
            self.explanation_text,
            "נטענו ערכי דוגמה. לחץ על 'בדוק חדר' כדי להפעיל את בדיקת החוקים.",
        )

    def _load_example_question(self) -> None:
        """Load an example planning question."""
        self.question_var.set(self.EXAMPLE_QUESTION)
        self.answer_status_var.set("נטענה שאלת דוגמה.")
        self.answer_status_label.configure(fg=self.COLORS["muted"])
        self._set_text_content(
            self.answer_text,
            "לחץ על 'שאל' כדי לחפש במסמכי התכנון המקומיים.",
        )
        self._set_text_content(self.sources_text, "")

    def _clear_question_answer(self) -> None:
        """Clear the planning question tab."""
        self.question_var.set("")
        self.answer_status_var.set("שאל שאלה כדי לחפש במסמכים המקומיים.")
        self.answer_status_label.configure(fg=self.COLORS["muted"])
        self._set_text_content(self.answer_text, "")
        self._set_text_content(self.sources_text, "")

    def _on_evaluate_clicked(self) -> None:
        """Read inputs, evaluate the room, and show the result."""
        room_data = self._parse_inputs()
        if room_data is None:
            return

        try:
            result = evaluate_room(room_data)
        except (FileNotFoundError, ValueError) as error:
            messagebox.showerror("שגיאת תצורה", str(error))
            return
        except Exception as error:
            messagebox.showerror(
                "שגיאה לא צפויה",
                f"אירעה שגיאה בזמן הערכת החדר:\n{error}",
            )
            return

        self._display_result(result)

    def _on_ask_question_clicked(self) -> None:
        """Search the local documents and answer the user's question."""
        question = self.question_var.get().strip()
        if not question:
            messagebox.showwarning("חסרה שאלה", "נא להזין שאלה תכנונית.")
            return

        try:
            result = answer_planning_question(question)
        except (FileNotFoundError, ValueError) as error:
            messagebox.showerror("שגיאת חיפוש במסמכים", str(error))
            return
        except Exception as error:
            messagebox.showerror(
                "שגיאה לא צפויה",
                f"אירעה שגיאה בזמן חיפוש במסמכים:\n{error}",
            )
            return

        self._display_question_answer(result)

    def _parse_inputs(self) -> Optional[dict]:
        """Read and validate the values entered by the user."""
        area = self._parse_positive_number(
            self.area_var.get(), "שטח החדר", "שטח החדר חייב להיות מספר חיובי."
        )
        if area is None:
            return None

        height = self._parse_positive_number(
            self.height_var.get(),
            "גובה החדר",
            "גובה החדר חייב להיות מספר חיובי.",
        )
        if height is None:
            return None

        return {
            "area": area,
            "height": height,
            "has_ventilation": self.ventilation_var.get(),
            "near_water": self.near_water_var.get(),
            "has_maintenance_access": self.maintenance_var.get(),
        }

    def _parse_positive_number(
        self, raw_value: str, field_name: str, error_message: str
    ) -> Optional[float]:
        """Convert a text input to a positive float."""
        value = raw_value.strip()
        if not value:
            messagebox.showwarning(
                "חסר קלט", f"נא להזין את {field_name} לפני ביצוע ההערכה."
            )
            return None

        try:
            number = float(value)
        except ValueError:
            messagebox.showwarning("קלט לא תקין", error_message)
            return None

        if number <= 0:
            messagebox.showwarning("קלט לא תקין", error_message)
            return None

        return number

    def _display_result(self, result: dict) -> None:
        """Update the room evaluation result panel."""
        decision = result["decision"]
        explanation = result["explanation"]

        self.decision_var.set(decision)
        color_map = {
            DECISION_APPROVED: self.COLORS["approved"],
            DECISION_REJECTED: self.COLORS["rejected"],
            DECISION_INSUFFICIENT: self.COLORS["insufficient"],
        }
        self.decision_label.configure(fg=color_map.get(decision, self.COLORS["muted"]))
        self._set_text_content(self.explanation_text, explanation)

    def _display_question_answer(self, result: dict) -> None:
        """Update the planning Q&A tab with the latest answer and sources."""
        matches = result.get("matches", [])
        status_text = (
            f"נמצאו {len(matches)} קטעים מתאימים."
            if matches
            else "לא נמצא מסמך מתאים ברמת ביטחון טובה."
        )

        self.answer_status_var.set(status_text)
        self.answer_status_label.configure(fg=self.COLORS["accent"])
        self._set_text_content(self.answer_text, result["answer"])

        source_lines = []
        for index, match in enumerate(matches, start=1):
            source_lines.append(f"{index}. {match['title']} ({match['document']})")
            source_lines.append(match["snippet"])
            source_lines.append("")

        self._set_text_content(self.sources_text, "\n".join(source_lines).strip())

    def _set_text_content(self, text_widget: tk.Text, content: str) -> None:
        """Write text into a read-only text widget."""
        text_widget.configure(state="normal")
        text_widget.delete("1.0", "end")
        text_widget.insert("end", content, "content")
        text_widget.configure(state="disabled")
