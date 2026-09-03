"""PDF extraction service."""

import fitz


class PDFProcessingError(ValueError):
    """Raised when a PDF cannot provide usable text."""


def extract_text(path: str) -> str:
    """Extract and combine text from every page in *path*.

    A domain-specific error keeps UI code independent from PyMuPDF's exception
    classes while still giving the user a useful message.
    """
    try:
        document = fitz.open(path)
    except (OSError, RuntimeError, ValueError) as error:
        raise PDFProcessingError(f"Could not open this PDF: {error}") from error

    try:
        extracted = "\n\n".join(page.get_text("text") for page in document).strip()
    except (RuntimeError, ValueError) as error:
        raise PDFProcessingError(f"Could not extract text from this PDF: {error}") from error
    finally:
        document.close()

    if not extracted:
        raise PDFProcessingError(
            "This PDF does not contain extractable text. Scanned PDFs need OCR first."
        )
    return extracted
