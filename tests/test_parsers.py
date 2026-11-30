"""
Unit tests for PDF Parser and Vision / QR Parser modules.
"""

import io
import pymupdf as fitz
import pytest
import numpy as np
from PIL import Image, ImageDraw
from deepphish.parsers.pdf_parser import PDFParser
from deepphish.parsers.qr_parser import QRParser


def create_sample_pdf_with_link() -> bytes:
    """Creates an in-memory PDF document with an embedded link annotation."""
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((50, 50), "Click here to verify: https://example.com/phish")
    link_rect = fitz.Rect(50, 40, 200, 60)
    page.insert_link({
        "kind": fitz.LINK_URI,
        "from": link_rect,
        "uri": "https://example.com/phish"
    })
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def test_pdf_parser_link_extraction():
    parser = PDFParser()
    pdf_bytes = create_sample_pdf_with_link()
    res = parser.parse_pdf(pdf_bytes)
    assert "https://example.com/phish" in res.urls
    assert res.error == ""


def test_qr_parser_blank_image():
    parser = QRParser()
    # Create blank white image
    img = Image.new("RGB", (200, 200), color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    payloads = parser.parse_image_data(buf.getvalue())
    assert len(payloads) == 0
