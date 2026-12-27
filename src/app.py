"""Application shell and screen navigation."""

import tkinter as tk
from tkinter import ttk
from pathlib import Path
from datetime import datetime
from uuid import uuid4

from src.services.flashcard_generator import generate_flashcards
from src.services.text_processor import process_text
from src.storage.json_storage import load_study_history, save_study_history
from src.ui.flashcards import FlashcardsView
from src.ui.home import HomeView
from src.ui.history import HistoryView
from src.ui.notes import NotesView


class FlashcardGeneratorApp(tk.Tk):
    """Main window that coordinates the application's screens."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Flashcard Generator")
        self.geometry("1120x760")
        self.minsize(900, 620)
        self.configure(bg="#FFF9E8")

        self._configure_styles()
        self.content = ttk.Frame(self, style="App.TFrame")
        self.content.pack(fill="both", expand=True)
        self.storage_path = Path(__file__).parent.parent / "data" / "flashcards.json"
        self.study_history = load_study_history(self.storage_path)
        self.current_material = self.study_history[-1] if self.study_history else None
        self.show_home()

    def _configure_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("App.TFrame", background="#FFF9E8")
        style.configure("Card.TFrame", background="#FFFFFF")
        style.configure("Sidebar.TFrame", background="#123C3A")
        style.configure("Header.TLabel", background="#123C3A", foreground="#FFFFFF",
                        font=("Trebuchet MS", 20, "bold"))
        style.configure("Subtitle.TLabel", background="#123C3A", foreground="#BFE8DA",
                        font=("Segoe UI", 10))
        style.configure("Body.TLabel", background="#FFFFFF", foreground="#15232B",
                        font=("Segoe UI", 11))
        style.configure("Muted.TLabel", background="#FFFFFF", foreground="#52666B",
                        font=("Segoe UI", 10))
        style.configure("Section.TLabel", background="#FFFFFF", foreground="#123C3A",
                        font=("Trebuchet MS", 16, "bold"))
        style.configure("Page.Section.TLabel", background="#FFF9E8")
        style.configure("Page.Muted.TLabel", background="#FFF9E8")
        style.configure("Accent.TButton", background="#C9362B", foreground="#FFFFFF",
                        font=("Segoe UI", 11, "bold"), padding=(20, 12), borderwidth=0)
        style.map("Accent.TButton", background=[("active", "#AE2D24"), ("pressed", "#8F231C")])
        style.configure("Secondary.TButton", background="#FFE58A", foreground="#3D2F00",
                        font=("Segoe UI", 10, "bold"), padding=(13, 9), borderwidth=0)
        style.map("Secondary.TButton", background=[("active", "#BFE8DA"), ("pressed", "#F5C518")])
        style.configure("Mode.TButton", background="#FFFFFF", foreground="#123C3A",
                        font=("Segoe UI", 11, "bold"), padding=(16, 12), borderwidth=0)
        style.map("Mode.TButton", background=[("active", "#FFF1B8"), ("pressed", "#FFE58A")])
        style.configure("Study.Horizontal.TProgressbar", background="#2B9C7A",
                        troughcolor="#F0DFA6", borderwidth=0, thickness=10)
        style.configure("TEntry", padding=9, fieldbackground="#FFFFFF")
        style.configure("TNotebook", background="#FFF9E8", borderwidth=0)

    def _clear_content(self) -> None:
        for child in self.content.winfo_children():
            child.destroy()

    def show_home(self) -> None:
        self._clear_content()
        HomeView(
            self.content,
            on_generate=self.generate_material,
            on_mode=self.show_mode,
            history=self.study_history,
            current_material=self.current_material,
            on_select=self.select_material,
            on_delete=self.delete_material,
            on_open_notes=self.open_current_notes,
            on_open_flashcards=self.open_current_flashcards,
            on_history=self.show_history,
        ).pack(
            fill="both", expand=True
        )

    def generate_material(self, text: str, source: str = "Typed Text", title: str = "") -> None:
        result = process_text(text)
        cards = generate_flashcards(result.sentences)
        if not result.revision_notes and not cards:
            raise ValueError("No useful revision notes or flashcards could be generated.")
        material = {
            "id": uuid4().hex,
            "title": title or (result.headings[0] if result.headings else f"Study Material {len(self.study_history) + 1}"),
            "source": source,
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "revision_notes": list(result.revision_notes),
            "flashcards": list(cards),
        }
        self.study_history.append(material)
        self.current_material = material
        save_study_history(self.study_history, self.storage_path)
        self.show_notes()

    def select_material(self, material: dict) -> None:
        self.current_material = material
        self.show_home()

    def open_material(self, material: dict) -> None:
        self.current_material = material
        self.show_notes()

    def delete_material(self, material: dict) -> None:
        self.study_history = [item for item in self.study_history if item["id"] != material["id"]]
        if self.current_material and self.current_material["id"] == material["id"]:
            self.current_material = self.study_history[-1] if self.study_history else None
        save_study_history(self.study_history, self.storage_path)
        self.show_history()

    def show_history(self) -> None:
        self._clear_content()
        HistoryView(
            self.content,
            materials=self.study_history,
            on_home=self.show_home,
            on_open=self.open_material,
            on_delete=self.delete_material,
        ).pack(fill="both", expand=True)

    def open_current_notes(self) -> None:
        if self.current_material:
            self.show_notes()

    def open_current_flashcards(self) -> None:
        if self.current_material:
            self.show_flashcards()

    def show_notes(self) -> None:
        self._clear_content()
        NotesView(
            self.content,
            notes=self.current_material.get("revision_notes", []) if self.current_material else [],
            on_home=self.show_home,
            on_flashcards=self.show_flashcards,
            flashcard_count=len(self.current_material.get("flashcards", [])) if self.current_material else 0,
        ).pack(fill="both", expand=True)

    def show_flashcards(self) -> None:
        self._clear_content()
        FlashcardsView(self.content, cards=self.current_material.get("flashcards", []) if self.current_material else [],
                       on_home=self.show_home,
                       on_notes=self.show_notes).pack(fill="both", expand=True)

    def show_mode(self, mode: str, text: str) -> None:
        try:
            self.generate_material(text)
            if mode == "flashcards":
                self.show_flashcards()
        except ValueError as error:
            from tkinter import messagebox
            messagebox.showerror("Could not generate study material", str(error))