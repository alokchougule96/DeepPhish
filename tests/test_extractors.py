import io
import pymupdf as fitz
import pytest
from PIL import Image

from core.exceptions import PDFStreamParsingError
from services.extractors.pdf_scanner import PDFScanner
from services.extractors.qr_decoder import QRDecoder


def create_mock_pdf_with_action() -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((50, 50), "Verify credentials: https://example.com/login")
    link_rect = fitz.Rect(50, 40, 300, 60)
    page.insert_link({
        "kind": fitz.LINK_URI,
        "from": link_rect,
        "uri": "https://example.com/login"
    })
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def test_pdf_scanner_success():
    scanner = PDFScanner()
    pdf_bytes = create_mock_pdf_with_action()
    res = scanner.scan_pdf(pdf_bytes)

    assert "https://example.com/login" in res.urls
    assert res.page_count == 1


def test_pdf_scanner_corrupted_input():
    scanner = PDFScanner()
    malformed_bytes = b"%PDF-1.4 malformed garbage header binary data string \x00\xFF"

    with pytest.raises(PDFStreamParsingError):
        scanner.scan_pdf(malformed_bytes)


def test_pdf_scanner_empty_input():
    scanner = PDFScanner()
    with pytest.raises(PDFStreamParsingError):
        scanner.scan_pdf(b"")


def test_qr_decoder_blank_canvas():
    decoder = QRDecoder()
    img = Image.new("RGB", (300, 300), color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    payloads = decoder.decode_bytes(buf.getvalue())
    assert len(payloads) == 0
