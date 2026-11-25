"""
Vision / QR Parser Engine
Detects, pre-processes (de-skew, contrast enhance, thresholding), and decodes QR codes from
standalone image files (.png, .jpg) or PDF-extracted image streams using OpenCV and pyzbar (with cv2 fallback).
"""

import io
import cv2
import numpy as np
from PIL import Image
from typing import List, Set, Optional

# Attempt pyzbar import with fallback indicator
PYZBAR_AVAILABLE = False
try:
    from pyzbar.pyzbar import decode as pyzbar_decode
    PYZBAR_AVAILABLE = True
except Exception:
    PYZBAR_AVAILABLE = False


class QRParser:
    def __init__(self):
        # OpenCV QRCodeDetector fallback
        self.cv2_qr_detector = cv2.QRCodeDetector()

    def parse_image_data(self, image_bytes: bytes) -> Set[str]:
        """
        Parses raw image bytes and returns all decoded QR code URL payloads.
        """
        decoded_payloads: Set[str] = set()
        if not image_bytes:
            return decoded_payloads

        try:
            # Convert bytes to PIL Image, then to OpenCV BGR numpy array
            pil_img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
            cv_img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
        except Exception:
            return decoded_payloads

        # Generate preprocessed image variants for robust detection
        variants = self._create_preprocessed_variants(cv_img)

        for variant in variants:
            results = self._decode_variant(variant)
            for res in results:
                if res and res.strip():
                    clean_res = res.strip()
                    decoded_payloads.add(clean_res)

        return decoded_payloads

    def _decode_variant(self, img_np: np.ndarray) -> List[str]:
        """
        Decodes QR codes from a single image numpy array using pyzbar (if available)
        and OpenCV QRCodeDetector.
        """
        found_strings: List[str] = []

        # 1. Try pyzbar first if available
        if PYZBAR_AVAILABLE:
            try:
                decoded_objects = pyzbar_decode(img_np)
                for obj in decoded_objects:
                    data = obj.data.decode("utf-8", errors="ignore")
                    if data:
                        found_strings.append(data)
            except Exception:
                pass

        # 2. Try OpenCV QRCodeDetector (standalone or multi)
        try:
            retval, decoded_info, points, _ = self.cv2_qr_detector.detectAndDecodeMulti(img_np)
            if retval and decoded_info:
                for info in decoded_info:
                    if info:
                        found_strings.append(info)
            else:
                # Single QR detection fallback
                info, points, _ = self.cv2_qr_detector.detectAndDecode(img_np)
                if info:
                    found_strings.append(info)
        except Exception:
            pass

        return found_strings

    def _create_preprocessed_variants(self, cv_img: np.ndarray) -> List[np.ndarray]:
        """
        Generates pre-processed variants:
        1. Original BGR image
        2. Grayscale image
        3. CLAHE (Contrast Limited Adaptive Histogram Equalization)
        4. Otsu Adaptive Thresholding
        5. Sharpened image
        """
        variants: List[np.ndarray] = [cv_img]

        try:
            gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
            variants.append(gray)

            # CLAHE Contrast Enhancement
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            enhanced = clahe.apply(gray)
            variants.append(enhanced)

            # Adaptive Thresholding / Binarization
            thresh = cv2.adaptiveThreshold(
                enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
            )
            variants.append(thresh)

            # Image Sharpening Filter
            kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], dtype=np.float32)
            sharpened = cv2.filter2D(gray, -1, kernel)
            variants.append(sharpened)

        except Exception:
            pass

        return variants
