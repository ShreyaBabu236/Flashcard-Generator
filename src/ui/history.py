"""Study history screen."""

import tkinter as tk
from tkinter import ttk


class HistoryView(ttk.Frame):
    """Scrollable list of saved study materials."""

    def __init__(self, parent, materials, on_home, on_open, on_delete):
        super().__init__(parent, style="App.TFrame", padding=36)
        ttk.Button(self, text="← Back to input", style="Secondary.TButton",
                   command=on_home).pack(anchor="w")
        ttk.Label(self, text="Study History", style="Page.Section.TLabel").pack(
            anchor="w", pady=(20, 5)
        )
        ttk.Label(
            self,
            text="Open a saved material to review its notes and flashcards.",
            style="Muted.TLabel",
        ).pack(anchor="w")

        outer = tk.Frame(self, bg="#FFFFFF", padx=14, pady=14,
                         highlightbackground="#F0DFA6", highlightthickness=1)
        outer.pack(fill="both", expand=True, pady=22)
        canvas = tk.Canvas(outer, bg="#FFFFFF", highlightthickness=0)
        scrollbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        content = tk.Frame(canvas, bg="#FFFFFF")
        window_id = canvas.create_window((0, 0), window=content, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.bind("<Configure>", lambda event: canvas.itemconfigure(
            window_id, width=event.width
        ))
        content.bind("<Configure>", lambda _: canvas.configure(
            scrollregion=canvas.bbox("all")
        ))
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        if not materials:
            tk.Label(
                content,
                text="No Study History Yet",
                bg="#FFFFFF",
                fg="#123C3A",
                font=("Trebuchet MS", 18, "bold"),
            ).pack(pady=(90, 6))
            tk.Label(
                content,
                text="Generate your first study material to see it here.",
                bg="#FFFFFF",
                fg="#52666B",
                font=("Segoe UI", 11),
            ).pack()
            return

        for material in reversed(materials):
            self._add_material_card(content, material, on_open, on_delete)

    @staticmethod
    def _add_material_card(parent, material, on_open, on_delete):
        card = tk.Frame(
            parent,
            bg="#EAF7F2",
            padx=18,
            pady=14,
            highlightbackground="#BFE8DA",
            highlightthickness=1,
        )
        card.pack(fill="x", padx=8, pady=7)
        tk.Label(
            card,
            text=material.get("title", "Study Material"),
            bg="#EAF7F2",
            fg="#123C3A",
            font=("Trebuchet MS", 13, "bold"),
            anchor="w",
        ).pack(fill="x")
        created_at = material.get("created_at", "").replace("T", " ")
        details = (
            f'{material.get("source", "Typed Text")}  •  '
            f'{len(material.get("revision_notes", []))} revision notes  •  '
            f'{len(material.get("flashcards", []))} flashcards'
        )
        if created_at:
            details += f"  •  {created_at}"
        tk.Label(
            card,
            text=details,
            bg="#EAF7F2",
            fg="#52666B",
            font=("Segoe UI", 10),
            anchor="w",
        ).pack(fill="x", pady=(4, 10))
        actions = tk.Frame(card, bg="#EAF7F2")
        actions.pack(fill="x")
        ttk.Button(
            actions,
            text="Open",
            style="Accent.TButton",
            command=lambda item=material: on_open(item),
        ).pack(side="left")
        ttk.Button(
            actions,
            text="Delete",
            style="Secondary.TButton",
            command=lambda item=material: on_delete(item),
        ).pack(side="right")
