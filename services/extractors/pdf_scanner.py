import io
import re
import pymupdf as fitz
from typing import List, Set, Dict, Any
from pdfminer.high_level import extract_pages
from pdfminer.layout import LTTextContainer, LTImage

from config.settings import settings
from core.exceptions import PDFStreamParsingError
from core.logging import logger
from services.extractors.qr_decoder import QRDecoder


class PDFScanResult:
    def __init__(self):
        self.urls: Set[str] = set()
        self.suspicious_actions: List[str] = []
        self.qr_payloads: Set[str] = set()
        self.raw_text: str = ""
        self.page_count: int = 0


class PDFScanner:
    URL_REGEX = re.compile(
        r'https?://(?:[a-zA-Z0-9$-_@.&+!*(),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+',
        re.IGNORECASE
    )

    def __init__(self, qr_decoder: QRDecoder = None):
        self.qr_decoder = qr_decoder or QRDecoder()

    def scan_pdf(self, pdf_bytes: bytes) -> PDFScanResult:
        if not pdf_bytes:
            raise PDFStreamParsingError("PDF stream payload is empty (0 bytes)")

        result = PDFScanResult()
        doc = None

        try:
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            result.page_count = len(doc)

            # Decompression / Page bomb protection
            max_pages = min(result.page_count, getattr(settings, "MAX_PDF_PAGES", 100))

            for page_num in range(max_pages):
                page = doc[page_num]

                # Extract annotation links
                links = page.get_links()
                for link in links:
                    uri = link.get("uri")
                    if uri and uri.strip().startswith(("http://", "https://")):
                        result.urls.add(uri.strip())

                # Text extraction and regex matching
                page_text = page.get_text("text") or ""
                result.raw_text += page_text + "\n"
                for u in self.URL_REGEX.findall(page_text):
                    result.urls.add(u.rstrip(r".,;)\]"))

                # Render page to memory buffer for vision QR parsing
                pix = page.get_pixmap(dpi=150)
                page_img_bytes = pix.tobytes("png")
                qr_hits = self.qr_decoder.decode_bytes(page_img_bytes)
                result.qr_payloads.update(qr_hits)

                # Extract embedded images
                image_list = page.get_images(full=True)
                for img_info in image_list:
                    xref = img_info[0]
                    try:
                        base_image = doc.extract_image(xref)
                        img_data = base_image.get("image")
                        if img_data:
                            qr_hits = self.qr_decoder.decode_bytes(img_data)
                            result.qr_payloads.update(qr_hits)
                    except Exception:
                        continue

            self._inspect_dictionary_objects(doc, result)

        except fitz.FileDataError as fde:
            logger.error("Corrupted PDF document stream", extra={"context": {"error": str(fde)}})
            raise PDFStreamParsingError(f"Corrupted or invalid PDF binary stream: {str(fde)}")
        except Exception as e:
            logger.error("Failed to parse PDF document stream", extra={"context": {"error": str(e)}})
            raise PDFStreamParsingError(f"PDF parsing failure: {str(e)}")
        finally:
            if doc:
                try:
                    doc.close()
                except Exception:
                    pass

        self._fallback_stream_inspection(pdf_bytes, result)
        return result

    def _inspect_dictionary_objects(self, doc: fitz.Document, result: PDFScanResult) -> None:
        try:
            for xref in range(1, doc.xref_length()):
                try:
                    obj_str = doc.xref_object(xref)
                    if not obj_str:
                        continue

                    if "/JS" in obj_str or "/JavaScript" in obj_str:
                        result.suspicious_actions.append(
                            f"XRef #{xref}: Embedded JavaScript execution object (/JS or /JavaScript)"
                        )

                    if "/Launch" in obj_str:
                        result.suspicious_actions.append(
                            f"XRef #{xref}: External process launch directive (/Launch)"
                        )

                    if "/GoToR" in obj_str:
                        result.suspicious_actions.append(
                            f"XRef #{xref}: Remote file jump action (/GoToR)"
                        )

                    if "/URI" in obj_str:
                        matches = re.findall(r'/URI\s*\(([^)]+)\)', obj_str)
                        for m in matches:
                            if m.startswith(("http://", "https://")):
                                result.urls.add(m)

                except Exception:
                    continue
        except Exception as e:
            logger.warning("Object xref inspection warning", extra={"context": {"error": str(e)}})

    def _fallback_stream_inspection(self, pdf_bytes: bytes, result: PDFScanResult) -> None:
        pdf_stream = io.BytesIO(pdf_bytes)
        try:
            page_count = 0
            for page_layout in extract_pages(pdf_stream):
                page_count += 1
                if page_count > getattr(settings, "MAX_PDF_PAGES", 100):
                    break
                for element in page_layout:
                    if isinstance(element, LTTextContainer):
                        text = element.get_text()
                        for u in self.URL_REGEX.findall(text):
                            result.urls.add(u.rstrip(r".,;)\]"))
                    elif isinstance(element, LTImage):
                        try:
                            stream = element.stream
                            if stream and hasattr(stream, "get_data"):
                                data = stream.get_data()
                                if data:
                                    qr_hits = self.qr_decoder.decode_bytes(data)
                                    result.qr_payloads.update(qr_hits)
                        except Exception:
                            continue
        except Exception:
            pass
