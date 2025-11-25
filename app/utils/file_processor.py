# app/utils/file_processor.py
import os
import logging
from typing import Optional
from io import BytesIO

LOG = logging.getLogger("app.utils.file_processor")

def extract_text_from_attachment(path: str) -> Optional[str]:
    """
    Minimal attachment text extractor.
    Supports: .pdf, .docx, .txt
    Falls back to None on error.
    """
    try:
        _, ext = os.path.splitext(path.lower())
        if ext == ".pdf":
            return _extract_pdf_text(path)
        elif ext in [".docx", ".doc"]:
            return _extract_docx_text(path)
        elif ext in [".txt", ".md"]:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        else:
            LOG.info("Unsupported attachment type: %s", ext)
            return None
    except Exception:
        LOG.exception("Failed to extract attachment text")
        return None

def _extract_pdf_text(path: str) -> str:
    try:
        # PyPDF2 fallback
        from PyPDF2 import PdfReader
        txt = []
        with open(path, "rb") as fh:
            reader = PdfReader(fh)
            for p in reader.pages:
                try:
                    txt.append(p.extract_text() or "")
                except Exception:
                    continue
        return "\n".join(txt).strip()
    except Exception:
        LOG.exception("PDF extractor failed")
        return ""

def _extract_docx_text(path: str) -> str:
    try:
        from docx import Document
        doc = Document(path)
        paragraphs = [p.text for p in doc.paragraphs if p.text]
        return "\n".join(paragraphs).strip()
    except Exception:
        LOG.exception("DOCX extractor failed")
        return ""
