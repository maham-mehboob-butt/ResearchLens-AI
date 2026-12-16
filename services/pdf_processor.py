"""
Academic PDF parsing and page-indexed text extraction powered by PyMuPDF (fitz).
"""

import hashlib
import re
from datetime import datetime, timezone
from typing import Any
import fitz  # PyMuPDF


def _clean_whitespace(text: str) -> str:
    """Normalizes excessive line breaks and hyphenated line wraps from academic PDFs."""
    text = re.sub(r"-\s*\n\s*", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_pdf_document(file_bytes: bytes, filename: str) -> dict[str, Any]:
    """
    Extracts structured metadata, page-level text, and corpus metrics from an uploaded PDF.
    Raises ValueError if the file cannot be read or contains no extractable text.
    """
    if not file_bytes:
        raise ValueError(f"File '{filename}' is empty.")

    doc_hash = hashlib.sha256(file_bytes).hexdigest()[:16]

    try:
        pdf_doc = fitz.open(stream=file_bytes, filetype="pdf")
    except Exception as exc:
        raise ValueError(f"Unable to open PDF '{filename}': {exc}") from exc

    try:
        page_count = len(pdf_doc)
        if page_count == 0:
            raise ValueError(f"PDF '{filename}' contains zero pages.")

        meta = pdf_doc.metadata or {}
        raw_title = (meta.get("title") or "").strip()
        raw_author = (meta.get("author") or "").strip()

        pages_data: list[dict[str, Any]] = []
        full_text_parts: list[str] = []
        total_words = 0

        for page_index in range(page_count):
            page = pdf_doc[page_index]
            raw_page_text = page.get_text("text") or ""
            cleaned_page = _clean_whitespace(raw_page_text)
            words_on_page = len(cleaned_page.split())
            total_words += words_on_page

            pages_data.append(
                {
                    "page_number": page_index + 1,
                    "text": cleaned_page,
                    "word_count": words_on_page,
                }
            )
            if cleaned_page:
                full_text_parts.append(f"[Page {page_index + 1}]\n{cleaned_page}")

        if total_words < 25:
            raise ValueError(
                f"PDF '{filename}' appears to be scanned or image-only (only {total_words} words detected). "
                "Please upload a text-searchable academic PDF."
            )

        # Fallback title derivation from filename if embedded metadata is missing/generic
        clean_filename_title = (
            filename.rsplit(".", 1)[0]
            .replace("_", " ")
            .replace("-", " ")
            .strip()
        )
        display_title = (
            raw_title
            if raw_title and len(raw_title) > 4 and not raw_title.lower().startswith("microsoft word")
            else clean_filename_title
        )

        # Extract a concise abstract/opening preview from Page 1
        first_page_text = pages_data[0]["text"]
        preview_snippet = first_page_text[:480].strip()
        if len(first_page_text) > 480:
            preview_snippet += "..."

        return {
            "id": f"paper_{doc_hash}",
            "name": filename,
            "title": display_title,
            "authors": raw_author if raw_author else "Unspecified Authors",
            "page_count": page_count,
            "word_count": total_words,
            "uploaded_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            "preview": preview_snippet,
            "pages": pages_data,
            "full_text": "\n\n".join(full_text_parts),
        }
    finally:
        pdf_doc.close()