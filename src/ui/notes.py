"""Revision notes screen."""

import tkinter as tk
from tkinter import ttk


class NotesView(ttk.Frame):
    def __init__(self, parent, notes, on_home, on_flashcards, flashcard_count):
        super().__init__(parent, style="App.TFrame", padding=38)
        ttk.Button(self, text="← Back to input", style="Secondary.TButton", command=on_home).pack(anchor="w")
        ttk.Label(self, text="Study Material Generated!", style="Page.Section.TLabel").pack(anchor="w", pady=(24, 5))
        ttk.Label(self, text="Your revision notes and flashcards are ready.",
                  style="Page.Muted.TLabel").pack(anchor="w")
        ttk.Label(self, text=f"▤  Revision Notes  •  {len(notes)} focused points",
                  style="Page.Section.TLabel").pack(anchor="w", pady=(18, 0))
        outer = tk.Frame(self, bg="#FFFFFF", padx=14, pady=14,
                         highlightbackground="#F0DFA6", highlightthickness=1)
        outer.pack(fill="both", expand=True, pady=22)
        canvas = tk.Canvas(outer, bg="#FFFFFF", highlightthickness=0)
        scrollbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        content = tk.Frame(canvas, bg="#FFFFFF")
        content.bind("<Configure>", lambda _: canvas.configure(scrollregion=canvas.bbox("all")))
        window_id = canvas.create_window((0, 0), window=content, anchor="nw")
        canvas.bind(
            "<Configure>",
            lambda event: (
                canvas.itemconfigure(window_id, width=event.width),
                [grandchild.configure(wraplength=max(280, event.width - 120))
                 for child in content.winfo_children()
                 for grandchild in child.winfo_children()
                 if isinstance(grandchild, tk.Label) and grandchild.cget("width") == 0],
            ),
        )
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        for index, note in enumerate(notes, 1):
            card = tk.Frame(content, bg="#EAF7F2", padx=20, pady=16,
                            highlightbackground="#BFE8DA", highlightthickness=1)
            card.pack(fill="x", padx=10, pady=7)
            tk.Label(card, text=f"{index:02d}", bg="#C9362B", fg="#FFFFFF",
                     font=("Segoe UI", 11, "bold"), width=3, pady=5).pack(side="left", padx=(0, 14))
            tk.Label(card, text=note, bg="#EAF7F2", fg="#15232B",
                     font=("Segoe UI", 11), wraplength=700, justify="left",
                     anchor="w").pack(side="left", fill="x", expand=True)
        button_text = "▣  Practice Flashcards" if flashcard_count else "No flashcards available"
        ttk.Button(self, text=button_text, style="Accent.TButton",
                   command=on_flashcards, state="normal" if flashcard_count else "disabled").pack(anchor="e")
