"""Home/input screen."""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

from src.services.pdf_processor import PDFProcessingError, extract_text


class HomeView(ttk.Frame):
    def __init__(self, parent, on_generate, on_mode, history, current_material,
                 on_select, on_delete, on_open_notes, on_open_flashcards,
                 on_history):
        super().__init__(parent, style="App.TFrame")
        self.on_generate = on_generate
        self.on_mode = on_mode
        self.history = history
        self.current_material = current_material
        self.on_select = on_select
        self.on_delete = on_delete
        self.on_open_notes = on_open_notes
        self.on_open_flashcards = on_open_flashcards
        self.on_history = on_history
        self.source = "Typed Text"
        self.title = ""
        self.status_var = tk.StringVar(value="Ready for your study material")
        self._build()

    def _build(self):
        sidebar = ttk.Frame(self, style="Sidebar.TFrame", width=280)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        ttk.Label(sidebar, text="✦  Flashcard\n    Generator", style="Header.TLabel",
                  justify="left").pack(anchor="w", padx=28, pady=(42, 10))
        ttk.Label(sidebar, text="Turn your notes into\nsimple study wins.", style="Subtitle.TLabel",
                  justify="left").pack(anchor="w", padx=30, pady=(0, 45))
        for icon, label, command in [
            ("⌂", "Input material", lambda: None),
            ("▤", "Revision notes", self._open_notes),
            ("▣", "Flashcards", self._open_flashcards),
            ("◷", "Study History", self.on_history),
        ]:
            row = tk.Frame(sidebar, bg="#123C3A")
            row.pack(fill="x", padx=18, pady=3)
            tk.Button(row, text=f"{icon}  {label}", command=command, anchor="w",
                      bg="#1D5451", fg="#FFE58A", activebackground="#2B7570",
                      activeforeground="#FFFFFF", relief="flat", borderwidth=0,
                      padx=12, pady=9, font=("Segoe UI", 11, "bold")).pack(fill="x")
        tk.Label(sidebar, text="LOCAL • PRIVATE • SIMPLE", bg="#123C3A", fg="#FFD84D",
                 font=("Segoe UI", 8, "bold")).pack(side="bottom", anchor="w", padx=30, pady=28)

        main = ttk.Frame(self, style="App.TFrame")
        main.pack(side="left", fill="both", expand=True, padx=36, pady=32)
        ttk.Label(main, text="What are you learning today?", style="Page.Section.TLabel").pack(anchor="w")
        ttk.Label(main, text="Paste your study material or bring in a PDF to get started.",
                  style="Page.Muted.TLabel").pack(anchor="w", pady=(6, 22))

        input_card = tk.Frame(main, bg="#FFFFFF", padx=24, pady=22,
                              highlightbackground="#F0DFA6", highlightthickness=1)
        input_card.pack(fill="x")
        top = ttk.Frame(input_card, style="Card.TFrame")
        top.pack(fill="x")
        ttk.Label(top, text="Study material", style="Section.TLabel").pack(side="left")
        ttk.Button(top, text="↥  Upload PDF", style="Secondary.TButton",
                   command=self._upload_pdf).pack(side="right")
        self.source_var = tk.StringVar(value="Typed Text")
        ttk.Label(input_card, textvariable=self.source_var, style="Muted.TLabel").pack(anchor="w", pady=(8, 0))

        self.text = tk.Text(input_card, height=9, wrap="word", undo=True,
                            bg="#FFFDF5", fg="#15232B", insertbackground="#C9362B",
                            relief="flat", bd=0, padx=16, pady=14, font=("Segoe UI", 11))
        self.text.pack(fill="both", expand=True, pady=(18, 12))
        self.text.insert("1.0", "Paste your notes, lecture content, or textbook excerpt here...")
        self.text.configure(fg="#7A8C90")
        self.text.bind("<FocusIn>", self._clear_hint)
        ttk.Label(input_card, textvariable=self.status_var, style="Muted.TLabel",
                  wraplength=600).pack(anchor="w")
        ttk.Button(input_card, text="✨  Generate Study Material", style="Accent.TButton",
                   command=self._generate).pack(anchor="e", pady=(16, 0))
        modes = ttk.Frame(main, style="App.TFrame")
        modes.pack(fill="x", pady=(20, 0))
        ttk.Label(modes, text="Or jump straight to a mode", style="Page.Muted.TLabel").pack(anchor="w")
        buttons = ttk.Frame(modes, style="App.TFrame")
        buttons.pack(fill="x", pady=(8, 0))
        ttk.Button(buttons, text="▤  Revision Notes", style="Mode.TButton",
                   command=lambda: self._choose("notes")).pack(side="left", fill="x", expand=True, padx=(0, 8))
        ttk.Button(buttons, text="▣  Flashcards", style="Mode.TButton",
                   command=lambda: self._choose("flashcards")).pack(side="left", fill="x", expand=True)
        self._build_history(main)

    def _build_history(self, parent):
        history_header = ttk.Frame(parent, style="App.TFrame")
        history_header.pack(fill="x", pady=(24, 8))
        ttk.Button(
            history_header,
            text=f"Study History  •  {len(self.history)} saved",
            style="Mode.TButton",
            command=self.on_history,
        ).pack(side="left")
        outer = tk.Frame(parent, bg="#FFFFFF", padx=10, pady=10,
                         highlightbackground="#F0DFA6", highlightthickness=1)
        outer.pack(fill="both", expand=True, pady=(0, 8))
        canvas = tk.Canvas(outer, bg="#FFFFFF", highlightthickness=0, height=170)
        scrollbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        content = tk.Frame(canvas, bg="#FFFFFF")
        window_id = canvas.create_window((0, 0), window=content, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.bind("<Configure>", lambda event: canvas.itemconfigure(window_id, width=event.width))
        content.bind("<Configure>", lambda _: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        for material in reversed(self.history):
            card = tk.Frame(content, bg="#EAF7F2", padx=16, pady=11,
                            highlightbackground="#BFE8DA", highlightthickness=1)
            card.pack(fill="x", padx=6, pady=5)
            tk.Label(card, text=material["title"], bg="#EAF7F2", fg="#123C3A",
                     font=("Segoe UI", 11, "bold"), anchor="w").pack(fill="x")
            date = material.get("created_at", "").replace("T", " ")[:16] or "Saved material"
            tk.Label(card, text=f'{material["source"]}  •  {len(material["revision_notes"])} notes  •  {len(material["flashcards"])} cards  •  {date}',
                     bg="#EAF7F2", fg="#52666B", font=("Segoe UI", 9), anchor="w").pack(fill="x", pady=(4, 9))
            actions = tk.Frame(card, bg="#EAF7F2")
            actions.pack(fill="x")
            ttk.Button(actions, text="Open", style="Secondary.TButton",
                       command=lambda item=material: self.on_select(item)).pack(side="left")
            ttk.Button(actions, text="Delete", style="Secondary.TButton",
                       command=lambda item=material: self.on_delete(item)).pack(side="right")

    def _open_notes(self):
        if self.current_material:
            self.on_open_notes()
        else:
            messagebox.showinfo("No material selected", "Generate or open study material first.")

    def _open_flashcards(self):
        if self.current_material:
            self.on_open_flashcards()
        else:
            messagebox.showinfo("No material selected", "Generate or open study material first.")

    def _clear_hint(self, _event=None):
        if self.text.get("1.0", "end-1c") == "Paste your notes, lecture content, or textbook excerpt here...":
            self.text.delete("1.0", "end")
            self.text.configure(fg="#15232B")

    def _upload_pdf(self):
        path = filedialog.askopenfilename(title="Choose a PDF", filetypes=[("PDF files", "*.pdf")])
        if not path:
            return
        try:
            extracted = extract_text(path)
            self._clear_hint()
            self.text.delete("1.0", "end")
            self.text.insert("1.0", extracted)
            self.text.configure(fg="#15232B")
            self.source = Path(path).name
            self.title = Path(path).stem.replace("_", " ").replace("-", " ").title()
            self.source_var.set(f"PDF • {self.source}  •  {len(extracted):,} characters")
            self.status_var.set("PDF loaded. Review the text, then generate your material.")
        except PDFProcessingError as error:
            messagebox.showerror("Could not read PDF", str(error))
            self.status_var.set("PDF could not be loaded")

    def _get_text(self):
        value = self.text.get("1.0", "end-1c").strip()
        if value == "Paste your notes, lecture content, or textbook excerpt here...":
            return ""
        return value

    def _generate(self):
        value = self._get_text()
        if not value:
            messagebox.showwarning("Nothing to generate", "Add some study material first.")
            return
        try:
            self.on_generate(value, self.source, self.title)
        except ValueError as error:
            messagebox.showerror("Could not generate study material", str(error))
            self.status_var.set("No useful study material was generated")

    def _choose(self, mode):
        value = self._get_text()
        if not value:
            if self.current_material:
                (self.on_open_notes if mode == "notes" else self.on_open_flashcards)()
                return
            messagebox.showwarning("Nothing to study", "Add some study material first.")
            return
        self.on_mode(mode, value)
