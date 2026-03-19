"""Entry point for the AI Planning Assistant desktop application."""

import tkinter as tk
from tkinter import messagebox

from ui.app_window import AppWindow


def main() -> None:
    """Create the Tkinter root window and launch the application."""
    try:
        root = tk.Tk()
        AppWindow(root)
        root.mainloop()
    except Exception as error:
        messagebox.showerror(
            "Application Error",
            f"The application could not start.\n\nDetails: {error}",
        )


if __name__ == "__main__":
    main()
