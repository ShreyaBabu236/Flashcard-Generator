"""Interactive flashcard screen."""

import tkinter as tk
from tkinter import ttk


class FlashcardsView(ttk.Frame):
    def __init__(self, parent, cards, on_home, on_notes):
        super().__init__(parent, style="App.TFrame", padding=38)
        self.cards = cards
        self.index = 0
        self.showing_answer = False
        ttk.Button(self, text="← Back to input", style="Secondary.TButton", command=on_home).pack(anchor="w")
        ttk.Label(self, text="▣  Flashcards", style="Section.TLabel").pack(anchor="w", pady=(24, 5))
        self.progress = ttk.Label(self, style="Muted.TLabel")
        self.progress.pack(anchor="w")
        self.face_label = ttk.Label(self, style="Muted.TLabel")
        self.face_label.pack(anchor="w", pady=(5, 0))
        self.card_frame = tk.Frame(self, bg="#7C3AED", padx=36, pady=36)
        self.card_frame.pack(fill="both", expand=True, pady=22)
        self.card_label = tk.Label(self.card_frame, bg="#7C3AED", fg="#FFFFFF",
                                   font=("Segoe UI", 22, "bold"), wraplength=700, justify="center")
        self.card_label.pack(expand=True)
        controls = ttk.Frame(self, style="App.TFrame")
        controls.pack(fill="x")
        self.previous = ttk.Button(controls, text="← Previous", style="Secondary.TButton", command=self._previous)
        self.previous.pack(side="left")
        self.flip = ttk.Button(controls, text="Show Answer", style="Accent.TButton", command=self._flip)
        self.flip.pack(side="left", expand=True)
        self.next = ttk.Button(controls, text="Next →", style="Secondary.TButton", command=self._next)
        self.next.pack(side="right")
        ttk.Button(self, text="▤  Revision Notes", style="Mode.TButton", command=on_notes).pack(anchor="e", pady=(16, 0))
        self._render()
        self.card_frame.bind("<Configure>", self._resize_card_text)

    def _resize_card_text(self, event):
        self.card_label.configure(wraplength=max(280, event.width - 80))

    def _render(self):
        if not self.cards:
            self.progress.configure(text="No flashcards could be generated")
            self.face_label.configure(text="")
            self.card_label.configure(text="Try adding more definition-style sentences to your material.")
            self.flip.configure(state="disabled")
            self.previous.configure(state="disabled")
            self.next.configure(state="disabled")
            return
        card = self.cards[self.index]
        self.progress.configure(text=f"Card {self.index + 1} of {len(self.cards)}")
        self.face_label.configure(text="ANSWER" if self.showing_answer else "QUESTION")
        self.card_label.configure(text=card["answer"] if self.showing_answer else card["question"])
        self.flip.configure(text="Show Question" if self.showing_answer else "Show Answer")
        self.previous.configure(state="normal" if self.index else "disabled")
        self.next.configure(state="normal" if self.index < len(self.cards) - 1 else "disabled")

    def _flip(self):
        self.showing_answer = not self.showing_answer
        self._render()

    def _previous(self):
        if self.index:
            self.index -= 1
            self.showing_answer = False
            self._render()

    def _next(self):
        if self.index < len(self.cards) - 1:
            self.index += 1
            self.showing_answer = False
            self._render()
