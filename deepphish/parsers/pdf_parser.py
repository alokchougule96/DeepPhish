"""
PDF Parser Engine
Extracts clickable URLs, dictionary action objects (/URI, /Launch, /JS, /JavaScript, /Action),
stream-embedded links, raw text URLs, and embedded images from PDF documents using PyMuPDF and pdfminer.six.
"""

import io
import re
import pymupdf as fitz
from typing import List, Dict, Set, Tuple, Any
from pdfminer.high_level import extract_pages
from pdfminer.layout import LTTextContainer, LTAnno, LTChar, LTImage


class PDFParseResult:
    def __init__(self):
        self.urls: Set[str] = set()
        self.suspicious_actions: List[str] = []
        self.extracted_images: List[bytes] = []
        self.raw_text: str = ""
        self.error: str = ""


class PDFParser:
    URL_REGEX = re.compile(
        r'https?://(?:[a-zA-Z0-9$-_@.&+!*(),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+',
        re.IGNORECASE
    )

    def parse_pdf(self, pdf_data: bytes) -> PDFParseResult:
        """
        Parses a PDF document from raw bytes.
        Extracts URLs, action objects (/Launch, /JS, /URI, /Action), and embedded images.
        """
        result = PDFParseResult()
        if not pdf_data:
            result.error = "PDF data is empty"
            return result

        # 1. Parse via PyMuPDF (pymupdf / fitz)
        try:
            doc = fitz.open(stream=pdf_data, filetype="pdf")
            max_pages = min(len(doc), 100)  # Decompression bomb cap

            for page_num in range(max_pages):
                page = doc[page_num]

                # Extract Links from page annotations
                links = page.get_links()
                for link in links:
                    uri = link.get("uri")
                    if uri and uri.strip():
                        clean_uri = uri.strip()
                        if clean_uri.startswith(("http://", "https://")):
                            result.urls.add(clean_uri)

                # Extract Text and search regex
                text = page.get_text("text") or ""
                result.raw_text += text + "\n"
                found_text_urls = self.URL_REGEX.findall(text)
                for u in found_text_urls:
                    result.urls.add(u.rstrip(r".,;)\]"))

                # Extract Images from Page
                image_list = page.get_images(full=True)
                for img_info in image_list:
                    xref = img_info[0]
                    try:
                        base_image = doc.extract_image(xref)
                        image_bytes = base_image.get("image")
                        if image_bytes:
                            result.extracted_images.append(image_bytes)
                    except Exception:
                        continue

            # Check low-level Catalog & Trailer dictionary objects for /Launch, /JS, /JavaScript, /Action
            self._scan_pdf_objects(doc, result)
            doc.close()

        except Exception as e:
            result.error = f"PyMuPDF parsing error: {str(e)}"

        # 2. Secondary Extraction via pdfminer.six for stream fallback & deep inspection
        try:
            self._pdfminer_deep_scan(pdf_data, result)
        except Exception:
            pass

        return result

    def _scan_pdf_objects(self, doc: fitz.Document, result: PDFParseResult) -> None:
        """
        Scans low-level PDF dictionary objects for suspicious action triggers (/Launch, /JS, /JavaScript).
        """
        try:
            for xref in range(1, doc.xref_length()):
                try:
                    obj_str = doc.xref_object(xref)
                    if not obj_str:
                        continue

                    # Check for JavaScript execution actions
                    if "/JS" in obj_str or "/JavaScript" in obj_str:
                        result.suspicious_actions.append(
                            f"Object #{xref} contains embedded JavaScript action (/JS or /JavaScript)"
                        )

                    # Check for external process execution (/Launch)
                    if "/Launch" in obj_str:
                        result.suspicious_actions.append(
                            f"Object #{xref} contains external application launch action (/Launch)"
                        )

                    # Check for /URI actions
                    if "/URI" in obj_str:
                        uri_matches = re.findall(r'/URI\s*\(([^)]+)\)', obj_str)
                        for m in uri_matches:
                            if m.startswith(("http://", "https://")):
                                result.urls.add(m)

                except Exception:
                    continue
        except Exception as e:
            result.suspicious_actions.append(f"PDF object inspection warning: {str(e)}")

    def _pdfminer_deep_scan(self, pdf_data: bytes, result: PDFParseResult) -> None:
        """
        Uses pdfminer.six to parse layout containers and raw streams for additional text & image extraction.
        """
        pdf_stream = io.BytesIO(pdf_data)
        try:
            page_count = 0
            for page_layout in extract_pages(pdf_stream):
                page_count += 1
                if page_count > 100:
                    break
                for element in page_layout:
                    if isinstance(element, LTTextContainer):
                        text = element.get_text()
                        found = self.URL_REGEX.findall(text)
                        for u in found:
                            result.urls.add(u.rstrip(r".,;)\]"))
                    elif isinstance(element, LTImage):
                        try:
                            stream = element.stream
                            if stream and hasattr(stream, "get_data"):
                                img_data = stream.get_data()
                                if img_data and img_data not in result.extracted_images:
                                    result.extracted_images.append(img_data)
                        except Exception:
                            continue
        except Exception:
            pass
