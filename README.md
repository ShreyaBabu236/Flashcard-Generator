# Flashcard Generator

Flashcard Generator is a colourful, local-first desktop study companion. Paste study material or upload a PDF, then turn it into concise revision notes and interactive flashcards without sending content to an external service.

## Features

- Text-based study material processing
- PDF upload and text extraction
- Automated revision notes
- Automated flashcard generation
- Interactive flashcard mode
- Previous/Next navigation
- Local JSON storage
- Colourful Tkinter GUI

## Tech Stack

Built with Python, Tkinter/ttk, PyMuPDF, NLTK, Pillow, and JSON.

## Project Structure

```text
Flashcard generator/
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
├── data/
│   └── flashcards.json
└── src/
    ├── app.py
    ├── ui/
    │   ├── home.py
    │   ├── notes.py
    │   └── flashcards.py
    ├── services/
    │   ├── pdf_processor.py
    │   ├── text_processor.py
    │   └── flashcard_generator.py
    └── storage/
        └── json_storage.py
```

## Installation

```bash
git clone <repository-url>
cd <project-folder>
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\activate
```

Activate it on Linux/macOS:

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
python -m nltk.downloader punkt_tab
```

## Running the Application

```bash
python main.py
```

## How It Works

```text
Text/PDF
  → Text extraction
  → Text processing
  → Key-point extraction
  → Revision notes + flashcards
  → Interactive study
```

PDF text is extracted locally with PyMuPDF. The text processor cleans and segments the content, then deterministic rules identify useful sentences and generate notes and question-and-answer cards. Generated material is saved locally in `data/flashcards.json`.

## Limitations

Generation is deterministic and local; the application does not use an external AI API. It works best with text-based PDFs and clear study sentences. Scanned/image-only PDFs require OCR before their text can be extracted.

Generated study material is intentionally ignored by Git because it can contain personal or test content.

## Future Improvements

- AI-assisted question generation
- Better semantic summarization
- More flashcard templates
- Spaced repetition
- User accounts and cloud storage
