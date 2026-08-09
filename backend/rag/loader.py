"""
Document loader — extracts raw text from an uploaded file.

This is the first stage of the RAG pipeline:
Upload -> [loader.py] -> Cleaning -> Chunking -> Embedding -> Vector DB

Kept deliberately dumb: one function in, one string out. Cleaning and
chunking are separate stages (splitter.py) so each stage is independently
testable.
"""

from pathlib import Path

import docx
from pypdf import PdfReader

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


class UnsupportedFileTypeError(ValueError):
    pass


def load_text(file_path: str | Path) -> str:
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        return _load_pdf(path)
    if suffix == ".docx":
        return _load_docx(path)
    if suffix == ".txt":
        return _load_txt(path)

    raise UnsupportedFileTypeError(
        f"'{suffix}' is not supported. Allowed types: {sorted(SUPPORTED_EXTENSIONS)}"
    )


def _load_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    pages = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        # Page markers survive into chunk metadata so citations can say
        # "Page 32" instead of just a filename.
        pages.append(f"[[page:{page_number}]]\n{text}")
    return "\n\n".join(pages)


def _load_docx(path: Path) -> str:
    document = docx.Document(str(path))
    paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
    return "\n\n".join(paragraphs)


def _load_txt(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")
