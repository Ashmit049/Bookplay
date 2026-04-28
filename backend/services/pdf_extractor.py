"""PDF text extraction service using PyMuPDF (fitz)."""

import fitz  # PyMuPDF
import re


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract text content from a PDF file.
    
    Args:
        pdf_path: Path to the PDF file.
        
    Returns:
        Extracted text as a single string.
        
    Raises:
        ValueError: If the PDF cannot be read or contains no text.
    """
    try:
        doc = fitz.open(pdf_path)
    except Exception as e:
        raise ValueError(f"Could not open PDF file: {str(e)}")

    if doc.page_count == 0:
        raise ValueError("PDF file contains no pages")

    text_parts = []

    for page_num in range(doc.page_count):
        page = doc.load_page(page_num)
        page_text = page.get_text("text")

        if page_text.strip():
            text_parts.append(page_text)

    doc.close()

    if not text_parts:
        raise ValueError("PDF file contains no extractable text. It may be a scanned document.")

    full_text = "\n\n".join(text_parts)

    # Clean up common PDF extraction artifacts
    full_text = _clean_pdf_text(full_text)

    return full_text


def _clean_pdf_text(text: str) -> str:
    """Clean common artifacts from PDF text extraction."""
    # Fix hyphenated line breaks (e.g., "com-\nputer" → "computer")
    text = re.sub(r'(\w)-\n(\w)', r'\1\2', text)

    # Replace single newlines within paragraphs with spaces
    # but preserve double newlines (paragraph breaks)
    text = re.sub(r'(?<!\n)\n(?!\n)', ' ', text)

    # Normalize multiple spaces
    text = re.sub(r' {2,}', ' ', text)

    # Normalize multiple blank lines to double
    text = re.sub(r'\n{3,}', '\n\n', text)

    # Remove page numbers (common patterns)
    text = re.sub(r'\n\s*\d+\s*\n', '\n', text)

    # Strip leading/trailing whitespace
    text = text.strip()

    return text
