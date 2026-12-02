"""PDF reading with PyMuPDF. Falls back to page images for scanned documents."""
from __future__ import annotations

import base64

import pymupdf

MAX_IMAGE_PAGES = 6


def read_pdf(data: bytes) -> dict:
    """Return page texts and, for scanned PDFs, base64 PNG images of the pages."""
    doc = pymupdf.open(stream=data, filetype="pdf")
    pages = [page.get_text("text") for page in doc]
    n_pages = len(pages)
    chars = sum(len(t.strip()) for t in pages)
    scanned = n_pages == 0 or chars < 80 * n_pages
    images: list[str] = []
    if scanned:
        for i, page in enumerate(doc):
            if i >= MAX_IMAGE_PAGES:
                break
            pix = page.get_pixmap(dpi=130)
            images.append(base64.b64encode(pix.tobytes("png")).decode())
    doc.close()
    return {"pages": pages, "scanned": scanned, "images": images, "n_pages": n_pages}
